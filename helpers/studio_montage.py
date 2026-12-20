"""Montage lane for the studio: pure functions + validation over montage/ only.

The contract is montage/README.md. Nothing here reads or writes videos/; studio_ui.py
only routes HTTP calls to these functions. The studio writes files; agents run from chat.
"""

from __future__ import annotations

import json
import re
import subprocess
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Callable

REPO = Path(__file__).resolve().parent.parent
MONTAGE_DIR = REPO / "montage"

FOLDER_RE = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9][a-z0-9-]{0,59}$")
SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]+")
PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
CLIP_EXTS = {".mp4", ".mov", ".m4v"}
AUDIO_EXTS = {".mp3", ".m4a", ".wav", ".aac"}
SERVE_DIRS = ("media", "edit", "music")
GRID_SOURCES = ("track", "bpm")
BPM_RANGE = (40, 220)
MAX_FILE_BYTES = 2 * 1024 ** 3
TEXT_LIMITS = {"name": 80, "lyrics": 2000, "notes": 2000}
NOTE_LIMIT = 2000
SHOT_ID_RE = re.compile(r"^[st]\d{1,3}$")
PREVIEW_NAMES = ("final.mp4", "preview.mp4")
CHAT_MAKE = "make a montage for montage/projects/{folder}"


# -------- small helpers -----------------------------------------------------


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_json(path: Path):
    """Parsed JSON, None when missing, {"_error": ...} when broken."""
    try:
        return json.loads(path.read_text()) if path.is_file() else None
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {"_error": f"invalid JSON: {path.name}"}


def _ok_dict(data) -> dict | None:
    return data if isinstance(data, dict) and "_error" not in data else None


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def safe_slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (text or "").strip().lower()).strip("-")[:40].strip("-")


def safe_filename(name: str) -> str:
    base = SAFE_NAME.sub("_", Path(name or "").name).strip("._")
    return base or "file"


def unique_dest(dest: Path) -> Path:
    if not dest.exists():
        return dest
    for i in range(2, 1000):
        cand = dest.with_name(f"{dest.stem}_{i}{dest.suffix}")
        if not cand.exists():
            return cand
    raise ValueError(f"too many files named {dest.name}")


def projects_dir() -> Path:
    return MONTAGE_DIR / "projects"


def project_folder(name: str, must_exist: bool = True) -> Path:
    """Strict: date_slug, resolved inside montage/projects."""
    if not isinstance(name, str) or not FOLDER_RE.match(name):
        raise ValueError("bad montage folder name")
    root = projects_dir().resolve()
    folder = (root / name).resolve()
    if folder.parent != root:
        raise ValueError("bad montage folder name")
    if must_exist and not (folder / "brief.json").is_file():
        raise ValueError(f"no such montage project: {name}")
    return folder


# -------- kinds and vibes -----------------------------------------------------


def montage_kinds() -> dict:
    data = _ok_dict(read_json(MONTAGE_DIR / "kinds.json")) or {}
    return {"intentions": data.get("intentions") or {}, "text_modes": data.get("text_modes") or ["none"],
            "statuses": data.get("statuses") or ["media"], "length_s": data.get("length_s") or {"min": 6, "max": 60},
            "vibe_cap": data.get("vibe_cap", 8)}


def vibes() -> list[dict]:
    vdir = MONTAGE_DIR / "vibes"
    if not vdir.is_dir():
        return []
    out = []
    for p in sorted(vdir.glob("*.json")):
        v = _ok_dict(read_json(p))
        if not v:
            continue
        slug = str(v.get("slug") or p.stem)
        learned = [str(x.get("file", "")) for x in v.get("learned_from") or [] if isinstance(x, dict) and x.get("file")]
        has_preview = (vdir / f"{p.stem}.jpg").is_file()
        out.append({"slug": slug, "label": v.get("label") or slug, "feel": v.get("feel", ""), "learned_from": learned,
                    "length_s": v.get("length_s") or {}, "text_mode": (v.get("text") or {}).get("mode", ""),
                    "preview": f"/montage-vibe/{p.stem}.jpg" if has_preview else None})
    return out


def vibe_preview_path(name: str) -> Path:
    if not re.match(r"^[a-z0-9][a-z0-9-]{0,40}\.jpg$", name or ""):
        raise ValueError("bad vibe preview name")
    path = MONTAGE_DIR / "vibes" / name
    if not path.is_file():
        raise ValueError("no such vibe preview")
    return path


# -------- brief validation ----------------------------------------------------


def _number(value, key: str) -> float:
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{key} must be a number") from None
    if n != n:  # NaN
        raise ValueError(f"{key} must be a number")
    return n


def clean_grid(grid, old: dict | None = None) -> dict:
    old = old or {}
    grid = grid if isinstance(grid, dict) else {}
    merged = {"source": "track", "file": None, "in_s": None, "bpm": None, **old, **grid}
    if merged["source"] not in GRID_SOURCES:
        raise ValueError(f"grid.source must be one of: {', '.join(GRID_SOURCES)}")
    if merged["source"] == "bpm":
        bpm = _number(merged.get("bpm"), "grid.bpm")
        if not BPM_RANGE[0] <= bpm <= BPM_RANGE[1]:
            raise ValueError(f"grid.bpm must be {BPM_RANGE[0]}–{BPM_RANGE[1]}")
        merged["bpm"] = round(bpm, 2)
    elif merged.get("bpm") not in (None, ""):
        merged["bpm"] = round(_number(merged["bpm"], "grid.bpm"), 2)
    else:
        merged["bpm"] = None
    f = merged.get("file")
    if f not in (None, ""):
        f = str(f)
        if not re.match(r"^music/[A-Za-z0-9._-]+$", f) or Path(f).suffix.lower() not in AUDIO_EXTS:
            raise ValueError("grid.file must be music/<audio file>")
        merged["file"] = f
    else:
        merged["file"] = None
    if merged.get("in_s") not in (None, ""):
        in_s = _number(merged["in_s"], "grid.in_s")
        if in_s < 0:
            raise ValueError("grid.in_s must be zero or more")
        merged["in_s"] = round(in_s, 3)
    else:
        merged["in_s"] = None
    return merged


def validate_brief(brief: dict, kinds: dict | None = None, vibe_list: list[dict] | None = None) -> dict:
    """Check the fields the studio owns; every other key passes through untouched."""
    kinds = kinds or montage_kinds()
    slugs = {v["slug"] for v in (vibes() if vibe_list is None else vibe_list)}
    if brief.get("intention") not in kinds["intentions"]:
        raise ValueError(f"intention must be one of: {', '.join(kinds['intentions'])}")
    if brief.get("vibe") not in slugs:
        raise ValueError(f"vibe must be one of: {', '.join(sorted(slugs)) or '(none yet)'}")
    lo, hi = float(kinds["length_s"].get("min", 6)), float(kinds["length_s"].get("max", 60))
    length = _number(brief.get("length_s"), "length_s")
    if not lo <= length <= hi:
        raise ValueError(f"length_s must be {lo:g}–{hi:g}")
    if brief.get("text") not in kinds["text_modes"]:
        raise ValueError(f"text must be one of: {', '.join(kinds['text_modes'])}")
    texts = {k: str(brief.get(k, "") or "").strip()[:limit] for k, limit in TEXT_LIMITS.items()}
    if not texts["name"]:
        raise ValueError("a name is required")
    return {**brief, **texts, "length_s": round(length, 1) if length % 1 else int(length), "grid": clean_grid(brief.get("grid"))}


def index_line(brief: dict, folder: str) -> str:
    return f"- {folder} · {brief.get('intention', '')} · {brief.get('vibe', '')} · {brief.get('status', 'media')}"


def set_index_line(folder: str, brief: dict) -> str:
    """Replace this project's line in montage/projects/index.md, or append it."""
    index = projects_dir() / "index.md"
    text = index.read_text() if index.is_file() else "# montage projects — index\n\nOne line each: `- folder · intention · vibe · status`.\n"
    line = index_line(brief, folder)
    pat = re.compile(rf"^- {re.escape(folder)} ·.*$", re.M)
    new = pat.sub(lambda _m: line, text, count=1) if pat.search(text) else text.rstrip("\n") + "\n" + line + "\n"
    index.parent.mkdir(parents=True, exist_ok=True)
    index.write_text(new)
    return line


def create_project(fields: dict) -> dict:
    """The wizard's Create: montage/projects/<today>_<slug>/brief.json with the intention's defaults."""
    kinds = montage_kinds()
    intention = str(fields.get("intention", "")).strip()
    if intention not in kinds["intentions"]:
        raise ValueError(f"intention must be one of: {', '.join(kinds['intentions'])}")
    defaults = kinds["intentions"][intention].get("defaults") or {}
    name = str(fields.get("name", "") or "").strip()
    slug = safe_slug(fields.get("slug") or name)
    if not slug:
        raise ValueError("a name is required (letters or digits)")
    pick = lambda k: fields.get(k) if fields.get(k) not in (None, "") else defaults.get(k)  # noqa: E731
    stamp = now_iso()
    brief = validate_brief({"name": name, "slug": slug, "created": stamp, "intention": intention,
                            "vibe": pick("vibe"), "length_s": pick("length_s"), "text": pick("text"),
                            "grid": fields.get("grid") or {"source": "track"}, "lyrics": fields.get("lyrics", ""),
                            "notes": fields.get("notes", ""), "status": "media"}, kinds)
    base = f"{date.today():%Y-%m-%d}_{slug}"
    projects_dir().mkdir(parents=True, exist_ok=True)
    folder_name = base
    for i in range(2, 100):
        if not (projects_dir() / folder_name).exists():
            break
        folder_name = f"{base}-{i}"
    else:
        raise ValueError(f"too many projects named {slug}")
    folder = project_folder(folder_name, must_exist=False)
    for sub in ("media", "music", "edit"):
        (folder / sub).mkdir(parents=True)
    write_json(folder / "brief.json", {**brief, "updated": stamp})
    set_index_line(folder_name, brief)
    return {"folder": folder_name, "brief": read_json(folder / "brief.json")}


EDITABLE = ("name", "intention", "vibe", "length_s", "text", "lyrics", "notes")


def update_brief(folder_name: str, fields: dict) -> dict:
    """Merge the editable fields (and grid) into brief.json; unknown keys already there are kept."""
    folder = project_folder(folder_name)
    old = _ok_dict(read_json(folder / "brief.json"))
    if old is None:
        raise ValueError("brief.json is broken; fix it by hand first")
    changes = {k: fields[k] for k in EDITABLE if k in fields}
    grid = clean_grid(fields["grid"], old.get("grid") or {}) if isinstance(fields.get("grid"), dict) else old.get("grid")
    brief = validate_brief({**old, **changes, "grid": grid})
    brief = {**brief, "updated": now_iso()}
    write_json(folder / "brief.json", brief)
    set_index_line(folder.name, brief)
    return brief


# -------- media ---------------------------------------------------------------


def media_kind(name: str) -> str | None:
    ext = Path(name).suffix.lower()
    if ext in PHOTO_EXTS:
        return "photo"
    if ext in CLIP_EXTS:
        return "clip"
    if ext in AUDIO_EXTS:
        return "audio"
    return None


def convert_heic(src: Path) -> Path | None:
    """HEIC → JPEG next to it with macOS sips; the HEIC is removed on success."""
    dest = unique_dest(src.with_suffix(".jpg"))
    try:
        subprocess.run(["sips", "-s", "format", "jpeg", str(src), "--out", str(dest)],
                       check=True, capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    if not dest.is_file():
        return None
    src.unlink(missing_ok=True)
    return dest


def save_media(parts: list[dict], folder_name: str) -> dict:
    """Photos/clips → media/, audio → music/ (and brief.grid points at it). Returns what landed where."""
    folder = project_folder(folder_name)
    saved, skipped, music = [], [], None
    for part in (p for p in parts if p.get("filename")):
        name = safe_filename(part["filename"])
        kind, data = media_kind(name), part.get("data") or b""
        if kind is None:
            skipped.append({"file": name, "why": "not a photo, clip or audio file"})
            continue
        if not data or len(data) > MAX_FILE_BYTES:
            skipped.append({"file": name, "why": "empty or over 2 GB"})
            continue
        sub = "music" if kind == "audio" else "media"
        (folder / sub).mkdir(exist_ok=True)
        dest = unique_dest(folder / sub / name)
        dest.write_bytes(data)
        if dest.suffix.lower() == ".heic":
            jpg = convert_heic(dest)
            if jpg is None:
                skipped.append({"file": name, "why": "HEIC could not be converted (sips failed); kept as is"})
                continue
            dest = jpg
        if kind == "audio":
            music = f"music/{dest.name}"
        saved.append({"file": f"{sub}/{dest.name}", "kind": kind})
    brief = None
    if music:
        brief = update_brief(folder.name, {"grid": {"source": "track", "file": music}})
    return {"folder": folder.name, "saved": saved, "skipped": skipped, "brief": brief}


def media_url(folder: str, rel: str) -> str:
    return f"/montage-media/{folder}/{rel}"


def media_path(folder_name: str, relpath: str) -> Path:
    """A file inside this project's media/, edit/ or music/ only."""
    folder = project_folder(folder_name)
    parts = Path(relpath or "").parts
    if not parts or parts[0] not in SERVE_DIRS or ".." in parts or relpath.startswith("/"):
        raise ValueError("forbidden")
    target = (folder / relpath).resolve()
    if folder.resolve() not in target.parents or not target.is_file():
        raise ValueError("forbidden")
    return target


def list_media(folder: Path, sub: str = "media") -> list[dict]:
    d = folder / sub
    if not d.is_dir():
        return []
    out = []
    for p in sorted(d.iterdir()):
        kind = media_kind(p.name)
        if p.is_file() and kind and not p.name.startswith("."):
            out.append({"file": f"{sub}/{p.name}", "name": p.name, "kind": kind, "url": media_url(folder.name, f"{sub}/{p.name}"),
                        "size_mb": round(p.stat().st_size / 1048576, 1)})
    return out


# -------- reading projects -----------------------------------------------------


def _preview(folder: Path) -> Path | None:
    return next((folder / "edit" / n for n in PREVIEW_NAMES if (folder / "edit" / n).is_file()), None)


def _thumb(folder: Path, media: list[dict], thumb_fn: Callable | None) -> str | None:
    photo = next((m for m in media if m["kind"] == "photo" and not m["name"].lower().endswith(".heic")), None)
    if photo:
        return photo["url"]
    src = _preview(folder) or next((folder / m["file"] for m in media if m["kind"] == "clip"), None)
    if src and thumb_fn:
        t = thumb_fn(src, folder / "edit")
        if t and Path(t).is_file():
            return media_url(folder.name, f"edit/{Path(t).name}")
    return None


def list_projects(thumb_fn: Callable | None = None) -> list[dict]:
    root = projects_dir()
    if not root.is_dir():
        return []
    out = []
    for p in sorted(root.iterdir(), reverse=True):
        if not (p.is_dir() and FOLDER_RE.match(p.name) and (p / "brief.json").is_file()):
            continue
        brief = _ok_dict(read_json(p / "brief.json")) or {}
        media = list_media(p)
        out.append({"folder": p.name, "date": p.name[:10], "name": brief.get("name") or p.name[11:],
                    "intention": brief.get("intention", ""), "vibe": brief.get("vibe", ""),
                    "status": brief.get("status", "media"), "length_s": brief.get("length_s"),
                    "media_n": len(media), "thumb": _thumb(p, media, thumb_fn),
                    "has_preview": _preview(p) is not None, "broken": not brief})
    return out


def next_step(folder: str, brief: dict, media: list[dict], has: dict) -> dict:
    """What to say in chat next (the studio only writes files)."""
    make = CHAT_MAKE.format(folder=folder)
    grid = brief.get("grid") or {}
    if not media:
        return {"text": "Drop your photos and clips above.", "command": None}
    if grid.get("source") == "track" and not grid.get("file"):
        return {"text": "Drop a reference track (timing only) or switch the grid to a BPM, then:", "command": make}
    if not has.get("montage.json"):
        return {"text": "Media is in. Say in chat:", "command": make}
    if not has.get("preview.mp4") and not has.get("final.mp4"):
        return {"text": "The cut exists but no preview is rendered yet. Say in chat:", "command": make}
    if has.get("feedback.json") and brief.get("status") != "done":
        return {"text": "Notes saved. Say in chat:", "command": f"apply my notes on montage/projects/{folder}"}
    if not has.get("final.mp4"):
        return {"text": "Watch the preview, leave notes, or when it is right say:", "command": f"final for montage/projects/{folder}"}
    return {"text": "Final is rendered (silent). Post it and add the sound in Instagram.", "command": None}


ARTIFACTS = ("media_index.json", "media_tags.json", "beat_grid.json", "montage.json", "critic.md",
             "feedback.json", "preview.mp4", "final.mp4")


def project_detail(folder_name: str) -> dict:
    folder = project_folder(folder_name)
    edit = folder / "edit"
    brief = read_json(folder / "brief.json") or {}
    media = list_media(folder)
    has = {n: (edit / n).is_file() for n in ARTIFACTS}
    j = lambda n: _ok_dict(read_json(edit / n))  # noqa: E731
    feedback = j("feedback.json") or {"notes": []}
    variants = sorted(p.name for p in (edit / "variants").iterdir() if p.is_dir()) if (edit / "variants").is_dir() else []
    return {"folder": folder.name, "brief": brief, "media": media, "music": list_media(folder, "music"),
            "media_index": j("media_index.json"), "media_tags": j("media_tags.json"), "beat_grid": j("beat_grid.json"),
            "montage": j("montage.json"),
            "critic": (edit / "critic.md").read_text() if has["critic.md"] else "",
            "preview": media_url(folder.name, "edit/preview.mp4") if has["preview.mp4"] else None,
            "final": media_url(folder.name, "edit/final.mp4") if has["final.mp4"] else None,
            "variants": variants, "feedback": feedback, "has": has,
            "next": next_step(folder.name, brief if isinstance(brief, dict) else {}, media, has)}


# -------- notes ---------------------------------------------------------------


def write_montage_feedback(folder_name: str, notes: list) -> Path:
    """edit/feedback.json in the talking-lane shape; a swap note may carry shot + src."""
    folder = project_folder(folder_name)
    if not isinstance(notes, list):
        raise ValueError("notes must be a list")
    clean = []
    for n in notes:
        if not isinstance(n, dict):
            continue
        text = str(n.get("text", "")).strip()[:NOTE_LIMIT]
        if not text:
            continue
        note = {"t": round(max(0.0, _number(n.get("t", 0), "t")), 3), "text": text,
                "created": str(n.get("created") or now_iso())[:40], "done": bool(n.get("done", False))}
        shot, src = str(n.get("shot", "")), str(n.get("src", ""))
        if SHOT_ID_RE.match(shot) and re.match(r"^media/[A-Za-z0-9._-]+$", src):
            note = {**note, "shot": shot, "src": src}
        clean.append(note)
    path = folder / "edit" / "feedback.json"
    write_json(path, {"updated": now_iso(), "notes": sorted(clean, key=lambda x: x["t"])})
    return path
