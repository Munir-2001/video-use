"""probe.py + imgstats.py + sheets.py on generated images and a tiny clip."""

from __future__ import annotations

import json
import subprocess

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFilter

import imgstats as st
import probe
import sheets as sh
from common import MontageError, ffmpeg_bin
from conftest import needs_ffmpeg, write


def pattern(w=600, h=800, seed=0):
    rng = np.random.default_rng(seed)
    img = Image.new("RGB", (w, h), (30, 30, 40))
    d = ImageDraw.Draw(img)
    for _ in range(12):
        x, y, r = rng.integers(0, w), rng.integers(0, h), rng.integers(20, 120)
        d.rectangle([x - r, y - r, x + r, y + r], fill=tuple(int(v) for v in rng.integers(0, 255, 3)))
    return img


def test_sharpness_orders_sharp_over_blurry():
    sharp = pattern()
    blurry = sharp.filter(ImageFilter.GaussianBlur(8))
    s1 = st.laplacian_variance(st.luma(st.to_rgb_array(sharp)))
    s2 = st.laplacian_variance(st.luma(st.to_rgb_array(blurry)))
    assert s1 > 10 * s2


def test_luma_sat_extremes():
    white = np.full((4, 4, 3), 255, np.uint8)
    red = np.zeros((4, 4, 3), np.uint8)
    red[..., 0] = 255
    assert st.luma_sat(white) == pytest.approx((1.0, 0.0))
    assert st.luma_sat(red)[1] == pytest.approx(1.0)


def test_dhash_near_duplicate_and_different():
    a = pattern(seed=1)
    b = a.point(lambda v: min(255, int(v * 1.05)))
    c = pattern(seed=2)
    assert st.hamming(st.dhash(a), st.dhash(b)) <= st.DUP_HAMMING
    assert st.hamming(st.dhash(a), st.dhash(c)) > st.DUP_HAMMING
    assert len(st.dhash(a)) == 16


def test_find_dups_points_to_sharpest():
    items = [{"file": "a", "dhash": "ff00ff00ff00ff00", "sharpness": 10},
             {"file": "b", "dhash": "ff00ff00ff00ff01", "sharpness": 50},
             {"file": "c", "dhash": "0123456789abcdef", "sharpness": 5}]
    assert st.find_dups(items) == {"b": None, "a": "b", "c": None}


def test_motion_series_and_peak():
    f0 = np.zeros((4, 4, 3), np.uint8)
    f1 = np.full((4, 4, 3), 255, np.uint8)
    series = st.motion_series([f0, f0, f1], [0.0, 0.5, 1.0])
    assert [s["v"] for s in series] == [0.0, 0.0, 1.0]
    assert st.peak_time(series) == 1.0 and st.peak_time([]) is None
    with pytest.raises(ValueError):
        st.motion_series([f0], [0.0, 1.0])


def test_orientation_and_percentile():
    assert st.orientation(1080, 1920) == "portrait"
    assert st.orientation(1920, 1080) == "landscape"
    assert st.orientation(1000, 1010) == "square"
    assert st.orientation(0, 5) == "unknown"
    assert st.percentile([1, 2, 3], 50) == 2 and st.percentile([], 50) == 0.0


def test_grid_layout_and_chunks():
    lay = sh.grid_layout(24, 6, 100, 178, gap=6)
    assert lay["rows"] == 4 and lay["cols"] == 6 and len(lay["cells"]) == 24
    assert lay["cells"][6] == (6, 6 + 178 + 6)
    assert sh.grid_layout(0, 6, 10, 10)["cells"] == []
    assert [len(c) for c in sh.chunk(list(range(30)), 24)] == [24, 6]


def test_compose_sheet_size_and_label_check():
    imgs = [pattern(100, 100, i) for i in range(5)]
    sheet = sh.compose_sheet(imgs, [str(i) for i in range(5)], 4, tile_w=50, tile_h=50)
    assert sheet.size == (6 + 4 * 56, 6 + 2 * 56)
    with pytest.raises(ValueError):
        sh.compose_sheet(imgs, ["x"], 4)


def test_open_photo_applies_exif_rotation(tmp_path):
    stored = pattern(800, 600)
    exif = Image.Exif()
    exif[0x0112] = 6
    stored.save(tmp_path / "r.jpg", exif=exif.tobytes())
    img = probe.open_photo(tmp_path / "r.jpg", tmp_path)
    assert img.size == (600, 800)


def test_open_photo_rejects_garbage(tmp_path):
    (tmp_path / "bad.jpg").write_bytes(b"not an image")
    with pytest.raises(MontageError):
        probe.open_photo(tmp_path / "bad.jpg", tmp_path)


def test_per_second_and_sheet_names():
    fine = [{"t": 0.0, "v": 0.0}, {"t": 0.25, "v": 0.2}, {"t": 0.75, "v": 0.4}, {"t": 1.25, "v": 0.1}]
    assert probe.per_second(fine) == [{"t": 0.0, "v": 0.3}, {"t": 1.0, "v": 0.1}]
    assert probe.clip_sheet_name("media/clip03.mov") == "edit/sheets/clip_media_clip03.jpg"
    assert probe.sheet_times(8.0, 8) == [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5]


@needs_ffmpeg
def test_probe_project_end_to_end(tmp_path):
    media = tmp_path / "media"
    media.mkdir()
    write(tmp_path / "brief.json", {"name": "t"})
    base = pattern(seed=3)
    base.save(media / "a.jpg", quality=95)
    base.point(lambda v: min(255, v + 4)).save(media / "b.jpg", quality=80)
    pattern(seed=4).filter(ImageFilter.GaussianBlur(10)).save(media / "c.png")
    (media / "notes.txt").write_text("ignored")
    subprocess.run([ffmpeg_bin(), "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=15:d=2",
                    "-pix_fmt", "yuv420p", str(media / "clip.mp4")], check=True)
    assert probe.main([str(tmp_path)]) == 0
    idx = json.loads((tmp_path / "edit" / "media_index.json").read_text())
    by = {it["file"]: it for it in idx["items"]}
    assert set(by) == {"media/a.jpg", "media/b.jpg", "media/c.png", "media/clip.mp4"}
    assert {by["media/a.jpg"]["dup_of"], by["media/b.jpg"]["dup_of"]} - {None} <= {"media/a.jpg", "media/b.jpg"}
    assert sum(1 for f in ("media/a.jpg", "media/b.jpg") if by[f]["dup_of"]) == 1
    assert by["media/c.png"]["sharpness"] < by["media/a.jpg"]["sharpness"]
    clip = by["media/clip.mp4"]
    assert clip["kind"] == "clip" and clip["orientation"] == "landscape"
    assert clip["duration_s"] == pytest.approx(2.0, abs=0.1) and clip["motion"]
    assert by["media/a.jpg"]["sheet"] == "edit/sheets/photos_01.jpg" and by["media/a.jpg"]["sheet_index"] == 1
    for s in idx["sheets"]:
        assert (tmp_path / s).exists()


def test_probe_main_errors(tmp_path):
    assert probe.main([str(tmp_path / "missing")]) == 1
    write(tmp_path / "brief.json", {})
    assert probe.main([str(tmp_path)]) == 1          # no media/
    (tmp_path / "media").mkdir()
    assert probe.main([str(tmp_path)]) == 1          # empty media/
