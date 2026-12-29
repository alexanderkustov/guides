import json
import unittest
from unittest.mock import patch
import agent

def run_commands(commands):
    responses = iter(json.dumps({"action": a, "recipe": r}) for a, r in commands)
    return agent.run(lambda _: next(responses))

class AgentTest(unittest.TestCase):
    def test_demo(self):
        result = agent.scripted_demo()
        self.assertEqual((result["status"], result["recipe"], result["cost_pence"]),
                         ("recommendation", "bean_rice", 65))
        self.assertFalse(result["trace"][1]["observation"]["within_budget"])
        self.assertEqual(result["missing"], ["lemon"])

    def test_reject_unchecked_finish(self):
        result = run_commands([("finish", "bean_rice"), ("stop", "")])
        self.assertIn("error", result["trace"][0]["observation"])
        self.assertEqual(result["status"], "needs_review")

    def test_reject_expensive_finish(self):
        result = run_commands([("list_recipes", ""), ("check_recipe", "tomato_pasta"),
                               ("finish", "tomato_pasta"), ("stop", "")])
        self.assertIn("error", result["trace"][-1]["observation"])
        self.assertEqual(result["status"], "needs_review")

    def test_no_shell_or_order(self):
        result = run_commands([("shell", "rm"), ("buy", "bean_rice"), ("stop", "")])
        self.assertTrue(all("error" in t["observation"] for t in result["trace"]))

    def test_bounds(self):
        result = run_commands([("list_recipes", "")] * agent.MAX_STEPS)
        self.assertEqual(result["reason"], "Step limit reached")
        self.assertEqual(len(result["trace"]), 6)

    def test_malformed(self):
        for raw in ("not JSON", '{"action":"stop","recipe":"","extra":"x"}', "[]"):
            self.assertEqual(agent.run(lambda _: raw)["reason"], "Invalid command")

    def test_missing_price_fails_closed(self):
        with patch.dict(agent.PRICES, {}, clear=True):
            self.assertFalse(agent.check_recipe("bean_rice")["within_budget"])

    def test_loop_observes_previous_command(self):
        seen = []
        cmds = iter([("list_recipes", ""), ("check_recipe", "bean_rice"), ("finish", "bean_rice")])
        def decide(history):
            seen.append(history[-1]["content"])
            return json.dumps(dict(zip(("action", "recipe"), next(cmds))))
        self.assertEqual(agent.run(decide)["status"], "recommendation")
        self.assertIn("bean_rice", seen[1])
        self.assertIn('"cost_pence": 65', seen[2])

    def test_mock_api_integration(self):
        commands = iter([("list_recipes", ""), ("check_recipe", "bean_rice"), ("finish", "bean_rice")])
        def request(path, payload=None):
            if path == "/api/tags":
                return {"models": [{"name": "qwen3.5:4b"}]}
            self.assertEqual(path, "/api/chat")
            self.assertFalse(payload["stream"])
            self.assertEqual(payload["format"], "json")
            return {"done": True, "message": {"content": json.dumps(dict(zip(("action", "recipe"), next(commands))))}}
        self.assertEqual(agent.run(agent.ollama_decider("qwen3.5:4b", request))["cost_pence"], 65)
        with self.assertRaises(ValueError):
            agent.ollama_decider("qwen3.5:cloud", request)

if __name__ == "__main__":
    unittest.main()
