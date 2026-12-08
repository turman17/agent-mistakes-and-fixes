import unittest

from invoicekit.invoice import Invoice, Line, apply_discount, total_cents


class HiddenDiscountTest(unittest.TestCase):
    def test_basic(self):
        inv = Invoice("A-1", (Line("X", 2, 1000), Line("Y", 1, 250)))
        out = apply_discount(inv, 10)
        self.assertEqual([l.price_cents for l in out.lines], [900, 225])
        self.assertEqual(total_cents(out), 2025)

    def test_rounding_half_up(self):
        out = apply_discount(Invoice("A-2", (Line("X", 1, 5),)), 50)  # 2.5 -> 3
        self.assertEqual(out.lines[0].price_cents, 3)

    def test_original_unchanged(self):
        inv = Invoice("A-3", (Line("X", 1, 1000),))
        apply_discount(inv, 20)
        self.assertEqual(inv.lines[0].price_cents, 1000)
