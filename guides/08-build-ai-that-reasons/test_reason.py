import json
import unittest
from unittest.mock import patch
import reason as r

class ReasoningTests(unittest.TestCase):
    def test_complete_search(self):
        result = r.search()
        self.assertEqual(result["checked"], 6)
        self.assertEqual(result["valid"], 1)
        self.assertEqual(result["best"]["route"], ["pharmacy", "post", "grocer"])
        self.assertEqual(result["best"]["home_at"], "16:57")

    def test_nearest_first_fails(self):
        result = r.verify(["grocer", "pharmacy", "post"])
        self.assertFalse(result["ok"])
        self.assertIn("pharmacy", result["reason"])

    def test_missing_or_duplicate_stop_refused(self):
        for route in ([], ["grocer","post","post"], ["grocer","post","other"], [[], "post","grocer"]):
            self.assertFalse(r.verify(route)["ok"])

    def test_exact_closing_and_deadline(self):
        self.assertTrue(r.verify(["pharmacy","post","grocer"], 3)["ok"])
        self.assertEqual(r.verify(["pharmacy","post","grocer"],3)["home_at"],"17:00")
        self.assertFalse(r.verify(["pharmacy","post","grocer"],4)["ok"])
        with patch.dict(r.STOPS, {"pharmacy":{"duration":5,"closes":17}}):
            self.assertTrue(r.verify(["pharmacy","post","grocer"])["ok"])

    def test_proven_infeasible(self):
        self.assertEqual(r.search(15)["status"], "no_feasible_route")
        self.assertEqual(r.search(15)["checked"], 6)

    def test_repair_uses_feedback(self):
        def propose(trace):
            if not trace:
                return '{"route":["grocer","pharmacy","post"]}'
            self.assertIn("pharmacy", trace[-1]["check"]["reason"])
            return '{"route":["pharmacy","post","grocer"]}'
        result = r.repair(propose)
        self.assertEqual(result["status"], "verified")
        self.assertEqual(len(result["attempts"]), 2)

    def test_bad_json_bounded(self):
        result = r.repair(lambda _: "not JSON")
        self.assertEqual(result["status"],"unverified")
        self.assertEqual(len(result["attempts"]),3)

    def test_model_mock(self):
        def request(path,payload=None):
            if path=="/api/tags":
                return {"models":[{"name": "qwen3.5:4b"}]}
            self.assertEqual(path,"/api/chat")
            self.assertEqual(payload["format"],"json")
            self.assertIn("symmetric_travel_minutes",payload["messages"][1]["content"])
            return {"done":True,"message":{"content":'{"route":["pharmacy","post","grocer"]}'}}
        result=r.repair(r.model_proposer("qwen3.5:4b",request=request))
        self.assertEqual(result["status"],"verified")
        with self.assertRaises(ValueError):
            r.model_proposer("qwen3.5:cloud",request=request)

if __name__=="__main__":
    unittest.main()
