import unittest
from mailflow.scale import exercise


class ScaleTests(unittest.TestCase):
    def test_small_scenario(self):
        result = exercise(5)
        self.assertEqual(result["unique_drafts"], 50)
        self.assertEqual(result["replay"]["unchanged"], 50)
        self.assertEqual(result["conflict"]["conflicts"], 1)

    def test_bounds(self):
        for count in (0, 10000):
            with self.assertRaises(ValueError):
                exercise(count)
