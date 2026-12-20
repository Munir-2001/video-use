"""Tests for helpers/base_frame.py: per-stretch reframing + face motion on the cut base.

Pure functions first (scale curve, crop box, filter strings, frame plan, framed EDL),
then one integration run on a synthetic clip (ffmpeg testsrc + sine).
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))

import base_frame as bf  # noqa: E402

PUSH = {"push_in": [1.0, 1.08]}
PULL = {"push_in": [1.0, 1.08], "pull_out": {"word": "But", "t": 12.0, "from": 1.12, "to": 1.0, "ms": 400}}


# -------- scale curve ---------------------------------------------------------


def test_no_face_motion_means_no_zoom():
    assert [bf.scale_at(t, 4.0, None, 0.0) for t in (0.0, 2.0, 4.0)] == [1.0, 1.0, 1.0]


def test_push_in_is_linear_across_the_stretch():
    assert bf.scale_at(0.0, 4.0, PUSH, 0.0) == pytest.approx(1.0)
    assert bf.scale_at(2.0, 4.0, PUSH, 0.0) == pytest.approx(1.04)
    assert bf.scale_at(4.0, 4.0, PUSH, 0.0) == pytest.approx(1.08)


def test_pull_out_jumps_eases_out_cubic_then_push_in_restarts_to_the_end():
    # stretch starts at 10.0 output s, lasts 4 s; pull_out at 12.0 (local 2.0) over 400 ms
    before = bf.scale_at(1.99, 4.0, PULL, 10.0)
    at = bf.scale_at(2.0, 4.0, PULL, 10.0)
    half = bf.scale_at(2.2, 4.0, PULL, 10.0)
    landed = bf.scale_at(2.4, 4.0, PULL, 10.0)
    end = bf.scale_at(4.0, 4.0, PULL, 10.0)

    assert before == pytest.approx(1.0 + 0.08 * 1.99 / 4.0)   # push-in unaffected until the word
    assert at == pytest.approx(1.12)                           # jump to `from`
    assert half == pytest.approx(1.0 + 0.12 * 0.5 ** 3)        # ease-out cubic
    assert landed == pytest.approx(1.0)                        # at `to` after ms
    assert end == pytest.approx(1.08)                          # push-in restarted from `to`, reaches b at the end


def test_scale_expr_matches_scale_at_on_every_frame():
    fps, start, frames = 30.0, 10.0, 120
    expr = bf.scale_expr(frames / fps, fps, PULL, start)
    for n in range(frames):
        assert _eval_ffmpeg_expr(expr, n) == pytest.approx(bf.scale_at(n / fps, frames / fps, PULL, start), abs=1e-6)


def test_scale_expr_for_a_plain_push_in_matches_too():
    expr = bf.scale_expr(3.0, 30.0, PUSH, 0.0)
    for n in (0, 45, 89):
        assert _eval_ffmpeg_expr(expr, n) == pytest.approx(bf.scale_at(n / 30.0, 3.0, PUSH, 0.0))


def test_face_motion_validation_rejects_a_pull_out_outside_the_stretch():
    bad = {"push_in": [1.0, 1.08], "pull_out": {"t": 20.0, "from": 1.12, "to": 1.0, "ms": 350}}
    with pytest.raises(ValueError, match="s3"):
        bf.validate_face_motion(bad, 10.0, 14.0, "s3")


def test_face_motion_validation_rejects_bad_push_in():
    with pytest.raises(ValueError):
        bf.validate_face_motion({"push_in": [1.0]}, 0.0, 4.0, "s1")
    with pytest.raises(ValueError):
        bf.validate_face_motion({"push_in": [0.0, 1.08]}, 0.0, 4.0, "s1")


def test_face_motion_validation_rejects_bad_pull_out_fields():
    with pytest.raises(ValueError):
        bf.validate_face_motion({"pull_out": {"t": 1.0, "from": 1.12, "to": 1.0, "ms": 0}}, 0.0, 4.0, "s1")
    with pytest.raises(ValueError):
        bf.validate_face_motion({"pull_out": {"t": 1.0, "to": 1.0, "ms": 350}}, 0.0, 4.0, "s1")


# -------- face centre ---------------------------------------------------------


def test_face_comes_from_the_stretch_then_the_scenes_then_the_centre_with_a_warning(capsys):
    scenes = {"face": {"cx": 0.5, "cy": 0.35}}

    assert bf.resolve_face(scenes, {"id": "s1", "face": {"cx": 0.4, "cy": 0.3}}) == (0.4, 0.3)
    assert bf.resolve_face(scenes, {"id": "s2"}) == (0.5, 0.35)
    assert bf.resolve_face({}, {"id": "s3"}) == (0.5, 0.5)
    assert "s3" in capsys.readouterr().out


def test_face_outside_the_frame_is_an_error():
    with pytest.raises(ValueError):
        bf.resolve_face({"face": {"cx": 1.2, "cy": 0.4}}, {"id": "s1"})


# -------- split_top crop box ---------------------------------------------------


def test_split_top_box_is_a_9_by_8_window_centred_on_the_face():
    box = bf.split_box(1080, 1920, 0.5, 0.5, 0.35)

    assert (box["x"], box["y"], box["w"], box["h"]) == (0, 192, 1080, 960)
    assert (box["out_w"], box["out_h"]) == (1080, 960)
    assert (box["face_x"], box["face_y"]) == pytest.approx((540, 480))


def test_split_top_box_clamps_at_the_top_and_bottom_edges():
    top = bf.split_box(1080, 1920, 0.5, 0.5, 0.1)
    bottom = bf.split_box(1080, 1920, 0.5, 0.5, 0.95)

    assert top["y"] == 0 and top["face_y"] == pytest.approx(192)
    assert bottom["y"] == 960 and bottom["face_y"] == pytest.approx(864)


def test_split_top_box_is_always_full_width_so_cx_only_moves_the_zoom_centre():
    # the bottom box is twice as wide (relative to height) as the frame, so no frame is wider than it
    box = bf.split_box(1080, 1920, 0.5, 0.2, 0.4)

    assert (box["x"], box["w"]) == (0, 1080)
    assert box["face_x"] == pytest.approx(216)


# -------- filter strings -------------------------------------------------------


def test_face_full_without_motion_passes_through():
    assert bf.stretch_filter({"id": "s1", "layout": "face_full"}, 1080, 1920, 30.0, 0.0, 4.0, (0.5, 0.35)) == "null"


def test_face_full_push_in_zooms_about_the_face_with_a_per_frame_perspective():
    f = bf.stretch_filter({"id": "s1", "layout": "face_full", "face_motion": PUSH}, 1080, 1920, 30.0, 0.0, 4.0, (0.5, 0.35))

    assert f.startswith("perspective=") and "eval=frame" in f and "interpolation=cubic" in f
    # at zoom z the top-left source corner is face*(1-1/z): with z=1 it is 0
    assert "540.000*(1-1/(" in f and "672.000*(1-1/(" in f


def test_split_top_crops_scales_and_pads_the_panel_colour_on_top():
    f = bf.stretch_filter({"id": "s2", "layout": "split_top", "face_motion": PUSH}, 1080, 1920, 30.0, 0.0, 4.0, (0.5, 0.35),
                          panel_fraction=0.5, panel_color="#F3EEE4")

    assert f.startswith("crop=1080:960:0:192,scale=1080:960:flags=lanczos,setsar=1,perspective=")
    assert f.endswith("pad=1080:1920:0:960:color=0xF3EEE4")


def test_split_top_without_motion_still_reframes():
    f = bf.stretch_filter({"id": "s2", "layout": "split_top"}, 1080, 1920, 30.0, 0.0, 4.0, (0.5, 0.35))

    assert "perspective" not in f and f.startswith("crop=1080:960:0:192") and "pad=1080:1920:0:960" in f


@pytest.mark.parametrize("layout", ["graphic_full", "screen"])
def test_layouts_without_my_face_pass_through_and_warn_about_face_motion(layout, capsys):
    f = bf.stretch_filter({"id": "s4", "layout": layout, "face_motion": PUSH}, 1080, 1920, 30.0, 0.0, 4.0, (0.5, 0.5))

    assert f == "null"
    assert "s4" in capsys.readouterr().out


def test_face_corner_gets_the_motion_but_no_reframe():
    f = bf.stretch_filter({"id": "s5", "layout": "face_corner", "face_motion": PUSH}, 1080, 1920, 30.0, 0.0, 4.0, (0.5, 0.35))

    assert f.startswith("perspective=") and "crop=" not in f


def test_unknown_layout_is_an_error():
    with pytest.raises(ValueError, match="s9"):
        bf.stretch_filter({"id": "s9", "layout": "pip_left"}, 1080, 1920, 30.0, 0.0, 4.0, (0.5, 0.5))


# -------- frame plan -----------------------------------------------------------


def test_frame_plan_covers_every_frame_and_fills_gaps_with_pass_through():
    stretches = [{"id": "a", "start": 0.5, "end": 1.0, "layout": "face_full"},
                 {"id": "b", "start": 1.2, "end": 2.5, "layout": "split_top"}]

    plan = bf.frame_plan(stretches, 30.0, 60)

    assert [(p[0], p[1], p[2] and p[2]["id"]) for p in plan] == [(0, 15, None), (15, 30, "a"), (30, 36, None), (36, 60, "b")]


def test_frame_plan_rejects_overlapping_stretches():
    with pytest.raises(ValueError, match="overlap"):
        bf.frame_plan([{"id": "a", "start": 0.0, "end": 1.0}, {"id": "b", "start": 0.9, "end": 2.0}], 30.0, 60)


def test_frame_plan_skips_stretches_that_round_to_nothing():
    plan = bf.frame_plan([{"id": "a", "start": 0.0, "end": 0.01}, {"id": "b", "start": 0.01, "end": 2.0}], 30.0, 60)

    assert [p[2]["id"] for p in plan] == ["b"]


def test_filter_complex_splits_trims_and_concats_with_exact_frames():
    plan = [(0, 15, None), (15, 60, {"id": "b", "layout": "split_top"})]
    fc = bf.filter_complex(plan, ["null", "crop=1080:960:0:192"])

    assert fc.startswith("[0:v]split=2[i0][i1];")
    assert "[i0]trim=start_frame=0:end_frame=15,setpts=PTS-STARTPTS,null,setsar=1,format=yuv420p[v0]" in fc
    assert "[i1]trim=start_frame=15:end_frame=60,setpts=PTS-STARTPTS,crop=1080:960:0:192,setsar=1,format=yuv420p[v1]" in fc
    assert fc.endswith("[v0][v1]concat=n=2:v=1:a=0[out]")


# -------- framed EDL -----------------------------------------------------------


def test_framed_edl_has_one_source_one_range_and_keeps_overlays_and_captions():
    edl = {"version": 1, "profile": "vertical", "sources": {"take01": "/x/take01.MOV"},
           "ranges": [{"source": "take01", "start": 0.88, "end": 4.48}, {"source": "take01", "start": 5.0, "end": 9.0}],
           "grade": "auto", "overlays": [{"file": "animations/s1/render.mov", "start_in_output": 0.0, "duration": 3.4}],
           "subtitles": "master.ass"}

    out = bf.framed_edl(edl, 7.6, "base_framed.mp4")

    assert out["sources"] == {"framed": "base_framed.mp4"}
    assert out["ranges"] == [{"source": "framed", "start": 0.0, "end": 7.6, "beat": "FRAMED"}]
    assert out["overlays"] == edl["overlays"] and out["subtitles"] == "master.ass"
    assert out["grade"] == "none" and out["grade_in_base"] == "auto"   # graded once, in the base
    assert edl["sources"] == {"take01": "/x/take01.MOV"} and len(edl["ranges"]) == 2  # input untouched


# -------- integration ----------------------------------------------------------


def _ffprobe(path: Path, entries: str, stream: str = "v:0") -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", stream, "-count_packets", "-show_entries", entries,
                          "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
    return (json.loads(out).get("streams") or [{}])[0]


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_end_to_end_on_a_synthetic_clip(tmp_path):
    src = tmp_path / "take.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=s=360x640:r=30:d=3",
                    "-f", "lavfi", "-i", "sine=f=440:d=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-shortest", str(src)], check=True)
    edit = tmp_path / "edit"
    edit.mkdir()
    (edit / "edl.json").write_text(json.dumps({
        "sources": {"take": str(src)}, "grade": "none", "subtitles": "master.ass",
        "ranges": [{"source": "take", "start": 0.0, "end": 1.0}, {"source": "take", "start": 1.5, "end": 2.5}]}))
    (edit / "scenes.json").write_text(json.dumps({
        "face": {"cx": 0.5, "cy": 0.35},
        "stretches": [
            {"id": "s1", "start": 0.0, "end": 0.8, "layout": "face_full",
             "face_motion": {"push_in": [1.0, 1.08], "pull_out": {"t": 0.5, "from": 1.12, "to": 1.0, "ms": 300}}},
            {"id": "s2", "start": 0.8, "end": 1.4, "layout": "split_top", "face_motion": {"push_in": [1.0, 1.08]}},
            {"id": "s3", "start": 1.6, "end": 2.0, "layout": "graphic_full"}]}))

    result = bf.run(edit, preview=True)

    framed = edit / "base_framed.mp4"
    v = _ffprobe(framed, "stream=width,height,nb_read_packets,codec_name")
    a = _ffprobe(framed, "stream=codec_name,nb_read_packets", "a:0")
    base_a = _ffprobe(result["base"], "stream=nb_read_packets", "a:0")
    assert (v["width"], v["height"]) == (1080, 1920)          # render.py's 1080p portrait scale
    assert int(v["nb_read_packets"]) == 60                     # 2.0 s at 30 fps, no drift
    assert a["codec_name"] == "aac" and a["nb_read_packets"] == base_a["nb_read_packets"]  # audio copied
    # split_top stretch (frame 30 = 1.0 s): the top half is the paper panel
    rgb = subprocess.run(["ffmpeg", "-v", "error", "-i", str(framed), "-vf", "select=eq(n\\,30)", "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    px = rgb[(100 * 1080 + 100) * 3:(100 * 1080 + 100) * 3 + 3]
    assert all(abs(c - e) <= 6 for c, e in zip(px, (0xF3, 0xEE, 0xE4)))

    framed_edl = json.loads((edit / "edl_framed.json").read_text())
    assert framed_edl["sources"] == {"framed": "base_framed.mp4"}
    assert framed_edl["ranges"][0]["end"] == pytest.approx(2.0)
    assert framed_edl["subtitles"] == "master.ass"


# -------- helpers --------------------------------------------------------------


def _eval_ffmpeg_expr(expr: str, n: int) -> float:
    """Evaluate the subset of ffmpeg expression syntax base_frame emits (if, lt, pow, the `in` counter)
    for 0-based frame n. perspective's `in` is 1-based (frame_count_out + 1), measured on real output."""
    py = re.sub(r"\bin\b", "N", expr).replace("if(", "IF(").replace("lt(", "LT(").replace("pow(", "POW(")
    return float(eval(py, {"IF": lambda c, a, b: a if c else b, "LT": lambda a, b: 1 if a < b else 0,
                           "POW": lambda a, b: a ** b, "N": n + 1}))
