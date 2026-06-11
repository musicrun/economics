from __future__ import annotations

import re

import fitz


LABEL_RE = re.compile(
    r"(?m)^\s*(?:(\d{1,2})[.)]\s*)?(?:\(([a-z])\)\s*)?(?:\(([ivx]+)\)\s*)?"
)


def extract_pdf_text(path: str) -> str:
    with fitz.open(path) as document:
        return "\n".join(page.get_text("text") for page in document)


def split_markscheme(text: str) -> dict[str, str]:
    token_re = re.compile(
        r"(?m)^\s*(?:(\d{1,2})[.)])?\s*(?:\(([a-z])\))?\s*(?:\(([ivx]+)\))?"
        r"(?=\s|$)"
    )
    matches = [
        match
        for match in token_re.finditer(text)
        if any(match.group(index) for index in (1, 2, 3))
    ]
    sections: dict[str, str] = {}
    current_number: str | None = None
    current_alpha: str | None = None
    for index, match in enumerate(matches):
        number, alpha, roman = match.group(1), match.group(2), match.group(3)
        if number:
            current_number = number
            current_alpha = None
        if alpha:
            current_alpha = alpha.lower()
        if not current_number:
            continue
        if roman and current_alpha:
            label = f"{current_number}({current_alpha})({roman.lower()})"
        elif alpha:
            label = f"{current_number}({current_alpha})"
        else:
            label = current_number
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        chunk = re.sub(r"\n{3,}", "\n\n", text[match.start():end].strip())
        if chunk:
            sections[label] = chunk[:5000]
    return sections
