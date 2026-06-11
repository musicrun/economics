import os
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


DEFAULT_REAL_MANIFEST = Path(
    r"C:\Users\saifn\Downloads\Economics Past Papers\manifest.csv"
)


def real_manifest_path() -> Path:
    return Path(os.environ.get("ECONOMICS_MANIFEST", DEFAULT_REAL_MANIFEST))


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

    def test_normalize_variant_ignores_session_code(self):
        self.assertEqual(
            normalize_variant("N24 Economics HL Paper 2.pdf"),
            "paper-2-hl",
        )

    def test_normalize_variant_accepts_spaced_timezone(self):
        self.assertEqual(
            normalize_variant("Economics paper 2 TZ 2 HL.pdf"),
            "paper-2-tz2-hl",
        )

    def test_normalize_variant_skips_invalid_timezone_token(self):
        self.assertEqual(
            normalize_variant("Economics_paper_2_TZX_HL.pdf"),
            "paper-2-hl",
        )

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

    def test_pair_sources_reports_differing_hash_collision_and_prefers_standard_source(self):
        rows = [
            {
                "paper": "3",
                "year": "2023",
                "session": "November",
                "type": "Question paper",
                "level": "HL",
                "filename": "Economics_paper_3_HL_cadc0ba8.pdf",
                "output_path": r"C:\duplicate.pdf",
                "source_path": "DONATED PAPERS N23/Economics_paper_3_HL.pdf",
                "sha256": "donated-hash",
            },
            {
                "paper": "3",
                "year": "2023",
                "session": "November",
                "type": "Question paper",
                "level": "HL",
                "filename": "Economics_paper_3_HL.pdf",
                "output_path": r"C:\canonical.pdf",
                "source_path": "IB PAST PAPERS - YEAR/2023/Economics_paper_3_HL.pdf",
                "sha256": "standard-hash",
            },
            {
                "paper": "3",
                "year": "2023",
                "session": "November",
                "type": "Markscheme",
                "level": "HL",
                "filename": "Economics_paper_3_HL_markscheme.pdf",
                "output_path": r"C:\ms.pdf",
                "source_path": "IB PAST PAPERS - YEAR/2023/Economics_paper_3_HL_markscheme.pdf",
                "sha256": "ms-hash",
            },
        ]

        pairs = pair_sources(rows)

        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0].question_path, r"C:\canonical.pdf")
        self.assertEqual(pairs[0].markscheme_path, r"C:\ms.pdf")
        self.assertEqual(pairs[0].question_alternates, (r"C:\duplicate.pdf",))
        self.assertEqual(len(pairs[0].issues), 1)
        self.assertIn("differing sha256", pairs[0].issues[0])

    def test_pair_sources_collapses_byte_identical_rows_without_issue(self):
        rows = [
            {
                "paper": "3",
                "year": "2023",
                "session": "November",
                "type": "Question paper",
                "level": "HL",
                "filename": "Economics_paper_3_HL.pdf",
                "output_path": r"C:\first.pdf",
                "source_path": "standard/Economics_paper_3_HL.pdf",
                "sha256": "same-hash",
            },
            {
                "paper": "3",
                "year": "2023",
                "session": "November",
                "type": "Question paper",
                "level": "HL",
                "filename": "Economics_paper_3_HL_copy.pdf",
                "output_path": r"C:\copy.pdf",
                "source_path": "DONATED/Economics_paper_3_HL.pdf",
                "sha256": "same-hash",
            },
        ]

        pairs = pair_sources(rows)

        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0].question_path, r"C:\first.pdf")
        self.assertEqual(pairs[0].question_alternates, ())
        self.assertEqual(pairs[0].issues, ())

    def test_donated_question_paper_can_pair_to_matching_standard_markscheme(self):
        rows = [
            {
                "paper": "2",
                "year": "2024",
                "session": "November",
                "type": "Question paper",
                "level": "HL",
                "filename": "N24 Economics HL Paper 2.pdf",
                "output_path": r"C:\donated.pdf",
                "source_path": "DONATED PAPERS N24/N24 Economics HL Paper 2.pdf",
                "sha256": "qp-hash",
            },
            {
                "paper": "2",
                "year": "2024",
                "session": "November",
                "type": "Markscheme",
                "level": "HL",
                "filename": "Economics_paper_2_HL_markscheme.pdf",
                "output_path": r"C:\standard-ms.pdf",
                "source_path": "standard/Economics_paper_2_HL_markscheme.pdf",
                "sha256": "ms-hash",
            },
        ]

        pairs = pair_sources(rows)

        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0].variant, "paper-2-hl")
        self.assertEqual(pairs[0].markscheme_path, r"C:\standard-ms.pdf")

    def test_real_manifest_contains_only_paper_2_and_3_with_both_present(self):
        manifest = real_manifest_path()
        if not manifest.exists():
            self.skipTest(f"real manifest not found: {manifest}")

        pairs = pair_sources(read_manifest(manifest))
        papers = {pair.paper for pair in pairs}

        self.assertEqual(papers, {2, 3})

    def test_real_manifest_reports_differing_duplicate_scan(self):
        manifest = real_manifest_path()
        if not manifest.exists():
            self.skipTest(f"real manifest not found: {manifest}")

        pairs = pair_sources(read_manifest(manifest))
        donated = [
            pair
            for pair in pairs
            if pair.question_path.endswith("N24 Economics HL Paper 2.pdf")
        ]
        canonical = [
            pair
            for pair in pairs
            if pair.question_path.endswith("Economics_paper_3_HL.pdf")
            and pair.year == 2023
            and pair.session == "November"
        ]

        self.assertEqual(len(donated), 1)
        self.assertIsNone(donated[0].markscheme_path)
        self.assertEqual(len(canonical), 1)
        self.assertTrue(
            canonical[0].question_alternates[0].endswith(
                "Economics_paper_3_HL_cadc0ba8.pdf"
            )
        )
        self.assertTrue(canonical[0].issues)


if __name__ == "__main__":
    unittest.main()
