"""Frame generators for shots that ffmpeg filters cannot draw:
text_card (small + big words, Pillow) and cutout (subject as a solid
silhouette on the vibe's bg).

Cutout backend: mediapipe selfie segmentation (model cached in
~/.cache/montage/, a free public download) or, when mediapipe is missing, a
high-threshold luma key (brightest pixels white on black) — `cutout_backend()`
says which and the renderer reports it."""

from __future__ import annotations

import sys
import urllib.request
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))

from captions import apply_case, font_for  # noqa: E402
from common import hex_rgb  # noqa: E402

BASE_W = 1080
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/image_segmenter/"
             "selfie_segmenter/float16/latest/selfie_segmenter.tflite")
MODEL_PATH = Path.home() / ".cache" / "montage" / "selfie_segmenter.tflite"
LUMA_KEY_MIN = 0.55        # luma-key fallback: never key below this brightness
LUMA_KEY_PCT = 80          # ... and only the brightest 20 % of the frame
MIN_PERSON_AREA = 0.01     # a selfie mask smaller than 1 % of the frame means no person
BIG_SCALE = 2.6            # big word size when the vibe has no big style
TEXT_MARGIN = 0.08         # fraction of the width kept clear on both sides
LINE_GAP = 0.25            # fraction of a line's height between lines


# -------- text cards -------------------------------------------------------


def card_styles(vibe: dict) -> tuple[dict, dict]:
    text = vibe.get("text") or {}
    base = {"size_px": int(text.get("size_px", 54)), "color": text.get("color", "#FFFFFF"),
            "case": text.get("case", "lower"), "weight": text.get("weight", "regular")}
    small = {**base, **(text.get("small") or {})}
    big_default = {"size_px": int(small["size_px"] * BIG_SCALE), "color": text.get("accent") or small["color"],
                   "case": "upper", "weight": "black"}
    return small, {**big_default, **(text.get("big") or {})}


def fitted_font(text: str, style: dict, max_w: int, scale: float) -> ImageFont.FreeTypeFont:
    """The style's font, shrunk until `text` fits in max_w."""
    _, path = font_for(style.get("weight"))
    size = max(8, int(style["size_px"] * scale))
    while True:
        font = ImageFont.truetype(str(path), size)
        if size <= 8 or font.getlength(text) <= max_w:
            return font
        size = int(size * 0.92)


def card_lines(text: dict, small: dict, big: dict) -> list[tuple[str, dict]]:
    lines = [(apply_case(s, small.get("case")), small) for s in text.get("small", []) if s]
    if text.get("big"):
        lines.append((apply_case(text["big"], big.get("case")), big))
    return lines


def text_card_image(text: dict, vibe: dict, width: int, height: int, bg: str = "#000000") -> Image.Image:
    small, big = card_styles(vibe)
    if text.get("big_color"):
        big = {**big, "color": text["big_color"]}
    scale = width / BASE_W
    max_w = int(width * (1 - 2 * TEXT_MARGIN))
    lines = card_lines(text, small, big)
    img = Image.new("RGB", (width, height), hex_rgb(bg))
    draw = ImageDraw.Draw(img)
    fonts = [fitted_font(s, st, max_w, scale) for s, st in lines]
    boxes = [draw.textbbox((0, 0), s, font=f) for (s, _), f in zip(lines, fonts)]
    heights = [b[3] - b[1] for b in boxes]
    gap = int(max(heights, default=0) * LINE_GAP)
    total_h = sum(heights) + gap * max(len(lines) - 1, 0)
    y_frac = float((vibe.get("text") or {}).get("y_fraction", 0.5))
    y = int(height * y_frac - total_h / 2)
    for (s, st), f, b, h in zip(lines, fonts, boxes, heights):
        x = (width - (b[2] - b[0])) // 2 - b[0]
        draw.text((x, y - b[1]), s, font=f, fill=hex_rgb(st["color"]))
        y += h + gap
    return img


# -------- cutout -----------------------------------------------------------


@lru_cache(maxsize=1)
def cutout_backend() -> str:
    try:
        import mediapipe  # noqa: F401
        from mediapipe.tasks.python import vision  # noqa: F401
    except Exception:  # any import failure means no segmentation
        return "luma"
    return "mediapipe"


def ensure_model(path: Path = MODEL_PATH) -> Path:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(MODEL_URL, str(path))  # noqa: S310 (fixed https URL)
    return path


@lru_cache(maxsize=1)
def _segmenter():
    from mediapipe.tasks.python import vision
    from mediapipe.tasks.python.core import base_options

    opts = vision.ImageSegmenterOptions(
        base_options=base_options.BaseOptions(model_asset_path=str(ensure_model())),
        output_confidence_masks=True)
    return vision.ImageSegmenter.create_from_options(opts)


def mask_mediapipe(frame: np.ndarray) -> np.ndarray:
    import mediapipe as mp

    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(frame))
    result = _segmenter().segment(image)
    return np.asarray(result.confidence_masks[0].numpy_view(), dtype=np.float32).reshape(frame.shape[:2])


def mask_luma(frame: np.ndarray) -> np.ndarray:
    f = frame.astype(np.float32) / 255.0
    lum = 0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]
    thr = max(LUMA_KEY_MIN, float(np.percentile(lum, LUMA_KEY_PCT)))
    return (lum >= thr).astype(np.float32)


def silhouette(mask: np.ndarray, fill: str, bg: str, soften: float = 1.5) -> np.ndarray:
    """Solid fill where the mask is on, bg elsewhere; edges slightly softened."""
    m = Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8))
    m = m.filter(ImageFilter.GaussianBlur(soften)) if soften > 0 else m
    alpha = (np.asarray(m, dtype=np.float32) / 255.0)[..., None]
    a = (alpha > 0.5).astype(np.float32) * 0.85 + alpha * 0.15
    fill_rgb = np.array(hex_rgb(fill), dtype=np.float32)
    bg_rgb = np.array(hex_rgb(bg), dtype=np.float32)
    return (a * fill_rgb + (1 - a) * bg_rgb).astype(np.uint8)


def pick_mask(frame: np.ndarray, backend: str) -> tuple[np.ndarray, str]:
    """Segmentation mask and the method that produced it; a mediapipe mask with
    no person in it (under MIN_PERSON_AREA of the frame) falls back to the luma key."""
    if backend == "mediapipe":
        mask = mask_mediapipe(frame)
        if float((mask > 0.5).mean()) >= MIN_PERSON_AREA:
            return mask, "mediapipe"
    return mask_luma(frame), "luma"


def cutout_frames(frames: list[np.ndarray], fill: str, bg: str,
                  backend: str | None = None) -> tuple[list[np.ndarray], set[str]]:
    """Silhouette frames plus the set of methods used ({"mediapipe"}, {"luma"} or both)."""
    backend = backend or cutout_backend()
    picked = [pick_mask(f, backend) for f in frames]
    return [silhouette(m, fill, bg) for m, _ in picked], {how for _, how in picked}
