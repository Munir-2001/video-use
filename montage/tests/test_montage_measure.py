"""measure.py: cut merging, shot stats, flashes, stutters, grid share; one tiny real run."""

from __future__ import annotations

import json
import subprocess

import numpy as np
import pytest

import measure as ms
from common import ffmpeg_bin
from conftest import needs_ffmpeg


def test_parse_showinfo():
    text = "[Parsed_showinfo_1] n:0 pts:900 pts_time:0.5 duration\n... pts_time:1.25 x"
    assert ms.parse_showinfo(text) == [0.5, 1.25]


def test_merge_cuts_drops_close_ones():
    assert ms.merge_cuts([1.0, 0.5, 1.05, 2.0, 2.09, 2.2]) == [0.5, 1.0, 2.0, 2.2]
    assert ms.merge_cuts([]) == []


def test_shot_bounds_and_stats():
    bounds = ms.shot_bounds([0.5, 1.0, 3.0, 9.0], 4.0)
    assert bounds == [(0.0, 0.5), (0.5, 1.0), (1.0, 3.0), (3.0, 4.0)]
    s = ms.shot_stats(bounds)
    assert s["shots"] == 4 and s["median_shot_s"] == 0.75 and s["longest_hold_s"] == 2.0
    assert s["min_shot_s"] == 0.5 and ms.shot_stats([]) == {"shots": 0}


def test_runs():
    assert ms.runs([False, True, True, False, True]) == [(1, 2), (4, 4)]
    assert ms.runs([]) == []


def test_stutter_frames_detect_back_jumps():
    a, b, c, d = "0000000000000000", "ffffffffffffffff", "00000000ffffffff", "ffffffff00000000"
    assert ms.stutter_frames([a, b, a, b, c, d]) == [2, 3]
    assert ms.stutter_frames([a, a, a, a]) == []


def test_group_events():
    ev = ms.group_events([10, 11, 12, 60], 30.0)
    assert ev[0]["frames"] == 3 and ev[1]["t"] == 2.0


def test_cuts_on_grid():
    assert ms.cuts_on_grid([0.5, 1.02, 1.3], [0.0, 0.5, 1.0, 1.5]) == pytest.approx(2 / 3, abs=1e-3)
    assert ms.cuts_on_grid([], [1.0]) is None


def test_aspect_label():
    assert ms.aspect_label(1080, 1920) == "9:16" and ms.aspect_label(1276, 718) == "16:9"
    assert ms.aspect_label(1000, 300) == "10:3"


def test_per_shot_flags_bw():
    lum = np.array([0.5] * 10)
    sat = np.array([0.01] * 5 + [0.4] * 5)
    shots = ms.per_shot([(0.0, 0.5), (0.5, 1.0)], lum, sat, 10.0)
    assert shots[0]["bw"] and not shots[1]["bw"]


@needs_ffmpeg
def test_measure_synthetic_reel(tmp_path):
    src = tmp_path / "s.mp4"
    graph = ("color=c=red:s=180x320:r=30:d=1[a];color=c=white:s=180x320:r=30:d=0.1[f];"
             "testsrc2=s=180x320:r=30:d=1,hue=s=0[b];color=c=blue:s=180x320:r=30:d=1[c];"
             "[a][f][b][c]concat=n=4:v=1:a=0[v]")
    subprocess.run([ffmpeg_bin(), "-y", "-v", "error", "-filter_complex", graph, "-map", "[v]",
                    "-pix_fmt", "yuv420p", str(src)], check=True)
    assert ms.main([str(src), "--out-dir", str(tmp_path)]) == 0
    out = json.loads((tmp_path / "s.measure.json").read_text())
    assert out["aspect"] == "9:16" and out["duration_s"] == pytest.approx(3.1, abs=0.1)
    assert out["shots"] >= 3 and out["flash_frames"] >= 2 and out["bw_shots"] >= 1
    assert (tmp_path / "s_2fps.jpg").exists() and (tmp_path / "s_hook_8fps.jpg").exists()
    assert "cuts_on_grid_pct" not in out              # silent: no grid


def test_measure_missing_file(tmp_path):
    assert ms.main([str(tmp_path / "nope.mp4")]) == 1
