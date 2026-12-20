"""fx.py filter-string builders and geometry; captions.py .ass output; frames.py."""

from __future__ import annotations

import numpy as np
import pytest

import captions as cap
import frames as fr
import fx

VIBE = {"slug": "v", "grade": {"filter": "eq=contrast=1.1"}, "frame": {"bg": "#000000"},
        "punctuation": {"bw": {"contrast": 1.4}, "glitch": {"frames": 3}, "light_leak": {"frames": 5},
                        "flash": {"color": "#FFFFFF"}},
        "text": {"mode": "lyric_words", "size_px": 54, "color": "#FFFFFF", "accent": "#B388FF",
                 "y_fraction": 0.5, "case": "lower", "weight": "regular"}}


def test_cover_geometry_portrait_source_ok():
    geo = fx.cover_geometry(1200, 1600, 1080, 1920)
    assert (geo["w"], geo["h"]) == (900, 1600) and geo["ok"]
    assert geo["upscale_eff"] == pytest.approx(1.2)


def test_cover_geometry_flags_upscale_over_limit():
    assert not fx.cover_geometry(1280, 720, 1080, 1920)["ok"]
    assert not fx.cover_geometry(1080, 1920, 1080, 1920, zoom=1.6)["ok"]
    with pytest.raises(ValueError):
        fx.cover_filter(1280, 720, 1080, 1920)
    assert fx.cover_filter(1280, 720, 1080, 1920, strict=False).startswith("crop=")
    with pytest.raises(ValueError):
        fx.cover_geometry(0, 10, 1080, 1920)


def test_cover_filter_crops_at_x():
    f = fx.cover_filter(2400, 1600, 1080, 1920, x=0.0, y=0.5)
    assert f.startswith("crop=900:1600:0:0,scale=1080:1920")


def test_focus_in_box_clamps():
    box = {"x": 100, "y": 0, "w": 900, "h": 1600}
    assert fx.focus_in_box(box, 1200, 1600, 0.5, 0.5) == pytest.approx((500 / 900, 0.5))
    assert fx.focus_in_box(box, 1200, 1600, 0.0, 1.0) == (0.0, 1.0)


def test_window_size_and_filter():
    assert fx.window_size(1280, 720, 1080, 1920, 0.62) == (668, 376)
    w, h = fx.window_size(100, 1000, 1080, 1920, 1.0)
    assert h <= 1920 and w < 1080
    f = fx.window_filter(1280, 720, 1080, 1920, 0.62, "#000000")
    assert "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:0x000000" in f
    with pytest.raises(ValueError):
        fx.window_size(10, 10, 1080, 1920, 0)


def test_zoompan_punch_in_and_ken_burns():
    f = fx.zoompan_filter({"type": "punch_in", "from": 1.0, "to": 1.08}, 0.5, 0.4, 30, 1080, 1920, 30)
    assert "zoompan=z='(1.0000+(1.0800-1.0000)*on/29)'" in f
    assert ":s=2160x3840:fps=30" in f and f.endswith("scale=1080:1920:flags=lanczos,setsar=1")
    kb = fx.zoompan_filter({"type": "ken_burns", "from": 1.0, "to": 1.1, "dx": 0.2}, 0.5, 0.5, 10, 100, 200, 30)
    assert "clip(" in kb
    still = fx.zoompan_filter({"type": "none"}, 0.5, 0.5, 10, 100, 200, 30)
    assert "(1.0000+(1.0000-1.0000)" in still
    with pytest.raises(ValueError):
        fx.zoompan_filter({"type": "spin"}, 0.5, 0.5, 10, 100, 200, 30)
    with pytest.raises(ValueError):
        fx.zoompan_filter({"type": "punch_in", "from": 0.9, "to": 1.0}, 0.5, 0.5, 10, 100, 200, 30)


def test_stutter_frame_map_and_filter():
    assert fx.stutter_frame_map(10, 3, 2) == [0, 1, 0, 1, 0, 1, 2, 3, 4, 5]
    assert fx.stutter_frame_map(4, 3, 2) == [0, 1, 0, 1]
    assert fx.stutter_filter(3, 2) == "loop=loop=2:size=2:start=0,setpts=N/FRAME_RATE/TB"
    with pytest.raises(ValueError):
        fx.stutter_frame_map(5, 0, 2)
    with pytest.raises(ValueError):
        fx.stutter_filter(1, 0)


def test_simple_looks():
    assert fx.bw_filter(1.3) == "hue=s=0,eq=contrast=1.300"
    assert "lt(n,4)" in fx.glitch_filter(4) and "rgbashift" in fx.glitch_filter(4)
    leak = fx.light_leak_filter(6)
    assert "eval=frame" in leak and "lt(n,6)" in leak and "colorbalance" in leak
    assert fx.flash_filter(2, "#FF0000") == "drawbox=x=0:y=0:w=iw:h=ih:color=0xFF0000@1:t=fill:enable='lt(n,2)'"


def test_whip_split_and_filters():
    assert fx.whip_split(4) == (2, 2) and fx.whip_split(3) == (2, 1)
    assert "gte(n,8)" in fx.whip_out_filter(2, 10, 1080)
    assert "lt(n,2)" in fx.whip_in_filter(2, 1080)
    assert fx.whip_in_filter(0, 1080) == "" and fx.whip_out_filter(0, 10, 1080) == ""


def test_grade_and_shot_fx():
    assert fx.grade_filter(VIBE) == "eq=contrast=1.1"
    assert fx.grade_filter(VIBE, "none") == ""
    assert fx.grade_filter(VIBE, "eq=gamma=1.2") == "eq=gamma=1.2"
    chain = fx.shot_fx_filters([{"type": "bw"}, {"type": "glitch"}, {"type": "stutter"}], VIBE)
    assert chain.startswith("hue=s=0,eq=contrast=1.400") and "lt(n,3)" in chain
    assert "lt(n,5)" in fx.shot_fx_filters([{"type": "light_leak"}], VIBE)
    with pytest.raises(ValueError):
        fx.shot_fx_filters([{"type": "sparkle"}], VIBE)


def test_chain_and_tail():
    assert fx.chain("a", "", "b") == "a,b"
    assert fx.tail_filter(30, 15).endswith("stop_duration=0.500")


# -------- captions ---------------------------------------------------------


def test_ass_colour_time_case_escape():
    assert cap.ass_colour("#B388FF") == "&H00FF88B3"
    assert cap.ass_time(61.234) == "0:01:01.23"
    assert cap.apply_case("Hi", "upper") == "HI" and cap.apply_case("Hi", "lower") == "hi"
    assert cap.apply_case("Hi", None) == "Hi"
    assert cap.escape_ass("a{b}\\") == "a(b)\\\\"


def test_build_ass_one_dialogue_per_word_with_accent():
    words = [{"start": 0.9, "end": 1.6, "text": "Bands", "accent": True}, {"start": 0.4, "end": 0.9, "text": "some"}]
    ass = cap.build_ass(words, VIBE)
    dialogues = [l for l in ass.splitlines() if l.startswith("Dialogue:")]
    assert len(dialogues) == 2
    assert dialogues[0].startswith("Dialogue: 0,0:00:00.40,0:00:00.90,Word")
    assert "\\pos(540,960)" in dialogues[0] and dialogues[1].endswith("bands")
    assert "\\c&H00FF88B3" in dialogues[1]
    assert "PlayResX: 1080" in ass and "Style: Word,Inter SemiBold,54" in ass


def test_word_style_kinetic_vibe_uses_small():
    vibe = {"text": {"mode": "kinetic_cards", "small": {"size_px": 46, "color": "#FFFFFF", "case": "lower"},
                     "big": {"size_px": 150, "color": "#D7263D"}, "y_fraction": 0.4}}
    s = cap.word_style(vibe)
    assert s["size_px"] == 46 and s["accent"] == "#D7263D" and s["y_fraction"] == 0.4


def test_write_ass(tmp_path):
    out = cap.write_ass([{"start": 0, "end": 1, "text": "x"}], VIBE, tmp_path / "w.ass")
    assert out.read_text().count("Dialogue:") == 1


# -------- frames -----------------------------------------------------------


def test_text_card_image_draws_words_centred():
    img = fr.text_card_image({"small": ["I am"], "big": "different"}, VIBE, 540, 960)
    arr = np.asarray(img)
    assert img.size == (540, 960)
    rows = np.where(arr.max(axis=(1, 2)) > 0)[0]
    assert rows.min() > 300 and rows.max() < 660          # text block sits around the middle
    assert arr[..., 0].max() > 150                         # big word in the accent colour


def test_card_styles_defaults_and_overrides():
    small, big = fr.card_styles(VIBE)
    assert big["case"] == "upper" and big["size_px"] > small["size_px"] and big["color"] == "#B388FF"
    _, big2 = fr.card_styles({"text": {"big": {"size_px": 150, "color": "#D7263D"}}})
    assert big2["size_px"] == 150


def test_silhouette_and_luma_mask():
    frame = np.zeros((20, 20, 3), np.uint8)
    frame[5:15, 5:15] = 250
    mask = fr.mask_luma(frame)
    assert mask[10, 10] == 1.0 and mask[0, 0] == 0.0
    out = fr.silhouette(mask, "#FFFFFF", "#000000", soften=0)
    assert out[10, 10].tolist() == [255, 255, 255] and out[0, 0].tolist() == [0, 0, 0]


def test_cutout_frames_luma_backend():
    frame = np.zeros((20, 20, 3), np.uint8)
    frame[:10] = 255
    outs, used = fr.cutout_frames([frame], "#FFFFFF", "#000000", backend="luma")
    assert used == {"luma"} and outs[0].shape == (20, 20, 3)
    assert fr.cutout_backend() in ("mediapipe", "luma")
