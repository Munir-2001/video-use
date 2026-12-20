"""Reframe and move my face on the cut base, stretch by stretch, from scenes.json.

render.py cuts the EDL ranges and lays overlays + captions on top; nothing moves
or reframes the camera footage per stretch. This helper sits in between:

  1. builds the cut base exactly as render.py does (its own functions, imported:
     same grade, same 30 ms audio fades, same 1080p scale, same frame rate)
  2. one ffmpeg pass over it: split per stretch on exact frame numbers, apply the
     stretch's layout framing and face motion, concat back (hard cuts, no drift)
  3. writes edit/base_framed.mp4 (audio copied untouched) and edit/edl_framed.json
     (one source, one range, same overlays/subtitles, grade already in the base)

Per layout:
  split_top    a crop with the bottom box's aspect (9:8 on a 9:16 frame), centred on
               the face, in the bottom half; the top is the panel colour (the overlay
               covers it anyway)
  face_full    full frame, face where it is
  face_corner  full frame (the overlay makes the corner)
  graphic_full, screen   pass through (face_motion ignored, with a warning)
face_motion (brand/motion.md §4), scaled about the face, sub-pixel via `perspective`:
  push_in [a, b]   linear a -> b across the stretch
  pull_out         at t the view jumps to `from`, eases out (cubic) to `to` over `ms`,
                   then pushes in again from `to` to b at the stretch's end
The helper never chooses: no face detection; without face_motion nothing moves;
without a face centre it uses 0.5/0.5 and says so.

Usage:
    python helpers/base_frame.py videos/<folder>/edit [--preview|--draft] [--fps 30] [--base <cut.mp4>]
    python helpers/render.py videos/<folder>/edit/edl_framed.json -o videos/<folder>/edit/preview.mp4 --preview --no-loudnorm
"""

from __future__ import annotations

import argparse
import copy
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import render
from reframe import crop_box

REPO = Path(__file__).resolve().parent.parent
BRAND_STYLE = REPO / "brand" / "style.json"
FACE_LAYOUTS = {"face_full", "face_corner"}
PASS_LAYOUTS = {"graphic_full", "screen"}
DEFAULT_FACE = (0.5, 0.5)
DEFAULT_PANEL_FRACTION = 0.5
DEFAULT_PANEL_COLOR = "#F3EEE4"
FRAMED_NAME = "base_framed.mp4"
CUT_NAME = "base_cut.mp4"   # not base_preview.mp4: render.py overwrites that when it renders edl_framed.json


def warn(msg: str) -> None:
    print(f"warning: {msg}")


# -------- face motion ----------------------------------------------------------


def validate_face_motion(motion: dict | None, start: float, end: float, sid: str) -> None:
    """Raise ValueError when the planner's face_motion cannot be executed as written."""
    if not motion:
        return
    push = motion.get("push_in", [1.0, 1.0])
    if not (isinstance(push, list) and len(push) == 2 and all(isinstance(v, (int, float)) and v > 0 for v in push)):
        raise ValueError(f"{sid}: face_motion.push_in must be [start_scale, end_scale] > 0, got {push!r}")
    pull = motion.get("pull_out")
    if pull is None:
        return
    for key in ("t", "from", "to", "ms"):
        if not isinstance(pull.get(key), (int, float)):
            raise ValueError(f"{sid}: face_motion.pull_out needs a number for '{key}'")
    if pull["ms"] <= 0 or pull["from"] <= 0 or pull["to"] <= 0:
        raise ValueError(f"{sid}: face_motion.pull_out from/to/ms must be > 0")
    if not start <= pull["t"] < end:
        raise ValueError(f"{sid}: face_motion.pull_out t={pull['t']} is outside the stretch {start}-{end} (output seconds)")


def _curve(motion: dict | None, start: float) -> tuple[float, float, dict | None]:
    a, b = (motion or {}).get("push_in", [1.0, 1.0])
    pull = (motion or {}).get("pull_out")
    if pull:
        pull = {"tp": pull["t"] - start, "m": pull["ms"] / 1000.0, "f": pull["from"], "o": pull["to"]}
    return float(a), float(b), pull


def scale_at(tau: float, duration: float, motion: dict | None, start: float) -> float:
    """Zoom at local time tau (s) of a stretch of `duration` s that starts at `start` output s."""
    a, b, p = _curve(motion, start)
    if p is None or tau < p["tp"]:
        return a + (b - a) * tau / duration
    if tau < p["tp"] + p["m"]:
        return p["o"] + (p["f"] - p["o"]) * (1 - (tau - p["tp"]) / p["m"]) ** 3
    rest = max(duration - p["tp"] - p["m"], 1e-6)
    return p["o"] + (b - p["o"]) * (tau - p["tp"] - p["m"]) / rest


def scale_expr(duration: float, fps: float, motion: dict | None, start: float) -> str:
    """The same curve as scale_at, as an ffmpeg expression in the filter's frame counter `in`."""
    a, b, p = _curve(motion, start)
    tau = f"(in-1)/{fps:.6f}"   # perspective's `in` is 1-based (frame_count_out + 1)
    push = f"{a:.6f}+{b - a:.6f}*{tau}/{duration:.6f}"
    if p is None:
        return f"{a:.6f}" if a == b else push
    ease = f"{p['o']:.6f}+{p['f'] - p['o']:.6f}*pow(1-({tau}-{p['tp']:.6f})/{p['m']:.6f},3)"
    rest = max(duration - p["tp"] - p["m"], 1e-6)
    after = f"{p['o']:.6f}+{b - p['o']:.6f}*({tau}-{p['tp'] + p['m']:.6f})/{rest:.6f}"
    return f"if(lt({tau},{p['tp']:.6f}),{push},if(lt({tau},{p['tp'] + p['m']:.6f}),{ease},{after}))"


def is_still(motion: dict | None) -> bool:
    a, b, p = _curve(motion, 0.0)
    return p is None and a == b == 1.0


# -------- geometry -------------------------------------------------------------


def resolve_face(scenes: dict, stretch: dict) -> tuple[float, float]:
    face = stretch.get("face") or scenes.get("face")
    if not face:
        warn(f"{stretch.get('id', '?')}: no face centre in scenes.json (scenes 'face' or stretch 'face'); using 0.5/0.5")
        return DEFAULT_FACE
    cx, cy = face.get("cx"), face.get("cy")
    if not all(isinstance(v, (int, float)) and 0.0 <= v <= 1.0 for v in (cx, cy)):
        raise ValueError(f"{stretch.get('id', '?')}: face cx/cy must be fractions 0-1, got {face!r}")
    return float(cx), float(cy)


def split_box(frame_w: int, frame_h: int, panel_fraction: float, cx: float, cy: float) -> dict:
    """Crop for my half of split_top: the bottom box's aspect, centred on the face, clamped.
    Adds the output size (bottom box) and the face position inside that output."""
    out_w = frame_w
    out_h = int(round(frame_h * (1 - panel_fraction)))
    out_h -= out_h % 2
    box = crop_box(frame_w, frame_h, out_w, out_h, cx, cy)
    face_x = min(max((cx * frame_w - box["x"]) * out_w / box["w"], 0.0), out_w)
    face_y = min(max((cy * frame_h - box["y"]) * out_h / box["h"], 0.0), out_h)
    return {**box, "out_w": out_w, "out_h": out_h, "face_x": face_x, "face_y": face_y}


def zoom_filter(expr: str, w: int, h: int, fx: float, fy: float) -> str:
    """Scale a w x h frame by `expr` about (fx, fy): that point stays put, the rest grows."""
    z = f"({expr})"
    left, top = f"{fx:.3f}*(1-1/{z})", f"{fy:.3f}*(1-1/{z})"
    right, bottom = f"{left}+{w}/{z}", f"{top}+{h}/{z}"
    corners = {"x0": left, "y0": top, "x1": right, "y1": top, "x2": left, "y2": bottom, "x3": right, "y3": bottom}
    return "perspective=" + ":".join(f"{k}='{v}'" for k, v in corners.items()) + ":interpolation=cubic:sense=source:eval=frame"


def stretch_filter(stretch: dict, frame_w: int, frame_h: int, fps: float, start: float, duration: float,
                   face: tuple[float, float], panel_fraction: float = DEFAULT_PANEL_FRACTION,
                   panel_color: str = DEFAULT_PANEL_COLOR) -> str:
    """ffmpeg filter chain for one stretch of the base (`null` = untouched)."""
    sid, layout, motion = stretch.get("id", "?"), stretch.get("layout"), stretch.get("face_motion")
    if layout in PASS_LAYOUTS:
        if motion:
            warn(f"{sid}: face_motion on a {layout} stretch is ignored (my face is not on screen)")
        return "null"
    if layout not in FACE_LAYOUTS and layout != "split_top":
        raise ValueError(f"{sid}: unknown layout {layout!r}")
    expr = None if is_still(motion) else scale_expr(duration, fps, motion, start)
    if layout in FACE_LAYOUTS:
        return "null" if expr is None else zoom_filter(expr, frame_w, frame_h, face[0] * frame_w, face[1] * frame_h)
    box = split_box(frame_w, frame_h, panel_fraction, *face)
    parts = [f"crop={box['w']}:{box['h']}:{box['x']}:{box['y']}",
             f"scale={box['out_w']}:{box['out_h']}:flags=lanczos", "setsar=1"]
    if expr is not None:
        parts.append(zoom_filter(expr, box["out_w"], box["out_h"], box["face_x"], box["face_y"]))
    parts.append(f"pad={frame_w}:{frame_h}:0:{frame_h - box['out_h']}:color=0x{panel_color.lstrip('#')}")
    return ",".join(parts)


# -------- timeline -------------------------------------------------------------


def frame_plan(stretches: list[dict], fps: float, total_frames: int) -> list[tuple[int, int, dict | None]]:
    """(first_frame, end_frame, stretch) covering 0..total_frames; gaps are pass-through (None)."""
    plan: list[tuple[int, int, dict | None]] = []
    cursor = 0
    for s in sorted(stretches, key=lambda s: float(s["start"])):
        a = min(int(round(float(s["start"]) * fps)), total_frames)
        b = min(int(round(float(s["end"]) * fps)), total_frames)
        if b <= a:
            continue
        if a < cursor:
            raise ValueError(f"stretch {s.get('id', '?')} starts at {s['start']} and would overlap the one before it")
        if a > cursor:
            plan.append((cursor, a, None))
        plan.append((a, b, s))
        cursor = b
    if cursor < total_frames:
        plan.append((cursor, total_frames, None))
    return plan


def filter_complex(plan: list[tuple[int, int, dict | None]], chains: list[str]) -> str:
    n = len(plan)
    parts = ["[0:v]split=" + str(n) + "".join(f"[i{k}]" for k in range(n))]
    for k, ((a, b, _), chain) in enumerate(zip(plan, chains)):
        parts.append(f"[i{k}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,{chain},setsar=1,format=yuv420p[v{k}]")
    parts.append("".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0[out]")
    return ";".join(parts)


def framed_edl(edl: dict, total_s: float, framed_name: str) -> dict:
    """edl.json with the framed base as its only source; overlays, subtitles and the rest kept.
    The grade is already baked into the base, so it is not applied a second time."""
    out = copy.deepcopy(edl)
    out["sources"] = {"framed": framed_name}
    out["ranges"] = [{"source": "framed", "start": 0.0, "end": round(total_s, 6), "beat": "FRAMED"}]
    out["grade_in_base"] = edl.get("grade") or "none"
    out["grade"] = "none"
    return out


# -------- ffmpeg ---------------------------------------------------------------


def probe_video(path: Path) -> tuple[int, int, Fraction, int]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=width,height,avg_frame_rate,nb_read_packets", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    return int(s["width"]), int(s["height"]), Fraction(s["avg_frame_rate"]), int(s["nb_read_packets"])


def panel_style(style_path: Path) -> tuple[float, str]:
    if not style_path.exists():
        return DEFAULT_PANEL_FRACTION, DEFAULT_PANEL_COLOR
    style = json.loads(style_path.read_text())
    panel = style.get("layouts", {}).get("split_top", {}).get("panel", {})
    color = panel.get("color", "paper")
    color = style.get("colors", {}).get(color, color)
    return float(panel.get("top_fraction", DEFAULT_PANEL_FRACTION)), color if color.startswith("#") else DEFAULT_PANEL_COLOR


def build_cut(edl: dict, edit_dir: Path, preview: bool, draft: bool, fps: str | None) -> Path:
    """The concatenated cut, built by render.py's own functions (no edit to render.py)."""
    segments = render.extract_all_segments(edl, edit_dir, preview=preview, draft=draft, fps=fps)
    cut = edit_dir / CUT_NAME
    render.concat_segments(segments, cut, edit_dir)
    return cut


def frame_base(base: Path, scenes: dict, out: Path, style_path: Path = BRAND_STYLE) -> float:
    """Write `out` from `base` following scenes.json; returns the duration in seconds."""
    w, h, fps_q, total = probe_video(base)
    fps = float(fps_q)
    panel_fraction, panel_color = panel_style(style_path)
    plan = frame_plan(scenes.get("stretches", []), fps, total)
    chains = []
    for a, b, s in plan:
        if s is None:
            chains.append("null")
            continue
        start, duration = a / fps, (b - a) / fps
        validate_face_motion(s.get("face_motion"), float(s["start"]), float(s["end"]), s.get("id", "?"))
        face = resolve_face(scenes, s) if s.get("layout") not in PASS_LAYOUTS else DEFAULT_FACE
        chains.append(stretch_filter(s, w, h, fps, start, duration, face, panel_fraction, panel_color))
        print(f"  {s.get('id', '?'):>4} {start:7.2f}-{b / fps:7.2f}  {s.get('layout'):<12} "
              f"{'still' if is_still(s.get('face_motion')) else json.dumps(s.get('face_motion'))}")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(base), "-filter_complex", filter_complex(plan, chains),
           "-map", "[out]", "-map", "0:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
           "-fps_mode", "passthrough", "-c:a", "copy", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    framed_total = probe_video(out)[3]
    if framed_total != total:
        raise RuntimeError(f"{out.name} has {framed_total} frames, the base has {total}")
    return total / fps


def run(edit_dir: Path, base: Path | None = None, preview: bool = False, draft: bool = False,
        fps: str | None = None, style_path: Path = BRAND_STYLE) -> dict:
    edit_dir = edit_dir.resolve()
    edl_path, scenes_path = edit_dir / "edl.json", edit_dir / "scenes.json"
    for p in (edl_path, scenes_path):
        if not p.exists():
            raise FileNotFoundError(f"missing {p}")
    edl, scenes = json.loads(edl_path.read_text()), json.loads(scenes_path.read_text())
    base = base.resolve() if base else build_cut(edl, edit_dir, preview, draft, fps)
    out = edit_dir / FRAMED_NAME
    print(f"framing {base.name} → {out.name}")
    total_s = frame_base(base, scenes, out, style_path)
    (edit_dir / "edl_framed.json").write_text(json.dumps(framed_edl(edl, total_s, FRAMED_NAME), indent=1) + "\n")
    print(f"done: {out} ({total_s:.3f} s) + edl_framed.json")
    return {"base": base, "framed": out, "total_s": total_s}


def main() -> None:
    ap = argparse.ArgumentParser(description="Reframe + face motion on the cut base, per scenes.json stretch")
    ap.add_argument("edit_dir", type=Path, help="videos/<folder>/edit (holds edl.json and scenes.json)")
    ap.add_argument("--base", type=Path, default=None, help="use this already-cut base instead of building it from edl.json")
    ap.add_argument("--preview", action="store_true", help="build the cut at render.py's preview quality")
    ap.add_argument("--draft", action="store_true", help="build the cut at render.py's draft quality (720p)")
    ap.add_argument("--fps", type=render.parse_fps, default=None, help="as render.py --fps (default: the source's rate)")
    args = ap.parse_args()
    try:
        run(args.edit_dir, args.base, args.preview, args.draft, args.fps)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        sys.exit(f"base_frame: {e}")


if __name__ == "__main__":
    main()
