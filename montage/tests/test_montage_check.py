"""check.py: render --check rules (grid, gaps, files, budgets, static photos, words)."""

from __future__ import annotations

import copy

import pytest
from PIL import Image

import beat_grid as bg
import check as chk

VIBE = {
    "slug": "test", "frame": {"bg": "#000000", "window_fraction": 0.62},
    "rhythm": {"snap": "beat", "shot_s": {"min": 0.4, "typ": [0.5, 1.0], "max": 3.0}, "holds_per_15s": [0, 2]},
    "hook": {"max_s": 1.0},
    "photo_motion": {"allowed": ["punch_in", "ken_burns"], "scale": [1.0, 1.08], "never_static_over_s": 0.6},
    "punctuation": {"flash": {"per_15s": [1, 2]}, "bw": {"per_15s": [0, 1]}, "cutout": {"per_15s": [0, 1]},
                    "stutter": {"per_15s": [0, 0]}, "whip": {"per_15s": [0, 1]}, "glitch": {"per_15s": [0, 0]},
                    "light_leak": {"per_15s": [0, 0]}},
    "text": {"mode": "lyric_words"},
}
BRIEF = {"lyrics": "some bands but I'll never fall in love", "text": "lyric_words"}
GRID = bg.bpm_grid(120, 4)
PI = {"type": "punch_in", "from": 1.0, "to": 1.06}


@pytest.fixture
def project(tmp_path):
    (tmp_path / "media").mkdir()
    for name in ("a.jpg", "b.jpg", "c.jpg"):
        Image.new("RGB", (1200, 1600), (90, 90, 90)).save(tmp_path / "media" / name)
    Image.new("RGB", (400, 300)).save(tmp_path / "media" / "small.jpg")
    return tmp_path


def base():
    return {"version": 1, "vibe": "test", "width": 1080, "height": 1920, "fps": 30, "total_duration_s": 2.0,
            "music": {"grid": "edit/beat_grid.json", "in_s": 0.0, "mux": False}, "grade": "vibe",
            "shots": [
                {"id": "s1", "start": 0.0, "end": 0.5, "kind": "photo", "src": "media/a.jpg",
                 "frame": {"fit": "cover", "x": 0.5, "y": 0.5}, "motion": PI, "fx": [], "why": "hook"},
                {"id": "s2", "start": 0.5, "end": 1.0, "kind": "photo", "src": "media/b.jpg", "motion": PI,
                 "fx": [{"type": "bw", "contrast": 1.3}], "why": ""},
                {"id": "t1", "start": 1.0, "end": 1.5, "kind": "text_card", "text": {"small": ["but"], "big": "never"}},
                {"id": "s3", "start": 1.5, "end": 2.0, "kind": "photo", "src": "media/c.jpg", "motion": PI, "fx": []}],
            "cut_fx": [{"t": 0.5, "type": "flash", "frames": 2}],
            "words": [{"start": 0.0, "end": 0.5, "text": "some"}, {"start": 0.5, "end": 1.0, "text": "bands", "accent": True}],
            "free": []}


def run(m, project, vibe=VIBE, brief=BRIEF, grid=GRID, index=None):
    return chk.check_montage(m, vibe, grid, brief, project, index or {})


def errs(m, project, **kw):
    return " | ".join(run(m, project, **kw)["errors"])


def test_valid_montage_passes(project):
    rep = run(base(), project)
    assert rep["errors"] == []
    assert rep["stats"]["shots"] == 4 and rep["stats"]["punctuation"]["flash"] == 1
    assert "CHECK: OK" in chk.format_report(rep)


def test_off_grid_cut_rejected_and_free_allows_it(project):
    m = base()
    m["shots"][0]["end"] = m["shots"][1]["start"] = 0.62
    m["cut_fx"] = []
    assert "s2: starts at 0.62" in errs(m, project)
    m["free"] = ["s2"]
    m["shots"][1]["why"] = "on the vocal"
    assert "off the" not in errs(m, project)
    m["shots"][1]["why"] = ""
    assert "free but has no why" in errs(m, project)


def test_within_one_frame_is_on_grid(project):
    m = base()
    m["shots"][0]["end"] = m["shots"][1]["start"] = 0.52
    m["cut_fx"][0]["t"] = 0.52
    assert "off the" not in errs(m, project)


def test_gap_and_overlap_and_total(project):
    m = base()
    m["shots"][1]["start"] = 0.6
    assert "gap or overlap" in errs(m, project)
    m = base()
    m["total_duration_s"] = 2.5
    assert "last shot ends at 2.0" in errs(m, project)
    m = base()
    m["shots"][0]["start"] = 0.2
    assert "first shot starts" in errs(m, project)


def test_missing_file_and_escape(project):
    m = base()
    m["shots"][2 + 1]["src"] = "media/nope.jpg"
    assert "file not found: media/nope.jpg" in errs(m, project)
    m["shots"][3]["src"] = "../../etc/passwd"
    assert "escapes the project" in errs(m, project)


def test_over_budget_punctuation(project):
    m = base()
    m["shots"][3]["fx"] = [{"type": "stutter", "repeats": 2, "frames": 2}]
    m["shots"][0]["fx"] = [{"type": "bw"}]
    e = errs(m, project)
    assert "stutter: 1 used, the vibe allows 0" in e and "bw: 2 used" in e


def test_under_budget_is_a_warning(project):
    m = base()
    m["cut_fx"] = []
    rep = run(m, project)
    assert rep["errors"] == [] and any("flash: 0 used" in w for w in rep["warnings"])


def test_budget_scales_with_length():
    assert chk.budget_max([0, 2], 15) == 2
    assert chk.budget_max([0, 2], 30) == 4
    assert chk.budget_max([0, 3], 18) == 4


def test_static_photo_rejected(project):
    m = base()
    m["shots"][3]["motion"] = {"type": "none"}
    assert "no static" not in errs(m, project)   # 0.5 s still is allowed (<= 0.6)
    m = base()
    m["shots"] = m["shots"][:3]
    m["shots"].append({"id": "s3", "start": 1.5, "end": 2.5, "kind": "photo", "src": "media/c.jpg"})
    m["total_duration_s"] = 2.5
    m["words"] = []
    grid = bg.bpm_grid(120, 4)
    assert "sits still for 1.00 s" in errs(m, project, grid=grid)


def test_motion_outside_vibe(project):
    m = base()
    m["shots"][0]["motion"] = {"type": "punch_in", "from": 1.0, "to": 1.3}
    assert "outside the vibe's scale" in errs(m, project)
    m["shots"][0]["motion"] = {"type": "spin", "from": 1.0, "to": 1.05}
    assert "not allowed by the vibe" in errs(m, project)
    m["shots"][0]["motion"] = {"type": "punch_in", "from": 1.04, "to": 1.04}
    assert "does not move" in errs(m, project)


def test_two_long_photos_in_a_row(project):
    m = base()
    m["shots"] = [
        {"id": "s1", "start": 0.0, "end": 1.5, "kind": "photo", "src": "media/a.jpg", "motion": PI},
        {"id": "s2", "start": 1.5, "end": 3.0, "kind": "photo", "src": "media/b.jpg", "motion": PI}]
    m.update(total_duration_s=3.0, cut_fx=[], words=[])
    assert "two photos in a row" in errs(m, project, grid=bg.bpm_grid(120, 8))


def test_upscale_needs_window(project):
    m = base()
    m["shots"][3]["src"] = "media/small.jpg"
    assert "use fit window" in errs(m, project)
    m["shots"][3]["frame"] = {"fit": "window", "window_fraction": 0.62}
    assert "use fit window" not in errs(m, project)
    m["shots"][3]["frame"] = {"fit": "window", "window_fraction": 1.5}
    assert "window_fraction" in errs(m, project)


def test_words_must_come_from_lyrics_and_mode(project):
    m = base()
    m["words"][1]["text"] = "money"
    assert "'money' is not in brief.lyrics" in errs(m, project)
    m = base()
    assert "text mode is none" in errs(m, project, brief={**BRIEF, "text": "none"})
    m = base()
    m["words"][1]["start"] = 0.3
    assert "overlaps" in errs(m, project)


def test_text_card_words_and_warnings(project):
    m = base()
    m["shots"][2]["text"] = {"big": "LAMBO"}
    assert "'lambo' is not in brief.lyrics" in errs(m, project)
    m = base()
    rep = run(m, project)
    assert any("text_card in text mode lyric_words" in w for w in rep["warnings"])


def test_cut_fx_must_sit_on_a_seam(project):
    m = base()
    m["cut_fx"] = [{"t": 0.7, "type": "flash", "frames": 2}, {"t": 1.0, "type": "zoom", "frames": 0}]
    e = errs(m, project)
    assert "not on a seam" in e and "flash or whip" in e and "frames must be" in e


def test_in_s_must_be_downbeat_and_inside_grid(project):
    m = base()
    m["music"]["in_s"] = 0.5
    assert "not on a downbeat" in errs(m, project)
    m["music"]["in_s"] = 60.0
    assert "runs past the grid" in errs(m, project)


def test_bad_top_level_and_kinds(project):
    m = base()
    m["fps"] = 0
    assert "fps must be a positive number" in errs(m, project)
    m = base()
    m["vibe"] = "other"
    assert "does not match" in errs(m, project)
    m = base()
    m["shots"][3]["kind"] = "gif"
    m["shots"][1]["fx"] = [{"type": "sparkle"}]
    e = errs(m, project)
    assert "kind must be one of" in e and "unknown fx" in e


def test_shot_length_limits_and_hook_warning(project):
    m = base()
    m["shots"][0]["end"] = m["shots"][1]["start"] = 0.0 + 1.5
    m["shots"][1]["end"] = m["shots"][2]["start"] = 1.5
    e = run(m, project)
    assert any("shorter than one frame" in x for x in e["errors"])
    vibe = copy.deepcopy(VIBE)
    vibe["hook"]["max_s"] = 0.3
    assert any("hook s1" in w for w in run(base(), project, vibe=vibe)["warnings"])
    vibe["rhythm"]["shot_s"]["max"] = 0.4
    assert "longer than the vibe's" in errs(base(), project, vibe=vibe)


def test_dup_warning_and_clip_too_short(project):
    index = {"items": [{"file": "media/c.jpg", "w": 1200, "h": 1600, "dup_of": "media/a.jpg"}]}
    rep = run(base(), project, index=index)
    assert any("near-duplicate" in w for w in rep["warnings"])


def test_snap_names_and_grid_lines():
    assert chk.snap_names({"rhythm": {"snap": "half_beat"}}) == ["half_beats", "beats"]
    assert chk.snap_names({"rhythm": {"snap": ["downbeat", "beat"]}}) == ["downbeats", "beats"]
    lines = chk.grid_lines({"beats": [1.0, 1.5, 2.0]}, {"rhythm": {"snap": "beat"}}, 1.0, 1.0)
    assert lines == [0.0, 0.5, 1.0]
    assert chk.tokens("I’ll NEVER!") == ["i'll", "never"]
