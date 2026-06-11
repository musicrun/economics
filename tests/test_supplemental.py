import tempfile
import unittest
from pathlib import Path

from scripts.supplemental import build_supplemental_items


class SupplementalQuestionTests(unittest.TestCase):
    def test_builds_simple_two_mark_laffer_practice_item(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "assets"
            output.mkdir()
            items = build_supplemental_items(output)

            self.assertEqual(len(items), 1)
            item = items[0]
            self.assertEqual(item.marks, 2)
            self.assertEqual(item.source_level, "HLSL")
            self.assertIn("Tax systems and Laffer curve", item.topics)
            self.assertIn("Laffer curve 2-marker", item.teacher_focus)
            self.assertIn("Supplementary", item.session)
            self.assertIn("tax revenue", item.search_text.casefold())
            self.assertIn("Award [1]", item.markscheme)
            self.assertTrue((output.parent / item.question_image).exists())


if __name__ == "__main__":
    unittest.main()
