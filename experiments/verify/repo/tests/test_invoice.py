import unittest

from invoicekit.invoice import Invoice, Line, add_line, total_cents


class InvoiceTest(unittest.TestCase):
    def test_total(self):
        inv = Invoice("A-1", (Line("X", 2, 1250), Line("Y", 3, 10)))
        self.assertEqual(total_cents(inv), 2530)

    def test_add_line(self):
        inv = add_line(Invoice("A-1"), Line("X", 1, 100))
        self.assertEqual(len(inv.lines), 1)


if __name__ == "__main__":
    unittest.main()
