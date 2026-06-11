from __future__ import annotations

from pathlib import Path

import fitz
from PIL import Image

from scripts.boundaries import Region


def render_regions(
    pdf_path: str,
    regions: tuple[Region, ...],
    output_path: Path,
    scale: float = 1.8,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    segments: list[Image.Image] = []
    with fitz.open(pdf_path) as document:
        for region in regions:
            page = document[region.page]
            clip = fitz.Rect(region.x0, region.y0, region.x1, region.y1) & page.rect
            if clip.height <= 4 or clip.width <= 20:
                continue
            pixmap = page.get_pixmap(
                matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False
            )
            segments.append(
                Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
            )
    if not segments:
        raise ValueError(f"No renderable regions for {output_path}")
    width = max(image.width for image in segments)
    gap = 14
    height = sum(image.height for image in segments) + gap * (len(segments) - 1)
    canvas = Image.new("RGB", (width, height), "white")
    y = 0
    for image in segments:
        canvas.paste(image, (0, y))
        y += image.height + gap
        image.close()
    canvas.save(output_path, "WEBP", quality=88, method=6)
    canvas.close()
