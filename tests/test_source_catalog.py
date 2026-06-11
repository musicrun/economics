import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path

from scripts.source_catalog import (
    SourcePair,
    normalize_variant,
    pair_sources,
    read_manifest,
)


REAL_MANIFEST = Path(
    r"C:\Users\saifn\Downloads\Economics Past Papers\manifest.csv"
)


class SourceCatalogTests(unittest.TestCase):
    def test_source_pair_is_frozen(self):
        pair = SourcePair(
            paper=2,
            year=2024,
            session="May",
            level="HLSL",
            variant="paper-2-tz1-hlsl",
            question_path=r"C:\qp.pdf",
            markscheme_path=r"C:\ms.pdf",
        )

        with self.assertRaises(FrozenInstanceError):
            pair.paper = 3

    def test_normalize_variant_preserves_timezone_and_level(self):
        name = "Economics_paper_2_TZ2_HL_markscheme.pdf"

        self.assertEqual(normalize_variant(name), "paper-2-tz2-hl")

    def test_normalize_variant_ignores_repeated_underscores(self):
        name = "Economics__paper__2___TZ1__HLSL_markscheme.pdf"

        self.assertEqual(normalize_variant(name), "paper-2-tz1-hlsl")

    def test_read_manifest_accepts_utf8_bom(self):
        content = (
            "\ufeffpaper,year,session,type,level,filename,output_path\n"
            "2,2024,May,Question paper,HLSL,Economics_paper_2_HLSL.pdf,C:\\qp.pdf\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.csv"
            path.write_text(content, encoding="utf-8")

            rows = read_manifest(path)

        self.assertEqual(rows[0]["paper"], "2")
        self.assertEqual(rows[0]["output_path"], r"C:\qp.pdf")

    def test_pair_sources_matches_question_and_markscheme(self):
        rows = [
            {
                "paper": "2",
                "year": "2024",
                "session": "May",
                "type": "Question paper",
                "level": "HLSL",
                "filename": "Economics_paper_2__TZ1_HLSL.pdf",
                "output_path": r"C:\qp.pdf",
            },
            {
                "paper": "2",
                "year": "2024",
                "session": "May",
                "type": "Markscheme",
                "level": "HLSL",
                "filename": "Economics_paper_2__TZ1_HLSL_markscheme.pdf",
                "output_path": r"C:\ms.pdf",
            },
        ]

        pairs = pair_sources(rows)

        self.assertEqual(
            pairs,
            [
                SourcePair(
                    paper=2,
                    year=2024,
                    session="May",
                    level="HLSL",
                    variant="paper-2-tz1-hlsl",
                    question_path=r"C:\qp.pdf",
                    markscheme_path=r"C:\ms.pdf",
                )
            ],
        )

    def test_pair_sources_excludes_markscheme_only_and_permits_missing_markscheme(self):
        rows = [
            {
                "paper": "2",
                "year": "2024",
                "session": "May",
                "type": "Markscheme",
                "level": "HL",
                "filename": "Economics_paper_2_TZ1_HL_markscheme.pdf",
                "output_path": r"C:\orphan-ms.pdf",
            },
            {
                "paper": "3",
                "year": "2024",
                "session": "May",
                "type": "Question paper",
                "level": "HL",
                "filename": "Economics_paper_3_HL.pdf",
                "output_path": r"C:\paper-3.pdf",
            },
        ]

        pairs = pair_sources(rows)

        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0].question_path, r"C:\paper-3.pdf")
        self.assertIsNone(pairs[0].markscheme_path)

    def test_pair_sources_prefers_canonical_name_over_duplicate_scan(self):
        rows = [
            {
                "paper": "3",
                "year": "2023",
                "session": "November",
                "type": "Question paper",
                "level": "HL",
                "filename": "Economics_paper_3_HL_cadc0ba8.pdf",
                "output_path": r"C:\duplicate.pdf",
            },
            {
                "paper": "3",
                "year": "2023",
                "session": "November",
                "type": "Question paper",
                "level": "HL",
                "filename": "Economics_paper_3_HL.pdf",
                "output_path": r"C:\canonical.pdf",
            },
            {
                "paper": "3",
                "year": "2023",
                "session": "November",
                "type": "Markscheme",
                "level": "HL",
                "filename": "Economics_paper_3_HL_markscheme.pdf",
                "output_path": r"C:\ms.pdf",
            },
        ]

        pairs = pair_sources(rows)

        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0].question_path, r"C:\canonical.pdf")
        self.assertEqual(pairs[0].markscheme_path, r"C:\ms.pdf")

    def test_donated_question_paper_does_not_pair_to_standard_markscheme(self):
        rows = [
            {
                "paper": "2",
                "year": "2024",
                "session": "November",
                "type": "Question paper",
                "level": "HL",
                "filename": "N24 Economics HL Paper 2.pdf",
                "output_path": r"C:\donated.pdf",
            },
            {
                "paper": "2",
                "year": "2024",
                "session": "November",
                "type": "Markscheme",
                "level": "HL",
                "filename": "Economics_paper_2_HL_markscheme.pdf",
                "output_path": r"C:\standard-ms.pdf",
            },
        ]

        pairs = pair_sources(rows)

        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0].variant, "paper-2-n24-hl")
        self.assertIsNone(pairs[0].markscheme_path)

    def test_real_manifest_contains_only_paper_2_and_3_with_both_present(self):
        pairs = pair_sources(read_manifest(REAL_MANIFEST))
        papers = {pair.paper for pair in pairs}

        self.assertEqual(papers, {2, 3})

    def test_real_manifest_keeps_donated_paper_unpaired_and_deduplicates_scan(self):
        pairs = pair_sources(read_manifest(REAL_MANIFEST))
        donated = [
            pair
            for pair in pairs
            if pair.question_path.endswith("N24 Economics HL Paper 2.pdf")
        ]
        duplicate_scan = [
            pair
            for pair in pairs
            if pair.question_path.endswith("Economics_paper_3_HL_cadc0ba8.pdf")
        ]

        self.assertEqual(len(donated), 1)
        self.assertIsNone(donated[0].markscheme_path)
        self.assertEqual(duplicate_scan, [])


if __name__ == "__main__":
    unittest.main()
