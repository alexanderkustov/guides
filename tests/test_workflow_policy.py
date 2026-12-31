import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from workflow_policy import (MCP_FILES, action_ref, lint_repository, lint_workflow, load_yaml)

BASE = {"on": {"push": {}}, "permissions": {"contents": "read"}, "jobs": {"check": {"steps": [{"uses": "actions/checkout@" + "a" * 40}]}}}


class PolicyTests(unittest.TestCase):
    def lint(self, data, repo="website", path=".github/workflows/test.yml"):
        return lint_workflow(data, repo, path)

    def test_valid(self):
        self.assertEqual([], self.lint(BASE))

    def test_missing_or_broad_permissions(self):
        for p in (None, "write-all", "read-all", {"contents": "write"}):
            bad = copy.deepcopy(BASE)
            bad["permissions"] = p
            self.assertTrue(self.lint(bad))

    def test_job_escalation(self):
        bad = copy.deepcopy(BASE)
        bad["jobs"]["check"]["permissions"] = {"contents": "write"}
        self.assertTrue(self.lint(bad))

    def test_codeql_exception_is_exact(self):
        good = copy.deepcopy(BASE)
        good["jobs"] = {"analyze": {"permissions": {"contents": "read", "security-events": "write"}}}
        self.assertFalse(self.lint(good, "guides", ".github/workflows/codeql.yml"))
        self.assertTrue(self.lint(good, "website", ".github/workflows/codeql.yml"))
        self.assertTrue(self.lint(good, "guides", ".github/workflows/random.yml"))
        good["jobs"]["analyze"]["permissions"]["contents"] = "write"
        self.assertTrue(self.lint(good, "guides", ".github/workflows/codeql.yml"))

    def test_privileged_target_trigger(self):
        good = copy.deepcopy(BASE)
        good["on"] = {"pull_request_target": {}}
        good["jobs"] = {"analyze": {"permissions": {"security-events": "write"}}}
        self.assertTrue(self.lint(good, "guides", ".github/workflows/codeql.yml"))

    def test_unpinned_remote_actions(self):
        for ref in ("actions/checkout@v7", "org/action@main", "org/action@" + "a"*39, "docker://alpine:latest", "org/action@${{ inputs.ref }}"):
            self.assertFalse(action_ref(ref))
            bad = copy.deepcopy(BASE)
            bad["jobs"]["check"]["steps"][0]["uses"] = ref
            self.assertTrue(self.lint(bad))
        self.assertTrue(action_ref("org/repo/action@" + "b"*40))
        self.assertTrue(action_ref("docker://alpine@sha256:" + "b"*64))

    def test_reusable_workflow(self):
        bad = copy.deepcopy(BASE)
        bad["jobs"]["check"] = {"uses": "org/repo/.github/workflows/build.yml@main"}
        self.assertTrue(self.lint(bad))
        bad["jobs"]["check"]["uses"] = "org/repo/.github/workflows/build.yml@" + "a"*40
        self.assertFalse(self.lint(bad))

    def test_duplicate_yaml_key(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.yml"
            path.write_text("permissions: {}\npermissions: write-all\n")
            with self.assertRaises(ValueError):
                load_yaml(path)

    def test_local_composite_and_mcp_pin(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            workflow = root / ".github/workflows/check.yml"
            workflow.parent.mkdir(parents=True)
            workflow.write_text("on: push\npermissions: {}\njobs:\n  check:\n    steps:\n      - uses: ./.github/actions/local\n")
            for path in MCP_FILES:
                p = root / path
                p.parent.mkdir(parents=True)
                p.write_text("mcp==2.4.1\n")
            self.assertFalse(lint_repository(root, "guides"))
            (root / MCP_FILES[1]).write_text("mcp==2.4.2\n")
            self.assertTrue(lint_repository(root, "guides"))
            action = root / ".github/actions/local/action.yml"
            action.parent.mkdir(parents=True)
            action.write_text("runs:\n  using: composite\n  steps:\n    - uses: actions/checkout@v7\n")
            self.assertTrue(any("composite" in e or "action.yml" in e for e in lint_repository(root, "guides")))


if __name__ == "__main__":
    unittest.main()
