"""montage.json words[] → an .ass file, one Dialogue per word, in the vibe's
text style (size, colour, accent, case, y_fraction). Burned last by render.py.

Fonts: Inter from brand/fonts (read-only; render.subtitles_filter passes that
folder to libass), falling back to the system sans when a face is missing."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import REPO, hex_rgb  # noqa: E402

FONTS_DIR = REPO / "brand" / "fonts"
WEIGHT_FONTS = {  # weight → (libass family name, font file)
    "regular": ("Inter SemiBold", "Inter-SemiBold.ttf"),
    "bold": ("Inter", "Inter-Bold.ttf"),
    "black": ("Inter ExtraBold", "Inter-ExtraBold.ttf"),
}
SYSTEM_FONT = ("Helvetica", "/System/Library/Fonts/Helvetica.ttc")
DEFAULT_SIZE = 54


def ass_colour(hex_colour: str, alpha: int = 0) -> str:
    r, g, b = hex_rgb(hex_colour)
    return f"&H{alpha:02X}{b:02X}{g:02X}{r:02X}"


def ass_time(t: float) -> str:
    cs = int(round(max(t, 0.0) * 100))
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, c = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"


def apply_case(text: str, case: str | None) -> str:
    if case == "upper":
        return text.upper()
    if case == "lower":
        return text.lower()
    return text


def escape_ass(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", " ")


def font_for(weight: str | None) -> tuple[str, Path]:
    """(family name for libass / Pillow file path) for a vibe weight."""
    family, file = WEIGHT_FONTS.get(weight or "regular", WEIGHT_FONTS["regular"])
    path = FONTS_DIR / file
    if path.exists():
        return family, path
    return SYSTEM_FONT[0], Path(SYSTEM_FONT[1])


def word_style(vibe: dict) -> dict:
    """The style words[] use. kinetic_cards vibes carry small/big; words over
    footage use `small` there."""
    text = vibe.get("text") or {}
    base = text.get("small") if "size_px" not in text and isinstance(text.get("small"), dict) else text
    return {"size_px": int(base.get("size_px", DEFAULT_SIZE)), "color": base.get("color", "#FFFFFF"),
            "accent": text.get("accent") or (text.get("big") or {}).get("color") or base.get("color", "#FFFFFF"),
            "case": base.get("case", text.get("case")), "weight": base.get("weight", text.get("weight", "regular")),
            "y_fraction": float(text.get("y_fraction", 0.5))}


def build_ass(words: list[dict], vibe: dict, width: int = 1080, height: int = 1920) -> str:
    style = word_style(vibe)
    family, _ = font_for(style["weight"])
    x, y = width // 2, int(round(style["y_fraction"] * height))
    header = "\n".join([
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {width}", f"PlayResY: {height}",
        "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Word,{family},{style['size_px']},{ass_colour(style['color'])},{ass_colour(style['color'])},"
        f"{ass_colour('#000000', 0x70)},{ass_colour('#000000', 0xA0)},0,0,0,0,100,100,0,0,1,1.5,1,5,0,0,0,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ])
    lines = []
    for w in sorted(words, key=lambda w: float(w["start"])):
        colour = f"\\c{ass_colour(style['accent'])}" if w.get("accent") else ""
        text = escape_ass(apply_case(str(w["text"]), style["case"]))
        lines.append(f"Dialogue: 0,{ass_time(float(w['start']))},{ass_time(float(w['end']))},Word,,0,0,0,,"
                     f"{{\\an5\\pos({x},{y}){colour}}}{text}")
    return header + "\n" + "\n".join(lines) + "\n"


def write_ass(words: list[dict], vibe: dict, out: Path, width: int = 1080, height: int = 1920) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_ass(words, vibe, width, height))
    return out
