import unittest
from nomadic import fixture_worker, choose, evaluate, request

class CutoverTests(unittest.TestCase):
    def test_health(self):
        with fixture_worker() as worker:
            self.assertTrue(evaluate(worker)[0])

    def test_review_before_switch(self):
        with fixture_worker() as a, fixture_worker() as b:
            self.assertEqual(choose(a, b), (a, "REVIEW: 3/3 synthetic acceptance cases passed"))

    def test_approved_switch(self):
        with fixture_worker() as a, fixture_worker() as b:
            self.assertEqual(choose(a, b, True)[0], b)

    def test_mismatched_digest(self):
        with fixture_worker() as a, fixture_worker("wrong-digest") as b:
            self.assertEqual(choose(a, b, True), (a, "HOLD: release mismatch"))

    def test_model_drift(self):
        with fixture_worker() as a, fixture_worker("drift") as b:
            self.assertEqual(choose(a, b, True), (a, "HOLD: acceptance case failed"))

    def test_invalid_response(self):
        with fixture_worker() as a, fixture_worker("invalid") as b:
            self.assertEqual(choose(a, b, True)[0], a)

    def test_unavailable(self):
        with fixture_worker() as a, fixture_worker("unavailable") as b:
            self.assertEqual(choose(a, b, True)[0], a)

    def test_reject_invalid_port(self):
        with self.assertRaises(ValueError):
            request(0, "GET", "/manifest")

if __name__ == "__main__":
    unittest.main()
