"""Offline regression tests for Guide 23; no real model or OS scheduler calls."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from routine_runner import (
    FICTIONAL_ITEMS, RoutineConfig, RoutineLock, call_local_ollama_summary,
    run_weekly_routine, scheduled_for, write_new_draft,
)

SCRIPT = Path(__file__).with_name("routine_runner.py")


class RoutineRunnerTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="dv-guide23-test-")
        self.root = Path(self._tmp.name)
        self.workspace = self.root / "workspace"
        self.config = RoutineConfig(self.workspace, "UTC")
        self.sunday = datetime(2026, 1, 11, 19, 0, tzinfo=timezone.utc)

    def tearDown(self):
        self._tmp.cleanup()

    def test_normal_run_creates_pending_draft_and_logs(self):
        result = run_weekly_routine(self.config, FICTIONAL_ITEMS, now=self.sunday)
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["notify"])
        draft = json.loads((self.workspace / result["draft_path"]).read_text())
        self.assertEqual(draft["status"], "PENDING_HUMAN_REVIEW")
        self.assertFalse(draft["external_actions_taken"])
        self.assertEqual(draft["deterministic_items"], FICTIONAL_ITEMS)
        self.assertEqual(json.loads((self.workspace / "runs.jsonl").read_text()), result)

    def test_monday_wake_is_same_week_and_preserves_human_edit(self):
        first = run_weekly_routine(self.config, FICTIONAL_ITEMS, now=self.sunday)
        path = self.workspace / first["draft_path"]
        path.write_text('{"human_edit":true}')
        monday = datetime(2026, 1, 12, 9, 0, tzinfo=timezone.utc)
        second = run_weekly_routine(self.config, FICTIONAL_ITEMS, now=monday)
        self.assertEqual(first["week"], second["week"])
        self.assertEqual(second["status"], "skipped_already_completed")
        self.assertEqual(path.read_text(), '{"human_edit":true}')
        self.assertEqual(len((self.workspace / "runs.jsonl").read_text().splitlines()), 2)

    def test_zone_controls_schedule_and_quiet_hours(self):
        utc_dt = datetime(2026, 1, 11, 12, 0, tzinfo=timezone.utc)
        local, slot = scheduled_for(utc_dt, "Asia/Bangkok")
        self.assertEqual(local.hour, 19)
        self.assertEqual(local, slot)
        late = datetime(2026, 1, 11, 16, 30, tzinfo=timezone.utc)
        result = run_weekly_routine(RoutineConfig(self.workspace, "Asia/Bangkok"),
                                    FICTIONAL_ITEMS, now=late)
        self.assertTrue(result["quiet_hours"])
        self.assertFalse(result["notify"])
        self.assertTrue((self.workspace / result["draft_path"]).is_file())

    def test_dst_week_uses_local_time(self):
        summer = datetime(2026, 7, 12, 17, 59, tzinfo=timezone.utc)
        local, slot = scheduled_for(summer, "Europe/London")
        self.assertEqual(local.hour, 18)
        self.assertEqual(slot.date().isoformat(), "2026-07-05")
        summer = datetime(2026, 7, 12, 18, 0, tzinfo=timezone.utc)
        local, slot = scheduled_for(summer, "Europe/London")
        self.assertEqual(local.hour, 19)
        self.assertEqual(slot.date().isoformat(), "2026-07-12")

    def test_model_failure_degrades_without_losing_items(self):
        def failing_model(items):
            items[0]["title"] = "Mutated"
            raise RuntimeError("Offline")
        result = run_weekly_routine(self.config, FICTIONAL_ITEMS, now=self.sunday, model_fn=failing_model)
        self.assertEqual(result["model_status"], "degraded:RuntimeError")
        draft = json.loads((self.workspace / result["draft_path"]).read_text())
        self.assertIsNone(draft["optional_model_intro"])
        self.assertEqual(draft["deterministic_items"], FICTIONAL_ITEMS)

    def test_dry_run_calls_no_model_writes_nothing(self):
        def forbidden(_items):
            self.fail("dry-run must not invoke the model")
        result = run_weekly_routine(self.config, FICTIONAL_ITEMS, now=self.sunday,
                                    dry_run=True, model_fn=forbidden)
        self.assertEqual(result["status"], "dry_run")
        self.assertFalse(self.workspace.exists())

    def test_create_only_publication_never_overwrites(self):
        path = self.root / "draft.json"
        path.write_text("human-owned")
        with self.assertRaises(FileExistsError):
            write_new_draft(path, {"new": True})
        self.assertEqual(path.read_text(), "human-owned")
        self.assertEqual(list(self.root.glob(".pending-*")), [])

    def test_live_old_lock_blocks_and_crashed_owner_releases(self):
        self.workspace.mkdir()
        lock_path = self.workspace / ".weekly-briefing.lock"
        child = subprocess.Popen(
            [sys.executable, "-c",
             "from routine_runner import RoutineLock; from pathlib import Path; "
             "import sys,time; lock=RoutineLock(Path(sys.argv[1])); "
             "assert lock.acquire(); print('ready', flush=True); time.sleep(60)",
             str(lock_path)], cwd=SCRIPT.parent, stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual(child.stdout.readline().strip(), "ready")
            inode = lock_path.stat().st_ino
            # A still-live owner wins even when its inode appears very old.
            os.utime(lock_path, (1, 1))
            result = run_weekly_routine(self.config, FICTIONAL_ITEMS, now=self.sunday)
            self.assertEqual(result["status"], "skipped_locked")
            self.assertFalse((self.workspace / "drafts" / "briefing-2026-W02.json").exists())
            child.kill()
            child.wait(timeout=5)
            recovered = run_weekly_routine(self.config, FICTIONAL_ITEMS, now=self.sunday)
            self.assertEqual(recovered["status"], "completed")
            self.assertEqual(lock_path.stat().st_ino, inode)
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=5)
            child.stdout.close()

    def test_two_live_cli_processes_only_create_one_draft(self):
        items = self.root / "items.json"
        items.write_text(json.dumps(FICTIONAL_ITEMS))
        args = [sys.executable, str(SCRIPT), "--items", str(items), "--workspace",
                str(self.workspace), "--timezone", "UTC"]
        procs = [subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True) for _ in range(2)]
        rows = []
        try:
            for child in procs:
                out, err = child.communicate(timeout=15)
                self.assertEqual(child.returncode, 0, err)
                rows.append(json.loads(out))
        finally:
            for child in procs:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=5)
        self.assertEqual(sum(row["status"] == "completed" for row in rows), 1)
        self.assertTrue(any(row["status"] in ("skipped_locked", "skipped_already_completed") for row in rows))
        self.assertEqual(len(list((self.workspace / "drafts").glob("briefing-*.json"))), 1)
        self.assertEqual(len((self.workspace / "runs.jsonl").read_text().splitlines()), 2)

    def test_cli_persistent_entrypoint_and_dry_run(self):
        items = self.root / "items.json"
        items.write_text(json.dumps(FICTIONAL_ITEMS))
        args = [sys.executable, str(SCRIPT), "--items", str(items), "--workspace",
                str(self.workspace), "--timezone", "Europe/London"]
        def run(extra):
            return subprocess.run(args + extra, text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(run(["--dry-run"]).stdout)["status"], "dry_run")
        self.assertFalse(self.workspace.exists())
        self.assertEqual(json.loads(run([]).stdout)["status"], "completed")
        self.assertTrue((self.workspace / "runs.jsonl").exists())
        self.assertEqual(json.loads(run([]).stdout)["status"], "skipped_already_completed")
        self.assertNotEqual(subprocess.run([sys.executable, str(SCRIPT)],
                                           capture_output=True).returncode, 0)

    def test_cli_rejects_invalid_items_before_writing(self):
        items = self.root / "items.json"
        items.write_text('[{"id":"1","due":"2026-99-99","title":"wrong"}]')
        result = subprocess.run([sys.executable, str(SCRIPT), "--items", str(items),
                                 "--workspace", str(self.workspace), "--timezone", "UTC"],
                                capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.workspace.exists())

    def test_local_model_requires_confirmation_and_local_tag(self):
        with patch("routine_runner._local_json") as request:
            with self.assertRaises(ValueError):
                call_local_ollama_summary("qwen:4b", FICTIONAL_ITEMS)
            request.assert_not_called()
            request.return_value = {"models": [{"name": "qwen:4b", "remote_host": "remote"}]}
            with self.assertRaises(ValueError):
                call_local_ollama_summary("qwen:4b", FICTIONAL_ITEMS, local_only_confirmed=True)
            self.assertEqual(request.call_count, 1)

    def test_redirect_local_api_response_is_not_followed(self):
        response = unittest.mock.Mock(status=302)
        response.read.return_value = b""
        connection = unittest.mock.Mock()
        connection.getresponse.return_value = response
        with patch("routine_runner.http.client.HTTPConnection", return_value=connection) as factory:
            from routine_runner import _local_json
            with self.assertRaises(RuntimeError):
                _local_json("/api/tags", None, 30)
            factory.assert_called_once_with("127.0.0.1", 11434, timeout=30)
            self.assertEqual(connection.request.call_count, 1)
            connection.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
