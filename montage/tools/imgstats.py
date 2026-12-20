"""Pure image maths for probe.py and measure.py (numpy + Pillow, no IO).

Every function takes arrays or PIL images and returns new values; nothing is
mutated in place."""

from __future__ import annotations

import numpy as np
from PIL import Image

ANALYSIS_W = 512          # images are measured at this width so sharpness is comparable
DUP_HAMMING = 6           # dHash distance at or below which two shots are near-duplicates
LAPLACE = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float64)


def to_rgb_array(img: Image.Image, width: int = ANALYSIS_W) -> np.ndarray:
    """RGB uint8 array resized to `width` (aspect kept)."""
    rgb = img.convert("RGB")
    if rgb.width != width:
        h = max(1, int(round(rgb.height * width / rgb.width)))
        rgb = rgb.resize((width, h), Image.BILINEAR)
    return np.asarray(rgb, dtype=np.uint8)


def luma(rgb: np.ndarray) -> np.ndarray:
    """Rec.601 luma in 0..1 as float64."""
    f = rgb.astype(np.float64) / 255.0
    return 0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]


def laplacian_variance(gray01: np.ndarray) -> float:
    """Variance of the 3x3 Laplacian on a 0..255 scale (higher = sharper)."""
    g = gray01.astype(np.float64) * 255.0
    if g.shape[0] < 3 or g.shape[1] < 3:
        return 0.0
    out = (g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:] - 4.0 * g[1:-1, 1:-1])
    return float(out.var())


def luma_sat(rgb: np.ndarray) -> tuple[float, float]:
    """Mean luma and mean HSV saturation, both 0..1."""
    f = rgb.astype(np.float64) / 255.0
    mx, mn = f.max(axis=-1), f.min(axis=-1)
    sat = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    return float(luma(rgb).mean()), float(sat.mean())


def dhash(img: Image.Image, size: int = 8) -> str:
    """Difference hash: 64 bits as 16 hex chars."""
    g = np.asarray(img.convert("L").resize((size + 1, size), Image.BILINEAR), dtype=np.int16)
    bits = (g[:, 1:] > g[:, :-1]).flatten()
    value = 0
    for b in bits:
        value = (value << 1) | int(b)
    return f"{value:0{size * size // 4}x}"


def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def find_dups(items: list[dict], max_dist: int = DUP_HAMMING) -> dict[str, str | None]:
    """{file: dup_of}. Within a group of near-duplicates the sharpest one is the
    original (dup_of None) and every other member points at it."""
    ranked = sorted(items, key=lambda it: (-float(it.get("sharpness", 0.0)), it["file"]))
    originals: list[dict] = []
    result: dict[str, str | None] = {}
    for it in ranked:
        match = next((o for o in originals if hamming(o["dhash"], it["dhash"]) <= max_dist), None)
        result[it["file"]] = match["file"] if match else None
        if match is None:
            originals.append(it)
    return result


def frame_diff(a: np.ndarray, b: np.ndarray) -> float:
    """Mean absolute luma difference between two equally sized frames, 0..1."""
    return float(np.abs(luma(a) - luma(b)).mean())


def motion_series(frames: list[np.ndarray], times: list[float]) -> list[dict]:
    """[{t, v}] where v is the diff between frame i and i-1 (first entry 0)."""
    if len(frames) != len(times):
        raise ValueError("frames and times must have the same length")
    out = []
    for i, t in enumerate(times):
        v = frame_diff(frames[i - 1], frames[i]) if i else 0.0
        out.append({"t": round(float(t), 3), "v": round(v, 4)})
    return out


def peak_time(series: list[dict]) -> float | None:
    if not series:
        return None
    best = max(series, key=lambda s: s["v"])
    return best["t"]


def percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    return float(np.percentile(np.asarray(values, dtype=np.float64), q))


def orientation(w: int, h: int, tol: float = 0.05) -> str:
    if w <= 0 or h <= 0:
        return "unknown"
    r = w / h
    if abs(r - 1.0) <= tol:
        return "square"
    return "landscape" if r > 1.0 else "portrait"
