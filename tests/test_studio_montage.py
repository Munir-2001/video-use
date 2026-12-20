"""Unit + endpoint tests for helpers/studio_montage.py (the studio's Montage lane)."""

from __future__ import annotations

import json
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))

import studio_montage as sm  # noqa: E402
import studio_ui as ui  # noqa: E402

TODAY = f"{date.today():%Y-%m-%d}"
KINDS = {
    "intentions": {
        "personal": {"label": "Personal", "hint": "a day", "defaults": {"vibe": "low-key", "length_s": 15, "text": "lyric_words"}},
        "travel": {"label": "Travel", "hint": "a trip", "defaults": {"vibe": "travel", "length_s": 18, "text": "none"}},
    },
    "text_modes": ["none", "lyric_words", "kinetic_cards"],
    "statuses": ["media", "indexed", "cut", "preview", "notes", "done"],
    "length_s": {"min": 6, "max": 60},
    "vibe_cap": 8,
}


@pytest.fixture
def root(tmp_path, monkeypatch):
    m = tmp_path / "montage"
    (m / "vibes").mkdir(parents=True)
    (m / "projects").mkdir()
    (m / "kinds.json").write_text(json.dumps(KINDS))
    (m / "vibes" / "low-key.json").write_text(json.dumps({"slug": "low-key", "label": "Low-key", "feel": "moody",
                                                           "learned_from": [{"file": "a.mp4"}], "text": {"mode": "lyric_words"}}))
    (m / "vibes" / "travel.json").write_text(json.dumps({"slug": "travel", "label": "Travel", "feel": "fast"}))
    (m / "vibes" / "travel.jpg").write_bytes(b"\xff\xd8jpg")
    (m / "projects" / "index.md").write_text("# montage projects — index\n\nOne line each: `- folder · intention · vibe · status`.\n")
    monkeypatch.setattr(sm, "MONTAGE_DIR", m)
    return m


def _new(**over):
    return sm.create_project({"name": "Dubai weekend", "intention": "travel", **over})


def _part(filename, data=b"x" * 10):
    return {"name": "files", "filename": filename, "data": data}


# -------- kinds, vibes, create --------------------------------------------------


def test_vibes_lists_label_feel_learned_from_and_preview(root):
    v = {x["slug"]: x for x in sm.vibes()}

    assert v["low-key"]["learned_from"] == ["a.mp4"] and v["low-key"]["preview"] is None
    assert v["travel"]["preview"] == "/montage-vibe/travel.jpg"
    assert sm.vibe_preview_path("travel.jpg").name == "travel.jpg"
    for bad in ("../kinds.json", "low-key.json", "nope.jpg"):
        with pytest.raises(ValueError):
            sm.vibe_preview_path(bad)


def test_create_fills_defaults_from_intention_and_appends_index_line(root):
    out = _new()

    brief = out["brief"]
    assert out["folder"] == f"{TODAY}_dubai-weekend"
    assert (brief["vibe"], brief["length_s"], brief["text"], brief["status"]) == ("travel", 18, "none", "media")
    assert brief["grid"] == {"source": "track", "file": None, "in_s": None, "bpm": None}
    folder = root / "projects" / out["folder"]
    assert all((folder / d).is_dir() for d in ("media", "music", "edit"))
    assert f"- {out['folder']} · travel · travel · media" in (root / "projects" / "index.md").read_text()


def test_create_overrides_defaults_and_makes_unique_folders(root):
    a = _new(vibe="low-key", length_s="12.5", text="kinetic_cards", grid={"source": "bpm", "bpm": "96"}, lyrics="I am")
    b = _new()

    assert a["brief"]["vibe"] == "low-key" and a["brief"]["length_s"] == 12.5 and a["brief"]["grid"]["bpm"] == 96
    assert b["folder"] == f"{TODAY}_dubai-weekend-2"


@pytest.mark.parametrize("over,msg", [
    ({"intention": "wedding"}, "intention"),
    ({"vibe": "nope"}, "vibe"),
    ({"length_s": 3}, "length_s"),
    ({"length_s": 61}, "length_s"),
    ({"length_s": "abc"}, "length_s"),
    ({"text": "subtitles"}, "text"),
    ({"grid": {"source": "radio"}}, "grid.source"),
    ({"grid": {"source": "bpm"}}, "grid.bpm"),
    ({"grid": {"source": "bpm", "bpm": 30}}, "grid.bpm"),
    ({"grid": {"source": "bpm", "bpm": 221}}, "grid.bpm"),
    ({"grid": {"source": "track", "file": "../x.mp3"}}, "grid.file"),
    ({"name": "!!!"}, "name"),
])
def test_create_validates_every_field_and_writes_nothing(root, over, msg):
    with pytest.raises(ValueError, match=msg):
        _new(**over)

    assert [p.name for p in (root / "projects").iterdir()] == ["index.md"]


# -------- update_brief ------------------------------------------------------------


def test_update_brief_merges_revalidates_and_keeps_unknown_keys(root):
    folder = _new()["folder"]
    path = root / "projects" / folder / "brief.json"
    path.write_text(json.dumps({**json.loads(path.read_text()), "agent_note": "keep me", "status": "cut"}))

    brief = sm.update_brief(folder, {"vibe": "low-key", "length_s": 20, "grid": {"source": "bpm", "bpm": 120},
                                     "status": "done", "evil": 1})

    assert brief["agent_note"] == "keep me" and brief["status"] == "cut" and "evil" not in brief
    assert brief["vibe"] == "low-key" and brief["grid"]["source"] == "bpm" and brief["grid"]["bpm"] == 120
    assert json.loads(path.read_text())["agent_note"] == "keep me"
    assert f"- {folder} · travel · low-key · cut" in (root / "projects" / "index.md").read_text()
    with pytest.raises(ValueError, match="vibe"):
        sm.update_brief(folder, {"vibe": "nope"})
    assert json.loads(path.read_text())["vibe"] == "low-key"


# -------- media -------------------------------------------------------------------


def test_save_media_sorts_photos_clips_audio_and_points_grid_at_the_track(root):
    folder = _new()["folder"]

    out = sm.save_media([_part("IMG 1.jpg"), _part("clip.MOV"), _part("ref.mp3"), _part("IMG 1.jpg"),
                         {"name": "x", "filename": None, "data": b"field"}], folder)

    files = [s["file"] for s in out["saved"]]
    assert files == ["media/IMG_1.jpg", "media/clip.MOV", "music/ref.mp3", "media/IMG_1_2.jpg"]
    assert [s["kind"] for s in out["saved"]] == ["photo", "clip", "audio", "photo"]
    assert out["brief"]["grid"] == {"source": "track", "file": "music/ref.mp3", "in_s": None, "bpm": None}
    assert (root / "projects" / folder / "music" / "ref.mp3").is_file()


def test_save_media_rejects_bad_extensions_and_empty_files(root):
    folder = _new()["folder"]

    out = sm.save_media([_part("evil.sh"), _part("doc.pdf"), _part("empty.jpg", b"")], folder)

    assert out["saved"] == [] and [s["file"] for s in out["skipped"]] == ["evil.sh", "doc.pdf", "empty.jpg"]
    assert list((root / "projects" / folder / "media").iterdir()) == []


def test_save_media_converts_heic_with_sips(root, monkeypatch):
    folder = _new()["folder"]
    calls = []

    def fake_run(cmd, **kw):
        calls.append(cmd)
        Path(cmd[cmd.index("--out") + 1]).write_bytes(b"\xff\xd8jpeg")
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(sm.subprocess, "run", fake_run)
    out = sm.save_media([_part("IMG_9.HEIC")], folder)

    media = root / "projects" / folder / "media"
    assert calls[0][:4] == ["sips", "-s", "format", "jpeg"]
    assert out["saved"] == [{"file": "media/IMG_9.jpg", "kind": "photo"}]
    assert sorted(p.name for p in media.iterdir()) == ["IMG_9.jpg"]


def test_save_media_reports_failed_heic(root, monkeypatch):
    folder = _new()["folder"]

    def boom(cmd, **kw):
        raise subprocess.CalledProcessError(1, cmd)

    monkeypatch.setattr(sm.subprocess, "run", boom)
    out = sm.save_media([_part("IMG_9.heic")], folder)

    assert out["saved"] == [] and "sips" in out["skipped"][0]["why"]


# -------- traversal -----------------------------------------------------------------


BAD_FOLDERS = ["../etc", "..", "2026-12-20_../x", "2026-12-20_x/../../y", "videos", "2026-12-20_UPPER", "", "2026-12-20_missing"]


@pytest.mark.parametrize("bad", BAD_FOLDERS)
def test_folder_traversal_is_rejected_everywhere(root, bad):
    for call in (lambda: sm.project_detail(bad), lambda: sm.write_montage_feedback(bad, []),
                 lambda: sm.media_path(bad, "media/x.jpg"), lambda: sm.update_brief(bad, {}),
                 lambda: sm.save_media([], bad)):
        with pytest.raises(ValueError):
            call()


def test_media_path_serves_only_project_media_edit_music(root):
    folder = _new()["folder"]
    sm.save_media([_part("a.jpg")], folder)

    assert sm.media_path(folder, "media/a.jpg").name == "a.jpg"
    for bad in ("brief.json", "media/../brief.json", "../../kinds.json", "/etc/passwd", "media/missing.jpg", "edit", ""):
        with pytest.raises(ValueError):
            sm.media_path(folder, bad)


# -------- reading -------------------------------------------------------------------


def test_project_detail_tolerates_missing_and_broken_files(root):
    folder = _new()["folder"]
    (root / "projects" / folder / "edit" / "montage.json").write_text("{broken")

    d = sm.project_detail(folder)

    assert d["media"] == [] and d["beat_grid"] is None and d["montage"] is None and d["preview"] is None
    assert d["feedback"] == {"notes": []} and d["next"]["command"] is None


def test_project_detail_reads_artifacts_and_next_step(root):
    folder = _new(grid={"source": "bpm", "bpm": 100})["folder"]
    sm.save_media([_part("a.jpg")], folder)
    edit = root / "projects" / folder / "edit"
    (edit / "montage.json").write_text(json.dumps({"total_duration_s": 15, "shots": []}))
    (edit / "preview.mp4").write_bytes(b"v")

    d = sm.project_detail(folder)

    assert d["montage"]["total_duration_s"] == 15 and d["preview"].endswith(f"{folder}/edit/preview.mp4")
    assert d["media"][0]["url"] == f"/montage-media/{folder}/media/a.jpg"
    assert d["next"]["command"] == f"final for montage/projects/{folder}"


def test_next_step_asks_for_make_when_media_is_in(root):
    folder = _new(grid={"source": "bpm", "bpm": 100})["folder"]
    sm.save_media([_part("a.jpg")], folder)

    assert sm.project_detail(folder)["next"]["command"] == f"make a montage for montage/projects/{folder}"


def test_list_projects_ignores_folders_without_brief_and_uses_photo_thumb(root):
    folder = _new()["folder"]
    sm.save_media([_part("a.jpg")], folder)
    (root / "projects" / f"{TODAY}_no-brief").mkdir()
    (root / "projects" / "_scratch").mkdir()

    rows = sm.list_projects()

    assert [r["folder"] for r in rows] == [folder]
    assert rows[0]["thumb"].endswith("/media/a.jpg") and rows[0]["media_n"] == 1 and rows[0]["intention"] == "travel"


def test_list_projects_uses_thumb_fn_for_clip_only_projects(root):
    folder = _new()["folder"]
    sm.save_media([_part("c.mp4")], folder)

    def fake_thumb(video, edit_dir):
        (edit_dir / "thumb.jpg").write_bytes(b"j")
        return edit_dir / "thumb.jpg"

    assert sm.list_projects(fake_thumb)[0]["thumb"] == f"/montage-media/{folder}/edit/thumb.jpg"


# -------- feedback --------------------------------------------------------------------


def test_feedback_sorts_drops_empty_and_keeps_swap_fields(root):
    folder = _new()["folder"]

    path = sm.write_montage_feedback(folder, [
        {"t": 4.2, "text": "swap s07 for media/b.jpg", "shot": "s07", "src": "media/b.jpg"},
        {"t": 1, "text": "  "}, {"t": 0.5, "text": "hook too slow", "shot": "../x", "src": "/etc/passwd"}, "junk"])

    notes = json.loads(path.read_text())["notes"]
    assert path == root / "projects" / folder / "edit" / "feedback.json"
    assert [n["text"] for n in notes] == ["hook too slow", "swap s07 for media/b.jpg"]
    assert "shot" not in notes[0] and notes[1]["shot"] == "s07" and notes[1]["src"] == "media/b.jpg"
    assert notes[1]["done"] is False and notes[1]["created"]


# -------- HTTP ------------------------------------------------------------------------


@pytest.fixture
def server(root):
    srv = ui.ThreadingHTTPServer(("127.0.0.1", 0), ui.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def _req(port, path, body=None, headers=None, raw=None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data,
                                 headers={"Content-Type": ctype, **(headers or {})}, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req) as r:
            payload = r.read()
            return r.status, (json.loads(payload) if r.headers.get_content_type() == "application/json" else payload)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_endpoints_create_upload_detail_brief_feedback_and_serve(server, root):
    port = server

    status, out = _req(port, "/api/montage/new", {"name": "Trip", "intention": "personal"})
    assert status == 200 and out["brief"]["vibe"] == "low-key"
    folder = out["folder"]
    boundary = "XyZ"
    raw = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"files\"; filename=\"a.png\"\r\n\r\n").encode() + b"PNGDATA" + \
          f"\r\n--{boundary}--\r\n".encode()
    status, out = _req(port, f"/api/montage/media/{folder}", raw=raw, ctype=f"multipart/form-data; boundary={boundary}")
    assert status == 200 and out["saved"] == [{"file": "media/a.png", "kind": "photo"}]
    assert _req(port, f"/montage-media/{folder}/media/a.png") == (200, b"PNGDATA")
    assert _req(port, f"/montage-media/{folder}/brief.json")[0] == 404
    assert _req(port, "/montage-media/../montage/kinds.json")[0] == 404
    status, d = _req(port, f"/api/montage/{folder}")
    assert status == 200 and d["media"][0]["name"] == "a.png"
    status, out = _req(port, f"/api/montage/brief/{folder}", {"length_s": 99})
    assert status == 400 and "length_s" in out["error"]
    assert _req(port, f"/api/montage/brief/{folder}", {"length_s": 10})[1]["brief"]["length_s"] == 10
    status, out = _req(port, f"/api/montage/feedback/{folder}", {"notes": [{"t": 1, "text": "x"}]})
    assert status == 200 and out["file"].endswith("edit/feedback.json")
    status, listing = _req(port, "/api/montage")
    assert [p["folder"] for p in listing["projects"]] == [folder] and "personal" in listing["kinds"]["intentions"]
    assert _req(port, "/api/montage/../../etc")[0] == 404


@pytest.mark.parametrize("path", ["/api/montage/new", "/api/montage/brief/x", "/api/montage/feedback/x", "/api/montage/media/x"])
def test_montage_posts_refuse_other_origins(server, root, path):
    status, out = _req(server, path, {"name": "x", "intention": "travel"}, headers={"Origin": "https://evil.example"})

    assert status == 403 and "studio page" in out["error"]
    assert [p.name for p in (root / "projects").iterdir()] == ["index.md"]
