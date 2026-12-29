import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock

import agent

NOTE = "Please reply by 2027-01-05 to confirm whether you can attend."


def reply(**updates):
    value = {"status": "action", "summary": "Review and respond to appointment notice.",
             "deadline": "2027-01-05", "evidence": NOTE,
             "draft": "Thanks for the notice. I'll check my availability and respond."}
    value.update(updates)
    return json.dumps(value)


class AgentTests(unittest.TestCase):
    def test_valid_action_single_call(self):
        chat = Mock(return_value=reply())
        item = agent.extract(NOTE, chat, "local", "job")
        self.assertEqual(item["deadline"], "2027-01-05")
        chat.assert_called_once()

    def test_unbacked_date_retried_once(self):
        chat = Mock(side_effect=[reply(deadline="2027-01-06"), reply()])
        self.assertEqual(agent.extract(NOTE, chat, "local", "job")["deadline"], "2027-01-05")
        self.assertEqual(chat.call_count, 2)

    def test_invalid_quote_goes_to_review(self):
        chat = Mock(return_value=reply(evidence="Invented notice"))
        item = agent.extract(NOTE, chat, "local", "job")
        self.assertEqual(item["status"], "review")
        self.assertIsNone(item["draft"])
        self.assertEqual(chat.call_count, 2)

    def test_bad_json_goes_to_review(self):
        chat = Mock(return_value="not JSON")
        self.assertEqual(agent.extract(NOTE, chat, "local", "job")["status"], "review")
        self.assertEqual(chat.call_count, 2)

    def test_information_cannot_include_draft_or_deadline(self):
        self.assertIsNone(agent.validate(reply(status="information"), NOTE))
        self.assertIsNone(agent.validate(reply(status="information", deadline=None), NOTE))
        self.assertIsNotNone(agent.validate(reply(status="information", deadline=None, draft=None), NOTE))

    def test_invalid_calendar_date_and_unexpected_action_key(self):
        note = "Please reply by 2027-02-30."
        self.assertIsNone(agent.validate(reply(deadline="2027-02-30", evidence=note), note))
        self.assertIsNone(agent.validate(reply(send=True), NOTE))

    def test_folder_limits_and_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "ok.txt").write_text(NOTE)
            (folder / "link.txt").symlink_to(folder / "ok.txt")
            (folder / "ignore.pdf").write_text("ignore")
            self.assertEqual(agent.load_notices(folder), [("ok.txt", NOTE)])
            (folder / "big.txt").write_text("x" * (agent.MAX_BYTES + 1))
            with self.assertRaises(ValueError):
                agent.load_notices(folder)

    def test_all_five_examples_sort_and_render(self):
        notices = agent.load_notices(agent.ROOT / "examples/inbox")
        expected = json.loads((agent.ROOT / "examples/expected.json").read_text())
        quotes = dict(notices)
        outputs = {}
        for name, label in expected.items():
            outputs[quotes[name]] = reply(
                status=label["status"], deadline=label["deadline"], evidence=quotes[name],
                draft="Thanks. I'll check my availability." if label["has_draft"] else None,
                summary=f"Review {name}")
        chat = Mock(side_effect=lambda m, s, note: outputs[note])
        rows = agent.briefing(notices, chat, "local")
        self.assertEqual(chat.call_count, 5)
        self.assertTrue(all(agent.check_examples(rows, expected).values()))
        self.assertEqual([r["source"] for r in rows],
                         ["suspicious.txt", "unclear.txt", "dentist.txt", "electricity.txt", "library.txt"])
        text = agent.render(rows, date(2027, 1, 3))
        self.assertIn("DUE WITHIN 7 DAYS | 2027-01-05", text)
        self.assertIn("DRAFT (not sent)", text)
        self.assertEqual(text.count("DRAFT (not sent)"), 1)
        self.assertEqual(sum(name in text for name in expected), 5)
        # Incorrect field labels are detected, and no LLM score is used.
        rows[2]["deadline"] = None
        self.assertFalse(agent.check_examples(rows, expected)["dentist.txt"])

    def test_model_cloud_tag_rejected_before_import(self):
        with self.assertRaises(ValueError):
            agent.local_chat("some-model:cloud")

    def test_terminal_escape_removed(self):
        self.assertNotIn("\x1b", agent.clean("\x1b[31mtext\n"))


if __name__ == "__main__":
    unittest.main()
