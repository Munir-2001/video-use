"""Contact sheets: numbered photo grids and timestamped frame strips (Pillow).

`grid_layout` is pure geometry; `compose_sheet` draws. Labels sit in a black
band at the top-left of each tile so the curator can name a tile by number."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

PHOTOS_PER_SHEET = 24
PHOTO_COLS = 6
CLIP_FRAMES = 8
CLIP_COLS = 4
TILE_W = 240
SHEET_BG = (18, 18, 18)
FONT_CANDIDATES = ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf",
                   "/Library/Fonts/Arial.ttf")


def grid_layout(n: int, cols: int, tile_w: int, tile_h: int, gap: int = 6) -> dict:
    """Sheet size and the top-left corner of each of n tiles, row-major."""
    if n <= 0:
        return {"w": 0, "h": 0, "cells": []}
    cols = max(1, min(cols, n))
    rows = math.ceil(n / cols)
    cells = [(gap + (i % cols) * (tile_w + gap), gap + (i // cols) * (tile_h + gap)) for i in range(n)]
    return {"w": gap + cols * (tile_w + gap), "h": gap + rows * (tile_h + gap), "cells": cells,
            "cols": cols, "rows": rows}


def chunk(items: list, size: int) -> list[list]:
    return [items[i:i + size] for i in range(0, len(items), size)]


def label_font(size: int = 18) -> ImageFont.ImageFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def fit_tile(img: Image.Image, tile_w: int, tile_h: int) -> Image.Image:
    """Letterbox an image into a tile (whole picture visible)."""
    thumb = ImageOps.contain(img.convert("RGB"), (tile_w, tile_h), Image.BILINEAR)
    tile = Image.new("RGB", (tile_w, tile_h), SHEET_BG)
    tile.paste(thumb, ((tile_w - thumb.width) // 2, (tile_h - thumb.height) // 2))
    return tile


def compose_sheet(images: list[Image.Image], labels: list[str], cols: int,
                  tile_w: int = TILE_W, tile_h: int | None = None) -> Image.Image:
    if len(images) != len(labels):
        raise ValueError("one label per image")
    tile_h = tile_h or int(tile_w * 16 / 9)
    lay = grid_layout(len(images), cols, tile_w, tile_h)
    sheet = Image.new("RGB", (max(lay["w"], 1), max(lay["h"], 1)), SHEET_BG)
    draw = ImageDraw.Draw(sheet)
    font = label_font(max(14, tile_w // 12))
    for img, label, (x, y) in zip(images, labels, lay["cells"]):
        sheet.paste(fit_tile(img, tile_w, tile_h), (x, y))
        box = draw.textbbox((0, 0), label, font=font)
        draw.rectangle([x, y, x + box[2] - box[0] + 10, y + box[3] - box[1] + 8], fill=(0, 0, 0))
        draw.text((x + 5, y + 3 - box[1]), label, fill=(255, 230, 0), font=font)
    return sheet


def save_sheet(sheet: Image.Image, path: Path, quality: int = 82) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, "JPEG", quality=quality)
    return path
