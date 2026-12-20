"""Validate montage.json against the vibe, the beat grid, the brief and the files.

Pure apart from `source_dims` (reads media_index or the file). Returns a report
{errors, warnings, stats}; render.py --check prints it and exits 1 on errors."""

from __future__ import annotations

import math
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import MontageError, inside, media_kind, video_info  # noqa: E402
from fx import MAX_UPSCALE, cover_geometry  # noqa: E402

KINDS = ("photo", "clip", "cutout", "text_card")
FITS = ("cover", "window")
SHOT_FX = ("bw", "stutter", "glitch", "light_leak")
CUT_FX = ("flash", "whip")
PUNCTUATION = ("flash", "bw", "cutout", "stutter", "whip", "glitch", "light_leak")
TWO_PHOTOS_MAX_S = 1.0
DEFAULT_WINDOW = 0.62


def frame_tol(fps: float) -> float:
    return 1.0 / fps + 1e-6


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", (text or "").lower().replace("’", "'"))


def snap_names(vibe: dict) -> list[str]:
    snap = (vibe.get("rhythm") or {}).get("snap", "beat")
    names = snap if isinstance(snap, list) else [snap]
    out = []
    for n in names:
        out += {"beat": ["beats", "downbeats"], "half_beat": ["half_beats", "beats"],
                "downbeat": ["downbeats"], "onset": ["onsets", "beats"]}.get(n, [n])
    return list(dict.fromkeys(out))


def grid_lines(grid: dict, vibe: dict, in_s: float, total: float) -> list[float]:
    times = sorted({round(float(t) - in_s, 4) for name in snap_names(vibe) for t in grid.get(name, [])})
    return [0.0] + [t for t in times if 0.0 < t <= total + 1e-6]


def nearest_gap(t: float, lines: list[float]) -> float:
    return min((abs(t - g) for g in lines), default=math.inf)


def budget_max(per_15s: list, total: float) -> int:
    hi = int(per_15s[1]) if per_15s else 0
    return hi if total <= 15.0 + 1e-6 else math.ceil(hi * total / 15.0 - 1e-9)


def count_punctuation(m: dict) -> dict:
    counts = {k: 0 for k in PUNCTUATION}
    for s in m.get("shots", []):
        if s.get("kind") == "cutout":
            counts["cutout"] += 1
        for fx in s.get("fx", []) or []:
            if fx.get("type") in counts:
                counts[fx["type"]] += 1
    for c in m.get("cut_fx", []) or []:
        if c.get("type") in counts:
            counts[c["type"]] += 1
    return counts


def text_mode(brief: dict, vibe: dict) -> str:
    return brief.get("text") or (vibe.get("text") or {}).get("mode", "none")


def source_dims(project: Path, rel: str, index: dict) -> tuple[int, int] | None:
    for it in index.get("items", []):
        if it.get("file") == rel:
            return int(it["w"]), int(it["h"])
    path = inside(project, rel)
    if media_kind(path) == "clip":
        info = video_info(path)
        return info["w"], info["h"]
    from probe import open_photo  # local import: Pillow image open with EXIF + HEIC
    img = open_photo(path, project / "edit" / "_work")
    return img.width, img.height


# -------- the checks -------------------------------------------------------


def check_top(m: dict, vibe: dict) -> list[str]:
    errs = []
    for key in ("width", "height", "fps", "total_duration_s"):
        if not isinstance(m.get(key), (int, float)) or m.get(key) <= 0:
            errs.append(f"{key} must be a positive number")
    if not m.get("shots"):
        errs.append("shots is empty")
    if m.get("vibe") != vibe.get("slug"):
        errs.append(f"montage vibe {m.get('vibe')!r} does not match the loaded vibe {vibe.get('slug')!r}")
    return errs


def check_timeline(shots: list[dict], total: float, fps: float) -> list[str]:
    errs, half = [], 0.5 / fps
    ids = [s.get("id") for s in shots]
    if len(set(ids)) != len(ids) or None in ids:
        errs.append("every shot needs a unique id")
    if shots and abs(float(shots[0]["start"])) > half:
        errs.append(f"first shot starts at {shots[0]['start']}, not 0")
    for a, b in zip(shots, shots[1:]):
        if abs(float(b["start"]) - float(a["end"])) > half:
            errs.append(f"{b['id']}: starts at {b['start']} but {a['id']} ends at {a['end']} (gap or overlap)")
    for s in shots:
        if float(s["end"]) - float(s["start"]) < 1.0 / fps - 1e-6:
            errs.append(f"{s['id']}: shorter than one frame ({s['start']}-{s['end']})")
    if shots and abs(float(shots[-1]["end"]) - total) > half:
        errs.append(f"last shot ends at {shots[-1]['end']}, total_duration_s is {total}")
    return errs


def check_grid(m: dict, vibe: dict, grid: dict) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    fps, total = float(m["fps"]), float(m["total_duration_s"])
    in_s = float((m.get("music") or {}).get("in_s") or 0.0)
    tol = frame_tol(fps)
    if nearest_gap(in_s, [float(t) for t in grid.get("downbeats", [])]) > tol:
        errs.append(f"music.in_s {in_s} is not on a downbeat (the reel must start on one)")
    if in_s + total > float(grid.get("duration_s", 0)) + tol:
        errs.append(f"music.in_s {in_s} + {total} s runs past the grid ({grid.get('duration_s')} s)")
    lines = grid_lines(grid, vibe, in_s, total)
    free = set(m.get("free") or [])
    for s in m["shots"][1:]:
        gap = nearest_gap(float(s["start"]), lines)
        if s["id"] in free:
            if not s.get("why"):
                errs.append(f"{s['id']}: listed in free but has no why")
        elif gap > tol:
            errs.append(f"{s['id']}: starts at {s['start']}, {gap * 1000:.0f} ms off the "
                        f"{'/'.join(snap_names(vibe))} grid")
    for fid in free - {s["id"] for s in m["shots"]}:
        errs.append(f"free lists unknown shot {fid}")
    if nearest_gap(total, lines) > tol:
        warns.append(f"the reel ends at {total}, off the grid (ends mid-beat)")
    return errs, warns


def check_rhythm(m: dict, vibe: dict) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    rhythm, total = vibe.get("rhythm") or {}, float(m["total_duration_s"])
    lo, hi = (rhythm.get("shot_s") or {}).get("min", 0.0), (rhythm.get("shot_s") or {}).get("max", 99.0)
    typ_hi = ((rhythm.get("shot_s") or {}).get("typ") or [0, hi])[1]
    shots = m["shots"]
    tol = 1.0 / float(m["fps"])
    for s in shots:
        d = float(s["end"]) - float(s["start"])
        if d < lo - tol and s["id"] not in (m.get("free") or []):
            errs.append(f"{s['id']}: {d:.2f} s is shorter than the vibe's {lo} s minimum")
        if d > hi + tol:
            errs.append(f"{s['id']}: {d:.2f} s is longer than the vibe's {hi} s maximum")
    holds = sum(1 for s in shots if float(s["end"]) - float(s["start"]) > typ_hi + tol)
    hold_max = budget_max(rhythm.get("holds_per_15s") or [0, 99], total)
    if holds > hold_max:
        warns.append(f"{holds} holds over {typ_hi} s; the vibe allows {hold_max}")
    hook = vibe.get("hook") or {}
    first = shots[0]
    if float(first["end"]) - float(first["start"]) > float(hook.get("max_s", 99)) + tol:
        warns.append(f"hook {first['id']} lasts {float(first['end']) - float(first['start']):.2f} s "
                     f"(vibe hook max {hook.get('max_s')} s)")
    return errs, warns


def check_photo_motion(s: dict, vibe: dict, fps: float) -> list[str]:
    pm = vibe.get("photo_motion") or {}
    motion = s.get("motion") or {"type": "none"}
    d = float(s["end"]) - float(s["start"])
    errs = []
    if motion.get("type", "none") == "none":
        if d > float(pm.get("never_static_over_s", 99)) + 1.0 / fps:
            errs.append(f"{s['id']}: photo sits still for {d:.2f} s (vibe never_static_over_s "
                        f"{pm.get('never_static_over_s')})")
        return errs
    if motion["type"] not in pm.get("allowed", []):
        errs.append(f"{s['id']}: motion {motion['type']} not allowed by the vibe ({pm.get('allowed')})")
    lo, hi = (pm.get("scale") or [1.0, 1.2])
    for key in ("from", "to"):
        v = float(motion.get(key, 1.0))
        if not lo - 1e-6 <= v <= hi + 1e-6:
            errs.append(f"{s['id']}: motion {key} {v} outside the vibe's scale {lo}-{hi}")
    if abs(float(motion.get("from", 1.0)) - float(motion.get("to", 1.0))) < 1e-6 and motion["type"] == "punch_in":
        errs.append(f"{s['id']}: punch_in with from == to does not move")
    return errs


def check_media_shot(s: dict, project: Path, vibe: dict, index: dict, m: dict) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    src = s.get("src")
    try:
        path = inside(project, src)
    except MontageError as exc:
        return [f"{s['id']}: {exc}"], []
    if not path.exists():
        return [f"{s['id']}: file not found: {src}"], []
    kind = media_kind(path)
    if s["kind"] == "photo" and kind != "photo":
        errs.append(f"{s['id']}: kind photo but {src} is not a photo")
    if s["kind"] == "clip" and kind != "clip":
        errs.append(f"{s['id']}: kind clip but {src} is not a clip")
    item = next((it for it in index.get("items", []) if it.get("file") == src), {})
    if item.get("dup_of"):
        warns.append(f"{s['id']}: {src} is a near-duplicate of {item['dup_of']}")
    if kind == "clip" and item:
        need = float(s.get("in_s", 0.0)) + float(s["end"]) - float(s["start"])
        if need > float(item.get("duration_s", need)) + 1e-3:
            warns.append(f"{s['id']}: needs {need:.2f} s of {src} ({item.get('duration_s')} s); the last frame holds")
    frame = s.get("frame") or {"fit": "cover"}
    fit = frame.get("fit", "cover")
    if s["kind"] != "cutout" and fit not in FITS:
        errs.append(f"{s['id']}: frame.fit must be cover or window")
    if fit == "window":
        wf = frame.get("window_fraction", (vibe.get("frame") or {}).get("window_fraction") or DEFAULT_WINDOW)
        if not 0.0 < float(wf) <= 1.0:
            errs.append(f"{s['id']}: window_fraction must be in (0, 1]")
    elif s["kind"] != "cutout" and fit == "cover":
        x, y = float(frame.get("x", 0.5)), float(frame.get("y", 0.5))
        if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
            errs.append(f"{s['id']}: frame x/y must be 0-1")
        else:
            dims = source_dims(project, src, index)
            zoom = max(float((s.get("motion") or {}).get(k, 1.0)) for k in ("from", "to"))
            geo = cover_geometry(dims[0], dims[1], int(m["width"]), int(m["height"]), x, y, zoom)
            if not geo["ok"]:
                errs.append(f"{s['id']}: cover crop of {src} upscales {geo['upscale_eff']}x "
                            f"(> {MAX_UPSCALE}x); use fit window")
    if s["kind"] == "photo":
        errs += check_photo_motion(s, vibe, float(m["fps"]))
    return errs, warns


def check_shots(m: dict, vibe: dict, brief: dict, project: Path, index: dict) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    lyric = set(tokens(brief.get("lyrics", "")))
    mode = text_mode(brief, vibe)
    for s in m["shots"]:
        if s.get("kind") not in KINDS:
            errs.append(f"{s.get('id')}: kind must be one of {KINDS}")
            continue
        for fx in s.get("fx", []) or []:
            if fx.get("type") not in SHOT_FX:
                errs.append(f"{s['id']}: unknown fx {fx.get('type')!r}")
            elif fx["type"] == "stutter" and (int(fx.get("repeats", 0)) < 1 or int(fx.get("frames", 0)) < 1):
                errs.append(f"{s['id']}: stutter needs repeats >= 1 and frames >= 1")
        if s["kind"] == "text_card":
            text = s.get("text") or {}
            words = tokens(" ".join(text.get("small", []) + [text.get("big", "")]))
            if not words:
                errs.append(f"{s['id']}: text_card has no words")
            if mode == "none":
                errs.append(f"{s['id']}: text_card but the text mode is none")
            elif mode != "kinetic_cards":
                warns.append(f"{s['id']}: text_card in text mode {mode} (cards are a kinetic_cards device)")
            errs += [f"{s['id']}: word {w!r} is not in brief.lyrics" for w in words if w not in lyric]
            continue
        e, w = check_media_shot(s, project, vibe, index, m)
        errs, warns = errs + e, warns + w
    photos = [s for s in m["shots"] if s.get("kind") == "photo"]
    for a, b in zip(m["shots"], m["shots"][1:]):
        if a in photos and b in photos and all(float(x["end"]) - float(x["start"]) > TWO_PHOTOS_MAX_S
                                               for x in (a, b)):
            errs.append(f"{a['id']}+{b['id']}: two photos in a row longer than {TWO_PHOTOS_MAX_S} s each")
    return errs, warns


def check_cut_fx(m: dict) -> list[str]:
    tol = frame_tol(float(m["fps"]))
    seams = [float(s["start"]) for s in m["shots"][1:]]
    errs = []
    for c in m.get("cut_fx", []) or []:
        if c.get("type") not in CUT_FX:
            errs.append(f"cut_fx at {c.get('t')}: type must be flash or whip")
        if int(c.get("frames", 0)) < 1:
            errs.append(f"cut_fx at {c.get('t')}: frames must be >= 1")
        if nearest_gap(float(c.get("t", -1)), seams) > tol:
            errs.append(f"cut_fx {c.get('type')} at {c.get('t')} is not on a seam")
    return errs


def check_words(m: dict, vibe: dict, brief: dict) -> list[str]:
    words = m.get("words") or []
    if not words:
        return []
    mode, total = text_mode(brief, vibe), float(m["total_duration_s"])
    if mode != "lyric_words":
        return [f"words[] present but the text mode is {mode} (words need lyric_words)"]
    lyric, errs = set(tokens(brief.get("lyrics", ""))), []
    prev_end = 0.0
    for w in words:
        a, b = float(w.get("start", -1)), float(w.get("end", -1))
        if not 0.0 <= a < b <= total + 1e-6:
            errs.append(f"word {w.get('text')!r}: bad times {a}-{b}")
        if a < prev_end - 1e-6:
            errs.append(f"word {w.get('text')!r} at {a} overlaps the previous word")
        prev_end = max(prev_end, b)
        errs += [f"word {t!r} is not in brief.lyrics" for t in tokens(str(w.get("text", ""))) if t not in lyric]
    return errs


def check_budgets(m: dict, vibe: dict) -> tuple[list[str], list[str], dict]:
    counts, total = count_punctuation(m), float(m["total_duration_s"])
    punct = vibe.get("punctuation") or {}
    errs, warns = [], []
    for kind, n in counts.items():
        budget = (punct.get(kind) or {}).get("per_15s", [0, 0])
        hi = budget_max(budget, total)
        if n > hi:
            errs.append(f"{kind}: {n} used, the vibe allows {hi} in {total:g} s")
        elif n < int(budget[0]):
            warns.append(f"{kind}: {n} used, the vibe expects at least {budget[0]} per 15 s")
    return errs, warns, counts


def check_montage(m: dict, vibe: dict, grid: dict, brief: dict, project: Path, index: dict | None = None) -> dict:
    index = index or {}
    errors = check_top(m, vibe)
    if errors:
        return {"errors": errors, "warnings": [], "stats": {}}
    shots = m["shots"]
    errors += check_timeline(shots, float(m["total_duration_s"]), float(m["fps"]))
    warnings: list[str] = []
    for fn in (check_grid, check_rhythm):
        e, w = fn(m, vibe, grid) if fn is check_grid else fn(m, vibe)
        errors, warnings = errors + e, warnings + w
    e, w = check_shots(m, vibe, brief, project, index)
    errors, warnings = errors + e + check_cut_fx(m) + check_words(m, vibe, brief), warnings + w
    e, w, counts = check_budgets(m, vibe)
    durs = [float(s["end"]) - float(s["start"]) for s in shots]
    stats = {"shots": len(shots), "median_shot_s": round(statistics.median(durs), 3),
             "min_shot_s": round(min(durs), 3), "max_shot_s": round(max(durs), 3),
             "punctuation": counts, "words": len(m.get("words") or [])}
    return {"errors": errors + e, "warnings": warnings + w, "stats": stats}


def format_report(report: dict) -> str:
    lines = [f"CHECK: {'FAIL' if report['errors'] else 'OK'}  "
             f"({len(report['errors'])} errors, {len(report['warnings'])} warnings)"]
    if report.get("stats"):
        st = report["stats"]
        lines.append(f"  shots {st['shots']} · median {st['median_shot_s']} s · range "
                     f"{st['min_shot_s']}-{st['max_shot_s']} s · words {st['words']}")
        lines.append("  punctuation " + ", ".join(f"{k} {v}" for k, v in st["punctuation"].items()))
    lines += [f"  ERROR {e}" for e in report["errors"]]
    lines += [f"  warn  {w}" for w in report["warnings"]]
    return "\n".join(lines)
