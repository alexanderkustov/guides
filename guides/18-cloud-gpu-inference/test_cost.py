import unittest
from decimal import Decimal as D
from cost import DATA, estimate, parity_hours, money


class CostTests(unittest.TestCase):
    def setUp(self):
        self.aws = DATA["scenarios"]["aws96"]
        self.runpod = DATA["scenarios"]["runpod96"]

    def test_aws_storage_continues(self):
        self.assertEqual(estimate(self.aws, 0)["gbp"], D("13.029120"))

    def test_aws_runtime_and_ipv4(self):
        actual = estimate(self.aws, 5)["gbp"]
        expected = (D("150") * D(".0928") + D("5") * (D("6.94905") + D(".005"))) * D(".78") * D("1.2")
        self.assertEqual(actual, expected)

    def test_runpod_full_month_container(self):
        actual = estimate(self.runpod, 730)["gbp"]
        expected = (D("730") * D("2.69") + D("150") * D(".09") + D("20") * D(".10")) * D(".78") * D("1.2")
        self.assertEqual(actual, expected)

    def test_parity(self):
        hours = parity_hours(self.aws, 20)
        self.assertEqual(money(estimate(self.aws, hours)["gbp"]), "20.00")

    def test_extras(self):
        self.assertEqual(estimate(self.aws, 0, fx=1, vat=0, extras=2)["gbp"], D("15.9200"))

    def test_fixed_exceeds_subscription(self):
        self.assertIsNone(parity_hours(self.aws, 1))

    def test_reject_invalid(self):
        for value in (-1, 731, "NaN", "Infinity"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    estimate(self.aws, value)


if __name__ == "__main__":
    unittest.main()
