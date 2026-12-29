import json
import unittest
from client import new_client, discover, call, ask, local_decider

def connected(fn):
    async def test(self):
        async with new_client() as client:
            self.client=client
            await fn(self)
    return test

class ConnectorTest(unittest.IsolatedAsyncioTestCase):
    @connected
    async def test_discovery_real_stdio(self):
        tools=await discover(self.client)
        self.assertEqual({x["function"]["name"] for x in tools},{"list_items","lookup_receipt"})
        lookup=next(t["function"] for t in tools if t["function"]["name"]=="lookup_receipt")
        self.assertEqual(lookup["parameters"]["properties"]["item_id"]["type"],"string")

    @connected
    async def test_record_real_stdio(self):
        items=await call(self.client,"list_items",{})
        self.assertEqual(items["washer"],"Washing machine")
        row=await call(self.client,"lookup_receipt",{"item_id":"washer"})
        self.assertEqual(row["recorded_warranty_end"],"2028-03-14")

    @connected
    async def test_missing_record_refused(self):
        result=await self.client.call_tool("lookup_receipt",{"item_id":"../secret.txt"})
        self.assertTrue(result.is_error)

    @connected
    async def test_host_allowlist(self):
        for name,args in [("shell",{"command":"ls"}),("list_items",{"path":"/"}),
                          ("lookup_receipt",{"item_id":"washer","path":"/"}),("lookup_receipt",{"item_id":1})]:
            with self.assertRaises(ValueError):
                await call(self.client,name,args)

    @connected
    async def test_mock_model_alongside_real_mcp(self):
        async def decide(messages,tools):
            if messages[-1]["role"]=="user":
                name,args="list_items",{}
            else:
                self.assertIn("washer",json.loads(messages[-1]["content"]))
                name,args="lookup_receipt",{"item_id":"washer"}
            return {"role":"assistant","tool_calls":[{"function":{"name":name,"arguments":args}}]}
        result=await ask(self.client,"Washing machine warranty?",decide)
        self.assertEqual(result["status"],"record_for_review")
        self.assertEqual(result["record"]["receipt_reference"],"RECEIPT-001")
        self.assertEqual(len(result["trace"]),2)

    @connected
    async def test_tool_call_limit(self):
        async def decide(messages,tools):
            return {"role":"assistant","tool_calls":[{"function":{"name":"list_items","arguments":{}}}]}
        result=await ask(self.client,"find something",decide)
        self.assertEqual(result["status"],"needs_review")
        self.assertEqual(len(result["trace"]),4)

    @connected
    async def test_unverified_text_not_accepted(self):
        async def decide(messages,tools):
            return {"role":"assistant","content":"Warranty ends in 2099."}
        self.assertEqual((await ask(self.client,"washer?",decide))["status"],"needs_review")

    @connected
    async def test_mock_ollama_adapter(self):
        def request(path,payload=None):
            if path=="/api/tags":
                return {"models":[{"name":"qwen3.5:4b"}]}
            self.assertEqual(path,"/api/chat")
            self.assertTrue(payload["tools"])
            return {"done":True,"message":{"role":"assistant","tool_calls":[
                {"function":{"name":"lookup_receipt","arguments":{"item_id":"washer"}}}]}}
        result=await ask(self.client,"washer warranty",local_decider("qwen3.5:4b",request))
        self.assertEqual(result["record"]["receipt_reference"],"RECEIPT-001")
        with self.assertRaises(ValueError):
            local_decider("qwen3.5:cloud",request)

if __name__=="__main__":
    unittest.main()
