import unittest

from invoicekit.money import format_cents, parse_dollars


class MoneyTest(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_cents(1250), "$12.50")
        self.assertEqual(format_cents(-5), "-$0.05")

    def test_parse(self):
        self.assertEqual(parse_dollars("$12.5"), 1250)
        self.assertEqual(parse_dollars("0.07"), 7)


if __name__ == "__main__":
    unittest.main()
