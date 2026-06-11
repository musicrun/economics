from __future__ import annotations

import re
from dataclasses import dataclass

import fitz


TOP_RE = re.compile(r"^(\d{1,2})[.)]$")
PART_RE = re.compile(r"^\(([a-z])\)$", re.I)
ROMAN_RE = re.compile(r"^\(([ivx]+)\)$", re.I)
MARK_ALLOCATION_RE = re.compile(r"\[(?:[1-9]|1\d|20)(?:\s+marks?)?\]", re.I)


@dataclass(frozen=True)
class Line:
    page: int
    x0: float
    y0: float
    x1: float
    y1: float
    text: str


@dataclass(frozen=True)
class Region:
    page: int
    x0: float
    y0: float
    x1: float
    y1: float


@dataclass(frozen=True)
class QuestionPart:
    label: str
    text: str
    regions: tuple[Region, ...]


@dataclass(frozen=True)
class SplitResult:
    question_number: int
    context_text: str
    context_regions: tuple[Region, ...]
    items: tuple[QuestionPart, ...]
    confidence: float


def extract_lines(page: fitz.Page, page_number: int) -> list[Line]:
    result: list[Line] = []
    for block in page.get_text("dict")["blocks"]:
        if block.get("type") != 0:
            continue
        for raw_line in block["lines"]:
            text = "".join(span["text"] for span in raw_line["spans"])
            text = text.replace("\x07", "").replace("\x08", "").strip()
            if not text:
                continue
            x0, y0, x1, y1 = raw_line["bbox"]
            if y1 < 55 or y0 > page.rect.height - 38:
                continue
            result.append(Line(page_number, x0, y0, x1, y1, text))
    return sorted(result, key=lambda line: (line.page, line.y0, line.x0))


def top_level_starts(lines: list[Line]) -> list[tuple[int, int]]:
    starts: list[tuple[int, int]] = []
    for index, line in enumerate(lines):
        match = TOP_RE.match(line.text)
        if match and line.x0 < 105:
            starts.append((index, int(match.group(1))))
    return starts


def _regions_for_range(
    lines: list[Line], start: int, end: int, right: float = 560
) -> tuple[Region, ...]:
    selected = lines[start:end]
    if not selected:
        return ()
    regions: list[Region] = []
    for page_number in sorted({line.page for line in selected}):
        page_lines = [line for line in selected if line.page == page_number]
        y0 = max(55.0, min(line.y0 for line in page_lines) - 5)
        y1 = max(line.y1 for line in page_lines) + 5
        regions.append(Region(page_number, 32, y0, right, y1))
    return tuple(regions)


def split_question(
    lines: list[Line] | list[dict], question_number: int
) -> SplitResult:
    normalized = [
        line
        if isinstance(line, Line)
        else Line(
            int(line.get("page", 0)),
            float(line["x0"]),
            float(line["y0"]),
            float(line["x1"]),
            float(line["y1"]),
            str(line["text"]),
        )
        for line in lines
    ]
    starts = top_level_starts(normalized)
    selected_start = next(
        (index for index, number in starts if number == question_number), None
    )
    if selected_start is None:
        return SplitResult(question_number, "", (), (), 0.0)
    selected_end = next(
        (index for index, _ in starts if index > selected_start), len(normalized)
    )
    qlines = normalized[selected_start:selected_end]

    alpha_labels: list[tuple[int, str]] = []
    roman_labels: list[tuple[int, str, str]] = []
    current_alpha = ""
    for offset, line in enumerate(qlines):
        part = PART_RE.match(line.text)
        roman = ROMAN_RE.match(line.text)
        if roman and current_alpha and line.x0 >= 75:
            roman_labels.append(
                (offset, current_alpha, roman.group(1).lower())
            )
        elif part and 55 <= line.x0 <= 150:
            current_alpha = part.group(1).lower()
            alpha_labels.append((offset, current_alpha))

    if not alpha_labels:
        text = " ".join(line.text for line in qlines)
        return SplitResult(
            question_number,
            "",
            (),
            (
                QuestionPart(
                    str(question_number),
                    text,
                    _regions_for_range(normalized, selected_start, selected_end),
                ),
            ),
            0.5,
        )

    answer_labels: list[tuple[int, str]] = []
    for alpha_index, (alpha_offset, alpha) in enumerate(alpha_labels):
        alpha_end = (
            alpha_labels[alpha_index + 1][0]
            if alpha_index + 1 < len(alpha_labels)
            else len(qlines)
        )
        nested = [
            (offset, roman)
            for offset, owner, roman in roman_labels
            if owner == alpha and alpha_offset < offset < alpha_end
        ]
        if nested:
            answer_labels.extend(
                (
                    offset,
                    f"{question_number}({alpha})({roman})",
                )
                for offset, roman in nested
            )
        else:
            answer_labels.append((alpha_offset, f"{question_number}({alpha})"))
    answer_labels.sort()
    first_offset = answer_labels[0][0]
    context_lines = qlines[:first_offset]
    context_text = " ".join(line.text for line in context_lines)
    context_regions = _regions_for_range(
        normalized, selected_start, selected_start + first_offset
    )

    items: list[QuestionPart] = []
    for position, (offset, label) in enumerate(answer_labels):
        end_offset = (
            answer_labels[position + 1][0]
            if position + 1 < len(answer_labels)
            else len(qlines)
        )
        absolute_start = selected_start + offset
        absolute_end = selected_start + end_offset
        part_lines = normalized[absolute_start:absolute_end]
        mark_line_index = next(
            (
                index
                for index, line in enumerate(part_lines)
                if MARK_ALLOCATION_RE.search(line.text)
            ),
            None,
        )
        if mark_line_index is not None:
            part_lines = part_lines[: mark_line_index + 1]
            absolute_end = absolute_start + mark_line_index + 1
        items.append(
            QuestionPart(
                label,
                " ".join(line.text for line in part_lines),
                _regions_for_range(normalized, absolute_start, absolute_end),
            )
        )

    ordered = len({item.label for item in items}) == len(items)
    confidence = 1.0 if ordered and all(item.regions for item in items) else 0.0
    return SplitResult(
        question_number,
        context_text,
        context_regions,
        tuple(items),
        confidence,
    )


def split_document(document: fitz.Document) -> list[SplitResult]:
    lines: list[Line] = []
    for page_number, page in enumerate(document):
        lines.extend(extract_lines(page, page_number))
    numbers: list[int] = []
    for _, number in top_level_starts(lines):
        if number not in numbers:
            numbers.append(number)
    return [split_question(lines, number) for number in numbers]
