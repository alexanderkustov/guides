import tempfile
import unittest
from pathlib import Path
from prepare_local import harden, new_env, prepare, SOURCE, TARGET

SAMPLE = """    - 11434:11434
      - 5678:5678
      - 6333:6333
      - ./shared:/data/shared
    - N8N_DIAGNOSTICS_ENABLED=false
  container_name: ollama
"""


class PrepareTests(unittest.TestCase):
    def test_all_ports_loopback(self):
        result = harden(SAMPLE)
        for port in (11434, 5678, 6333):
            self.assertIn(f"127.0.0.1:{port}:{port}", result)

    def test_read_only_local_only(self):
        result = harden(SAMPLE)
        self.assertIn("./shared:/data/shared:ro", result)
        self.assertIn("OLLAMA_NO_CLOUD=1", result)
        self.assertIn("N8N_BLOCK_ENV_ACCESS_IN_NODE=true", result)
        self.assertIn("N8N_RESTRICT_FILE_ACCESS_TO=/data/shared", result)

    def test_unknown_layout(self):
        with self.assertRaises(ValueError):
            harden(SAMPLE.replace("6333:6333", "6334:6333"))

    def test_unique_random_secrets(self):
        first, second = new_env(), new_env()
        def values(s):
            return dict(line.split("=", 1) for line in s.splitlines())
        for key in ("POSTGRES_PASSWORD", "N8N_ENCRYPTION_KEY",
                    "N8N_USER_MANAGEMENT_JWT_SECRET"):
            self.assertEqual(len(values(first)[key]), 64)
            self.assertNotEqual(values(first)[key], values(second)[key])

    def test_existing_files_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / SOURCE).write_text(SAMPLE)
            prepare(root)
            saved = (root / ".env").read_text()
            self.assertTrue((root / TARGET).exists())
            with self.assertRaises(FileExistsError):
                prepare(root)
            self.assertEqual((root / ".env").read_text(), saved)

    def test_no_write_on_unexpected_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / SOURCE).write_text("not the pinned layout")
            with self.assertRaises(ValueError):
                prepare(root)
            self.assertFalse((root / ".env").exists())


if __name__ == "__main__":
    unittest.main()
