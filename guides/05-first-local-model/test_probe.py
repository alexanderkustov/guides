import json
import unittest
from unittest.mock import Mock
from probe import CASES, installed_model, probe, result_matches, timing


def model_list():
    return {"models": [{"name": "qwen3.5:0.8b", "digest": "synthetic-digest"}]}


class ProbeTests(unittest.TestCase):
    def test_local_model_required(self):
        request = Mock(return_value=model_list())
        self.assertEqual(installed_model("qwen3.5:0.8b", request),
                         ("qwen3.5:0.8b", "synthetic-digest"))
        with self.assertRaises(ValueError):
            installed_model("not-installed:latest", request)

    def test_cloud_tag_rejected(self):
        request = Mock()
        with self.assertRaises(ValueError):
            installed_model("example:cloud", request)
        request.assert_not_called()

    def test_json_strict(self):
        expected = CASES[0][1]
        self.assertTrue(result_matches(json.dumps(expected), expected))
        for bad in ["not JSON", '{"item":"apples","quantity":3.0}',
                    '{"item":"apples","quantity":true}', '{"item":"bananas","quantity":3}',
                    '{"item":"apples","quantity":3,"extra":1}']:
            self.assertFalse(result_matches(bad, expected))

    def test_timing_units(self):
        report = timing({"load_duration": 1_000_000_000,
                         "total_duration": 2_000_000_000,
                         "eval_duration": 500_000_000, "eval_count": 10})
        self.assertEqual(report, {"load_s": 1.0, "server_s": 2.0, "output_tokens_per_s": 20.0})

    def test_missing_timing(self):
        self.assertIsNone(timing({})["output_tokens_per_s"])
        self.assertIsNone(timing({"eval_count": 10, "eval_duration": 0})["output_tokens_per_s"])

    def test_cases_and_request_settings(self):
        requests = []
        def fake(path, payload=None):
            if path == "/api/tags":
                return model_list()
            requests.append(payload)
            expected = CASES[len(requests) - 1][1]
            return {"response": json.dumps(expected), "done": True, "eval_count": 10,
                    "eval_duration": 500_000_000}
        report = probe("qwen3.5:0.8b", fake)
        self.assertEqual((report["passed"], report["total"]), (3, 3))
        self.assertEqual(len(requests), 3)
        for payload in requests:
            self.assertNotIn("tools", payload)
            self.assertEqual(payload["options"]["num_ctx"], 4096)
            self.assertFalse(payload["stream"])

    def test_incomplete_response_not_pass(self):
        request = Mock(side_effect=[model_list()] + [
            {"response": json.dumps(expected), "done": False} for _, expected in CASES])
        self.assertEqual(probe("qwen3.5:0.8b", request)["passed"], 0)


if __name__ == "__main__":
    unittest.main()
