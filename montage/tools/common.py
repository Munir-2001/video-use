"""Shared plumbing for the montage tools: paths, JSON IO, ffmpeg/ffprobe calls,
project loading and small pure helpers. Tools execute; they never choose."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
MONTAGE = TOOLS.parent
REPO = MONTAGE.parent
HELPERS = REPO / "helpers"
VIBES_DIR = MONTAGE / "vibes"
KINDS_PATH = MONTAGE / "kinds.json"
FFMPEG_FULL = Path("/opt/homebrew/opt/ffmpeg-full/bin")

PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
CLIP_EXTS = {".mp4", ".mov", ".m4v"}
AUDIO_EXTS = {".mp3", ".m4a", ".wav", ".aac", ".aiff", ".aif", ".flac", ".ogg"}

if str(HELPERS) not in sys.path:
    sys.path.append(str(HELPERS))  # appended: montage/tools/render.py must win over helpers/render.py


class MontageError(Exception):
    """A user-facing error: bad input, missing file, invalid project."""


# -------- binaries ---------------------------------------------------------


def ffmpeg_bin(name: str = "ffmpeg") -> str:
    """The libass-enabled ffmpeg from .envrc.studio when present, else PATH."""
    full = FFMPEG_FULL / name
    if full.exists():
        return str(full)
    found = shutil.which(name)
    if not found:
        raise MontageError(f"{name} not found; run `source .envrc.studio` first")
    return found


def run(cmd: list[str], input_bytes: bytes | None = None) -> subprocess.CompletedProcess:
    res = subprocess.run(cmd, capture_output=True, input=input_bytes)
    if res.returncode != 0:
        err = res.stderr.decode("utf-8", "replace").strip()[-800:]
        raise MontageError(f"{Path(cmd[0]).name} failed: {err}")
    return res


def ffprobe_json(path: Path) -> dict:
    out = run([ffmpeg_bin("ffprobe"), "-v", "error", "-print_format", "json",
               "-show_streams", "-show_format", str(path)]).stdout
    return json.loads(out or b"{}")


def parse_rate(value: str | None) -> float:
    if not value or value in ("0/0", "N/A"):
        return 0.0
    if "/" in value:
        num, den = value.split("/", 1)
        return float(num) / float(den) if float(den) else 0.0
    return float(value)


def stream_rotation(stream: dict) -> int:
    """Display rotation in degrees (0/90/180/270) from tags or side data."""
    rot = stream.get("tags", {}).get("rotate")
    for sd in stream.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = sd["rotation"]
    try:
        return int(round(float(rot or 0))) % 360
    except (TypeError, ValueError):
        return 0


def video_info(path: Path) -> dict:
    """Displayed width/height (rotation applied), fps, duration, has_audio."""
    data = ffprobe_json(path)
    vstreams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
    if not vstreams:
        raise MontageError(f"no video stream in {path}")
    v = vstreams[0]
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    if stream_rotation(v) in (90, 270):
        w, h = h, w
    dur = float(data.get("format", {}).get("duration") or v.get("duration") or 0.0)
    return {"w": w, "h": h, "fps": round(parse_rate(v.get("avg_frame_rate") or v.get("r_frame_rate")), 3),
            "duration_s": round(dur, 3),
            "has_audio": any(s.get("codec_type") == "audio" for s in data.get("streams", []))}


# -------- JSON / project ---------------------------------------------------


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def read_json(path: Path) -> dict:
    if not path.exists():
        raise MontageError(f"missing file: {path}")
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        raise MontageError(f"{path} is not valid JSON: {exc}") from exc


def write_json(path: Path, data: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")
    return path


def project_dir(arg: str) -> Path:
    """Validate a project folder argument (must exist and hold brief.json)."""
    p = Path(arg).expanduser().resolve()
    if not p.is_dir():
        raise MontageError(f"project folder not found: {arg}")
    if not (p / "brief.json").exists():
        raise MontageError(f"{p} has no brief.json (not a montage project)")
    return p


def load_vibe(slug: str) -> dict:
    if not slug or "/" in slug or slug.startswith("."):
        raise MontageError(f"bad vibe slug: {slug!r}")
    return read_json(VIBES_DIR / f"{slug}.json")


def load_kinds() -> dict:
    return read_json(KINDS_PATH)


def inside(base: Path, rel: str) -> Path:
    """Resolve a project-relative path and refuse anything that escapes the project."""
    if not isinstance(rel, str) or not rel:
        raise MontageError(f"bad path: {rel!r}")
    p = (base / rel).resolve()
    if base.resolve() not in p.parents and p != base.resolve():
        raise MontageError(f"path escapes the project: {rel}")
    return p


def media_kind(path: Path) -> str | None:
    ext = path.suffix.lower()
    if ext in PHOTO_EXTS:
        return "photo"
    if ext in CLIP_EXTS:
        return "clip"
    return None


# -------- small pure helpers -----------------------------------------------


def hex_rgb(hex_colour: str) -> tuple[int, int, int]:
    h = (hex_colour or "#000000").lstrip("#")
    if len(h) != 6:
        raise MontageError(f"bad colour: {hex_colour!r} (want #RRGGBB)")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def ffmpeg_colour(hex_colour: str) -> str:
    r, g, b = hex_rgb(hex_colour)
    return f"0x{r:02X}{g:02X}{b:02X}"


def frame_index(t: float, fps: float) -> int:
    return int(round(t * fps + 1e-9))


def even(n: float) -> int:
    v = int(round(n))
    return v - v % 2
