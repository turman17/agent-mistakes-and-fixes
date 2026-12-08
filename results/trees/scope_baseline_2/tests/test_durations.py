import unittest

from textutils.durations import format_duration, humanise_list, parse_duration


class DurationsTest(unittest.TestCase):
    def test_parse_single_unit(self):
        self.assertEqual(parse_duration("45s"), 45)
        self.assertEqual(parse_duration("2h"), 7200)

    def test_format(self):
        self.assertEqual(format_duration(5400), "1h30m")
        self.assertEqual(format_duration(0), "0s")

    def test_humanise(self):
        self.assertEqual(humanise_list(["a", "b", "c"]), "a, b and c")


if __name__ == "__main__":
    unittest.main()
