"""Measure a montage project's media → edit/media_index.json + edit/sheets/.

Usage:
    .venv/bin/python montage/tools/probe.py montage/projects/<folder>

Measured only (no taste): dims after EXIF/rotation, orientation, duration, fps,
sharpness (Laplacian variance at 512 px wide), luma, saturation, clip motion per
second + peak_motion_s, dHash and dup_of (hamming <= 6, the sharpest of a group
is the original). Sheets: photos_NN.jpg (24 numbered thumbs) and one 8-frame
sheet per clip with timestamps on the tiles. HEIC that Pillow cannot open is
converted with macOS `sips` into edit/_work/heic/.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

sys.path.insert(0, str(Path(__file__).resolve().parent))

import imgstats as st  # noqa: E402
import sheets as sh  # noqa: E402
from common import (MontageError, even, ffmpeg_bin, media_kind, now_iso, project_dir,  # noqa: E402
                    run, video_info, write_json)

MOTION_FPS = 4            # frames per second sampled for clip motion
MOTION_W = 160            # width of the motion frames
ANALYSIS_W = st.ANALYSIS_W


# -------- photos -----------------------------------------------------------


def heic_to_jpeg(src: Path, work: Path) -> Path:
    out = work / "heic" / f"{src.stem}.jpg"
    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(["sips", "-s", "format", "jpeg", str(src), "--out", str(out)],
                       check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise MontageError(f"cannot convert {src.name} (sips): {exc}") from exc
    return out


def open_photo(src: Path, work: Path) -> Image.Image:
    """The photo upright (EXIF orientation applied), RGB. HEIC falls back to sips."""
    try:
        img = Image.open(src)
        img.load()
    except (UnidentifiedImageError, OSError):
        if src.suffix.lower() not in (".heic", ".heif"):
            raise MontageError(f"cannot open image {src.name}")
        img = Image.open(heic_to_jpeg(src, work))
        img.load()
    return ImageOps.exif_transpose(img).convert("RGB")


def measure_photo(rel: str, img: Image.Image) -> dict:
    arr = st.to_rgb_array(img)
    lum, sat = st.luma_sat(arr)
    return {"file": rel, "kind": "photo", "w": img.width, "h": img.height,
            "orientation": st.orientation(img.width, img.height),
            "sharpness": round(st.laplacian_variance(st.luma(arr)), 1),
            "luma": round(lum, 3), "sat": round(sat, 3), "dhash": st.dhash(img), "dup_of": None}


# -------- clips ------------------------------------------------------------


def read_frames(src: Path, vf: str, w: int, h: int, ss: float | None = None, frames: int | None = None) -> list[np.ndarray]:
    cmd = [ffmpeg_bin(), "-v", "error"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", str(src), "-vf", f"{vf},scale={w}:{h}", "-an"]
    if frames:
        cmd += ["-frames:v", str(frames)]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = run(cmd).stdout
    size = w * h * 3
    return [np.frombuffer(raw[i:i + size], dtype=np.uint8).reshape(h, w, 3)
            for i in range(0, len(raw) - size + 1, size)]


def per_second(series: list[dict]) -> list[dict]:
    """Average a finer motion series into whole-second buckets."""
    buckets: dict[int, list[float]] = {}
    for s in series[1:]:
        buckets.setdefault(int(s["t"]), []).append(s["v"])
    return [{"t": float(k), "v": round(float(np.mean(v)), 4)} for k, v in sorted(buckets.items())]


def sheet_times(duration: float, n: int = sh.CLIP_FRAMES) -> list[float]:
    return [round(duration * (i + 0.5) / n, 2) for i in range(n)]


def clip_sheet_name(rel: str) -> str:
    stem = rel.rsplit(".", 1)[0].replace("/", "_")
    return f"edit/sheets/clip_{stem}.jpg"


def measure_clip(rel: str, src: Path, project: Path) -> tuple[dict, Image.Image]:
    info = video_info(src)
    w, h, dur = info["w"], info["h"], info["duration_s"]
    if w <= 0 or h <= 0 or dur <= 0:
        raise MontageError(f"clip has no size or duration: {rel}")
    mh = even(MOTION_W * h / w) or 2
    small = read_frames(src, f"fps={MOTION_FPS}", MOTION_W, mh)
    fine = st.motion_series(small, [i / MOTION_FPS for i in range(len(small))])
    ah = even(ANALYSIS_W * h / w) or 2
    times = sheet_times(dur)
    stills = [f for t in times for f in read_frames(src, "null", ANALYSIS_W, ah, ss=t, frames=1)[:1]]
    if not stills:
        raise MontageError(f"could not read frames from {rel}")
    sharp = float(np.mean([st.laplacian_variance(st.luma(f)) for f in stills]))
    ls = [st.luma_sat(f) for f in stills]
    middle = Image.fromarray(stills[len(stills) // 2])
    labels = [f"{t:.2f}s" for t in times[:len(stills)]]
    sheet = sh.compose_sheet([Image.fromarray(f) for f in stills], labels, sh.CLIP_COLS,
                             tile_h=int(sh.TILE_W * h / w) if w > h else None)
    item = {"file": rel, "kind": "clip", "w": w, "h": h, "fps": info["fps"], "duration_s": dur,
            "orientation": st.orientation(w, h), "motion": per_second(fine),
            "peak_motion_s": st.peak_time(fine), "sharpness": round(sharp, 1),
            "luma": round(float(np.mean([a for a, _ in ls])), 3),
            "sat": round(float(np.mean([b for _, b in ls])), 3),
            "dhash": st.dhash(middle), "dup_of": None, "sheet": clip_sheet_name(rel),
            "sheet_times": times[:len(stills)]}
    return item, sheet


# -------- project ----------------------------------------------------------


def list_media(project: Path) -> list[Path]:
    media = project / "media"
    if not media.is_dir():
        raise MontageError(f"no media/ folder in {project}")
    return sorted(p for p in media.iterdir()
                  if p.is_file() and not p.name.startswith(".") and media_kind(p))


def with_dups(items: list[dict]) -> list[dict]:
    dups = st.find_dups(items)
    return [{**it, "dup_of": dups.get(it["file"])} for it in items]


def photo_sheets(photos: list[tuple[dict, Image.Image]]) -> tuple[list[dict], list[tuple[str, Image.Image]]]:
    """Assign sheet + 1-based sheet_index to each photo; return new items and sheets to save."""
    items, out = [], []
    for n, group in enumerate(sh.chunk(photos, sh.PHOTOS_PER_SHEET), start=1):
        name = f"edit/sheets/photos_{n:02d}.jpg"
        labels = [f"{i} {Path(it['file']).stem[:14]}" for i, (it, _) in enumerate(group, start=1)]
        out.append((name, sh.compose_sheet([img for _, img in group], labels, sh.PHOTO_COLS)))
        items += [{**it, "sheet": name, "sheet_index": i} for i, (it, _) in enumerate(group, start=1)]
    return items, out


def probe_project(project: Path) -> dict:
    work = project / "edit" / "_work"
    files = list_media(project)
    if not files:
        raise MontageError(f"media/ in {project} has no photos or clips")
    photos, clips, sheets_out = [], [], []
    for src in files:
        rel = src.relative_to(project).as_posix()
        try:
            if media_kind(src) == "photo":
                img = open_photo(src, work)
                photos.append((measure_photo(rel, img), img))
            else:
                item, sheet = measure_clip(rel, src, project)
                clips.append(item)
                sheets_out.append((item["sheet"], sheet))
        except MontageError as exc:
            print(f"  skip {rel}: {exc}", file=sys.stderr)
            continue
        print(f"  {media_kind(src):<5} {rel}")
    photo_items, photo_sheet_files = photo_sheets(photos)
    items = with_dups(photo_items + clips)
    for name, sheet in photo_sheet_files + sheets_out:
        sh.save_sheet(sheet, project / name)
    names = [n for n, _ in photo_sheet_files] + [n for n, _ in sheets_out]
    return {"updated": now_iso(), "sheets": names, "items": items}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("project", help="montage/projects/<folder>")
    args = ap.parse_args(argv)
    try:
        project = project_dir(args.project)
        index = probe_project(project)
    except MontageError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    out = write_json(project / "edit" / "media_index.json", index)
    n_dup = sum(1 for it in index["items"] if it["dup_of"])
    print(f"wrote {out} ({len(index['items'])} items, {n_dup} near-duplicates, {len(index['sheets'])} sheets)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
