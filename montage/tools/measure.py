"""Measure a sample reel → <stem>.measure.json + <stem>_2fps.jpg + <stem>_hook_8fps.jpg.

Usage:
    .venv/bin/python montage/tools/measure.py montage/samples/<file>.mp4 [--out-dir DIR]

Measured only: scene cuts (ffmpeg scene > 0.3, cuts < 0.1 s apart merged),
shot length stats, per-shot luma/sat, flash frames (luma > 0.95), B&W shots
(sat < 0.05), stutters (a frame that jumps back to the one 2-4 frames before),
frozen runs, aspect, duration, the sample's own beat grid and the share of cuts
on it. Text on screen and cutouts are read by the montage_vibe agent from the
sheets. Samples teach patterns only; nothing here copies media into an edit.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from math import gcd
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

import imgstats as st  # noqa: E402
import sheets as sh  # noqa: E402
from common import MontageError, ffmpeg_bin, now_iso, run, video_info, write_json  # noqa: E402
from probe import read_frames  # noqa: E402

SCENE_THRESHOLD = 0.3
MERGE_CUTS_S = 0.1
FLASH_LUMA = 0.95
BW_SAT = 0.05
STUTTER_LOOKBACK = (2, 3, 4)
STUTTER_SAME = 1           # dHash distance that counts as "the same frame"
STUTTER_JUMP = 5           # ... and the previous frame must differ by more than this
GRID_TOL_S = 0.07          # ~2 frames: hand-cut samples sit a frame or two off the beat
ANALYSE_W = 96
SHEET_W = 200


# -------- pure maths -------------------------------------------------------


def parse_showinfo(stderr: str) -> list[float]:
    return [float(m) for m in re.findall(r"pts_time:\s*([0-9.]+)", stderr)]


def merge_cuts(cuts: list[float], min_gap: float = MERGE_CUTS_S) -> list[float]:
    """Sorted cuts with any cut closer than min_gap to the kept one before it dropped."""
    out: list[float] = []
    for c in sorted(cuts):
        if not out or c - out[-1] >= min_gap:
            out.append(round(c, 3))
    return out


def shot_bounds(cuts: list[float], duration: float) -> list[tuple[float, float]]:
    edges = [0.0] + [c for c in cuts if 0.0 < c < duration] + [duration]
    return [(a, b) for a, b in zip(edges, edges[1:]) if b - a > 1e-6]


def shot_stats(bounds: list[tuple[float, float]]) -> dict:
    lens = [b - a for a, b in bounds]
    if not lens:
        return {"shots": 0}
    return {"shots": len(lens), "median_shot_s": round(float(np.median(lens)), 3),
            "mean_shot_s": round(float(np.mean(lens)), 3),
            "shot_s_p10_p90": [round(st.percentile(lens, 10), 3), round(st.percentile(lens, 90), 3)],
            "min_shot_s": round(min(lens), 3), "longest_hold_s": round(max(lens), 3)}


def runs(flags: list[bool]) -> list[tuple[int, int]]:
    """(first, last) index of every run of True."""
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def stutter_frames(hashes: list[str]) -> list[int]:
    """Frames that jump back to a frame 2-4 before while differing from the last one."""
    hits = []
    for i in range(1, len(hashes)):
        if st.hamming(hashes[i], hashes[i - 1]) <= STUTTER_JUMP:
            continue
        if any(i - k >= 0 and st.hamming(hashes[i], hashes[i - k]) <= STUTTER_SAME for k in STUTTER_LOOKBACK):
            hits.append(i)
    return hits


def group_events(frames: list[int], fps: float, gap_s: float = 0.2) -> list[dict]:
    """Merge frame hits closer than gap_s into bursts [{t, end, frames}]."""
    out: list[dict] = []
    for f in frames:
        t = f / fps
        if out and t - out[-1]["end"] <= gap_s:
            out[-1] = {**out[-1], "end": round(t, 3), "frames": out[-1]["frames"] + 1}
        else:
            out.append({"t": round(t, 3), "end": round(t, 3), "frames": 1})
    return out


def cuts_on_grid(cuts: list[float], lines: list[float], tol: float = GRID_TOL_S) -> float | None:
    if not cuts or not lines:
        return None
    arr = np.asarray(lines)
    hits = sum(1 for c in cuts if float(np.min(np.abs(arr - c))) <= tol)
    return round(hits / len(cuts), 3)


def aspect_label(w: int, h: int) -> str:
    known = {(9, 16): "9:16", (16, 9): "16:9", (1, 1): "1:1", (4, 5): "4:5", (3, 4): "3:4", (4, 3): "4:3"}
    r = w / h if h else 0
    for (a, b), name in known.items():
        if abs(r - a / b) < 0.02:
            return name
    g = gcd(w, h) or 1
    return f"{w // g}:{h // g}"


def per_shot(bounds: list[tuple[float, float]], lum: np.ndarray, sat: np.ndarray, fps: float) -> list[dict]:
    out = []
    for a, b in bounds:
        i, j = int(round(a * fps)), max(int(round(b * fps)), int(round(a * fps)) + 1)
        seg_l, seg_s = lum[i:j], sat[i:j]
        out.append({"start": round(a, 3), "end": round(b, 3), "luma": round(float(seg_l.mean()), 3) if len(seg_l) else None,
                    "sat": round(float(seg_s.mean()), 3) if len(seg_s) else None,
                    "bw": bool(len(seg_s) and float(seg_s.mean()) < BW_SAT)})
    return out


# -------- IO ---------------------------------------------------------------


def scene_cuts(src: Path) -> list[float]:
    res = subprocess.run([ffmpeg_bin(), "-hide_banner", "-i", str(src), "-an", "-vf",
                          f"select='gt(scene,{SCENE_THRESHOLD})',showinfo", "-f", "null", "-"],
                         capture_output=True, text=True)
    if res.returncode != 0:
        raise MontageError(f"scene detection failed: {res.stderr[-400:]}")
    return merge_cuts(parse_showinfo(res.stderr))


def frame_stats(src: Path, w: int, h: int, fps: float) -> tuple[np.ndarray, np.ndarray, list[str]]:
    ah = max(2, int(round(ANALYSE_W * h / w)) // 2 * 2)
    frames = read_frames(src, f"fps={fps}", ANALYSE_W, ah)
    ls = [st.luma_sat(f) for f in frames]
    return (np.array([a for a, _ in ls]), np.array([b for _, b in ls]),
            [st.dhash(Image.fromarray(f)) for f in frames])


def sample_grid(src: Path) -> dict | None:
    from beat_grid import track_grid
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "a.wav"
        try:
            run([ffmpeg_bin(), "-y", "-v", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", "22050", str(wav)])
            return track_grid(wav, 15.0, rel=src.name)
        except MontageError as exc:
            print(f"  no beat grid: {exc}", file=sys.stderr)
            return None


def make_sheet(src: Path, w: int, h: int, fps: float, start: float, dur: float, cols: int, out: Path) -> Path:
    sh_h = max(2, int(round(SHEET_W * h / w)) // 2 * 2)
    frames = read_frames(src, f"trim=start={start}:duration={dur},setpts=PTS-STARTPTS,fps={fps}", SHEET_W, sh_h)
    labels = [f"{start + i / fps:.2f}s" for i in range(len(frames))]
    sheet = sh.compose_sheet([Image.fromarray(f) for f in frames], labels, cols, tile_w=SHEET_W, tile_h=sh_h)
    return sh.save_sheet(sheet, out)


def measure(src: Path, out_dir: Path) -> dict:
    info = video_info(src)
    w, h, fps, dur = info["w"], info["h"], info["fps"] or 30.0, info["duration_s"]
    cuts = [c for c in scene_cuts(src) if 0.0 < c < dur]
    bounds = shot_bounds(cuts, dur)
    lum, sat, hashes = frame_stats(src, w, h, fps)
    flashes = [{"t": round(a / fps, 3), "frames": b - a + 1} for a, b in runs([float(x) > FLASH_LUMA for x in lum])]
    frozen = [{"t": round(a / fps, 3), "frames": b - a + 1}
              for a, b in runs([i > 0 and hashes[i] == hashes[i - 1] for i in range(len(hashes))]) if b - a + 1 >= 3]
    shots = per_shot(bounds, lum, sat, fps)
    grid = sample_grid(src) if info["has_audio"] else None
    stem = src.stem
    sheets = [make_sheet(src, w, h, 2, 0.0, dur, 8, out_dir / f"{stem}_2fps.jpg").name,
              make_sheet(src, w, h, 8, 0.0, min(2.0, dur), 8, out_dir / f"{stem}_hook_8fps.jpg").name]
    result = {"file": src.name, "measured": now_iso(), "duration_s": dur, "w": w, "h": h, "fps": fps,
              "aspect": aspect_label(w, h), "cuts": cuts, **shot_stats(bounds),
              "mean_luma": round(float(lum.mean()), 3) if len(lum) else None,
              "mean_sat": round(float(sat.mean()), 3) if len(sat) else None,
              "flash_frames": int(sum(f["frames"] for f in flashes)), "flashes": flashes,
              "bw_shots": sum(1 for s in shots if s["bw"]),
              "stutters": group_events(stutter_frames(hashes), fps), "frozen_runs": frozen,
              "shot_list": shots, "sheets": sheets}
    if grid:
        result["grid"] = {"bpm": grid["bpm"], "beats": len(grid["beats"]), "downbeats": grid["downbeats"][:16]}
        result["cuts_on_grid_pct"] = cuts_on_grid(cuts, grid["beats"])
        result["cuts_on_half_grid_pct"] = cuts_on_grid(cuts, grid["half_beats"])
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sample", help="a reel file (mp4/mov)")
    ap.add_argument("--out-dir", help="where to write (default: next to the sample)")
    args = ap.parse_args(argv)
    src = Path(args.sample).expanduser().resolve()
    try:
        if not src.is_file():
            raise MontageError(f"sample not found: {args.sample}")
        out_dir = Path(args.out_dir).resolve() if args.out_dir else src.parent
        result = measure(src, out_dir)
    except MontageError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    out = write_json(out_dir / f"{src.stem}.measure.json", result)
    print(f"wrote {out}: {result['shots']} shots, median {result.get('median_shot_s')} s, "
          f"{result['flash_frames']} flash frames, {result['bw_shots']} bw shots, "
          f"{len(result['stutters'])} stutter bursts, on grid {result.get('cuts_on_grid_pct')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
