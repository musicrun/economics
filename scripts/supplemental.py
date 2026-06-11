from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from scripts.models import PracticeItem


QUESTION_ID = "PRACTICE-LAFFER-2M"
QUESTION_TEXT = (
    "Explain why tax revenue may fall when a government increases the tax rate "
    "beyond the revenue-maximizing point on a Laffer curve."
)


def _font(name: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = Path(r"C:\Windows\Fonts") / name
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def _wrapped_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    width: int,
) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textlength(candidate, font=font) <= width:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _render_question(output_path: Path) -> None:
    width = 951
    margin = 44
    label_font = _font("arial.ttf", 17)
    body_font = _font("times.ttf", 29)
    body_bold = _font("timesbd.ttf", 29)
    measure = Image.new("RGB", (width, 1), "white")
    measure_draw = ImageDraw.Draw(measure)
    text_width = width - (margin * 2) - 90
    lines = _wrapped_lines(measure_draw, QUESTION_TEXT, body_font, text_width)
    line_height = 39
    height = 62 + max(2, len(lines)) * line_height + 35
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)

    draw.text(
        (margin, 18),
        "SUPPLEMENTARY PRACTICE - TEACHER-CREATED",
        fill="#5f6368",
        font=label_font,
    )
    y = 58
    draw.text((margin, y), "1.", fill="black", font=body_bold)
    for line in lines:
        draw.text((margin + 42, y), line, fill="black", font=body_font)
        y += line_height
    draw.text((width - margin - 38, y - line_height), "[2]", fill="black", font=body_font)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, "WEBP", quality=90, method=6)
    measure.close()
    image.close()


def build_supplemental_items(output: Path) -> list[PracticeItem]:
    question_rel = f"assets/question-images/{QUESTION_ID}.webp"
    _render_question(output.parent / question_rel)
    return [
        PracticeItem(
            id=QUESTION_ID,
            paper=2,
            source_level="HLSL",
            year=2026,
            session="Supplementary practice",
            source_id="teacher-practice-laffer-2m",
            question_label="1",
            marks=2,
            topics=("Tax systems and Laffer curve",),
            teacher_focus=("Laffer curve 2-marker", "Tax-focused"),
            question_image=question_rel,
            context_image=None,
            search_text=QUESTION_TEXT,
            markscheme=(
                "Award [1] for explaining that a higher tax rate can reduce "
                "incentives to work, invest or declare taxable income.\n\n"
                "Award [1] for linking the resulting smaller tax base to a fall "
                "in total tax revenue."
            ),
        )
    ]
