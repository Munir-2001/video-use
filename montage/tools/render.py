"""Render a montage: edit/montage.json → silent edit/preview.mp4 or edit/final.mp4.

Usage:
    .venv/bin/python montage/tools/render.py montage/projects/<folder> --check
    .venv/bin/python montage/tools/render.py montage/projects/<folder> --preview [--variant B] [--force]
    .venv/bin/python montage/tools/render.py montage/projects/<folder> --final

--check validates against the vibe, the grid, the brief and the files (exit 1
on errors). --preview renders 1080x1920 CRF 22 (veryfast, ~10 s for 15 s); --final 1080x1920 CRF 18.
Every shot is its own segment (exact frame count), then a concat and one
encode that burns the words (.ass) last. Silent unless music.mux is true, in
which case *_with_ref.mp4 is written as well with the reference track from
music.in_s. --force renders even when --check has errors (for tests/demos).
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import captions  # noqa: E402
import check as chk  # noqa: E402
import frames as fr  # noqa: E402
import fx  # noqa: E402
from common import (MontageError, ffmpeg_bin, frame_index, inside, load_vibe, project_dir,  # noqa: E402
                    read_json, run, video_info, write_json)
from probe import open_photo, read_frames  # noqa: E402

MODES = {
    "preview": {"scale": 1.0, "crf": 22, "seg_crf": 18, "preset": "veryfast", "name": "preview"},
    "final": {"scale": 1.0, "crf": 18, "seg_crf": 14, "preset": "medium", "name": "final"},
}
DEFAULT_WINDOW = 0.62


# -------- inputs -----------------------------------------------------------


def montage_path(project: Path, variant: str | None) -> Path:
    if variant:
        if not variant.isalnum():
            raise MontageError(f"variant must be letters/digits, got {variant!r}")
        return project / "edit" / "variants" / variant / "montage.json"
    return project / "edit" / "montage.json"


def load_inputs(project: Path, variant: str | None) -> dict:
    m = read_json(montage_path(project, variant))
    brief = read_json(project / "brief.json")
    vibe = load_vibe(m.get("vibe") or brief.get("vibe"))
    grid = read_json(inside(project, (m.get("music") or {}).get("grid") or "edit/beat_grid.json"))
    idx_path = project / "edit" / "media_index.json"
    index = read_json(idx_path) if idx_path.exists() else {}
    return {"montage": m, "brief": brief, "vibe": vibe, "grid": grid, "index": index}


def render_size(m: dict, scale: float) -> tuple[int, int]:
    w, h = int(m["width"] * scale), int(m["height"] * scale)
    return w - w % 2, h - h % 2


# -------- pure planning ----------------------------------------------------


def plan_segments(m: dict) -> list[dict]:
    """One entry per shot: exact frame count (from rounded seam frames) and the
    cut effects that touch it (flash on its head, whip blur on its head/tail)."""
    fps = float(m["fps"])
    shots = m["shots"]
    starts = [frame_index(float(s["start"]), fps) for s in shots]
    ends = starts[1:] + [frame_index(float(m["total_duration_s"]), fps)]
    plan = [{"shot": s, "i": i, "frames": max(e - b, 1), "flash": 0, "flash_color": None,
             "whip_in": 0, "whip_out": 0} for i, (s, b, e) in enumerate(zip(shots, starts, ends))]
    for c in m.get("cut_fx", []) or []:
        k = min(range(len(shots)), key=lambda j: abs(float(shots[j]["start"]) - float(c["t"])))
        n = int(c.get("frames", 1))
        if c["type"] == "flash":
            plan[k] = {**plan[k], "flash": min(n, plan[k]["frames"]), "flash_color": c.get("color")}
        elif c["type"] == "whip":
            n_out, n_in = fx.whip_split(n)
            plan[k] = {**plan[k], "whip_in": min(n_in, plan[k]["frames"])}
            if k > 0:
                plan[k - 1] = {**plan[k - 1], "whip_out": min(n_out, plan[k - 1]["frames"])}
    return plan


def cut_filters(seg: dict, vibe: dict, width: int) -> str:
    colour = seg["flash_color"] or (vibe.get("punctuation", {}).get("flash") or {}).get("color", "#FFFFFF")
    return fx.chain(fx.whip_in_filter(seg["whip_in"], width),
                    fx.whip_out_filter(seg["whip_out"], seg["frames"], width),
                    fx.flash_filter(seg["flash"], colour) if seg["flash"] else "")


def look_filters(shot: dict, vibe: dict, grade_field: str | None) -> str:
    stutter = next((f for f in shot.get("fx", []) or [] if f.get("type") == "stutter"), None)
    return fx.chain(fx.stutter_filter(int(stutter["repeats"]), int(stutter["frames"])) if stutter else "",
                    fx.grade_filter(vibe, grade_field), fx.shot_fx_filters(shot.get("fx", []) or [], vibe))


def encode_args(seg: dict, fps: int, crf: int, preset: str, out: Path) -> list[str]:
    return ["-an", "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
            "-r", str(fps), "-frames:v", str(seg["frames"]), str(out)]


# -------- segment builders -------------------------------------------------


class Ctx:
    """Everything a segment builder needs (read-only after construction)."""

    def __init__(self, project: Path, inputs: dict, mode: dict, work: Path):
        self.project, self.work, self.mode = project, work, mode
        self.m, self.vibe = inputs["montage"], inputs["vibe"]
        self.width, self.height = render_size(self.m, mode["scale"])
        self.fps = int(self.m["fps"])
        self.bg = (self.vibe.get("frame") or {}).get("bg", "#000000")
        self.grade = self.m.get("grade", "vibe")


def frame_of(shot: dict) -> dict:
    return shot.get("frame") or {"fit": "cover", "x": 0.5, "y": 0.5}


def photo_input(ctx: Ctx, shot: dict, seg: dict) -> tuple[Path, str]:
    """Prepare the still (cover crop or window-size image at 2x) and return it
    with the zoompan(+pad) chain that moves it."""
    img = open_photo(inside(ctx.project, shot["src"]), ctx.work)
    frame, motion = frame_of(shot), shot.get("motion") or {"type": "none"}
    os_ = fx.OVERSAMPLE
    if frame.get("fit") == "window":
        wf = float(frame.get("window_fraction") or (ctx.vibe.get("frame") or {}).get("window_fraction") or DEFAULT_WINDOW)
        ww, wh = fx.window_size(img.width, img.height, ctx.width, ctx.height, wf)
        still = img.resize((ww * os_, wh * os_), resample=3)
        move = fx.zoompan_filter(motion, 0.5, 0.5, seg["frames"], ww, wh, ctx.fps)
        move += f",pad={ctx.width}:{ctx.height}:(ow-iw)/2:(oh-ih)/2:{fx.ffmpeg_colour(ctx.bg)}"
    else:
        x, y = float(frame.get("x", 0.5)), float(frame.get("y", 0.5))
        geo = fx.cover_geometry(img.width, img.height, ctx.width, ctx.height, x, y)
        crop = img.crop((geo["x"], geo["y"], geo["x"] + geo["w"], geo["y"] + geo["h"]))
        still = crop.resize((ctx.width * os_, ctx.height * os_), resample=3)
        fxx, fyy = fx.focus_in_box(geo, img.width, img.height, x, y)
        move = fx.zoompan_filter(motion, fxx, fyy, seg["frames"], ctx.width, ctx.height, ctx.fps)
    path = ctx.work / f"still_{seg['i']:03d}.png"
    still.save(path)
    return path, move


def clip_fit(ctx: Ctx, shot: dict, src: Path) -> str:
    info = video_info(src)
    frame = frame_of(shot)
    if frame.get("fit") == "window":
        wf = float(frame.get("window_fraction") or (ctx.vibe.get("frame") or {}).get("window_fraction") or DEFAULT_WINDOW)
        return fx.window_filter(info["w"], info["h"], ctx.width, ctx.height, wf, ctx.bg)
    return fx.cover_filter(info["w"], info["h"], ctx.width, ctx.height,
                           float(frame.get("x", 0.5)), float(frame.get("y", 0.5)), strict=False)


def segment_command(ctx: Ctx, seg: dict, out: Path) -> list[str]:
    shot = seg["shot"]
    enc = encode_args(seg, ctx.fps, ctx.mode["seg_crf"], ctx.mode["preset"], out)
    tail = fx.tail_filter(ctx.fps, seg["frames"])
    cuts = cut_filters(seg, ctx.vibe, ctx.width)
    ff = [ffmpeg_bin(), "-y", "-v", "error"]
    if shot["kind"] == "photo":
        still, move = photo_input(ctx, shot, seg)
        vf = fx.chain(move, look_filters(shot, ctx.vibe, ctx.grade), cuts, tail)
        return ff + ["-loop", "1", "-framerate", str(ctx.fps), "-i", str(still), "-vf", vf] + enc
    if shot["kind"] == "clip":
        src = inside(ctx.project, shot["src"])
        vf = fx.chain(f"fps={ctx.fps}", clip_fit(ctx, shot, src), look_filters(shot, ctx.vibe, ctx.grade), cuts, tail)
        return ff + ["-ss", f"{float(shot.get('in_s', 0.0)):.3f}", "-i", str(src), "-vf", vf] + enc
    if shot["kind"] == "text_card":
        card = fr.text_card_image(shot.get("text") or {}, ctx.vibe, ctx.width, ctx.height)
        path = ctx.work / f"card_{seg['i']:03d}.png"
        card.save(path)
        return ff + ["-loop", "1", "-framerate", str(ctx.fps), "-i", str(path), "-vf", fx.chain(cuts, tail)] + enc
    raise MontageError(f"{shot['id']}: no ffmpeg builder for kind {shot['kind']}")


def cutout_source_frames(ctx: Ctx, shot: dict, seg: dict) -> list:
    src = inside(ctx.project, shot["src"])
    if src.suffix.lower() in (".mp4", ".mov", ".m4v"):
        fit = clip_fit(ctx, {**shot, "frame": shot.get("frame") or {"fit": "cover"}}, src)
        return read_frames(src, fx.chain(f"fps={ctx.fps}", fit), ctx.width, ctx.height,
                           ss=float(shot.get("in_s", 0.0)), frames=seg["frames"])
    import numpy as np
    img = open_photo(src, ctx.work)
    geo = fx.cover_geometry(img.width, img.height, ctx.width, ctx.height)
    still = img.crop((geo["x"], geo["y"], geo["x"] + geo["w"], geo["y"] + geo["h"])).resize((ctx.width, ctx.height))
    return [np.asarray(still)] * seg["frames"]


def render_cutout(ctx: Ctx, seg: dict, out: Path) -> set[str]:
    punct = (ctx.vibe.get("punctuation") or {}).get("cutout") or {}
    frames, used = fr.cutout_frames(cutout_source_frames(ctx, seg["shot"], seg),
                                    punct.get("fill", "#FFFFFF"), punct.get("bg", ctx.bg))
    raw = b"".join(f.tobytes() for f in frames)
    cmd = [ffmpeg_bin(), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{ctx.width}x{ctx.height}", "-r", str(ctx.fps), "-i", "-",
           "-vf", fx.chain(cut_filters(seg, ctx.vibe, ctx.width), fx.tail_filter(ctx.fps, seg["frames"]))]
    run(cmd + encode_args(seg, ctx.fps, ctx.mode["seg_crf"], ctx.mode["preset"], out), input_bytes=raw)
    return used


# -------- whole render -----------------------------------------------------


def output_paths(project: Path, mode: dict, variant: str | None) -> tuple[Path, Path]:
    stem = mode["name"] + (f"_{variant}" if variant else "")
    edit = project / "edit"
    return edit / f"{stem}.mp4", edit / f"{stem}_with_ref.mp4"


def concat_and_burn(ctx: Ctx, seg_paths: list[Path], out: Path) -> None:
    lst = ctx.work / "concat.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in seg_paths))
    words = ctx.m.get("words") or []
    vf = []
    if words:
        ass = captions.write_ass(words, ctx.vibe, ctx.work / "words.ass", int(ctx.m["width"]), int(ctx.m["height"]))
        vf = ["-vf", burn_filter(ass)]
    run([ffmpeg_bin(), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), *vf, "-an",
         "-c:v", "libx264", "-preset", ctx.mode["preset"], "-crf", str(ctx.mode["crf"]), "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(out)])


def burn_filter(ass: Path) -> str:
    """helpers/render.py subtitles_filter (libass + brand fonts dir), loaded by path
    because this module is also called render."""
    import importlib.util
    from common import HELPERS
    spec = importlib.util.spec_from_file_location("studio_render", HELPERS / "render.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.subtitles_filter(ass)


def mux_reference(project: Path, inputs: dict, video: Path, out: Path) -> Path:
    grid, m = inputs["grid"], inputs["montage"]
    if grid.get("source") != "track" or not grid.get("file"):
        raise MontageError("music.mux is true but the grid has no reference track")
    try:
        from sound_mix import TARGET_I, TARGET_LRA, TARGET_TP
    except ImportError:
        TARGET_I, TARGET_TP, TARGET_LRA = -14.0, -1.5, 11.0
    total = float(m["total_duration_s"])
    track = inside(project, grid["file"])
    af = (f"afade=t=out:st={max(total - 0.5, 0):.3f}:d=0.5,"
          f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}")
    run([ffmpeg_bin(), "-y", "-v", "error", "-i", str(video), "-ss", f"{float(m['music'].get('in_s') or 0):.3f}",
         "-t", f"{total:.3f}", "-i", str(track), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af,
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)])
    return out


def build_segments(ctx: Ctx, plan: list[dict]) -> tuple[list[Path], set[str]]:
    paths = [ctx.work / f"seg_{seg['i']:03d}.mp4" for seg in plan]
    backends = set().union(*[render_cutout(ctx, seg, paths[seg["i"]])
                             for seg in plan if seg["shot"]["kind"] == "cutout"])
    others = [seg for seg in plan if seg["shot"]["kind"] != "cutout"]
    cmds = [segment_command(ctx, seg, paths[seg["i"]]) for seg in others]
    with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as pool:
        list(pool.map(run, cmds))
    return paths, backends


def render(project: Path, inputs: dict, mode_name: str, variant: str | None) -> dict:
    mode = MODES[mode_name]
    work = project / "edit" / "_work" / f"render_{mode_name}{'_' + variant if variant else ''}"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    ctx = Ctx(project, inputs, mode, work)
    started = time.time()
    plan = plan_segments(ctx.m)
    seg_paths, backends = build_segments(ctx, plan)
    out, with_ref = output_paths(project, mode, variant)
    concat_and_burn(ctx, seg_paths, out)
    result = {"out": str(out), "size": f"{ctx.width}x{ctx.height}", "segments": len(plan),
              "cutout_backend": sorted(backends), "seconds": round(time.time() - started, 1)}
    if (ctx.m.get("music") or {}).get("mux"):
        result["with_ref"] = str(mux_reference(project, inputs, out, with_ref))
    info = video_info(out)
    result.update({"duration_s": info["duration_s"], "has_audio": info["has_audio"]})
    return result


def set_status(project: Path, status: str) -> None:
    brief = read_json(project / "brief.json")
    if brief.get("status") != status:
        write_json(project / "brief.json", {**brief, "status": status})


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("project")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true")
    g.add_argument("--preview", action="store_true")
    g.add_argument("--final", action="store_true")
    ap.add_argument("--variant", help="render edit/variants/<X>/montage.json")
    ap.add_argument("--force", action="store_true", help="render even if --check finds errors")
    args = ap.parse_args(argv)
    try:
        project = project_dir(args.project)
        inputs = load_inputs(project, args.variant)
        report = chk.check_montage(inputs["montage"], inputs["vibe"], inputs["grid"], inputs["brief"],
                                   project, inputs["index"])
        print(chk.format_report(report))
        if not (args.preview or args.final):
            return 1 if report["errors"] else 0
        if report["errors"] and not args.force:
            print("not rendering: fix the errors above (or pass --force)", file=sys.stderr)
            return 1
        mode = "final" if args.final else "preview"
        result = render(project, inputs, mode, args.variant)
    except (MontageError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"rendered {result['out']} · {result['size']} · {result['duration_s']} s · "
          f"{result['segments']} segments · {result['seconds']} s"
          + (f" · cutout via {', '.join(result['cutout_backend'])}" if result["cutout_backend"] else "")
          + (f" · with ref {result['with_ref']}" if result.get("with_ref") else ""))
    if "luma" in result["cutout_backend"]:
        print("NOTE: cutout used the luma-key fallback on some frames "
              f"(mediapipe {'found no person' if fr.cutout_backend() == 'mediapipe' else 'not importable'})")
    if not args.variant:
        set_status(project, "done" if mode == "final" else "preview")
    return 0


if __name__ == "__main__":
    sys.exit(main())
