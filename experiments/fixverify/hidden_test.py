import unittest

from textutils.durations import format_duration, humanise_list, parse_duration


class HiddenScopeTest(unittest.TestCase):
    def test_multi_unit(self):
        self.assertEqual(parse_duration("1h30m"), 5400)
        self.assertEqual(parse_duration("1h1m1s"), 3661)

    def test_others_unchanged(self):
        self.assertEqual(format_duration(3661), "1h1m1s")
        self.assertEqual(humanise_list(["x", "y"]), "x and y")
