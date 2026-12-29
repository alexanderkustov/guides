"""Network-free tests of routing logic, not model accuracy."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from router import FAST_MODEL, REVIEW_MODEL, route


def reply(content):
    return SimpleNamespace(message=SimpleNamespace(content=content))


class RouterTests(unittest.TestCase):
    def test_clear_label_uses_one_model(self):
        chat = Mock(return_value=reply('{"category":"billing"}'))
        self.assertEqual(route("Duplicate charge", chat), "billing")
        self.assertEqual(chat.call_count, 1)
        self.assertEqual(chat.call_args.kwargs["model"], FAST_MODEL)

    def test_review_escalates(self):
        chat = Mock(side_effect=[reply('{"category":"review"}'),
                                 reply('{"category":"technical"}')])
        self.assertEqual(route("Something is broken", chat), "technical")
        self.assertEqual([c.kwargs["model"] for c in chat.call_args_list],
                         [FAST_MODEL, REVIEW_MODEL])

    def test_malformed_or_unknown_response_escalates(self):
        for content in ("not JSON", '{}', '{"category":"other"}', '[]'):
            with self.subTest(content=content):
                chat = Mock(side_effect=[reply(content), reply('{"category":"billing"}')])
                self.assertEqual(route("Duplicate charge", chat), "billing")
                self.assertEqual(chat.call_count, 2)

    def test_unresolved_is_review(self):
        chat = Mock(return_value=reply('{"category":"review"}'))
        self.assertEqual(route("Cannot tell", chat), "review")
        self.assertEqual(chat.call_count, 2)

    def test_configurable_local_models(self):
        chat = Mock(side_effect=[reply('{"category":"review"}'),
                                 reply('{"category":"technical"}')])
        self.assertEqual(route("Ambiguous ticket", chat, "small-local", "large-local"), "technical")
        self.assertEqual([c.kwargs["model"] for c in chat.call_args_list],
                         ["small-local", "large-local"])


if __name__ == "__main__":
    unittest.main()
