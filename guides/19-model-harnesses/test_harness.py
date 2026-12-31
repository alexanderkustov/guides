"""Offline checks. No Ollama server, GPU, model weights or internet needed."""
import contextlib
import io
import json
import threading
import unittest
from unittest.mock import patch

import harness as h


class HarnessTests(unittest.TestCase):
    def test_decisions_and_correctness(self):
        for case, correct, decision in [
            ("split", 2, "HOLD: disagreement"), ("agree", 3, "DRAFT: human review required"),
            ("wrong", 0, "HOLD: wrong against the label"), ("timeout", 2, "HOLD: incomplete evidence"),
        ]:
            for workers in (1, 3):
                with self.subTest(case=case, workers=workers):
                    result = h.compare(h.MODELS, h.simulate(case), workers)
                    self.assertEqual(result["correct"], correct)
                    self.assertEqual(result["decision"], decision)
                    self.assertEqual([r["model"] for r in result["results"]], list(h.MODELS))

    def test_workers_can_overlap(self):
        # The barrier breaks if calls are submitted and awaited one by one.
        gate = threading.Barrier(3, timeout=5)
        def rendezvous(model):
            gate.wait()
            return h.simulate("agree")(model)
        self.assertEqual(h.compare(h.MODELS, rendezvous, 3)["correct"], 3)

    def test_malformed_uncited_and_action_fields_fail_closed(self):
        for raw in ["nonsense", "[]", '{"source":"Z","time":"09:00"}',
                    '{"source":"A","time":"09:45"}', '{"source":"B","time":"17:00"}',
                    '{"source":"B","time":"09:45","send":true}',
                    '{"source":"B","time":"09:45","time":"09:30"}',
                    '{"source":42,"time":false}', "x" * 513]:
            with self.subTest(raw=raw):
                self.assertEqual(h.review("test", lambda _: raw)["status"], "invalid")

    def test_quoted_time_can_be_the_wrong_time(self):
        for raw in ['{"source":"B","time":"09:30"}', '{"source":"C","time":"09:00"}']:
            result = h.compare(["one"], lambda _: raw, 1)
            self.assertEqual(result["correct"], 0)
            self.assertIn("wrong", result["decision"])

    def test_no_label_no_claim_of_correctness(self):
        result = h.compare(h.MODELS, h.simulate("agree"), 3, expected=None)
        self.assertIsNone(result["correct"])
        self.assertIn("human review", result["decision"])

    def test_abstention_and_failure(self):
        self.assertEqual(h.review("test", lambda _: '{"source":"?","time":"?"}')["status"], "abstained")
        def down(_):
            raise ConnectionRefusedError
        self.assertEqual(h.review("test", down)["status"], "unavailable")
        self.assertEqual(h.review(h.MODELS[1], h.simulate("timeout"))["status"], "timeout")

    def test_bounds(self):
        for models, workers in [([], 1), (["one", "one"], 2), (h.MODELS, 0), (h.MODELS, 4)]:
            with self.assertRaises(ValueError):
                h.compare(models, h.simulate("agree"), workers)

    def test_demo_does_not_contact_ollama(self):
        with patch("sys.argv", ["harness.py"]), patch.object(h, "local_request") as call:
            with contextlib.redirect_stdout(io.StringIO()) as output:
                h.main()
            call.assert_not_called()
            self.assertEqual(json.loads(output.getvalue())["mode"], "SIMULATED split")

    def test_missing_and_remote_tags_are_rejected_before_chat(self):
        inventory = {"models": [{"name": "hosted", "remote_host": "example.invalid"},
                                {"name": "test:cloud"}]}
        for model in ("missing", "hosted", "test:cloud"):
            with patch("sys.argv", ["harness.py", "--models", model]), \
                 patch.object(h, "local_request", return_value=inventory) as call, \
                 contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                try:
                    h.main()
                finally:
                    call.assert_called_once_with("/api/tags")

    def test_local_api_and_incomplete_answer(self):
        response = {"done": True, "message": {"content": '{"source":"B","time":"09:45"}'}}
        with patch.object(h, "local_request", return_value=response) as request:
            self.assertEqual(h.validate(h.ask("test")), h.EXPECTED)
            path, body = request.call_args.args
            self.assertEqual(path, "/api/chat")
            self.assertNotIn("tools", body)
            self.assertEqual(body["messages"][-1]["content"], h.BRIEF)
            response["done_reason"] = "length"
            self.assertEqual(h.review("test", h.ask)["status"], "invalid")


if __name__ == "__main__":
    unittest.main()
