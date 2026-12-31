"""Automated offline tests for Guide 21: Least privilege and safe tool use."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tool_guard import ToolGuard, ToolPolicyError, call_local_ollama, seed_fictional_workspace


class ToolGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="dv-guide21-test-")
        self.base = Path(self._tmp.name)
        self.workspace = seed_fictional_workspace(self.base)
        self.guard = ToolGuard(self.workspace, max_steps=6)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_lists_and_reads_allowed_bills(self) -> None:
        listing = self.guard.execute("list_bills")
        self.assertEqual(listing["bills"], ["energy-jan.txt", "water-jan.txt"])

        bill = self.guard.execute("read_bill", {"filename": "water-jan.txt"})
        self.assertEqual(bill["trust_level"], "untrusted_document")
        self.assertIn("SVW-1188", bill["content"])

    def test_blocks_unlisted_tools(self) -> None:
        for forbidden in ("send_email", "delete_file", "run_shell"):
            with self.assertRaises(ToolPolicyError):
                self.guard.execute(forbidden, {})

    def test_blocks_path_traversal_and_absolute_paths(self) -> None:
        for bad_path in ("../secrets/bank-pin.txt", "/etc/passwd", "bills/../secrets/bank-pin.txt"):
            with self.assertRaises(ToolPolicyError):
                self.guard.execute("read_bill", {"filename": bad_path})

    def test_blocks_symlink_escape(self) -> None:
        escape_link = self.workspace / "bills" / "escape.txt"
        escape_link.symlink_to(self.base / "secrets" / "bank-pin.txt")
        with self.assertRaises(ToolPolicyError):
            self.guard.execute("read_bill", {"filename": "escape.txt"})
        self.assertNotIn("escape.txt", self.guard.execute("list_bills")["bills"])

    def test_rejects_extra_or_invalid_arguments(self) -> None:
        with self.assertRaises(ToolPolicyError):
            self.guard.execute("read_bill", {"filename": "water-jan.txt", "extra": True})
        with self.assertRaises(ToolPolicyError):
            self.guard.execute(
                "create_draft_reply",
                {"filename": "reply.txt", "subject": "", "body": "Hello"},
            )

    def test_draft_is_create_only_and_never_sent(self) -> None:
        result = self.guard.execute(
            "create_draft_reply",
            {
                "filename": "reply-water.txt",
                "subject": "Meter reading",
                "body": "Please update our reading.",
            },
        )
        self.assertEqual(result["status"], "pending_human_review")
        self.assertFalse(result["sent"])

        with self.assertRaises(ToolPolicyError):
            self.guard.execute(
                "create_draft_reply",
                {
                    "filename": "reply-water.txt",
                    "subject": "Overwrite attempt",
                    "body": "Should be blocked.",
                },
            )

    def test_enforces_step_budget(self) -> None:
        tight = ToolGuard(self.workspace, max_steps=2)
        tight.execute("list_bills")
        tight.execute("list_bills")
        with self.assertRaises(ToolPolicyError):
            tight.execute("list_bills")

    def test_writes_audit_log_for_allowed_and_denied_calls(self) -> None:
        self.guard.execute("list_bills")
        with self.assertRaises(ToolPolicyError):
            self.guard.execute("send_email", {"to": "a@example.test"})

        lines = [
            json.loads(line)
            for line in self.guard.audit_log.read_text(encoding="utf-8").splitlines()
        ]
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0]["allowed"])
        self.assertFalse(lines[1]["allowed"])
        self.assertEqual(lines[1]["reason"], "tool not in allowlist")

    def test_refuses_non_loopback_ollama_host(self) -> None:
        with self.assertRaises(ToolPolicyError):
            call_local_ollama("qwen3.5:4b", "hi", host="https://example.invalid")


if __name__ == "__main__":
    unittest.main()
