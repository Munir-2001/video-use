"""Build videos/registry.json: keyword → reel, from every edit/brief.json (plan) and
edit/publish.json. Run after a reel is planned or published, or let the studio call it.

    .venv/bin/python helpers/registry.py            # writes videos/registry.json, prints duplicates
    .venv/bin/python helpers/registry.py --check    # exit 1 on a duplicate keyword, writes nothing

No creative decision lives here: it only collects what the agents and the studio wrote.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
VIDEOS_DIR = REPO / "videos"
REGISTRY_NAME = "registry.json"


def _read(path: Path) -> dict:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def reel_folders(videos_dir: Path) -> list[Path]:
    """Reel folders only: directories not starting with `_` (schemas, inboxes)."""
    if not videos_dir.is_dir():
        return []
    return sorted(p for p in videos_dir.iterdir() if p.is_dir() and not p.name.startswith("_"))


def build_registry(videos_dir: Path) -> dict:
    """{"keywords": {KEYWORD: {folder, job, series, hook_mode, posts}}, "duplicates": [...], "updated"}.

    A keyword is unique per reel, except a waitlist keyword (`plan.cta_kind == "waitlist"`): every reel
    marked waitlist may share it (the post tells which reel a comment came from); it gets `folders`."""
    keywords: dict[str, dict] = {}
    duplicates: list[dict] = []
    for folder in reel_folders(videos_dir):
        plan = _read(folder / "edit" / "brief.json").get("plan") or {}
        publish = _read(folder / "edit" / "publish.json")
        metrics = _read(folder / "edit" / "metrics.json")
        keyword = str(publish.get("cta_keyword") or plan.get("cta_keyword") or "").strip().upper()
        if not keyword:
            continue
        entry = {"folder": folder.name, "job": plan.get("job", ""), "series": plan.get("series", ""),
                 "hook_mode": plan.get("hook_mode", ""), "hook": plan.get("hook", "") or plan.get("idea", ""),
                 "published": bool(publish), "posts": metrics.get("posts", {}) if isinstance(metrics.get("posts"), dict) else {}}
        is_waitlist = plan.get("cta_kind") == "waitlist"
        if keyword in keywords:
            first = keywords[keyword]
            if is_waitlist and first.get("waitlist"):
                keywords[keyword] = {**first, "folders": [*first["folders"], folder.name]}
            else:
                duplicates.append({"keyword": keyword, "folders": [first["folder"], folder.name]})
            continue
        keywords[keyword] = {**entry, "waitlist": True, "folders": [folder.name]} if is_waitlist else entry
    return {"keywords": keywords, "duplicates": duplicates,
            "updated": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def write_registry(videos_dir: Path) -> dict:
    reg = build_registry(videos_dir)
    (videos_dir / REGISTRY_NAME).write_text(json.dumps(reg, indent=2, ensure_ascii=False) + "\n")
    return reg


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--videos", type=Path, default=VIDEOS_DIR)
    ap.add_argument("--check", action="store_true", help="only report; exit 1 on duplicates")
    args = ap.parse_args(argv)
    reg = build_registry(args.videos) if args.check else write_registry(args.videos)
    for d in reg["duplicates"]:
        print(f"DUPLICATE keyword {d['keyword']}: {', '.join(d['folders'])}", file=sys.stderr)
    print(f"{len(reg['keywords'])} keyword(s)" + ("" if args.check else f" -> {args.videos / REGISTRY_NAME}"))
    return 1 if reg["duplicates"] else 0


if __name__ == "__main__":
    sys.exit(main())
