"""Network-free tests of routing logic, not semantic task-extraction accuracy."""
import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from router import FAST_MODEL, REVIEW_MODEL, route


def reply(content):
    return SimpleNamespace(message=SimpleNamespace(content=content))


def accepted(task="Buy eggs", source="Buy eggs"):
    return reply(json.dumps({"review": False, "tasks": [{"task": task, "source": source}]}))


class RouterTests(unittest.TestCase):
    def test_grounded_tasks_use_one_model(self):
        chat = Mock(return_value=accepted())
        self.assertEqual(route("Buy eggs tomorrow.", chat)[0]["task"], "Buy eggs")
        self.assertEqual(chat.call_count, 1)
        self.assertEqual(chat.call_args.kwargs["model"], FAST_MODEL)

    def test_review_escalates(self):
        chat = Mock(side_effect=[reply('{"review":true,"tasks":[]}'), accepted()])
        self.assertEqual(route("Buy eggs", chat)[0]["task"], "Buy eggs")
        self.assertEqual([c.kwargs["model"] for c in chat.call_args_list],
                         [FAST_MODEL, REVIEW_MODEL])

    def test_invalid_json_or_schema_escalates(self):
        for content in ("not JSON", '{}', '[]', '{"review":false,"tasks":[]}',
                        '{"review":false,"tasks":[{"task":"","source":"Buy eggs"}]}',
                        '{"review":"false","tasks":[{"task":"Buy eggs","source":"Buy eggs"}]}'):
            with self.subTest(content=content):
                chat = Mock(side_effect=[reply(content), accepted()])
                self.assertEqual(route("Buy eggs", chat)[0]["task"], "Buy eggs")
                self.assertEqual(chat.call_count, 2)

    def test_invented_source_escalates(self):
        chat = Mock(side_effect=[accepted("Book a flight", "Book a flight"), accepted()])
        self.assertEqual(route("Buy eggs", chat)[0]["task"], "Buy eggs")
        self.assertEqual(chat.call_count, 2)

    def test_unresolved_is_human_review(self):
        chat = Mock(return_value=reply('{"review":true,"tasks":[]}'))
        self.assertIsNone(route("Maybe sometime, not sure what.", chat))
        self.assertEqual(chat.call_count, 2)

    def test_configurable_local_models(self):
        chat = Mock(side_effect=[reply('{"review":true,"tasks":[]}'), accepted()])
        self.assertEqual(route("Buy eggs", chat, "small-local", "large-local")[0]["task"], "Buy eggs")
        self.assertEqual([c.kwargs["model"] for c in chat.call_args_list],
                         ["small-local", "large-local"])


if __name__ == "__main__":
    unittest.main()
