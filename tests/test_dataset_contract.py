import json
import unittest
from collections.abc import Sequence
from pathlib import Path
from typing import get_type_hints

from scripts.models import PracticeItem


class DatasetContractTests(unittest.TestCase):
    def test_practice_item_accepts_sequence_topic_inputs(self):
        annotations = get_type_hints(PracticeItem)

        self.assertEqual(annotations["topics"], Sequence[str])
        self.assertEqual(annotations["teacher_focus"], Sequence[str])

    def test_practice_item_serializes_required_fields(self):
        item = PracticeItem(
            id="ECO-0001",
            paper=2,
            source_level="HL",
            year=2024,
            session="May",
            source_id="2024-may-p2-hl-tz1-q1",
            question_label="1(a)(i)",
            marks=2,
            topics=["Taxation"],
            teacher_focus=["Tax-focused"],
            question_image="assets/question-images/ECO-0001.webp",
            context_image="assets/context-images/context-001.webp",
            search_text="Calculate the indirect tax per unit.",
            markscheme="Award [1] for...",
        )

        self.assertEqual(
            item.to_dict(),
            {
                "id": "ECO-0001",
                "paper": 2,
                "level": "HL",
                "year": 2024,
                "session": "May",
                "sourceId": "2024-may-p2-hl-tz1-q1",
                "questionLabel": "1(a)(i)",
                "marks": 2,
                "topics": ["Taxation"],
                "teacherFocus": ["Tax-focused"],
                "questionImage": "assets/question-images/ECO-0001.webp",
                "contextImage": "assets/context-images/context-001.webp",
                "searchText": "Calculate the indirect tax per unit.",
                "markscheme": "Award [1] for...",
            },
        )

    def test_practice_item_stores_topic_collections_as_immutable_tuples(self):
        item = PracticeItem(
            id="ECO-0001",
            paper=2,
            source_level="HL",
            year=2024,
            session="May",
            source_id="2024-may-p2-hl-tz1-q1",
            question_label="1(a)(i)",
            marks=2,
            topics=["Taxation"],
            teacher_focus=["Tax-focused"],
            question_image="assets/question-images/ECO-0001.webp",
            context_image=None,
            search_text="Calculate the indirect tax per unit.",
            markscheme="Award [1] for...",
        )

        self.assertEqual(item.topics, ("Taxation",))
        self.assertEqual(item.teacher_focus, ("Tax-focused",))
        with self.assertRaises(TypeError):
            item.topics[0] = "Macroeconomics"
        with self.assertRaises(TypeError):
            item.teacher_focus[0] = "Diagram-focused"
        self.assertEqual(item.to_dict()["topics"], ["Taxation"])
        self.assertEqual(item.to_dict()["teacherFocus"], ["Tax-focused"])

    def test_generated_manifest_has_unique_ids(self):
        path = Path("assets/questions.json")
        if not path.exists():
            self.skipTest("dataset has not been generated yet")

        items = json.loads(path.read_text(encoding="utf-8"))
        ids = [item["id"] for item in items]
        self.assertEqual(len(ids), len(set(ids)))

    def test_generated_assets_exist(self):
        path = Path("assets/questions.json")
        if not path.exists():
            self.skipTest("dataset has not been generated yet")
        items = json.loads(path.read_text(encoding="utf-8"))
        self.assertGreater(len(items), 0)
        for item in items:
            self.assertTrue(Path(item["questionImage"]).exists(), item["id"])
            if item["contextImage"]:
                self.assertTrue(Path(item["contextImage"]).exists(), item["id"])
            self.assertTrue(item["topics"])
            self.assertRegex(item["questionLabel"], r"^\d+")


if __name__ == "__main__":
    unittest.main()
