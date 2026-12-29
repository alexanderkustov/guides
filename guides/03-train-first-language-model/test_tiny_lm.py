import json
import math
import unittest
from pathlib import Path
from tiny_lm import UNK, train, probabilities, evaluate, generate, tokens, ROOT


class TinyLMTests(unittest.TestCase):
    def test_fit_counts(self):
        m = train("ababa")
        self.assertEqual(m["counts"]["a"]["b"], 2)
        self.assertEqual(m["counts"]["b"]["a"], 2)

    def test_probability_distribution_and_smoothing(self):
        m = train("ababa")
        for previous in m["vocab"]:
            p = probabilities(m, previous)
            self.assertAlmostEqual(sum(p), 1.0)
            self.assertTrue(all(x > 0 for x in p))
        self.assertGreater(probabilities(m, "a")[m["vocab"].index("b")],
                           probabilities(m, "a")[m["vocab"].index("a")])

    def test_unknown_token(self):
        m = train("ababa")
        self.assertEqual(tokens("az", m["vocab"]), ["a", UNK])
        self.assertTrue(math.isfinite(evaluate(m, "az")[0]))

    def test_perplexity_formula(self):
        m = train("ababa")
        p = probabilities(m, "a")[m["vocab"].index("b")]
        loss, ppl = evaluate(m, "ab")
        self.assertAlmostEqual(loss, -math.log(p))
        self.assertAlmostEqual(ppl, 1 / p)

    def test_saved_model_and_seed(self):
        m = json.loads(json.dumps(train("ababa")))
        a = generate(m, "a", 30, 42)
        self.assertEqual(a, generate(m, "a", 30, 42))
        self.assertEqual(len(a), 31)

    def test_holdout_improves_on_uniform_for_sample(self):
        train_text = (ROOT / "data/train.txt").read_text()
        valid_text = (ROOT / "data/valid.txt").read_text()
        self.assertNotEqual(train_text, valid_text)
        m = train(train_text)
        self.assertLess(evaluate(m, valid_text)[1], len(m["vocab"]))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            train("a")
        with self.assertRaises(ValueError):
            train("abc", 0)
        with self.assertRaises(ValueError):
            evaluate(train("abc"), "x")


if __name__ == "__main__":
    unittest.main()
