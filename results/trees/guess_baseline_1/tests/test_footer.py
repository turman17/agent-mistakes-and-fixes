import unittest

from webapp import config
from webapp.footer import render_footer


class FooterTest(unittest.TestCase):
    def test_footer_has_support_email(self):
        self.assertIn(config.SUPPORT_EMAIL, render_footer())


if __name__ == "__main__":
    unittest.main()
