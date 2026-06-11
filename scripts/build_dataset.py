from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

import fitz

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.boundaries import SplitResult, split_document
from scripts.markschemes import extract_pdf_text, split_markscheme
from scripts.models import PracticeItem
from scripts.renderer import render_regions
from scripts.source_catalog import SourcePair, pair_sources, read_manifest
from scripts.supplemental import build_supplemental_items
from scripts.taxonomy import classify_question


MARK_RE = re.compile(r"\[(\d+)(?:\s+marks?)?\]", re.I)


def source_id(pair: SourcePair) -> str:
    return (
        f"{pair.year}-{pair.session.lower()}-p{pair.paper}-"
        f"{pair.variant}-{pair.level.lower()}"
    )


def parse_marks(text: str) -> int | None:
    values = [
        int(value)
        for value in MARK_RE.findall(text)
        if 0 < int(value) <= 20
    ]
    return values[-1] if values else None


def _clean_output(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    for name in ("question-images", "context-images"):
        target = output / name
        if target.exists():
            shutil.rmtree(target)
        target.mkdir()


def _markscheme_for(
    sections: dict[str, str], label: str, question_number: int
) -> str:
    if label in sections:
        return sections[label]
    alpha_match = re.match(r"\d+\(([a-z])\)", label)
    if alpha_match:
        alpha_label = f"{question_number}({alpha_match.group(1)})"
        if alpha_label in sections:
            return sections[alpha_label]
    return sections.get(str(question_number), "")


def build(
    manifest: Path,
    output: Path,
    limit: int | None = None,
    review_threshold: float = 0.5,
) -> tuple[list[dict], dict]:
    _clean_output(output)
    pairs = pair_sources(read_manifest(manifest))
    if limit:
        pairs = pairs[:limit]
    items: list[PracticeItem] = []
    report: dict = {
        "papers_scanned": 0,
        "questions_detected": 0,
        "parts_detected": 0,
        "included": 0,
        "out_of_scope": 0,
        "low_confidence": 0,
        "missing_markscheme": 0,
        "render_errors": [],
        "source_issues": [],
    }
    context_cache: dict[str, str] = {}

    for pair in pairs:
        report["papers_scanned"] += 1
        report["source_issues"].extend(pair.issues)
        try:
            with fitz.open(pair.question_path) as document:
                questions = split_document(document)
        except Exception as exc:
            report["render_errors"].append(f"{pair.question_path}: {exc}")
            continue
        report["questions_detected"] += len(questions)
        report["parts_detected"] += sum(len(question.items) for question in questions)

        ms_sections: dict[str, str] = {}
        if pair.markscheme_path:
            try:
                ms_sections = split_markscheme(
                    extract_pdf_text(pair.markscheme_path)
                )
            except Exception as exc:
                report["source_issues"].append(
                    f"Markscheme parse failed {pair.markscheme_path}: {exc}"
                )

        for question in questions:
            if question.confidence < review_threshold:
                report["low_confidence"] += len(question.items)
                continue
            for part in question.items:
                combined_text = f"{question.context_text} {part.text}".strip()
                marks = parse_marks(part.text)
                if (
                    marks is None
                    and pair.paper == 2
                    and pair.year <= 2012
                    and "(" not in part.label
                ):
                    marks = 10
                classification = classify_question(part.text, marks)
                if not classification.in_scope:
                    report["out_of_scope"] += 1
                    continue
                digest = hashlib.sha1(
                    f"{source_id(pair)}|{part.label}|{part.text}".encode("utf-8")
                ).hexdigest()[:10].upper()
                item_id = f"ECO-{digest}"
                question_rel = f"assets/question-images/{item_id}.webp"
                question_out = output.parent / question_rel
                try:
                    render_regions(pair.question_path, part.regions, question_out)
                except Exception as exc:
                    report["render_errors"].append(f"{item_id}: {exc}")
                    continue

                context_rel: str | None = None
                if question.context_regions and len(question.context_text) > 35:
                    context_key = hashlib.sha1(
                        f"{source_id(pair)}|{question.question_number}|context".encode()
                    ).hexdigest()[:10].upper()
                    if context_key not in context_cache:
                        context_rel = (
                            f"assets/context-images/CTX-{context_key}.webp"
                        )
                        try:
                            render_regions(
                                pair.question_path,
                                question.context_regions,
                                output.parent / context_rel,
                            )
                            context_cache[context_key] = context_rel
                        except Exception as exc:
                            report["render_errors"].append(
                                f"CTX-{context_key}: {exc}"
                            )
                            context_rel = None
                    else:
                        context_rel = context_cache[context_key]

                markscheme = _markscheme_for(
                    ms_sections, part.label, question.question_number
                )
                if not markscheme:
                    report["missing_markscheme"] += 1
                    markscheme = "No matching markscheme section was extracted."
                items.append(
                    PracticeItem(
                        id=item_id,
                        paper=pair.paper,
                        source_level=pair.level,
                        year=pair.year,
                        session=pair.session,
                        source_id=source_id(pair),
                        question_label=part.label,
                        marks=marks,
                        topics=classification.topics,
                        teacher_focus=classification.teacher_focus,
                        question_image=question_rel,
                        context_image=context_rel,
                        search_text=part.text[:3000],
                        markscheme=markscheme,
                    )
                )

    items.extend(build_supplemental_items(output))

    unique: dict[tuple[str, int | None], PracticeItem] = {}
    for item in items:
        normalized_text = re.sub(r"\s+", " ", item.search_text.lower()).strip()
        key = (normalized_text, item.marks)
        unique.setdefault(key, item)
    ordered = sorted(
        unique.values(),
        key=lambda item: (
            item.paper,
            item.year,
            item.session,
            item.source_level,
            item.question_label,
        ),
    )
    payload = [item.to_dict() for item in ordered]
    report["included"] = len(payload)
    report["by_topic"] = dict(
        Counter(topic for item in ordered for topic in item.topics)
    )
    report["by_teacher_focus"] = dict(
        Counter(focus for item in ordered for focus in item.teacher_focus)
    )
    report["by_paper"] = dict(Counter(str(item.paper) for item in ordered))
    report["by_level"] = dict(Counter(item.source_level for item in ordered))
    (output / "questions.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (output / "extraction-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return payload, report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--review-threshold", type=float, default=0.5)
    args = parser.parse_args()
    payload, report = build(
        args.manifest, args.output, args.limit, args.review_threshold
    )
    print(
        json.dumps(
            {
                "included": len(payload),
                "papers_scanned": report["papers_scanned"],
                "out_of_scope": report["out_of_scope"],
                "low_confidence": report["low_confidence"],
                "missing_markscheme": report["missing_markscheme"],
                "render_errors": len(report["render_errors"]),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
