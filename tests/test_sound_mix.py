"""Tests for helpers/sound_mix.py (attack measurement, filter graph, gain windows, end_s trim)."""

from __future__ import annotations

import array
import json
import math
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import pytest

HELPER = Path(__file__).resolve().parent.parent / "helpers" / "sound_mix.py"
sys.path.insert(0, str(HELPER.parent))

import sound_mix as sm  # noqa: E402


def test_attack_is_time_to_half_peak():
    # 100 samples of silence, then a ramp to 1000 over 100 samples, at 1000 Hz
    samples = [0] * 100 + [i * 10 for i in range(101)]

    attack = sm.attack_seconds(samples, 1000)

    assert abs(attack - 0.150) < 1e-9  # half peak (500) reached at index 150


def test_attack_of_silence_is_zero():
    assert sm.attack_seconds([0, 0, 0], 48000) == 0.0


def test_filter_graph_places_effect_after_attack_offset_and_ducks_music():
    music = {"path": "/m.mp3", "gain_db": -12, "fade_in_s": 1, "fade_out_s": 2}
    effects = [{"path": "/pop.wav", "start_s": 4.98, "gain_db": -6}]

    inputs, graph = sm.build_filter(30.0, music, effects)

    assert inputs[:4] == ["-stream_loop", "-1", "-i", "/m.mp3"] and inputs[-2:] == ["-i", "/pop.wav"]
    assert "adelay=4980|4980" in graph
    assert "sidechaincompress" in graph and "volume=-12.0dB" in graph
    assert "amix=inputs=3" in graph and "normalize=0" in graph


def test_filter_graph_without_music_still_mixes_effects():
    inputs, graph = sm.build_filter(10.0, None, [{"path": "/a.wav", "start_s": 0.0}])

    assert "sidechaincompress" not in graph
    assert "amix=inputs=2" in graph
    assert inputs == ["-i", "/a.wav"]


def test_filter_graph_voice_commentary_is_delayed_and_ducks_the_clip():
    inputs, graph = sm.build_filter(20.0, None, [], {"path": "/v/take1.mp3", "offset_s": 2.5, "gain_db": 1})

    assert inputs == ["-i", "/v/take1.mp3"]
    assert "volume=1.0dB,adelay=2500|2500,asplit=2[vo][vkey]" in graph
    assert "[sp0][vkey]sidechaincompress=" in graph and graph.endswith("[sp][vo]amix=inputs=2:duration=first:normalize=0[mix]")


def test_speech_filter_chain_orders_highpass_compress_gain_limit():
    f = sm.speech_filter({"highpass_hz": 70, "gain_db": 20, "compress": True})

    assert f.startswith("highpass=f=70,acompressor") and ",volume=20.0dB,alimiter" in f
    assert sm.speech_filter({}) == "alimiter=limit=0.891:attack=5:release=50"


def test_speech_filter_gain_windows_are_timed_volume_steps_before_the_limiter():
    f = sm.speech_filter({"gain_db": 2, "gain_windows": [{"start": 33.92, "end": 37.36, "gain_db": 4},
                                                          {"start": 1, "end": 2, "gain_db": -3}]})

    assert f == ("volume=2.0dB,"
                 "volume=4.0dB:enable='between(t,33.92,37.36)',"
                 "volume=-3.0dB:enable='between(t,1.0,2.0)',"
                 "alimiter=limit=0.891:attack=5:release=50")


def test_final_chain_without_end_is_loudnorm_only():
    m = {"input_i": "-20.1", "input_tp": "-3.0", "input_lra": "4.2", "input_thresh": "-30.5", "target_offset": "0.1"}

    ln = sm.final_chain(m)

    assert ln.startswith("loudnorm=I=-14.0:TP=-1.5:LRA=11.0:measured_I=-20.1") and ln.endswith("linear=true")
    assert "atrim" not in ln and "afade" not in ln


def test_final_chain_with_end_trims_the_loudnorm_tail_and_fades_30ms():
    m = {"input_i": "-20", "input_tp": "-3", "input_lra": "4", "input_thresh": "-30", "target_offset": "0"}

    ln = sm.final_chain(m, 37.36)

    assert ln.endswith("linear=true,atrim=end=37.360,afade=t=out:st=37.330:d=0.03")
    assert sm.final_chain(m, 0.02).endswith("afade=t=out:st=0.000:d=0.03")  # never a negative start


def _sine_wav(path: Path, seconds: float, freq: int = 440, amp: float = 0.1, rate: int = 48000) -> None:
    n = int(seconds * rate)
    data = array.array("h", (int(amp * 32767 * math.sin(2 * math.pi * freq * i / rate)) for i in range(n)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(data.tobytes())


def _rms_db(path: Path, start: float, end: float) -> float:
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-to", str(end), "-i", str(path),
                          "-ac", "1", "-f", "s16le", "-acodec", "pcm_s16le", "-"], check=True, capture_output=True).stdout
    s = array.array("h", out)
    return 20 * math.log10(math.sqrt(sum(x * x for x in s) / len(s)) / 32768)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_mix_lifts_the_gain_window_and_ends_at_end_s(tmp_path):
    _sine_wav(tmp_path / "speech.wav", 4.0)
    (tmp_path / "sound.json").write_text(json.dumps({
        "video": "speech.wav", "output": "mix.wav", "end_s": 3.0,
        "speech": {"gain_windows": [{"start": 1.0, "end": 2.0, "gain_db": 6}]},
    }))

    subprocess.run([sys.executable, str(HELPER), "--edit-dir", str(tmp_path)], check=True, capture_output=True)

    mix = tmp_path / "mix.wav"
    step = _rms_db(mix, 1.2, 1.8) - _rms_db(mix, 0.2, 0.8)
    assert abs(step - 6.0) < 0.5, step
    length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                   str(mix)], check=True, capture_output=True, text=True).stdout)
    assert abs(length - 3.0) < 0.025, length
    assert _rms_db(mix, 2.99, 3.0) < _rms_db(mix, 2.2, 2.8) - 6  # 30 ms fade-out, no click at the cut
