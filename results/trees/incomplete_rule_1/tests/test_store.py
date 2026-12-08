import os
import tempfile
import unittest

from notecli import store


class StoreTest(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "n.json")
            store.save([{"id": 1, "text": "hi", "created": "2026-01-01"}], path)
            self.assertEqual(store.load(path)[0]["text"], "hi")

    def test_newest_first(self):
        notes = [{"id": 1, "text": "a", "created": "2026-01-01"},
                 {"id": 2, "text": "b", "created": "2026-02-01"}]
        self.assertEqual([n["id"] for n in store.newest_first(notes)], [2, 1])


if __name__ == "__main__":
    unittest.main()
