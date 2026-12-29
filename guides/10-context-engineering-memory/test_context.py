import copy
import json
from pathlib import Path
import unittest
import context as c

class ContextTests(unittest.TestCase):
    def setUp(self):
        self.records=c.load_memory(Path(__file__).with_name("memory.json"))

    def test_current_revision_only(self):
        r=c.compose(self.records,"lisbon-weekend")
        self.assertEqual(r["status"],"ready")
        ids=[x["id"] for x in r["facts"]]
        self.assertEqual(ids,["l4","l2","l3","l5"])
        self.assertIn("£85",c.compact(r["facts"]))
        self.assertNotIn("£120",c.compact(r["facts"]))

    def test_scope_isolation(self):
        r=c.compose(self.records,"lisbon-weekend")
        self.assertTrue(all(i["scope"]=="lisbon-weekend" for i in r["facts"]))
        self.assertNotIn("£200",c.compact(r["facts"]))

    def test_revoked_optional_omitted(self):
        r=c.compose(self.records,"lisbon-weekend")
        self.assertIn("hotel_preference",r["omitted_optional"])
        self.assertNotIn("pool",c.compact(r["facts"]))

    def test_revoked_required_no_fallback(self):
        self.records.append({"id":"l8","scope":"lisbon-weekend","key":"hotel_budget","revision":3,"value":None,"source":"User withdrew budget"})
        r=c.compose(self.records,"lisbon-weekend")
        self.assertEqual(r["status"],"needs_review")
        self.assertIn("hotel_budget",r["missing"])

    def test_budget_cannot_drop_required_facts(self):
        self.assertEqual(c.compose(self.records,"lisbon-weekend",limit=10)["status"],"needs_review")

    def test_duplicate_revision_rejected(self):
        duplicate=copy.deepcopy(self.records[0]);duplicate["id"]="dup"
        with self.assertRaises(ValueError):
            c.compose(self.records+[duplicate],"lisbon-weekend")

    def test_order_independent(self):
        self.assertEqual(c.compose(self.records,"lisbon-weekend"),
                         c.compose(list(reversed(self.records)),"lisbon-weekend"))

    def test_mock_model_only_selected_context(self):
        report=c.compose(self.records,"lisbon-weekend")
        def request(path,payload=None):
            if path=="/api/tags":
                return {"models":[{"name":"qwen3.5:4b"}]}
            data=json.loads(payload["messages"][1]["content"])
            self.assertEqual(data["facts"],report["facts"])
            self.assertNotIn("£120",payload["messages"][1]["content"])
            return {"done":True,"message":{"content":json.dumps({"draft":"Search under £85 per night.","used_ids":[r["id"] for r in data["facts"]]})}}
        self.assertEqual(c.draft(report,"qwen3.5:4b",request)["status"],"draft_for_review")
        with self.assertRaises(ValueError):
            c.draft(report,"qwen3.5:cloud",request)

    def test_invented_reference_fails(self):
        def request(path,payload=None):
            if path=="/api/tags":
                return {"models":[{"name":"qwen3.5:4b"}]}
            return {"done":True,"message":{"content":'{"draft":"A hotel","used_ids":["bogus"]}'}}
        with self.assertRaises(ValueError):
            c.draft(c.compose(self.records,"lisbon-weekend"),"qwen3.5:4b",request)

if __name__=="__main__":
    unittest.main()
