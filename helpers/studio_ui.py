"""Local studio dashboard: browse every video, its edit (EDL, scenes, captions,
sound, critic), the cards, the rules and the decisions. Leave timecoded notes
on a preview; they land in <video>/edit/feedback.json, which "apply my notes"
reads.

Pure stdlib. Serves studio/ (HTML/JS/CSS) plus a JSON API and media files
with HTTP Range support (video seeking in Safari/Chrome).

Usage:
    python helpers/studio_ui.py                 # http://127.0.0.1:8765
    python helpers/studio_ui.py --port 9000
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import threading
import time
import webbrowser
from datetime import date, datetime, timezone
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

import studio_montage as montage  # the Montage lane (montage/ only)

REPO = Path(__file__).resolve().parent.parent
STUDIO_DIR = REPO / "studio"
VIDEOS_DIR = REPO / "videos"
CARDS_DIR = REPO / "cards"
MEDIA_ROOTS = ("videos", "cards", "brand", "examples", "static")
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}
VOICE_EXTS = {".mp3", ".m4a", ".wav", ".aac", ".aiff", ".aif", ".flac", ".ogg"}
UPLOAD_MODES = ("voiceover", "commentary", "clips")
MAX_UPLOAD_BYTES = 4 * 1024 ** 3
REEL_KINDS_PATH = REPO / "brand" / "reel_kinds.json"
ASSET_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".mov", ".webm", ".m4v"}
ASSETS_HEADING = "## assets to capture"
MANIFEST_NAME = "manifest.json"
PLAN_TEXT_LIMITS = {"idea": 500, "audience": 300, "offer": 300, "cta_keyword": 40, "deliverable": 200, "slot": 20, "project": 60, "template": 40, "notes": 2000, "series": 40, "person": 60, "hook": 200, "hook_mode": 10, "for": 120, "job": 20}
IDEAS_DIR = REPO / "ideas"
TEMPLATES_DIR = REPO / "templates"
QUEUE_NAME = "queue.json"
IDEA_STATUSES = ("queued", "started", "dropped")
METRICS_NAME = "metrics.json"
PUBLISH_NAME = "publish.json"
METRIC_PLATFORMS = ("tiktok", "instagram", "youtube", "facebook", "linkedin", "x")
METRIC_KINDS = ("post", "snapshot", "lead")
SNAPSHOT_NUMBERS = ("views", "reach", "likes", "comments", "keyword_comments", "saves", "shares", "profile_visits", "follows",
                    "avg_watch_s", "completion_rate")
LEAD_VIAS = ("comment", "dm", "link", "call")
LEAD_FLAGS = ("file_sent", "call_booked", "joined")
VARIANT_RE = re.compile(r"^[A-Za-z0-9_-]{0,12}$")
PLAN_MAX_LINKS = 20
EARLY_STATUSES = ("idea", "scripted")  # the server may advance these; later statuses belong to the agents
SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]+")
PREVIEW_PRIORITY = ("final.mp4", "preview_mixed.mp4", "preview_subs.mp4", "preview.mp4")
THUMB_NAME = "thumb.jpg"
ASS_DIALOGUE = re.compile(r"^Dialogue:\s*\d+,([^,]+),([^,]+),[^,]*,[^,]*,[^,]*,[^,]*,[^,]*,[^,]*,(.*)$")
ASS_HL = re.compile(r"\{\\c[^}]*\}(.*?)\{(?:\\r|\\c)[^}]*\}")
ASS_TAGS = re.compile(r"\{[^}]*\}")
_PROBE_CACHE: dict[tuple[str, float], dict] = {}


# -------- parsing helpers (pure) --------------------------------------------


def ass_time_to_s(t: str) -> float:
    h, m, s = t.strip().split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def parse_ass_events(text: str) -> list[dict]:
    """Dialogue lines -> [{start, end, text, hl}] where hl is the highlighted word index."""
    events = []
    for line in text.splitlines():
        m = ASS_DIALOGUE.match(line.strip())
        if not m:
            continue
        raw = m.group(3)
        hl_match = ASS_HL.search(raw)
        hl_word = hl_match.group(1) if hl_match else None
        plain = ASS_TAGS.sub("", raw).strip()
        words = plain.split()
        hl = words.index(hl_word) if hl_word in words else -1
        events.append({"start": round(ass_time_to_s(m.group(1)), 3), "end": round(ass_time_to_s(m.group(2)), 3),
                       "text": plain, "hl": hl})
    return events


def parse_index(text: str) -> list[dict]:
    """videos/index.md lines `- YYYY-MM-DD · slug · status (note)` -> dicts."""
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("- "):
            continue
        parts = [p.strip() for p in line[2:].split("·")]
        if len(parts) < 3:
            continue
        status, _, note = parts[2].partition("(")
        out.append({"date": parts[0], "slug": parts[1], "status": status.strip(), "note": note.rstrip(")").strip()})
    return out


def parse_card(text: str, path: Path) -> dict:
    title = next((ln[2:].strip() for ln in text.splitlines() if ln.startswith("# ")), path.stem)
    fields = {}
    for key in ("kind", "from", "what", "use when", "avoid when", "prompt"):
        m = re.search(rf"\*\*{re.escape(key)}:\*\*\s*(.+)", text)
        fields[key.replace(" ", "_")] = m.group(1).strip() if m else ""
    return {"file": path.name, "title": title, **fields}


def parse_decisions(text: str, limit: int = 50) -> list[dict]:
    out = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        head, _, body = block.partition("\n")
        date, _, title = head.partition("·")
        out.append({"date": date.strip(), "title": title.strip(), "body": body.strip()})
        if len(out) >= limit:
            break
    return out


def parse_style_rules(text: str) -> list[dict]:
    out, section = [], ""
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        elif line.startswith("- "):
            m = re.match(r"- (.+?)\s*\((\d{4}-\d{2}-\d{2}) · (\w+)\)\s*$", line)
            if m:
                out.append({"section": section, "rule": m.group(1), "date": m.group(2), "origin": m.group(3)})
            else:
                out.append({"section": section, "rule": line[2:].strip(), "date": "", "origin": ""})
    return out


def read_json(path: Path) -> dict | list | None:
    try:
        return json.loads(path.read_text()) if path.exists() else None
    except json.JSONDecodeError:
        return {"_error": f"invalid JSON: {path.name}"}


# -------- media probing -----------------------------------------------------


def probe(path: Path) -> dict:
    key = (str(path), path.stat().st_mtime)
    if key in _PROBE_CACHE:
        return _PROBE_CACHE[key]
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,r_frame_rate:format=duration,size", "-of", "json", str(path)],
            capture_output=True, text=True, timeout=20).stdout
        data = json.loads(out or "{}")
        st = (data.get("streams") or [{}])[0]
        fr = st.get("r_frame_rate", "0/1")
        num, _, den = fr.partition("/")
        fps = round(int(num) / max(1, int(den or 1)), 2) if num.isdigit() else 0
        info = {"width": st.get("width"), "height": st.get("height"), "fps": fps,
                "duration": round(float(data.get("format", {}).get("duration", 0) or 0), 2),
                "size_mb": round(int(data.get("format", {}).get("size", 0) or 0) / 1048576, 1)}
    except Exception as exc:  # ffprobe missing or file unreadable
        info = {"error": str(exc)[:120]}
    _PROBE_CACHE[key] = info
    return info


def ensure_thumb(video: Path, edit_dir: Path) -> Path | None:
    thumb = edit_dir / THUMB_NAME
    if thumb.exists() and thumb.stat().st_mtime >= video.stat().st_mtime:
        return thumb
    edit_dir.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=480:-2", str(thumb)], check=True, timeout=30, capture_output=True)
        return thumb
    except Exception:
        return None


# -------- scanning ----------------------------------------------------------


def safe_slug(text: str) -> str:
    """Folder slug: lowercase ascii, dashes, max 40 chars."""
    return re.sub(r"[^a-z0-9]+", "-", (text or "").strip().lower()).strip("-")[:40]


def safe_filename(name: str) -> str:
    base = SAFE_NAME.sub("_", Path(name or "").name).strip("._")
    return base or "file"


def parse_multipart(body: bytes, boundary: str) -> list[dict]:
    """Minimal multipart/form-data parser (stdlib `cgi` is gone in 3.13).
    Returns [{name, filename|None, data: bytes}]."""
    delim = b"--" + boundary.encode()
    parts: list[dict] = []
    for chunk in body.split(delim)[1:]:
        if chunk.startswith(b"--"):
            break  # closing delimiter
        if chunk.startswith(b"\r\n"):
            chunk = chunk[2:]
        head, sep, data = chunk.partition(b"\r\n\r\n")
        if not sep:
            continue
        if data.endswith(b"\r\n"):
            data = data[:-2]
        disposition = ""
        for line in head.decode("utf-8", "replace").split("\r\n"):
            key, _, value = line.partition(":")
            if key.strip().lower() == "content-disposition":
                disposition = value
        name = re.search(r'name="([^"]*)"', disposition)
        fname = re.search(r'filename="([^"]*)"', disposition)
        parts.append({"name": name.group(1) if name else "", "filename": fname.group(1) if fname else None, "data": data})
    return parts


LOCAL_HOSTS = ("127.0.0.1", "localhost")


def is_local_request(host: str | None, origin: str | None, port: int) -> bool:
    """A write must come from the studio page itself: Host is this server (blocks DNS rebinding)
    and Origin, when the browser sends one, is too (blocks other sites posting into the agents' inputs)."""
    allowed = {f"{h}:{port}" for h in LOCAL_HOSTS}
    if host not in allowed:
        return False
    return origin is None or origin in {f"http://{a}" for a in allowed}


def video_folder(folder_name: str) -> Path:
    if not folder_name or "/" in folder_name or ".." in folder_name:
        raise ValueError("bad folder name")
    folder = VIDEOS_DIR / folder_name
    if not folder.is_dir():
        raise ValueError(f"no such video folder: {folder_name}")
    return folder


def write_brief(folder: Path, mode: str | None = None, footage_add: list[str] = (), voice_add: list[str] = (),
                voice_offset_s: float | None = None, notes: str | None = None) -> dict:
    """Merge into edit/brief.json: how the voice files relate to the clips."""
    edit = folder / "edit"
    edit.mkdir(exist_ok=True)
    path = edit / "brief.json"
    old = read_json(path) if path.exists() else {}
    if not isinstance(old, dict) or "_error" in old:
        old = {}
    footage = list(dict.fromkeys([*old.get("footage", []), *footage_add]))
    voice = list(dict.fromkeys([*old.get("voice", []), *voice_add]))
    new_mode = mode or old.get("mode") or ("voiceover" if voice else "clips")
    if new_mode not in UPLOAD_MODES:
        raise ValueError(f"mode must be one of {UPLOAD_MODES}")
    brief = {
        **old, "mode": new_mode, "footage": footage, "voice": voice,
        "voice_offset_s": float(voice_offset_s if voice_offset_s is not None else old.get("voice_offset_s", 0.0)),
        "notes": notes if notes is not None else old.get("notes", ""),
        "updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    brief.setdefault("created", brief["updated"])
    path.write_text(json.dumps(brief, indent=2, ensure_ascii=False) + "\n")
    return brief


def ensure_index_line(folder: Path, brief: dict) -> bool:
    """Add the one-line entry to videos/index.md if the folder has none."""
    index = VIDEOS_DIR / "index.md"
    text = index.read_text() if index.exists() else "# Videos\n\n"
    d, _, slug = folder.name.partition("_")
    if re.search(rf"^- {re.escape(d)} · {re.escape(slug)} ·", text, re.M):
        return False
    line = (f"- {d} · {slug} · raw (uploaded from the studio: {len(brief['footage'])} clip(s), "
            f"{len(brief['voice'])} voice file(s), mode {brief['mode']})")
    index.write_text(text.rstrip("\n") + "\n" + line + "\n")
    return True


def unique_dest(dest: Path) -> Path:
    if not dest.exists():
        return dest
    for i in range(2, 100):
        cand = dest.with_name(f"{dest.stem}_{i}{dest.suffix}")
        if not cand.exists():
            return cand
    raise ValueError(f"too many files named {dest.name}")


# -------- new-reel funnel: plan, status, assets ----------------------------


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def reel_kinds() -> dict:
    """brand/reel_kinds.json: the types and goals the wizard offers and the agents apply."""
    data = read_json(REEL_KINDS_PATH)
    if not isinstance(data, dict) or "types" not in data or "goals" not in data:
        return {"types": {}, "goals": {}, "statuses": []}
    return data


def templates() -> list[dict]:
    """templates/<slug>/template.md → [{slug, title}] (the whole-video shapes the plan can name)."""
    if not TEMPLATES_DIR.is_dir():
        return []
    out = []
    for p in sorted(TEMPLATES_DIR.iterdir()):
        md = p / "template.md"
        if p.is_dir() and not p.name.startswith("_") and md.exists():
            first = next((ln[2:].strip() for ln in md.read_text().splitlines() if ln.startswith("# ")), p.name)
            out.append({"slug": p.name, "title": first})
    return out


def clean_plan(fields: dict, kinds: dict | None = None) -> dict:
    """Validate the funnel answers. Type and goal must exist in reel_kinds.json; template in templates/."""
    kinds = kinds or reel_kinds()
    text = {k: str(fields.get(k, "") or "").strip()[:limit] for k, limit in PLAN_TEXT_LIMITS.items()}
    if not text["idea"]:
        raise ValueError("the idea is required (one line)")
    kind, goal = str(fields.get("type", "")).strip(), str(fields.get("goal", "")).strip()
    if kind not in kinds["types"]:
        raise ValueError(f"type must be one of: {', '.join(kinds['types'])}")
    if goal not in kinds["goals"]:
        raise ValueError(f"goal must be one of: {', '.join(kinds['goals'])}")
    series = text.get("series", "")
    if series and series not in (kinds.get("series") or {}):
        raise ValueError(f"series must be one of: {', '.join(kinds.get('series') or {})}")
    template = text.get("template", "")
    if template and template not in {t["slug"] for t in templates()}:
        raise ValueError(f"template must be one of: {', '.join(t['slug'] for t in templates()) or '(none yet)'}")
    links = fields.get("links", [])
    if isinstance(links, str):
        links = links.splitlines()
    links = [str(ln).strip()[:500] for ln in links if str(ln).strip()][:PLAN_MAX_LINKS]
    return {**text, "type": kind, "goal": goal, "links": links}


def write_plan(folder: Path, plan: dict) -> dict:
    """Merge the funnel answers into edit/brief.json under `plan` (voice fields untouched)."""
    edit = folder / "edit"
    edit.mkdir(exist_ok=True)
    path = edit / "brief.json"
    old = read_json(path) if path.exists() else {}
    if not isinstance(old, dict) or "_error" in old:
        old = {}
    stamp = now_iso()
    brief = {
        **old, "mode": old.get("mode", "clips"), "footage": old.get("footage", []), "voice": old.get("voice", []),
        "voice_offset_s": float(old.get("voice_offset_s", 0.0)), "notes": old.get("notes", ""),
        "plan": {**(old.get("plan") or {}), **plan, "updated": stamp}, "updated": stamp,
    }
    brief.setdefault("created", stamp)
    path.write_text(json.dumps(brief, indent=2, ensure_ascii=False) + "\n")
    return brief


def read_queue() -> dict:
    """ideas/queue.json as {"items": [...], "updated": ...}; empty when missing or broken."""
    path = IDEAS_DIR / QUEUE_NAME
    data = read_json(path) if path.exists() else None
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        return {"items": [], "updated": None}
    return {"items": [i for i in data["items"] if isinstance(i, dict) and i.get("id")], "updated": data.get("updated")}


def start_idea(idea_id: str) -> dict:
    """Create the reel for a queued idea (same path as the wizard) and mark the item started."""
    queue = read_queue()
    item = next((i for i in queue["items"] if str(i.get("id")) == str(idea_id)), None)
    if item is None:
        raise ValueError(f"no idea {idea_id!r} in ideas/{QUEUE_NAME}")
    if item.get("status", "queued") != "queued":
        raise ValueError(f"idea {idea_id} is already {item.get('status')}")
    fields = {k: item.get(k, "") for k in ("idea", "type", "goal", "audience", "offer", "cta_keyword", "deliverable", "slot", "project", "template", "series", "person", "hook", "hook_mode", "for", "job")}
    plain = item.get("plain") if isinstance(item.get("plain"), dict) else {}
    notes = "\n".join([f"{k}: {item[k]}" for k in ("on_screen", "needs") if item.get(k)]
                      + [f"plain {k}: {v}" for k, v in plain.items() if v])
    slug = item.get("slug") or str(item.get("cta_keyword", "")).lower() or str(item.get("hook", ""))
    result = create_reel({**fields, "notes": notes, "slug": slug})
    items = [{**i, "status": "started", "started_folder": result["folder"], "started": now_iso()} if i is item else i
             for i in queue["items"]]
    IDEAS_DIR.mkdir(exist_ok=True)
    (IDEAS_DIR / QUEUE_NAME).write_text(json.dumps({"updated": now_iso(), "items": items}, indent=2, ensure_ascii=False) + "\n")
    return {**result, "idea": idea_id}


def _number(value, key: str) -> float | int:
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{key} must be a number") from None
    if n < 0:
        raise ValueError(f"{key} must be zero or more")
    return n if key in ("avg_watch_s", "completion_rate") else int(n)


def read_metrics(folder: Path) -> dict:
    """edit/metrics.json in the contract shape; empty shape when missing."""
    path = folder / "edit" / METRICS_NAME
    data = read_json(path) if path.exists() else None
    if not isinstance(data, dict) or "_error" in data:
        data = {}
    plan = ((read_json(folder / "edit" / "brief.json") or {}) if (folder / "edit" / "brief.json").exists() else {}).get("plan") or {}
    return {"folder": folder.name, "cta_keyword": str(data.get("cta_keyword") or plan.get("cta_keyword") or "").upper(),
            "posts": data.get("posts") if isinstance(data.get("posts"), dict) else {},
            "snapshots": [s for s in data.get("snapshots", []) if isinstance(s, dict)],
            "leads": [l for l in data.get("leads", []) if isinstance(l, dict)], "updated": data.get("updated")}


def append_metrics(folder: Path, kind: str, row: dict) -> dict:
    """Studio Numbers tab: add one post, snapshot or lead to edit/metrics.json. Validates, never overwrites history."""
    if kind not in METRIC_KINDS:
        raise ValueError(f"kind must be one of: {', '.join(METRIC_KINDS)}")
    platform = str(row.get("platform", "")).strip().lower()
    if platform not in METRIC_PLATFORMS:
        raise ValueError(f"platform must be one of: {', '.join(METRIC_PLATFORMS)}")
    variant = str(row.get("variant", "") or "").strip().upper()
    if not VARIANT_RE.match(variant):
        raise ValueError("variant is a short label like A, B or C")
    at = str(row.get("at") or now_iso())[:40]
    data = read_metrics(folder)
    if kind == "post":
        post = {"id": str(row.get("id", ""))[:80], "url": str(row.get("url", ""))[:500], "posted": at}
        if variant:
            post["variant"] = variant
        posts = {**data["posts"], (f"{platform}:{variant}" if variant else platform): post}
        data = {**data, "posts": posts}
    elif kind == "snapshot":
        numbers = {k: _number(row[k], k) for k in SNAPSHOT_NUMBERS if row.get(k) not in (None, "")}
        if not numbers:
            raise ValueError("a snapshot needs at least one number")
        snap = {"at": at, "platform": platform, **({"variant": variant} if variant else {}), **numbers}
        data = {**data, "snapshots": [*data["snapshots"], snap]}
    else:
        via = str(row.get("via", "comment")).strip().lower()
        if via not in LEAD_VIAS:
            raise ValueError(f"via must be one of: {', '.join(LEAD_VIAS)}")
        lead = {"at": at, "platform": platform, "via": via, **({"variant": variant} if variant else {}),
                **{k: bool(row.get(k)) for k in LEAD_FLAGS}, "note": str(row.get("note", ""))[:300]}
        data = {**data, "leads": [*data["leads"], lead]}
    data = {**data, "updated": now_iso()}
    edit = folder / "edit"
    edit.mkdir(exist_ok=True)
    (edit / METRICS_NAME).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    return data


REVIEW_NAME = "script_review.json"
HOOK_KEEP = "keep"


def read_review(folder: Path) -> dict | None:
    """The script critic's machine-readable review (edit/script_review.json), or None."""
    data = read_json(folder / "edit" / REVIEW_NAME) if (folder / "edit" / REVIEW_NAME).exists() else None
    return data if isinstance(data, dict) and "_error" not in data else None


def choose_hook(folder: Path, choice: str) -> dict:
    """Record which of the critic's hooks the user picked (`keep` = the current one) in
    brief.json → plan.hook_choice / plan.hook_text. The writer applies it."""
    choice = str(choice or "").strip()
    review = read_review(folder)
    if review is None:
        raise ValueError("no script review yet: say 'review the script for videos/<folder>' first")
    hooks = {str(h.get("id")): h for h in review.get("hooks", []) if isinstance(h, dict)}
    if choice == HOOK_KEEP:
        return write_plan(folder, {"hook_choice": HOOK_KEEP, "hook_text": ""})
    if choice not in hooks:
        raise ValueError(f"hook must be one of: {', '.join([*hooks, HOOK_KEEP])}")
    return write_plan(folder, {"hook_choice": choice, "hook_text": str(hooks[choice].get("text", ""))[:300]})


VERDICT_NAME = "script_verdict.json"
VERDICTS = ("approved", "rejected")
VERDICT_REASON_LIMIT = 1000
FEEDBACK_DIR = REPO / "feedback"
SCRIPTS_LOG = "scripts.jsonl"
LOG_PLAN_KEYS = ("pillar", "project", "series", "type", "goal", "hook")


def script_sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def script_title(text: str) -> str:
    return next((ln[2:].strip() for ln in text.splitlines() if ln.startswith("# ")), "")


def read_verdict(folder: Path, script: str | None = None) -> dict | None:
    """edit/script_verdict.json plus `stale`: the script changed since the verdict was given."""
    data = read_json(folder / "edit" / VERDICT_NAME)
    if not isinstance(data, dict) or "_error" in data or data.get("verdict") not in VERDICTS:
        return None
    current = script_text(folder) if script is None else script
    return {**data, "stale": data.get("script_sha") != script_sha(current)}


def reel_id(folder: Path, plan: dict) -> str:
    """The queue id (r31…) of the reel: plan.id when set, else the queue row started into this folder."""
    if plan.get("id"):
        return str(plan["id"])
    row = next((i for i in read_queue()["items"] if i.get("started_folder") == folder.name), None)
    return str(row["id"]) if row else ""


def clean_verdict(verdict, reason) -> tuple[str, str]:
    verdict, reason = str(verdict or "").strip(), str(reason or "").strip()
    if verdict not in VERDICTS:
        raise ValueError(f"verdict must be one of: {', '.join(VERDICTS)}")
    if verdict == "rejected" and not reason:
        raise ValueError("a rejection needs a reason: say what is wrong so the writer can fix it")
    if len(reason) > VERDICT_REASON_LIMIT:
        raise ValueError(f"the reason is {len(reason)} characters; keep it under {VERDICT_REASON_LIMIT}")
    return verdict, reason


def set_verdict(folder: Path, verdict, reason) -> dict:
    """Approve or reject the current script.md: edit/script_verdict.json holds the latest,
    feedback/scripts.jsonl gets one appended line (never rewritten). The agents read both."""
    verdict, reason = clean_verdict(verdict, reason)
    script = script_text(folder)
    if not script.strip():
        raise ValueError("no script.md yet: say 'write a script for videos/<folder>' first")
    record = {"verdict": verdict, "reason": reason, "script_sha": script_sha(script), "at": now_iso(),
              "title": script_title(script)}
    brief = read_json(folder / "edit" / "brief.json")
    plan = (brief.get("plan") or {}) if isinstance(brief, dict) else {}
    row = {"folder": folder.name, "reel": reel_id(folder, plan),
           **{k: str(plan.get(k, "") or "") for k in LOG_PLAN_KEYS}, **record}
    (folder / "edit").mkdir(exist_ok=True)
    (folder / "edit" / VERDICT_NAME).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    FEEDBACK_DIR.mkdir(exist_ok=True)
    with (FEEDBACK_DIR / SCRIPTS_LOG).open("a", encoding="utf-8") as log:
        log.write(json.dumps(row, ensure_ascii=False) + "\n")
    return {**record, "stale": False}


def index_line_pattern(folder: Path) -> re.Pattern:
    d, _, slug = folder.name.partition("_")
    return re.compile(rf"^- {re.escape(d)} · {re.escape(slug)} · ([^\s(]+)(?:\s*\((.*)\))?\s*$", re.M)


def index_status(folder: Path) -> str | None:
    index = VIDEOS_DIR / "index.md"
    if not index.exists():
        return None
    m = index_line_pattern(folder).search(index.read_text())
    return m.group(1) if m else None


def set_index_status(folder: Path, status: str, note: str | None = None) -> str:
    """Rewrite the folder's line in videos/index.md (append it when missing).
    note=None keeps the existing note. Returns the line written."""
    index = VIDEOS_DIR / "index.md"
    text = index.read_text() if index.exists() else "# videos — index\n\n"
    pat = index_line_pattern(folder)
    m = pat.search(text)
    kept = (m.group(2) or "") if (m and note is None) else (note or "")
    d, _, slug = folder.name.partition("_")
    line = f"- {d} · {slug} · {status}" + (f" ({kept})" if kept else "")
    new = pat.sub(lambda _m: line, text, count=1) if m else text.rstrip("\n") + "\n" + line + "\n"
    index.write_text(new)
    return line


def create_reel(fields: dict) -> dict:
    """The wizard's last step: videos/<today>_<slug>/ with edit/brief.json (plan) and an
    `idea` line in videos/index.md. Clips come later; the writer reads the plan."""
    plan = clean_plan(fields)
    slug = safe_slug(fields.get("slug") or plan["idea"])
    if not slug:
        raise ValueError("a name for the reel is required")
    folder = VIDEOS_DIR / f"{date.today():%Y-%m-%d}_{slug}"
    if folder.exists():
        raise ValueError(f"videos/{folder.name} exists already; pick another name")
    (folder / "edit").mkdir(parents=True)
    (folder / "assets").mkdir()
    brief = write_plan(folder, plan)
    set_index_status(folder, "idea", plan["idea"][:80])
    return {"folder": folder.name, "brief": brief}


def parse_assets_table(script: str) -> list[dict]:
    """Rows of the writer's '## Assets to capture' table -> [{n, file, what, highlight, type}]."""
    rows, inside = [], False
    for line in script.splitlines():
        if line.startswith("## "):
            inside = line.strip().lower().startswith(ASSETS_HEADING)
            continue
        if not inside or not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5 or cells[0] in ("#", "") or set(cells[0]) <= set("-: "):
            continue
        rows.append({"n": cells[0], "file": cells[1].strip("`"), "what": cells[2], "highlight": cells[3], "type": cells[4]})
    return rows


def read_manifest(adir: Path) -> dict:
    data = read_json(adir / MANIFEST_NAME)
    return data if isinstance(data, dict) and isinstance(data.get("items"), list) else {"items": []}


def asset_url(folder: Path, name: str) -> str:
    return f"/media/videos/{folder.name}/assets/{name}"


def assets_status(folder: Path, rows: list[dict]) -> dict:
    """Match every script row to a dropped file: the manifest's beat first, then a
    file whose stem equals the file the script asked for."""
    adir = folder / "assets"
    files = sorted(p.name for p in adir.iterdir() if p.is_file() and p.suffix.lower() in ASSET_EXTS) if adir.is_dir() else []
    by_beat = {str(i.get("beat")): i.get("file") for i in read_manifest(adir)["items"] if i.get("file") in files}
    matched, used = [], set()
    for r in rows:
        want = Path(r["file"]).stem.lower()
        f = by_beat.get(r["n"]) or next((x for x in files if Path(x).stem.lower() == want), None)
        if f:
            used.add(f)
        matched.append({**r, "dropped": f, "url": asset_url(folder, f) if f else None})
    extra = [{"name": f, "url": asset_url(folder, f)} for f in files if f not in used]
    return {"rows": matched, "extra": extra, "complete": bool(rows) and all(r["dropped"] for r in matched)}


def effective_status(indexed: str, has_script: bool, assets_complete: bool, has_clips: bool) -> str:
    """The index line is the record, but a planned reel moves on when its files appear
    (the writer may not have touched the index yet). Later statuses are never changed."""
    if indexed not in (*EARLY_STATUSES, "assets", "empty"):
        return indexed
    if has_clips:
        return "raw"
    if assets_complete:
        return "assets"
    if has_script:
        return "scripted"
    return indexed


def script_text(folder: Path) -> str:
    p = folder / "script.md"
    return p.read_text() if p.exists() else ""


def save_asset_upload(parts: list[dict], folder_name: str) -> dict:
    """Drop screenshots / recordings into videos/<folder>/assets/; a `beat` field maps
    the first file to that row of the script's assets table (assets/manifest.json)."""
    folder = video_folder(folder_name)
    fields = {p["name"]: p["data"].decode("utf-8", "replace").strip() for p in parts if p["filename"] is None}
    files = [p for p in parts if p["filename"]]
    adir = folder / "assets"
    adir.mkdir(exist_ok=True)
    saved, skipped = [], []
    for f in files:
        name = safe_filename(f["filename"])
        if Path(name).suffix.lower() not in ASSET_EXTS:
            skipped.append(name)
            continue
        dest = unique_dest(adir / name)
        dest.write_bytes(f["data"])
        saved.append(dest.name)
    beat = fields.get("beat", "")
    if beat and saved:
        old = read_manifest(adir)
        items = [i for i in old["items"] if str(i.get("beat")) != beat] + [{"beat": beat, "file": saved[0], "added": now_iso()}]
        (adir / MANIFEST_NAME).write_text(json.dumps({"items": items, "updated": now_iso()}, indent=2) + "\n")
    status = assets_status(folder, parse_assets_table(script_text(folder)))
    if status["complete"] and index_status(folder) in EARLY_STATUSES:
        set_index_status(folder, "assets")
    return {"folder": folder.name, "saved": saved, "skipped": skipped, "assets": status}


def save_upload(parts: list[dict], folder_name: str | None = None) -> dict:
    """Store uploaded clips at the folder top level and voice files in voice/;
    update brief.json and videos/index.md. New folder: videos/<today>_<slug>."""
    fields = {p["name"]: p["data"].decode("utf-8", "replace").strip() for p in parts if p["filename"] is None}
    files = [p for p in parts if p["filename"]]
    if folder_name:
        folder = video_folder(folder_name)
    else:
        slug = safe_slug(fields.get("slug", ""))
        if not slug:
            raise ValueError("a name for the video is required")
        folder = VIDEOS_DIR / f"{date.today():%Y-%m-%d}_{slug}"
        folder.mkdir(parents=True, exist_ok=True)
    footage, voice, skipped = [], [], []
    for f in files:
        name = safe_filename(f["filename"])
        ext = Path(name).suffix.lower()
        if ext in VIDEO_EXTS:
            dest = unique_dest(folder / name)
            dest.write_bytes(f["data"])
            footage.append(dest.name)
        elif ext in VOICE_EXTS:
            (folder / "voice").mkdir(exist_ok=True)
            dest = unique_dest(folder / "voice" / name)
            dest.write_bytes(f["data"])
            voice.append("voice/" + dest.name)
        else:
            skipped.append(name)
    offset = fields.get("voice_offset_s")
    brief = write_brief(folder, fields.get("mode") or None, footage, voice,
                        float(offset) if offset else None, fields.get("notes") or None)
    if not ensure_index_line(folder, brief) and (footage or voice) and index_status(folder) in (*EARLY_STATUSES, "assets"):
        set_index_status(folder, "raw")  # a planned reel now has its take; the edit command moves it on from here
    return {"folder": folder.name, "footage": footage, "voice": voice, "skipped": skipped, "brief": brief}


def rel(path: Path) -> str:
    return str(path.relative_to(REPO))


def scan_video(folder: Path, index: dict[str, dict]) -> dict:
    edit = folder / "edit"
    clips = sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS)
    preview = next((edit / n for n in PREVIEW_PRIORITY if (edit / n).exists()), None)
    folder_date, _, slug = folder.name.partition("_")
    meta = index.get(slug) or index.get(folder.name) or {}
    thumb_src = preview or (clips[0] if clips else None)
    thumb = ensure_thumb(thumb_src, edit) if thumb_src else None
    edl = read_json(edit / "edl.json")
    vdir = folder / "voice"
    voice = sorted(p for p in vdir.iterdir() if p.is_file() and p.suffix.lower() in VOICE_EXTS) if vdir.is_dir() else []
    brief = read_json(edit / "brief.json") if (edit / "brief.json").exists() else None
    brief = brief if isinstance(brief, dict) else None
    adir = folder / "assets"
    n_assets = sum(1 for p in adir.iterdir() if p.is_file() and p.suffix.lower() in ASSET_EXTS) if adir.is_dir() else 0
    script = script_text(folder)
    assets_done = assets_status(folder, parse_assets_table(script))["complete"] if script else False
    status = effective_status(meta.get("status", "raw" if clips else "empty"), bool(script), assets_done, bool(clips))
    verdict = read_verdict(folder, script)
    return {
        "folder": folder.name, "date": folder_date, "slug": slug or folder.name,
        "voice": [{"name": v.name, "url": "/media/" + rel(v), **probe(v)} for v in voice],
        "brief": brief, "plan": (brief or {}).get("plan"),
        "script": bool(script), "assets_n": n_assets,
        "verdict": {"verdict": verdict["verdict"], "stale": verdict["stale"]} if verdict else None,
        "status": status, "note": meta.get("note", ""),
        "clips": [{"name": c.name, "url": "/media/" + rel(c), **probe(c)} for c in clips],
        "preview": "/media/" + rel(preview) if preview else None,
        "preview_name": preview.name if preview else None,
        "thumb": "/media/" + rel(thumb) if thumb else None,
        "duration": (edl or {}).get("total_duration_s") if isinstance(edl, dict) else None,
        "has": {n: (edit / n).exists() for n in ("edl.json", "scenes.json", "sound.json", "sound_report.json",
                                                    "master.ass", "critic.md", "project.md", "feedback.json",
                                                    "takes_packed.md", "brief.json", "voice_master.mp4", REVIEW_NAME, PUBLISH_NAME, METRICS_NAME)},
    }


def scan_videos() -> list[dict]:
    if not VIDEOS_DIR.is_dir():
        return []
    index_text = (VIDEOS_DIR / "index.md").read_text() if (VIDEOS_DIR / "index.md").exists() else ""
    index = {e["slug"]: e for e in parse_index(index_text)}
    folders = sorted((p for p in VIDEOS_DIR.iterdir() if p.is_dir() and not p.name.startswith("_")), reverse=True)
    return [scan_video(f, index) for f in folders]


def video_detail(folder_name: str) -> dict | None:
    folder = VIDEOS_DIR / folder_name
    if not folder.is_dir() or ".." in folder_name:
        return None
    edit = folder / "edit"
    base = scan_video(folder, {e["slug"]: e for e in parse_index((VIDEOS_DIR / "index.md").read_text())}
                      if (VIDEOS_DIR / "index.md").exists() else {})
    ass = (edit / "master.ass").read_text() if (edit / "master.ass").exists() else ""
    animations = []
    if (edit / "animations").is_dir():
        for slot in sorted(p for p in (edit / "animations").iterdir() if p.is_dir()):
            render = next((slot / n for n in ("render.mov", "render.mp4", "render.webm") if (slot / n).exists()), None)
            animations.append({"slot": slot.name,
                               "render": "/media/" + rel(render) if render else None,
                               "landing": "/media/" + rel(slot / "landing.png") if (slot / "landing.png").exists() else None,
                               "reasoning": (slot / "reasoning.md").read_text() if (slot / "reasoning.md").exists() else ""})
    script = script_text(folder)
    return {
        **base,
        "script_text": script,
        "script_review": read_review(folder),
        "script_verdict": read_verdict(folder, script),
        "assets": assets_status(folder, parse_assets_table(script)),
        "edl": read_json(edit / "edl.json"),
        "scenes": read_json(edit / "scenes.json"),
        "sound": read_json(edit / "sound.json"),
        "sound_report": read_json(edit / "sound_report.json"),
        "captions": parse_ass_events(ass),
        "critic": (edit / "critic.md").read_text() if (edit / "critic.md").exists() else "",
        "project": (edit / "project.md").read_text() if (edit / "project.md").exists() else "",
        "takes_packed": (edit / "takes_packed.md").read_text() if (edit / "takes_packed.md").exists() else "",
        "feedback": read_json(edit / "feedback.json") or {"notes": []},
        "animations": animations,
        "metrics": read_metrics(folder),
        "publish": read_json(edit / PUBLISH_NAME) if (edit / PUBLISH_NAME).exists() else None,
    }


def scan_cards() -> list[dict]:
    if not CARDS_DIR.is_dir():
        return []
    return [parse_card(p.read_text(), p) for p in sorted(CARDS_DIR.glob("*.md")) if not p.name.startswith("_")]


def state() -> dict:
    style = (REPO / "STYLE.md").read_text() if (REPO / "STYLE.md").exists() else ""
    decisions = (REPO / "DECISIONS.md").read_text() if (REPO / "DECISIONS.md").exists() else ""
    how = (REPO / "HOW_IT_WORKS.md").read_text() if (REPO / "HOW_IT_WORKS.md").exists() else ""
    return {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "videos": scan_videos(), "cards": scan_cards(), "style": parse_style_rules(style),
            "decisions": parse_decisions(decisions), "how": how, "kinds": reel_kinds(), "ideas": read_queue(), "templates": templates(),
            "montage": montage.list_projects(ensure_thumb),
            "inbox": sorted(p.name for p in (CARDS_DIR / "_inbox").iterdir() if p.is_file() and p.name != "links.md")
            if (CARDS_DIR / "_inbox").is_dir() else []}


def write_feedback(folder_name: str, notes: list[dict]) -> Path:
    if ".." in folder_name or "/" in folder_name:
        raise ValueError("bad folder")
    edit = VIDEOS_DIR / folder_name / "edit"
    edit.mkdir(parents=True, exist_ok=True)
    clean = []
    for n in notes:
        t = float(n.get("t", 0))
        text = str(n.get("text", "")).strip()[:2000]
        if text:
            clean.append({"t": round(max(0.0, t), 3), "text": text, "created": n.get("created") or
                          datetime.now(timezone.utc).isoformat(timespec="seconds"), "done": bool(n.get("done", False))})
    path = edit / "feedback.json"
    path.write_text(json.dumps({"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "notes": clean},
                               indent=2, ensure_ascii=False))
    return path


# -------- HTTP --------------------------------------------------------------


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(STUDIO_DIR), **kw)

    def log_message(self, fmt, *args):  # quieter
        if "/media/" not in (args[0] if args else ""):
            super().log_message(fmt, *args)

    def send_json(self, obj, status=HTTPStatus.OK):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        path = unquote(url.path)
        if path == "/api/state":
            return self.send_json(state())
        if path.startswith("/api/video/"):
            d = video_detail(path[len("/api/video/"):])
            return self.send_json(d if d else {"error": "not found"}, HTTPStatus.OK if d else HTTPStatus.NOT_FOUND)
        if path.startswith("/media/"):
            return self.serve_media(path[len("/media/"):])
        if path == "/api/montage" or path.startswith(("/api/montage/", "/montage-media/", "/montage-vibe/")):
            return self.montage_get(path)
        if path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        if not is_local_request(self.headers.get("Host"), self.headers.get("Origin"), self.server.server_address[1]):
            return self.send_json({"error": "writes are accepted only from the studio page"}, HTTPStatus.FORBIDDEN)
        path = unquote(urlparse(self.path).path)
        length = int(self.headers.get("Content-Length") or 0)
        if path == "/api/upload" or path.startswith("/api/upload/"):
            return self.handle_upload(path[len("/api/upload/"):] or None, length)
        if path.startswith("/api/assets/"):
            return self.handle_assets(path[len("/api/assets/"):], length)
        if path.startswith("/api/montage/"):
            return self.montage_post(path[len("/api/montage/"):], length)
        body = json.loads(self.rfile.read(length) or b"{}")
        if path == "/api/reel/new":
            try:
                result = create_reel(body)
            except ValueError as exc:
                return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            self.log_message("new reel -> videos/%s", result["folder"])
            return self.send_json({"ok": True, **result})
        if path.startswith("/api/plan/"):
            try:
                folder = video_folder(path[len("/api/plan/"):])
                brief = write_plan(folder, clean_plan(body))
            except ValueError as exc:
                return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return self.send_json({"ok": True, "brief": brief})
        if path == "/api/ideas/start":
            try:
                result = start_idea(str(body.get("id", "")))
            except ValueError as exc:
                return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            self.log_message("idea %s -> videos/%s", result["idea"], result["folder"])
            return self.send_json({"ok": True, **result})
        if path.startswith("/api/hook/"):
            try:
                folder = video_folder(path[len("/api/hook/"):])
                brief = choose_hook(folder, body.get("hook"))
            except ValueError as exc:
                return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            self.log_message("hook %s -> videos/%s", brief["plan"].get("hook_choice"), folder.name)
            return self.send_json({"ok": True, "brief": brief})
        if path.startswith("/api/verdict/"):
            try:
                folder = video_folder(path[len("/api/verdict/"):])
                verdict = set_verdict(folder, body.get("verdict"), body.get("reason"))
            except ValueError as exc:
                return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            self.log_message("script %s -> videos/%s", verdict["verdict"], folder.name)
            return self.send_json({"ok": True, "verdict": verdict})
        if path.startswith("/api/brief/"):
            try:
                folder = video_folder(path[len("/api/brief/"):])
                brief = write_brief(folder, body.get("mode"), (), (), body.get("voice_offset_s"), body.get("notes"))
            except ValueError as exc:
                return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return self.send_json({"ok": True, "brief": brief})
        if path.startswith("/api/metrics/"):
            try:
                folder = video_folder(path[len("/api/metrics/"):])
                data = append_metrics(folder, str(body.get("kind", "")), body.get("row") or {})
            except ValueError as exc:
                return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            self.log_message("metrics %s -> videos/%s", body.get("kind"), folder.name)
            return self.send_json({"ok": True, "metrics": data})
        if path.startswith("/api/feedback/"):
            try:
                out = write_feedback(path[len("/api/feedback/"):], body.get("notes", []))
            except ValueError as exc:
                return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return self.send_json({"ok": True, "file": rel(out)})
        return self.send_json({"error": "unknown endpoint"}, HTTPStatus.NOT_FOUND)

    def read_multipart(self, length: int) -> list[dict] | None:
        """Parse a multipart body or answer 400 and return None."""
        ctype = self.headers.get("Content-Type", "")
        m = re.search(r"boundary=\"?([^\";]+)", ctype)
        if not ctype.startswith("multipart/form-data") or not m:
            self.send_json({"error": "multipart/form-data expected"}, HTTPStatus.BAD_REQUEST)
            return None
        if length <= 0 or length > MAX_UPLOAD_BYTES:
            self.send_json({"error": f"upload must be 1 byte to {MAX_UPLOAD_BYTES >> 30} GB"}, HTTPStatus.BAD_REQUEST)
            return None
        return parse_multipart(self.rfile.read(length), m.group(1))

    def handle_upload(self, folder_name: str | None, length: int):
        parts = self.read_multipart(length)
        if parts is None:
            return None
        try:
            result = save_upload(parts, folder_name)
        except ValueError as exc:
            return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        self.log_message("upload -> videos/%s: %s", result["folder"], result["footage"] + result["voice"])
        return self.send_json({"ok": True, **result})

    def handle_assets(self, folder_name: str, length: int):
        parts = self.read_multipart(length)
        if parts is None:
            return None
        try:
            result = save_asset_upload(parts, folder_name)
        except ValueError as exc:
            return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        self.log_message("assets -> videos/%s/assets: %s", result["folder"], result["saved"])
        return self.send_json({"ok": True, **result})

    def montage_get(self, path: str):
        try:
            if path == "/api/montage":
                return self.send_json({"kinds": montage.montage_kinds(), "vibes": montage.vibes(),
                                       "projects": montage.list_projects(ensure_thumb)})
            if path.startswith("/api/montage/"):
                return self.send_json(montage.project_detail(path[len("/api/montage/"):]))
            if path.startswith("/montage-vibe/"):
                return self.send_file(montage.vibe_preview_path(path[len("/montage-vibe/"):]))
            folder, _, relpath = path[len("/montage-media/"):].partition("/")
            return self.send_file(montage.media_path(folder, relpath))
        except ValueError as exc:
            return self.send_json({"error": str(exc)}, HTTPStatus.NOT_FOUND)

    def montage_post(self, sub: str, length: int):
        try:
            if sub.startswith("media/"):
                parts = self.read_multipart(length)
                if parts is None:
                    return None
                result = montage.save_media(parts, sub[len("media/"):])
                self.log_message("montage media -> %s: %s", result["folder"], [s["file"] for s in result["saved"]])
                return self.send_json({"ok": True, **result})
            body = json.loads(self.rfile.read(length) or b"{}")
            if sub == "new":
                result = montage.create_project(body)
                self.log_message("new montage -> montage/projects/%s", result["folder"])
                return self.send_json({"ok": True, **result})
            if sub.startswith("brief/"):
                return self.send_json({"ok": True, "brief": montage.update_brief(sub[len("brief/"):], body)})
            if sub.startswith("feedback/"):
                out = montage.write_montage_feedback(sub[len("feedback/"):], body.get("notes", []))
                return self.send_json({"ok": True, "file": str(out.relative_to(montage.MONTAGE_DIR.parent))})
        except (ValueError, json.JSONDecodeError) as exc:
            return self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        return self.send_json({"error": "unknown endpoint"}, HTTPStatus.NOT_FOUND)

    def serve_media(self, relpath: str):
        target = (REPO / relpath).resolve()
        if not str(target).startswith(str(REPO)) or relpath.split("/")[0] not in MEDIA_ROOTS or not target.is_file():
            return self.send_json({"error": "forbidden"}, HTTPStatus.FORBIDDEN)
        return self.send_file(target)

    def send_file(self, target: Path):
        """Stream a file with HTTP Range support (video seeking)."""
        size = target.stat().st_size
        ctype = self.guess_type(str(target))
        if target.suffix.lower() == ".mov":
            ctype = "video/quicktime"
        elif target.suffix.lower() == ".m4a":
            ctype = "audio/mp4"
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        if rng and rng.startswith("bytes="):
            a, _, b = rng[6:].partition("-")
            start = int(a) if a else max(0, size - int(b))
            end = int(b) if (b and a) else size - 1
            end = min(end, size - 1)
            self.send_response(HTTPStatus.PARTIAL_CONTENT)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        with open(target, "rb") as f:
            f.seek(start)
            remaining = end - start + 1
            while remaining > 0:
                chunk = f.read(min(1 << 20, remaining))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return
                remaining -= len(chunk)


def main() -> None:
    ap = argparse.ArgumentParser(description="Serve the studio dashboard")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--no-open", action="store_true")
    args = ap.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    url = f"http://{args.host}:{args.port}/"
    print(f"studio dashboard: {url}  (repo: {REPO})")
    if not args.no_open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")


if __name__ == "__main__":
    main()
