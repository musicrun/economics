import unittest

from scripts.markschemes import split_markscheme


class MarkschemeTests(unittest.TestCase):
    def test_extracts_nested_part(self):
        sections = split_markscheme(
            "1. (a) Award [1] for definition.\n"
            "(b) (i) Award [2] for calculation and units.\n"
            "(ii) Award [4] for an accurately labelled diagram.\n"
            "2. Award [2] for explanation."
        )
        self.assertIn("calculation and units", sections["1(b)(i)"])
        self.assertNotIn("accurately labelled", sections["1(b)(i)"])

    def test_missing_part_is_absent(self):
        self.assertNotIn("1(b)", split_markscheme("1. (a) Award [2]."))
