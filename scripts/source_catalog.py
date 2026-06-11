import csv
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SourcePair:
    paper: int
    year: int
    session: str
    level: str
    variant: str
    question_path: str
    markscheme_path: str | None
    question_alternates: tuple[str, ...] = ()
    markscheme_alternates: tuple[str, ...] = ()
    issues: tuple[str, ...] = ()


def normalize_variant(filename: str) -> str:
    stem = Path(filename).stem.lower()
    normalized = re.sub(r"[^a-z0-9]+", " ", stem)
    tokens = normalized.split()

    paper_match = re.search(r"\bpaper\s*(\d+)\b", normalized)
    timezone_match = re.search(r"\btz\s*(\d+)\b", normalized)
    level = next(
        (candidate for candidate in ("hlsl", "hl", "sl") if candidate in tokens),
        None,
    )

    if paper_match is None or level is None:
        raise ValueError(f"Cannot determine paper and level from filename: {filename}")

    bits = [f"paper-{paper_match.group(1)}"]
    if timezone_match is not None:
        bits.append(f"tz{timezone_match.group(1)}")

    bits.append(level)
    return "-".join(bits)


def read_manifest(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _row_precedence(row: dict[str, str]) -> tuple[int, int, str, str]:
    source_path = row.get("source_path", "")
    donated = "donated" in source_path.casefold()
    scan_suffix = re.search(
        r"_[0-9a-f]{8,64}$",
        Path(row["filename"]).stem,
        flags=re.IGNORECASE,
    )
    return (
        int(donated),
        int(scan_suffix is not None),
        row["filename"].casefold(),
        row["output_path"].casefold(),
    )


def _resolve_rows(
    rows: list[dict[str, str]],
    source_type: str,
) -> tuple[dict[str, str], tuple[str, ...], str | None]:
    by_content: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        sha256 = row.get("sha256", "").strip().casefold()
        identity = f"sha256:{sha256}" if sha256 else f"path:{row['output_path'].casefold()}"
        by_content.setdefault(identity, []).append(row)

    representatives = [
        min(identical_rows, key=_row_precedence)
        for identical_rows in by_content.values()
    ]
    selected = min(representatives, key=_row_precedence)
    alternates = tuple(
        row["output_path"]
        for row in sorted(representatives, key=_row_precedence)
        if row is not selected
    )

    issue = None
    if alternates:
        issue = (
            f"{source_type} collision with differing sha256 or missing hashes; "
            f"selected {selected['output_path']} over {', '.join(alternates)}"
        )
    return selected, alternates, issue


def pair_sources(rows: list[dict[str, str]]) -> list[SourcePair]:
    grouped: dict[
        tuple[int, int, str, str, str],
        dict[str, list[dict[str, str]]],
    ] = {}

    for row in rows:
        paper = int(row["paper"])
        year = int(row["year"])
        session = row["session"].strip()
        level = row["level"].strip().upper()
        variant = normalize_variant(row["filename"])
        key = (paper, year, session, level, variant)
        grouped.setdefault(key, {}).setdefault(row["type"].strip(), []).append(row)

    pairs = []
    for (paper, year, session, level, variant), group in sorted(grouped.items()):
        question_rows = group.get("Question paper")
        if not question_rows:
            continue

        question, question_alternates, question_issue = _resolve_rows(
            question_rows,
            "Question paper",
        )
        markscheme_rows = group.get("Markscheme", [])
        if markscheme_rows:
            markscheme, markscheme_alternates, markscheme_issue = _resolve_rows(
                markscheme_rows,
                "Markscheme",
            )
        else:
            markscheme = None
            markscheme_alternates = ()
            markscheme_issue = None
        issues = tuple(
            issue
            for issue in (question_issue, markscheme_issue)
            if issue is not None
        )
        pairs.append(
            SourcePair(
                paper=paper,
                year=year,
                session=session,
                level=level,
                variant=variant,
                question_path=question["output_path"],
                markscheme_path=markscheme["output_path"] if markscheme else None,
                question_alternates=question_alternates,
                markscheme_alternates=markscheme_alternates,
                issues=issues,
            )
        )

    return pairs
