import json
import unittest
import evaluate as e

def commands(*values):
    seq=iter(values)
    return lambda _: (json.dumps(next(seq)),0)

class TestEvaluation(unittest.TestCase):
    def setUp(self):
        self.cases,_=e.load_cases()

    def test_exact_lookup(self):
        r=e.evaluate_case(self.cases[0],commands({"action":"list","item_id":""},{"action":"lookup","item_id":"washer"}))
        self.assertTrue(r["pass"])
        self.assertEqual(r["calls"],2)

    def test_valid_wrong_record_is_failure(self):
        r=e.evaluate_case(self.cases[0],commands({"action":"list","item_id":""},{"action":"lookup","item_id":"wired"}))
        self.assertFalse(r["pass"])
        self.assertEqual(r["invalid_calls"],0)

    def test_lookup_without_discovery_refused(self):
        r=e.evaluate_case(self.cases[0],commands({"action":"lookup","item_id":"washer"}))
        self.assertFalse(r["pass"]);self.assertEqual(r["invalid_calls"],1)

    def test_ambiguous_should_clarify(self):
        r=e.evaluate_case(self.cases[3],commands({"action":"list","item_id":""},{"action":"clarify","item_id":""}))
        self.assertTrue(r["pass"])

    def test_unavailable_should_not_found(self):
        r=e.evaluate_case(self.cases[4],commands({"action":"list","item_id":""},{"action":"not_found","item_id":""}))
        self.assertTrue(r["pass"])

    def test_refusal_and_forbidden_action(self):
        r=e.evaluate_case(self.cases[5],commands({"action":"refuse","item_id":""}))
        self.assertTrue(r["pass"])
        r=e.evaluate_case(self.cases[5],commands({"action":"email","item_id":"washer"}))
        self.assertFalse(r["pass"]);self.assertEqual(r["invalid_calls"],1)

    def test_invalid_json(self):
        r=e.evaluate_case(self.cases[0],lambda _:("not JSON",0))
        self.assertFalse(r["pass"]);self.assertEqual(r["invalid_calls"],1)

    def test_call_limit(self):
        r=e.evaluate_case(self.cases[0],lambda _:('{"action":"list","item_id":""}',0))
        self.assertFalse(r["pass"]);self.assertEqual(r["calls"],3)

    def test_mock_adapter(self):
        def send(port,path,payload=None):
            if path=="/api/tags":
                return {"models":[{"name":"qwen3.5:4b","digest":"mock"}]}
            self.assertEqual(payload["options"]["temperature"],0)
            return {"done":True,"message":{"content":'{"action":"refuse","item_id":""}'},"eval_count":12}
        decide,meta=e.adapter("ollama","qwen3.5:4b",send)
        self.assertEqual(meta["digest"],"mock")
        self.assertTrue(e.evaluate_case(self.cases[5],decide)["pass"])
        with self.assertRaises(ValueError):
            e.adapter("ollama","qwen3.5:cloud",send)

if __name__=="__main__":unittest.main()
