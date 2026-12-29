import asyncio,copy,datetime as dt,json,tempfile
from pathlib import Path
import unittest
import admin as a

DATE=dt.date(2027,1,4)
def records():return json.loads((a.BASE/"records.json").read_text())["notices"]
def memory():return a.load_memory()
def plan(rows=None,mem=None):
    return a.plan([r for r in records() if r["scope"]=="household"] if rows is None else rows,
                  a.active_memory(memory() if mem is None else mem),DATE)

class PlanningTests(unittest.TestCase):
    def test_current_memory_horizon(self):
        r=plan();self.assertEqual(r["through"],"2027-01-10");self.assertEqual(r["memory_ids"],["m2","m3"])
    def test_due_order_and_overdue(self):
        r=plan();self.assertEqual([n["id"] for n in r["due"]],["insurance","electrician","washer"])
        self.assertEqual(r["due"][0]["urgency"],"overdue")
    def test_undated_review_and_exclusions(self):
        r=plan();self.assertEqual([n["id"] for n in r["needs_date"]],["undated"])
        self.assertTrue(all(n["id"] not in {"water","future","work"} for n in r["due"]))
    def test_duplicate_revision(self):
        m=memory();r=copy.deepcopy(m[0]);r["id"]="dup";m.append(r)
        with self.assertRaises(ValueError):a.active_memory(m)
    def test_wrong_scope_denied(self):
        with self.assertRaises(ValueError):plan(records())
    def test_missing_required_memory(self):
        m=[r for r in memory() if r["key"]!="horizon_days"]
        with self.assertRaises(ValueError):a.active_memory(m)
    def test_create_only_output(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);path=a.save({"draft":"first"},root)
            with self.assertRaises(FileExistsError):a.save({"draft":"second"},root)
            self.assertEqual(json.loads(path.read_text()),{"draft":"first"})

class ConnectorTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_brief_and_receipt(self):
        async with a.new_client() as c:
            r=await a.brief(c,DATE,"washer")
            self.assertEqual(r["tool_trace"],["list_household_notices","lookup_receipt"])
            self.assertEqual(r["draft_context"]["receipt"]["receipt_reference"],"RECEIPT-001")
            self.assertEqual(r["draft"]["status"],"draft_for_review")
    async def test_no_receipt_without_draft(self):
        async with a.new_client() as c:
            r=await a.brief(c,DATE)
            self.assertEqual(r["tool_trace"],["list_household_notices"])
            self.assertNotIn("draft",r)
    async def test_arbitrary_tool_and_completed_task_refused(self):
        async with a.new_client() as c:
            with self.assertRaises(ValueError):await a.call(c,"shell",{})
            with self.assertRaises(ValueError):await a.brief(c,DATE,"water")
    async def test_model_adapter_uses_selected_context(self):
        async with a.new_client() as c:r=await a.brief(c,DATE,"washer")
        def send(port,path,payload=None):
            if path=="/api/tags":return {"models":[{"name":"qwen3.5:4b"}]}
            data=json.loads(payload["messages"][1]["content"])
            self.assertEqual(data["notice"]["id"],"washer")
            self.assertNotIn("insurance",payload["messages"][1]["content"])
            return {"done":True,"message":{"content":'{"task_id":"washer","message":"Hello, could you confirm next steps?"}'}}
        result=a.model_draft(r["draft_context"],"qwen3.5:4b",send=send)
        self.assertEqual(result["status"],"draft_for_review")
    def test_wrong_model_reference_refused(self):
        def send(port,path,payload=None):
            if path=="/api/tags":return {"models":[{"name":"qwen3.5:4b"}]}
            return {"done":True,"message":{"content":'{"task_id":"other","message":"Hi"}'}}
        with self.assertRaises(ValueError):
            a.model_draft({"notice":{"id":"washer"}},"qwen3.5:4b",send=send)

if __name__=="__main__":unittest.main()
