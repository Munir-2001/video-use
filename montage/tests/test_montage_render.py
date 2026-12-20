"""render.py: segment planning, cut effects, and a tiny real render (silent, exact length)."""

from __future__ import annotations

import json
import subprocess

import pytest
from PIL import Image

import beat_grid as bg
from common import ffmpeg_bin, video_info
from conftest import needs_ffmpeg, write

VIBE = {"slug": "low-key", "punctuation": {"flash": {"color": "#FFFFFF"}}}


def montage(shots, cut_fx=(), total=None, fps=30):
    return {"fps": fps, "width": 1080, "height": 1920, "shots": list(shots), "cut_fx": list(cut_fx),
            "total_duration_s": total or shots[-1]["end"]}


def test_plan_segments_frames_sum_to_total(mrender):
    shots = [{"id": f"s{i}", "start": i * 0.625, "end": (i + 1) * 0.625, "kind": "photo"} for i in range(24)]
    plan = mrender.plan_segments(montage(shots))
    assert sum(p["frames"] for p in plan) == 450
    assert {p["frames"] for p in plan} <= {18, 19}


def test_plan_segments_cut_fx(mrender):
    shots = [{"id": "a", "start": 0.0, "end": 1.0, "kind": "clip"}, {"id": "b", "start": 1.0, "end": 2.0, "kind": "clip"},
             {"id": "c", "start": 2.0, "end": 2.05, "kind": "clip"}]
    plan = mrender.plan_segments(montage(shots, [{"t": 1.0, "type": "whip", "frames": 4},
                                                 {"t": 2.0, "type": "flash", "frames": 5, "color": "#FF0000"}]))
    assert plan[0]["whip_out"] == 2 and plan[1]["whip_in"] == 2
    assert plan[2]["flash"] == 2 and plan[2]["flash_color"] == "#FF0000"   # clamped to the shot's frames
    assert plan[0]["flash"] == 0


def test_cut_filters_and_look(mrender):
    seg = {"frames": 10, "whip_in": 2, "whip_out": 0, "flash": 2, "flash_color": None}
    f = mrender.cut_filters(seg, VIBE, 1080)
    assert "dblur" in f and "drawbox" in f and "0xFFFFFF" in f
    look = mrender.look_filters({"fx": [{"type": "stutter", "repeats": 2, "frames": 2}, {"type": "bw"}]},
                                {"grade": {"filter": "eq=gamma=1"}}, "vibe")
    assert look.startswith("loop=loop=1:size=2") and "eq=gamma=1" in look and "hue=s=0" in look


def test_paths_and_sizes(mrender, tmp_path):
    assert mrender.render_size({"width": 1080, "height": 1920}, 2 / 3) == (720, 1280)
    assert mrender.montage_path(tmp_path, "B").parts[-3:] == ("variants", "B", "montage.json")
    with pytest.raises(Exception):
        mrender.montage_path(tmp_path, "../x")
    out, ref = mrender.output_paths(tmp_path, mrender.MODES["final"], "B")
    assert out.name == "final_B.mp4" and ref.name == "final_B_with_ref.mp4"


def make_project(tmp_path, mux=False):
    media = tmp_path / "media"
    media.mkdir()
    Image.new("RGB", (360, 640), (200, 60, 60)).save(media / "a.jpg")
    subprocess.run([ffmpeg_bin(), "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=10:d=2",
                    "-pix_fmt", "yuv420p", str(media / "c.mp4")], check=True)
    grid = bg.bpm_grid(120, 2)
    if mux:
        (tmp_path / "music").mkdir()
        subprocess.run([ffmpeg_bin(), "-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=440:d=6",
                        str(tmp_path / "music" / "ref.wav")], check=True)
        grid = {**grid, "source": "track", "file": "music/ref.wav"}
    write(tmp_path / "brief.json", {"lyrics": "some bands but never", "text": "lyric_words", "status": "cut"})
    write(tmp_path / "edit" / "beat_grid.json", grid)
    write(tmp_path / "edit" / "montage.json", {
        "version": 1, "vibe": "low-key", "width": 108, "height": 192, "fps": 10, "total_duration_s": 2.0,
        "music": {"grid": "edit/beat_grid.json", "in_s": 0.0, "mux": mux}, "grade": "vibe",
        "shots": [
            {"id": "s1", "start": 0.0, "end": 0.5, "kind": "photo", "src": "media/a.jpg",
             "frame": {"fit": "cover", "x": 0.5, "y": 0.5}, "motion": {"type": "punch_in", "from": 1.0, "to": 1.05},
             "fx": [{"type": "bw"}], "why": "hook"},
            {"id": "s2", "start": 0.5, "end": 1.0, "kind": "clip", "src": "media/c.mp4", "in_s": 0.2,
             "frame": {"fit": "window", "window_fraction": 0.62}, "fx": [], "why": "window"},
            {"id": "t1", "start": 1.0, "end": 1.5, "kind": "text_card", "text": {"small": ["but"], "big": "never"}},
            {"id": "s3", "start": 1.5, "end": 2.0, "kind": "cutout", "src": "media/c.mp4", "in_s": 1.0, "fx": []}],
        "cut_fx": [{"t": 0.5, "type": "flash", "frames": 1}],
        "words": [{"start": 0.0, "end": 0.5, "text": "some"}], "free": []})
    return tmp_path


@needs_ffmpeg
def test_render_preview_is_silent_and_exact(mrender, tmp_path):
    project = make_project(tmp_path)
    assert mrender.main([str(project), "--check"]) == 0
    assert mrender.main([str(project), "--preview"]) == 0
    info = video_info(project / "edit" / "preview.mp4")
    assert info["duration_s"] == pytest.approx(2.0, abs=0.1) and not info["has_audio"]
    assert (info["w"], info["h"]) == (108, 192)
    assert json.loads((project / "brief.json").read_text())["status"] == "preview"


@needs_ffmpeg
def test_render_mux_writes_with_ref(mrender, tmp_path):
    project = make_project(tmp_path, mux=True)
    assert mrender.main([str(project), "--final"]) == 0
    assert not video_info(project / "edit" / "final.mp4")["has_audio"]
    assert video_info(project / "edit" / "final_with_ref.mp4")["has_audio"]


@needs_ffmpeg
def test_render_refuses_errors_without_force(mrender, tmp_path):
    project = make_project(tmp_path)
    m = json.loads((project / "edit" / "montage.json").read_text())
    m["shots"][1]["fx"] = [{"type": "glitch", "frames": 2}]
    write(project / "edit" / "montage.json", m)
    assert mrender.main([str(project), "--check"]) == 1
    assert mrender.main([str(project), "--preview"]) == 1
    assert mrender.main([str(project), "--preview", "--force"]) == 0


def test_render_main_bad_project(mrender, tmp_path):
    assert mrender.main([str(tmp_path / "missing"), "--check"]) == 1
