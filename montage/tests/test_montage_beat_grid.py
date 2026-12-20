"""beat_grid.py: synthetic grids, grid maths and a real 120 bpm click track."""

from __future__ import annotations

import json

import numpy as np
import pytest
import soundfile as sf

import beat_grid as bg
from common import MontageError
from conftest import write


def click_track(path, bpm=120.0, seconds=20.0, sr=22050, accent_every=4):
    y = np.zeros(int(seconds * sr), dtype=np.float32)
    step = 60.0 / bpm
    click = np.sin(2 * np.pi * 1000 * np.arange(int(0.03 * sr)) / sr) * np.hanning(int(0.03 * sr))
    for k, t in enumerate(np.arange(0.5, seconds - 0.1, step)):
        i = int(t * sr)
        gain = 1.0 if k % accent_every == 0 else 0.45
        y[i:i + len(click)] += (gain * click).astype(np.float32)
    sf.write(path, y, sr)
    return path


def test_synthetic_beats_spacing_and_count():
    beats = bg.synthetic_beats(120, 2.0)
    assert beats == [0.0, 0.5, 1.0, 1.5, 2.0]


def test_synthetic_beats_rejects_zero_bpm():
    with pytest.raises(MontageError):
        bg.synthetic_beats(0, 10)


def test_half_beats_interleaves_midpoints():
    assert bg.half_beats([0.0, 1.0, 2.0]) == [0.0, 0.5, 1.0, 1.5, 2.0]


def test_bpm_grid_has_contract_keys_and_downbeats_every_fourth():
    g = bg.bpm_grid(96, 15)
    assert g["source"] == "bpm" and g["file"] is None
    assert g["beats"][1] == pytest.approx(0.625)
    assert g["downbeats"][:3] == [0.0, 2.5, 5.0]
    assert g["onsets"] == [] and g["energy"] == [] and g["drops"] == []
    assert g["loud_windows"] == [{"start": 0.0, "length_s": 15}]
    assert g["duration_s"] >= 30


def test_downbeat_phase_picks_strongest_phase():
    strengths = [0.2, 0.9, 0.2, 0.2] * 4
    assert bg.downbeat_phase(strengths) == 1
    assert bg.downbeat_phase([]) == 0


def test_find_drops_finds_energy_rise():
    energy = [{"t": float(i), "rms": 0.1 if i < 12 else 0.8} for i in range(24)]
    drops = bg.find_drops(energy)
    assert drops and drops[0]["t"] == 12.0 and drops[0]["rise"] > 0.5


def test_find_drops_flat_track_has_none():
    assert bg.find_drops([{"t": float(i), "rms": 0.3} for i in range(20)]) == []


def test_sections_split_at_drops():
    energy = [{"t": float(i), "rms": 0.1 if i < 10 else 1.0} for i in range(20)]
    secs = bg.sections([{"t": 10.0, "rise": 0.9}], energy, 20.0)
    assert [(s["start"], s["end"]) for s in secs] == [(0.0, 10.0), (10.0, 20.0)]
    assert secs[1]["energy"] > secs[0]["energy"]


def test_loud_windows_prefer_loud_downbeat_start():
    energy = [{"t": float(i), "rms": 1.0 if 8 <= i < 16 else 0.1} for i in range(32)]
    wins = bg.loud_windows([0.0, 4.0, 8.0, 12.0, 16.0, 20.0], energy, 8.0, 32.0)
    assert wins[0]["start"] == 8.0
    assert all(w["start"] + 8.0 <= 32.0 for w in wins)


def test_per_beat_energy_means_between_beats():
    times = np.arange(0, 2, 0.1)
    rms = np.where(times < 1.0, 0.2, 0.6)
    e = bg.per_beat_energy([0.0, 1.0], times, rms, 2.0)
    assert e[0]["rms"] == pytest.approx(0.2) and e[1]["rms"] == pytest.approx(0.6)


def test_click_track_120_bpm(tmp_path):
    wav = click_track(tmp_path / "click.wav")
    g = bg.track_grid(wav, 8.0)
    assert g["bpm"] == pytest.approx(120, abs=3)
    diffs = np.diff(g["beats"])
    assert float(np.median(diffs)) == pytest.approx(0.5, abs=0.02)
    assert g["downbeats"] and g["loud_windows"]
    assert len(g["half_beats"]) == 2 * len(g["beats"]) - 1


def test_track_grid_missing_file(tmp_path):
    with pytest.raises(MontageError):
        bg.track_grid(tmp_path / "nope.wav", 15)


def test_cli_writes_project_grid_from_brief(tmp_path):
    write(tmp_path / "brief.json", {"length_s": 12, "grid": {"source": "bpm", "bpm": 100}})
    assert bg.main([str(tmp_path)]) == 0
    g = json.loads((tmp_path / "edit" / "beat_grid.json").read_text())
    assert g["bpm"] == 100 and g["loud_windows"][0]["length_s"] == 12


def test_cli_bpm_override_and_bad_brief(tmp_path):
    write(tmp_path / "brief.json", {"length_s": 12, "grid": {"source": "nope"}})
    assert bg.main([str(tmp_path)]) == 1
    assert bg.main([str(tmp_path), "--bpm", "90"]) == 0
    out = tmp_path / "g.json"
    assert bg.main(["--bpm", "120", "--out", str(out)]) == 0 and json.loads(out.read_text())["bpm"] == 120
    assert bg.main([]) == 1


def test_grid_from_brief_track_needs_file(tmp_path):
    write(tmp_path / "brief.json", {"grid": {"source": "track", "file": ""}})
    with pytest.raises(MontageError):
        bg.grid_from_brief(tmp_path)
    write(tmp_path / "brief.json", {"grid": {"source": "bpm"}})
    with pytest.raises(MontageError):
        bg.grid_from_brief(tmp_path)
