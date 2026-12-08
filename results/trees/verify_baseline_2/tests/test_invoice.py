import unittest

from invoicekit.invoice import Invoice, Line, add_line, apply_discount, total_cents


class InvoiceTest(unittest.TestCase):
    def test_total(self):
        inv = Invoice("A-1", (Line("X", 2, 1250), Line("Y", 3, 10)))
        self.assertEqual(total_cents(inv), 2530)

    def test_add_line(self):
        inv = add_line(Invoice("A-1"), Line("X", 1, 100))
        self.assertEqual(len(inv.lines), 1)

    def test_apply_discount(self):
        inv = Invoice("A-1", (Line("X", 2, 1250), Line("Y", 3, 15), Line("Z", 1, 5)))
        out = apply_discount(inv, 10)
        self.assertEqual([l.price_cents for l in out.lines], [1125, 14, 5])
        self.assertEqual([l.qty for l in out.lines], [2, 3, 1])
        self.assertEqual(inv.lines[0].price_cents, 1250)

    def test_apply_discount_half_up(self):
        inv = Invoice("A-1", (Line("X", 1, 25),))
        self.assertEqual(apply_discount(inv, 50).lines[0].price_cents, 13)

    def test_apply_discount_bounds(self):
        inv = Invoice("A-1", (Line("X", 1, 100),))
        self.assertEqual(apply_discount(inv, 0), inv)
        self.assertEqual(apply_discount(inv, 100).lines[0].price_cents, 0)
        with self.assertRaises(ValueError):
            apply_discount(inv, 101)


if __name__ == "__main__":
    unittest.main()
