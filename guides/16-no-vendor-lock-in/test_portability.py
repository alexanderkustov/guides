"""Offline contract and adapter integration tests; no actual model inference."""
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from model import Model, ModelError
from evaluate import check, run, ROOT


class Handler(BaseHTTPRequestHandler):
    requests = []

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.requests.append(payload)
        note = payload["messages"][-1]["content"]
        expected = next((p.with_suffix(".expected.json").read_text()
                         for p in (ROOT / "examples").glob("*.txt")
                         if p.read_text() in note), "[]")
        if self.path == "/fail":
            self.send_error(503)
            return
        body = ({"message": {"content": expected}} if self.path == "/api/chat"
                else {"choices": [{"message": {"content": expected}}]})
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def log_message(self, *args):
        pass


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_two_adapters_same_contract(self):
        for api, path in [("ollama", "/api/chat"), ("compatible", "/v1/chat/completions")]:
            with self.subTest(api=api):
                results = run(Model(api, "stub", self.base + path).complete)
                self.assertEqual(len(results), 4)
                self.assertTrue(all(r["pass"] for r in results))

    def test_failed_primary_then_local_fallback(self):
        primary = run(Model("ollama", "stub", self.base + "/fail").complete)
        self.assertTrue(all(not r["pass"] and "error" in r for r in primary))
        fallback = run(Model("compatible", "stub", self.base + "/v1/chat/completions").complete)
        self.assertTrue(all(r["pass"] for r in fallback))

    def test_block_remote_default(self):
        with self.assertRaises(ModelError):
            Model("compatible", "x", "https://example.com/v1/chat/completions").complete("a","b")

    def test_block_insecure_remote_even_with_permission(self):
        with self.assertRaises(ModelError):
            Model("compatible", "x", "http://example.com/v1/chat/completions", True).complete("a","b")

    def test_empty_agreement(self):
        self.assertTrue(check("[]", []))
        self.assertFalse(check('[{"owner":"Sam","action":"pay","deadline":null}]', []))

    def test_reject_invalid_json(self):
        self.assertFalse(check("Just a summary", []))
        self.assertFalse(check("{}", []))

    def test_reject_guessed_owner(self):
        expected = [{"owner":"unassigned","action":"replace the kettle","deadline":None}]
        self.assertFalse(check('[{"owner":"Sam","action":"replace the kettle","deadline":null}]', expected))

    def test_reject_omission_and_duplicate(self):
        row = {"owner":"Sam","action":"book","deadline":"Friday"}
        self.assertFalse(check("[]", [row]))
        self.assertFalse(check(json.dumps([row, row]), [row]))

    def test_order_independent(self):
        a = {"owner":"Sam","action":"book","deadline":"Friday"}
        b = {"owner":"Priya","action":"print","deadline":None}
        self.assertTrue(check(json.dumps([b,a]), [a,b]))


if __name__ == "__main__":
    unittest.main()
