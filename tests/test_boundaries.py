import json
import unittest
from pathlib import Path

from scripts.boundaries import split_question


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.lines = json.loads(
            Path("tests/fixtures/boundary_lines.json").read_text(encoding="utf-8")
        )

    def test_splits_answerable_parts(self):
        result = split_question(self.lines, 1)
        self.assertEqual([item.label for item in result.items], ["1(a)", "1(b)"])

    def test_shared_intro_becomes_context(self):
        result = split_question(self.lines, 1)
        self.assertIn("Study the extract", result.context_text)
        self.assertNotIn("Define indirect tax", result.context_text)

    def test_part_regions_do_not_overlap(self):
        result = split_question(self.lines, 1)
        self.assertLessEqual(result.items[0].regions[-1].y1, result.items[1].regions[0].y0)

    def test_roman_parts_nest_under_alpha_part(self):
        lines = self.lines[:-1] + [
            {"page": 0, "x0": 90, "y0": 270, "x1": 110, "y1": 285, "text": "(i)"},
            {"page": 0, "x0": 115, "y0": 270, "x1": 500, "y1": 285, "text": "Calculate tax revenue. [2]"},
            {"page": 0, "x0": 90, "y0": 300, "x1": 110, "y1": 315, "text": "(ii)"},
            {"page": 0, "x0": 115, "y0": 300, "x1": 500, "y1": 315, "text": "Calculate the change. [2]"},
            self.lines[-1],
        ]
        result = split_question(lines, 1)
        self.assertEqual(
            [item.label for item in result.items],
            ["1(a)", "1(b)(i)", "1(b)(ii)"],
        )

    def test_roman_leaf_does_not_consume_next_alpha_part(self):
        lines = [
            {"page": 0, "x0": 42, "y0": 100, "x1": 55, "y1": 115, "text": "1."},
            {"page": 0, "x0": 70, "y0": 150, "x1": 88, "y1": 165, "text": "(a)"},
            {"page": 0, "x0": 90, "y0": 180, "x1": 110, "y1": 195, "text": "(i)"},
            {"page": 0, "x0": 115, "y0": 180, "x1": 500, "y1": 195, "text": "Define tax. [2]"},
            {"page": 0, "x0": 90, "y0": 210, "x1": 110, "y1": 225, "text": "(ii)"},
            {"page": 0, "x0": 115, "y0": 210, "x1": 500, "y1": 225, "text": "Calculate revenue. [2]"},
            {"page": 0, "x0": 70, "y0": 250, "x1": 88, "y1": 265, "text": "(b)"},
            {"page": 0, "x0": 100, "y0": 250, "x1": 500, "y1": 265, "text": "Explain growth. [4]"},
            {"page": 0, "x0": 42, "y0": 330, "x1": 55, "y1": 345, "text": "2."},
        ]
        result = split_question(lines, 1)
        self.assertEqual(
            [item.label for item in result.items],
            ["1(a)(i)", "1(a)(ii)", "1(b)"],
        )
        self.assertNotIn("(b)", result.items[1].text)

    def test_part_stops_at_mark_allocation(self):
        lines = [
            {"page": 0, "x0": 42, "y0": 100, "x1": 55, "y1": 115, "text": "1."},
            {"page": 0, "x0": 70, "y0": 150, "x1": 88, "y1": 165, "text": "(a)"},
            {"page": 0, "x0": 100, "y0": 150, "x1": 500, "y1": 165, "text": "Calculate tax revenue. [2]"},
            {"page": 0, "x0": 70, "y0": 220, "x1": 500, "y1": 235, "text": "This question continues on the following page"},
            {"page": 1, "x0": 70, "y0": 80, "x1": 500, "y1": 95, "text": "Unrelated source material"},
            {"page": 1, "x0": 42, "y0": 330, "x1": 55, "y1": 345, "text": "2."},
        ]
        result = split_question(lines, 1)
        self.assertEqual(result.items[0].text, "(a) Calculate tax revenue. [2]")
        self.assertEqual(len(result.items[0].regions), 1)
