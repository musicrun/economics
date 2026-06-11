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


def normalize_variant(filename: str) -> str:
    stem = Path(filename).stem.lower()
    tokens = re.sub(r"[^a-z0-9]+", " ", stem).split()

    paper_match = re.search(r"\bpaper\s*(\d+)\b", " ".join(tokens))
    timezone_match = next(
        (re.fullmatch(r"tz(\d+)", token) for token in tokens if token.startswith("tz")),
        None,
    )
    level = next(
        (candidate for candidate in ("hlsl", "hl", "sl") if candidate in tokens),
        None,
    )

    if paper_match is None or level is None:
        raise ValueError(f"Cannot determine paper and level from filename: {filename}")

    bits = [f"paper-{paper_match.group(1)}"]
    if timezone_match is not None:
        bits.append(f"tz{timezone_match.group(1)}")

    donor_code = next(
        (token for token in tokens if re.fullmatch(r"[mn]\d{2}", token)),
        None,
    )
    if donor_code is not None:
        bits.append(donor_code)

    bits.append(level)
    return "-".join(bits)


def read_manifest(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _canonical_row(rows: list[dict[str, str]]) -> dict[str, str]:
    return min(
        rows,
        key=lambda row: (
            len(Path(row["filename"]).stem),
            row["filename"].casefold(),
            row["output_path"].casefold(),
        ),
    )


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

        question = _canonical_row(question_rows)
        markscheme_rows = group.get("Markscheme", [])
        markscheme = _canonical_row(markscheme_rows) if markscheme_rows else None
        pairs.append(
            SourcePair(
                paper=paper,
                year=year,
                session=session,
                level=level,
                variant=variant,
                question_path=question["output_path"],
                markscheme_path=markscheme["output_path"] if markscheme else None,
            )
        )

    return pairs
