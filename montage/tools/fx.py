"""Pure ffmpeg filter-string builders for the montage renderer.

Nothing here runs ffmpeg or touches files: each function takes numbers and
returns a string (or a small dict of geometry). Frame-relative effects use the
segment's own frame counter `n` (every shot is rendered as its own segment
starting at n = 0)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import HELPERS, ffmpeg_colour  # noqa: E402

if str(HELPERS) not in sys.path:
    sys.path.append(str(HELPERS))

from reframe import crop_box  # noqa: E402  (helpers/reframe.py, imported, never edited)

MAX_UPSCALE = 1.5          # STYLE.md: never upscale a source more than 1.5x for a cover crop
OVERSAMPLE = 2             # photos are zoomed at 2x the output size, then scaled down (no zoompan jitter)
WHIP_RADIUS_FRACTION = 1 / 18
GLITCH_SHIFT_PX = 14


def chain(*parts: str) -> str:
    return ",".join(p for p in parts if p)


def enable_first(frames: int) -> str:
    return f"enable='lt(n,{int(frames)})'"


def enable_last(frames: int, total: int) -> str:
    return f"enable='gte(n,{int(total) - int(frames)})'"


# -------- geometry ---------------------------------------------------------


def cover_geometry(src_w: int, src_h: int, out_w: int, out_h: int, x: float = 0.5, y: float = 0.5,
                   zoom: float = 1.0) -> dict:
    """The 9:16 crop box at (x, y) plus the effective upscale (crop upscale × the
    motion's peak zoom). `ok` is False when it breaks the 1.5x rule."""
    if src_w <= 0 or src_h <= 0:
        raise ValueError("source size must be positive")
    box = crop_box(src_w, src_h, out_w, out_h, float(x), float(y))
    eff = round(out_w / box["w"] * max(1.0, float(zoom)), 3)
    return {**box, "upscale_eff": eff, "ok": eff <= MAX_UPSCALE + 1e-6}


def focus_in_box(box: dict, src_w: int, src_h: int, x: float, y: float) -> tuple[float, float]:
    """Where the (x, y) source point falls inside the crop box, as 0..1 fractions."""
    fx = (x * src_w - box["x"]) / box["w"]
    fy = (y * src_h - box["y"]) / box["h"]
    return min(max(fx, 0.0), 1.0), min(max(fy, 0.0), 1.0)


def cover_filter(src_w: int, src_h: int, out_w: int, out_h: int, x: float = 0.5, y: float = 0.5,
                 strict: bool = True) -> str:
    geo = cover_geometry(src_w, src_h, out_w, out_h, x, y)
    if strict and not geo["ok"]:
        raise ValueError(f"cover crop upscales {geo['upscale_eff']}x (> {MAX_UPSCALE}x); use a window")
    return f"crop={geo['w']}:{geo['h']}:{geo['x']}:{geo['y']},scale={out_w}:{out_h}:flags=lanczos,setsar=1"


def window_size(src_w: int, src_h: int, out_w: int, out_h: int, fraction: float) -> tuple[int, int]:
    """Size of the window: `fraction` of the output width, never taller than the frame."""
    if not 0.0 < fraction <= 1.0:
        raise ValueError(f"window_fraction must be in (0, 1], got {fraction}")
    w = out_w * fraction
    h = w * src_h / src_w
    if h > out_h:
        h, w = out_h, out_h * src_w / src_h
    return int(w) - int(w) % 2, int(h) - int(h) % 2


def window_filter(src_w: int, src_h: int, out_w: int, out_h: int, fraction: float, bg_hex: str) -> str:
    w, h = window_size(src_w, src_h, out_w, out_h, fraction)
    return (f"scale={w}:{h}:flags=lanczos,setsar=1,"
            f"pad={out_w}:{out_h}:(ow-iw)/2:(oh-ih)/2:{ffmpeg_colour(bg_hex)}")


# -------- photo motion -----------------------------------------------------


def lerp_expr(a: float, b: float, frames: int, var: str = "on") -> str:
    return f"({a:.4f}+({b:.4f}-{a:.4f})*{var}/{max(int(frames) - 1, 1)})"


def zoompan_filter(motion: dict, fx: float, fy: float, frames: int, out_w: int, out_h: int, fps: int,
                   oversample: int = OVERSAMPLE) -> str:
    """Photo motion on an image already cover-cropped and scaled to out*oversample.

    punch_in: zoom from→to keeping the focus point (fx, fy) fixed on screen.
    ken_burns: same zoom while the focus drifts by (dx, dy) of the frame.
    none: a still frame.
    The zoom runs at `oversample`x, then scales down, which hides zoompan's
    integer pixel steps."""
    kind = motion.get("type", "none")
    big_w, big_h = out_w * oversample, out_h * oversample
    z_from, z_to = float(motion.get("from", 1.0)), float(motion.get("to", 1.0))
    if kind == "none":
        z_from = z_to = float(motion.get("from", 1.0))
    elif kind not in ("punch_in", "ken_burns"):
        raise ValueError(f"unknown photo motion {kind!r}")
    if z_from < 1.0 or z_to < 1.0:
        raise ValueError("zoom below 1.0 would show past the photo's edge")
    z = lerp_expr(z_from, z_to, frames)
    if kind == "ken_burns":
        px = f"clip({lerp_expr(fx, fx + float(motion.get('dx', 0.0)), frames)},0,1)"
        py = f"clip({lerp_expr(fy, fy + float(motion.get('dy', 0.0)), frames)},0,1)"
    else:
        px, py = f"{fx:.4f}", f"{fy:.4f}"
    return (f"zoompan=z='{z}':x='(iw-iw/zoom)*{px}':y='(ih-ih/zoom)*{py}'"
            f":d=1:s={big_w}x{big_h}:fps={fps},scale={out_w}:{out_h}:flags=lanczos,setsar=1")


# -------- looks ------------------------------------------------------------


def grade_filter(vibe: dict, grade_field: str | None = "vibe") -> str:
    if grade_field in (None, "", "none"):
        return ""
    if grade_field != "vibe":
        return grade_field  # an explicit ffmpeg chain written by the editor
    return (vibe.get("grade") or {}).get("filter", "")


def bw_filter(contrast: float = 1.3) -> str:
    return f"hue=s=0,eq=contrast={float(contrast):.3f}"


def stutter_frame_map(total: int, repeats: int, frames: int) -> list[int]:
    """Source frame index for each output frame: the first `frames` frames play
    `repeats` times, then the shot plays on from frame `frames`."""
    if repeats < 1 or frames < 1:
        raise ValueError("stutter needs repeats >= 1 and frames >= 1")
    head = list(range(frames)) * repeats
    out = head + list(range(frames, frames + max(total - len(head), 0)))
    return out[:total]


def stutter_filter(repeats: int, frames: int) -> str:
    if repeats < 1 or frames < 1:
        raise ValueError("stutter needs repeats >= 1 and frames >= 1")
    return f"loop=loop={int(repeats) - 1}:size={int(frames)}:start=0,setpts=N/FRAME_RATE/TB"


def glitch_filter(frames: int) -> str:
    on = enable_first(frames)
    s = GLITCH_SHIFT_PX
    return f"rgbashift=rh=-{s}:bh={s}:gv={s // 3}:{on},noise=alls=40:allf=t+u:{on}"


def light_leak_filter(frames: int) -> str:
    """Overexposed warm bloom that fades in and out over the first n frames."""
    f = max(int(frames), 1)
    on = enable_first(f)
    return (f"eq=brightness='0.30*sin(PI*min(n/{f},1))':saturation=1.15:eval=frame:{on},"
            f"colorbalance=rs=0.30:gs=0.10:bs=-0.25:rm=0.20:bm=-0.15:{on},gblur=sigma=5:{on}")


def flash_filter(frames: int, colour: str = "#FFFFFF") -> str:
    return f"drawbox=x=0:y=0:w=iw:h=ih:color={ffmpeg_colour(colour)}@1:t=fill:{enable_first(frames)}"


def whip_split(frames: int) -> tuple[int, int]:
    """Frames of blur before the seam (outgoing shot) and after it (incoming)."""
    out = (int(frames) + 1) // 2
    return out, int(frames) - out


def whip_out_filter(frames: int, total: int, out_w: int) -> str:
    radius = max(4, int(out_w * WHIP_RADIUS_FRACTION))
    return f"dblur=angle=0:radius={radius}:{enable_last(frames, total)}" if frames > 0 else ""


def whip_in_filter(frames: int, out_w: int) -> str:
    radius = max(4, int(out_w * WHIP_RADIUS_FRACTION))
    return f"dblur=angle=180:radius={radius}:{enable_first(frames)}" if frames > 0 else ""


def shot_fx_filters(fx_list: list[dict], vibe: dict) -> str:
    """bw / glitch / light_leak in the shot's fx list (stutter is applied
    before the grade by the renderer; unknown types raise)."""
    punct = vibe.get("punctuation", {})
    parts = []
    for fx in fx_list:
        kind = fx.get("type")
        if kind == "bw":
            parts.append(bw_filter(fx.get("contrast", punct.get("bw", {}).get("contrast", 1.3))))
        elif kind == "glitch":
            parts.append(glitch_filter(fx.get("frames", punct.get("glitch", {}).get("frames", 4))))
        elif kind == "light_leak":
            parts.append(light_leak_filter(fx.get("frames", punct.get("light_leak", {}).get("frames", 6))))
        elif kind != "stutter":
            raise ValueError(f"unknown shot fx {kind!r}")
    return chain(*parts)


def tail_filter(fps: int, frames: int) -> str:
    """Normalise every segment: fps, pixel format, and clone the last frame if
    the source runs short so the concat timing never drifts."""
    pad_s = frames / fps
    return f"fps={fps},setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration={pad_s:.3f}"
