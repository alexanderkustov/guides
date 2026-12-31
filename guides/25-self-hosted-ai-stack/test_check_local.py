"""Offline response fixtures; no live services or network calls."""
import json
import unittest
from unittest.mock import patch
from check_local import check_stack, get


class LocalSmokeTests(unittest.TestCase):
    def response(self, port, path):
        fixtures = {
            (5678, "/healthz/readiness"): b'{"status":"ok"}',
            (6333, "/readyz"): b"healthz check passed",
            (11434, "/api/tags"): b'{"models":[{"name":"qwen3.5:0.8b"},{"name":"nomic-embed-text:latest"}]}',
            (6333, "/collections/warranty_lab"): b'{"status":"ok","result":{"points_count":1}}',
        }
        return fixtures[(port, path)]

    def test_readiness_and_fixture(self):
        result = check_stack(self.response, "qwen3.5:0.8b", "nomic-embed-text:latest", True)
        self.assertEqual(len(result), 4)
        self.assertEqual(set(result.values()), {"PASS"})

    def test_missing_tag(self):
        result = check_stack(self.response, "not-installed", "nomic-embed-text:latest")
        self.assertEqual(result["Ollama requested model tags"], "FAIL")

    def test_unavailable_database(self):
        def fail_db(port, path):
            if port == 5678:
                raise ConnectionRefusedError()
            return self.response(port, path)
        result = check_stack(fail_db, "qwen3.5:0.8b", "nomic-embed-text:latest")
        self.assertEqual(result["n8n readiness / database connectivity"], "FAIL")
        self.assertEqual(result["Qdrant readiness"], "PASS")

    def test_empty_fixture(self):
        def empty(port, path):
            if path == "/collections/warranty_lab":
                return json.dumps({"status":"ok","result":{"points_count":0}}).encode()
            return self.response(port, path)
        result = check_stack(empty, "qwen3.5:0.8b", "nomic-embed-text:latest", True)
        self.assertEqual(result["Qdrant nonempty fictional warranty collection"], "FAIL")

    @patch("check_local.http.client.HTTPConnection")
    def test_no_redirect_external_host(self, connection):
        response = connection.return_value.getresponse.return_value
        response.read.return_value = b"redirect"
        response.status = 302
        with self.assertRaises(ValueError):
            get(5678, "/healthz/readiness")
        connection.assert_called_once_with("127.0.0.1", 5678, timeout=5)
        connection.return_value.request.assert_called_once_with(
            "GET", "/healthz/readiness", headers={"Accept": "application/json"})


if __name__ == "__main__":
    unittest.main()

