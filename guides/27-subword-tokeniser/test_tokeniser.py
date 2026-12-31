from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tokeniser import decode, encode, load, notes, save, train, vocabulary


class TokeniserTests(unittest.TestCase):
    def test_fixture_training_and_reload(self):
        expected = [(97, 109), (108, 256), (112, 32), (257, 258), (108, 111),
                    (111, 115), (259, 260), (261, 101), (262, 263)]
        merges = train(notes("training.json"))
        self.assertEqual(merges, expected)
        self.assertEqual(train(reversed(notes("training.json"))), expected)
        expected_ids = [
            [259, 97, 116, 32, 99, 97, 102, 195, 169, 32, 240, 159, 148, 167],
            [260, 263, 32, 99, 257, 112],
        ]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "merges.json"
            save(path, merges)
            restored = load(path)
        self.assertEqual(restored, expected)
        held_out = notes("held-out.json")
        self.assertEqual([encode(note, restored) for note in held_out], expected_ids)
        self.assertEqual([decode(ids, vocabulary(restored)) for ids in expected_ids], held_out)

    def test_overlap_and_empty_input(self):
        merges = train(["aaa"])
        self.assertEqual(merges, [(97, 97)])
        self.assertEqual(encode("aaa", merges), [256, 97])
        for note in ["aaa", "", "unseen café 🔧"]:
            self.assertEqual(decode(encode(note, merges), vocabulary(merges)), note)

    def test_note_boundaries(self):
        self.assertEqual(train(["a", "b", "a", "b"]), [])
        self.assertEqual(train([]), [])
