"""Unit tests for helpers/studio_ui.py parsers and feedback writer."""

from __future__ import annotations

import json
import sys

import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))

import studio_ui as ui  # noqa: E402


def test_parse_ass_events_extracts_times_text_and_highlight():
    ass = ("[Events]\n"
           "Dialogue: 0,0:00:00.55,0:00:00.71,Cap,,0,0,0,,{\\an5\\pos(470,960)}{\\c&H0066D1FF\\fscx112\\fscy112}video{\\r} of me,\n"
           "Dialogue: 0,0:01:02.00,0:01:02.50,Cap,,0,0,0,,video {\\c&H0066D1FF}of{\\r} me,\n")

    ev = ui.parse_ass_events(ass)

    assert ev[0] == {"start": 0.55, "end": 0.71, "text": "video of me,", "hl": 0}
    assert ev[1]["start"] == 62.0 and ev[1]["hl"] == 1


def test_parse_index_reads_date_slug_status_note():
    rows = ui.parse_index("# x\n- 2026-11-16 · test-clip · transcribed (31 s mic test)\n- bad line\n")

    assert rows == [{"date": "2026-11-16", "slug": "test-clip", "status": "transcribed", "note": "31 s mic test"}]


def test_parse_card_fields(tmp_path):
    p = tmp_path / "pop.md"
    p.write_text("# Number pop\n\n- **kind:** motion\n- **from:** ref-1\n- **what:** a number pops\n- **use when:** numbers\n- **avoid when:** never\n- **prompt:** do it\n")

    c = ui.parse_card(p.read_text(), p)

    assert c["title"] == "Number pop" and c["kind"] == "motion" and c["use_when"] == "numbers" and c["prompt"] == "do it"


def test_parse_style_rules_and_decisions():
    rules = ui.parse_style_rules("## Captions\n- Sentence case. (2026-11-16 · seed)\n## Sound\n- Music −12 dB. (2026-11-16 · rule)\n")
    decs = ui.parse_decisions("# D\n\n## 2026-11-16 · Fork\n**Why:** x\n\n## 2026-11-15 · Older\nbody\n")

    assert rules[0] == {"section": "Captions", "rule": "Sentence case.", "date": "2026-11-16", "origin": "seed"}
    assert rules[1]["section"] == "Sound"
    assert [d["title"] for d in decs] == ["Fork", "Older"] and decs[0]["body"] == "**Why:** x"


def test_write_feedback_sorts_and_drops_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "VIDEOS_DIR", tmp_path)
    (tmp_path / "2026-11-16_x").mkdir()

    out = ui.write_feedback("2026-11-16_x", [{"t": 5.2, "text": "late cut"}, {"t": 1, "text": "   "}])

    data = json.loads(out.read_text())
    assert out.name == "feedback.json" and data["notes"] == [{"t": 5.2, "text": "late cut", "created": data["notes"][0]["created"], "done": False}]


def test_write_feedback_rejects_path_traversal(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "VIDEOS_DIR", tmp_path)
    try:
        ui.write_feedback("../etc", [])
        assert False, "expected ValueError"
    except ValueError:
        pass


def _mp(fields, files):
    """Build a multipart/form-data body the way a browser does."""
    b = "xyzBOUNDARY42"
    out = b""
    for k, v in fields.items():
        out += f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
    for k, (fname, data) in files.items():
        out += f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{fname}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode() + data + b"\r\n"
    return out + f"--{b}--\r\n".encode(), b


def test_parse_multipart_fields_and_binary_files():
    body, b = _mp({"slug": "My Reel", "mode": "voiceover"}, {"voice": ("take 1.mp3", b"\x00\xff\r\n--not-a-boundary\r\n")})

    parts = ui.parse_multipart(body, b)

    assert [(p["name"], p["filename"]) for p in parts] == [("slug", None), ("mode", None), ("voice", "take 1.mp3")]
    assert parts[0]["data"] == b"My Reel" and parts[2]["data"] == b"\x00\xff\r\n--not-a-boundary\r\n"


def test_save_upload_creates_folder_voice_subdir_brief_and_index(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "VIDEOS_DIR", tmp_path)
    body, b = _mp({"slug": "My Reel!", "mode": "voiceover", "notes": "voice over the phone clip"},
                  {"footage": ("IMG_0001.MOV", b"vid"), "voice": ("take 1.mp3", b"aud"), "other": ("notes.txt", b"x")})

    r = ui.save_upload(ui.parse_multipart(body, b))

    folder = tmp_path / r["folder"]
    assert r["folder"].endswith("_my-reel") and r["footage"] == ["IMG_0001.MOV"] and r["voice"] == ["voice/take_1.mp3"]
    assert r["skipped"] == ["notes.txt"] and (folder / "IMG_0001.MOV").read_bytes() == b"vid" and (folder / "voice" / "take_1.mp3").exists()
    brief = json.loads((folder / "edit" / "brief.json").read_text())
    assert brief["mode"] == "voiceover" and brief["notes"] == "voice over the phone clip" and brief["voice_offset_s"] == 0.0
    assert "· my-reel · raw (uploaded from the studio: 1 clip(s), 1 voice file(s), mode voiceover)" in (tmp_path / "index.md").read_text()


def test_save_upload_into_existing_folder_merges_brief_and_rejects_traversal(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "VIDEOS_DIR", tmp_path)
    (tmp_path / "2026-11-16_x").mkdir()
    ui.write_brief(tmp_path / "2026-11-16_x", "clips", ["a.mp4"], [])
    body, b = _mp({"mode": "commentary", "voice_offset_s": "2.5"}, {"voice": ("v.m4a", b"a")})

    r = ui.save_upload(ui.parse_multipart(body, b), "2026-11-16_x")

    assert r["brief"]["footage"] == ["a.mp4"] and r["brief"]["voice"] == ["voice/v.m4a"] and r["brief"]["mode"] == "commentary" and r["brief"]["voice_offset_s"] == 2.5
    for bad in ("../x", "a/b"):
        try:
            ui.save_upload([], bad)
            assert False, "expected ValueError"
        except ValueError:
            pass


def test_parse_ass_events_accepts_explicit_highlight_close():
    ass = "[Events]\nDialogue: 0,0:00:01.00,0:00:01.50,Cap,,0,0,0,,{\\an5\\pos(1,2)\\fs64}a {\\c&H002A50F4\\fscx86\\fscy86}b{\\c&H00F7F5F5\\fscx100\\fscy100} c\n"

    ev = ui.parse_ass_events(ass)

    assert ev[0]["text"] == "a b c" and ev[0]["hl"] == 1


# -------- new-reel funnel ----------------------------------------------------

KINDS = {"types": {"explainer": {"label": "Explainer"}}, "goals": {"views": {"label": "Views"}}, "statuses": ["idea"]}


def _funnel(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "VIDEOS_DIR", tmp_path)
    kinds = tmp_path / "reel_kinds.json"
    kinds.write_text(json.dumps(KINDS))
    monkeypatch.setattr(ui, "REEL_KINDS_PATH", kinds)


def test_clean_plan_validates_type_goal_and_splits_links():
    plan = ui.clean_plan({"idea": "  Scrape leads with Claude Code ", "type": "explainer", "goal": "views",
                          "links": "https://a\n\nhttps://b", "cta_keyword": "Scrape"}, KINDS)

    assert plan["idea"] == "Scrape leads with Claude Code" and plan["links"] == ["https://a", "https://b"]
    assert plan["audience"] == "" and plan["cta_keyword"] == "Scrape"
    for bad in ({"idea": "", "type": "explainer", "goal": "views"}, {"idea": "x", "type": "nope", "goal": "views"},
                {"idea": "x", "type": "explainer", "goal": "nope"}):
        try:
            ui.clean_plan(bad, KINDS)
            assert False, f"expected ValueError for {bad}"
        except ValueError:
            pass


def test_create_reel_makes_folder_brief_plan_and_idea_index_line(tmp_path, monkeypatch):
    _funnel(tmp_path, monkeypatch)

    r = ui.create_reel({"idea": "Five Claude Code hooks I use daily", "type": "explainer", "goal": "views", "audience": "devs"})

    folder = tmp_path / r["folder"]
    assert r["folder"].endswith("_five-claude-code-hooks-i-use-daily") and (folder / "assets").is_dir()
    brief = json.loads((folder / "edit" / "brief.json").read_text())
    assert brief["plan"]["type"] == "explainer" and brief["plan"]["audience"] == "devs" and brief["mode"] == "clips"
    assert "· five-claude-code-hooks-i-use-daily · idea (Five Claude Code hooks I use daily)" in (tmp_path / "index.md").read_text()
    try:
        ui.create_reel({"idea": "Five Claude Code hooks I use daily", "type": "explainer", "goal": "views"})
        assert False, "expected ValueError on a duplicate folder"
    except ValueError:
        pass


def test_write_plan_keeps_voice_fields_and_merges(tmp_path, monkeypatch):
    _funnel(tmp_path, monkeypatch)
    folder = tmp_path / "2026-11-20_x"
    folder.mkdir()
    ui.write_brief(folder, "voiceover", ["a.mp4"], ["voice/v.m4a"], 1.5, "keep")

    brief = ui.write_plan(folder, {"idea": "one", "type": "explainer", "goal": "views"})
    brief = ui.write_plan(folder, {"offer": "the list"})

    assert brief["mode"] == "voiceover" and brief["voice_offset_s"] == 1.5 and brief["notes"] == "keep"
    assert brief["plan"]["idea"] == "one" and brief["plan"]["offer"] == "the list"


def test_set_index_status_replaces_line_keeps_note_or_appends(tmp_path, monkeypatch):
    _funnel(tmp_path, monkeypatch)
    (tmp_path / "index.md").write_text("# videos\n\n- 2026-11-20 · x · idea (my idea)\n")
    folder = tmp_path / "2026-11-20_x"

    ui.set_index_status(folder, "scripted")
    assert "- 2026-11-20 · x · scripted (my idea)" in (tmp_path / "index.md").read_text()
    assert ui.index_status(folder) == "scripted"

    ui.set_index_status(folder, "assets", "all 3 screens dropped")
    assert "- 2026-11-20 · x · assets (all 3 screens dropped)" in (tmp_path / "index.md").read_text()

    ui.set_index_status(tmp_path / "2026-11-21_y", "idea", "new")
    assert (tmp_path / "index.md").read_text().endswith("- 2026-11-21 · y · idea (new)\n")


SCRIPT = """# Title

## Say this
Hi.

## Assets to capture
| # | file | what | highlight on which word | type |
|---|---|---|---|---|
| 1 | `01_readme.png` | GitHub README | "Scrapling" | screenshot |
| 2 | 02_config.png | ~/.claude.json | "MCP" | screenshot |

## Recording notes
- none
"""


def test_parse_assets_table_reads_rows_only_from_its_section():
    rows = ui.parse_assets_table(SCRIPT)

    assert [r["file"] for r in rows] == ["01_readme.png", "02_config.png"] and rows[1]["highlight"] == '"MCP"'
    assert ui.parse_assets_table("# no table\n| a | b | c | d | e |\n") == []


def test_asset_upload_maps_beat_matches_names_and_advances_status(tmp_path, monkeypatch):
    _funnel(tmp_path, monkeypatch)
    folder = tmp_path / "2026-11-20_x"
    folder.mkdir()
    (folder / "script.md").write_text(SCRIPT)
    (tmp_path / "index.md").write_text("- 2026-11-20 · x · scripted (idea)\n")

    body, b = _mp({"beat": "2"}, {"file": ("Screenshot 2026.png", b"png"), "junk": ("notes.txt", b"x")})
    r = ui.save_asset_upload(ui.parse_multipart(body, b), "2026-11-20_x")
    assert r["saved"] == ["Screenshot_2026.png"] and r["skipped"] == ["notes.txt"]
    assert r["assets"]["rows"][1]["dropped"] == "Screenshot_2026.png" and r["assets"]["rows"][0]["dropped"] is None
    assert not r["assets"]["complete"] and ui.index_status(folder) == "scripted"

    body, b = _mp({}, {"file": ("01_README.png", b"png")})
    r = ui.save_asset_upload(ui.parse_multipart(body, b), "2026-11-20_x")
    assert r["assets"]["rows"][0]["dropped"] == "01_README.png" and r["assets"]["complete"] and r["assets"]["extra"] == []
    assert ui.index_status(folder) == "assets"
    manifest = json.loads((folder / "assets" / "manifest.json").read_text())
    assert manifest["items"] == [{"beat": "2", "file": "Screenshot_2026.png", "added": manifest["items"][0]["added"]}]


def test_clip_upload_moves_a_planned_reel_to_raw(tmp_path, monkeypatch):
    _funnel(tmp_path, monkeypatch)
    r = ui.create_reel({"idea": "x", "type": "explainer", "goal": "views"})
    body, b = _mp({"mode": "clips"}, {"footage": ("take.mov", b"vid")})

    ui.save_upload(ui.parse_multipart(body, b), r["folder"])

    assert ui.index_status(tmp_path / r["folder"]) == "raw"


def test_effective_status_moves_planned_reels_forward_only():
    assert ui.effective_status("idea", True, False, False) == "scripted"
    assert ui.effective_status("idea", True, True, False) == "assets"
    assert ui.effective_status("scripted", True, True, True) == "raw"
    assert ui.effective_status("idea", False, False, False) == "idea"
    assert ui.effective_status("preview", True, True, True) == "preview"


def _review(folder, hooks=("A", "B", "C")):
    (folder / "edit").mkdir(exist_ok=True)
    (folder / "edit" / "script_review.json").write_text(json.dumps({
        "verdict": "FIX FIRST", "fixes": ["shorter hook"],
        "hooks": [{"id": h, "kind": "outcome", "text": f"hook {h} for dentists", "why": "w"} for h in hooks]}))


def test_choose_hook_records_choice_or_keep_and_rejects_unknown(tmp_path, monkeypatch):
    _funnel(tmp_path, monkeypatch)
    folder = tmp_path / "2026-11-28_x"
    folder.mkdir()
    ui.write_plan(folder, {"idea": "one", "type": "explainer", "goal": "comments"})
    with pytest.raises(ValueError):
        ui.choose_hook(folder, "A")  # no review yet
    _review(folder)

    brief = ui.choose_hook(folder, "B")
    assert brief["plan"]["hook_choice"] == "B" and brief["plan"]["hook_text"] == "hook B for dentists"
    assert brief["plan"]["idea"] == "one"
    brief = ui.choose_hook(folder, "keep")
    assert brief["plan"]["hook_choice"] == "keep" and brief["plan"]["hook_text"] == ""
    with pytest.raises(ValueError):
        ui.choose_hook(folder, "Z")


def test_video_detail_exposes_script_review(tmp_path, monkeypatch):
    _funnel(tmp_path, monkeypatch)
    folder = tmp_path / "2026-11-28_y"
    folder.mkdir()
    (folder / "script.md").write_text("# t\n\n## Say this (read to camera)\nDentists, hello.\n")
    (tmp_path / "index.md").write_text("- 2026-11-28 · y · scripted\n")
    assert ui.video_detail("2026-11-28_y")["script_review"] is None
    _review(folder)

    d = ui.video_detail("2026-11-28_y")
    assert d["script_review"]["verdict"] == "FIX FIRST" and [h["id"] for h in d["script_review"]["hooks"]] == ["A", "B", "C"]
    assert d["has"]["script_review.json"] is True


def _queue(tmp_path, monkeypatch, items):
    ideas = tmp_path / "ideas"
    ideas.mkdir(exist_ok=True)
    (ideas / "queue.json").write_text(json.dumps({"updated": "x", "items": items}))
    monkeypatch.setattr(ui, "IDEAS_DIR", ideas)
    return ideas / "queue.json"


def test_read_queue_tolerates_missing_or_broken(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "IDEAS_DIR", tmp_path / "nope")
    assert ui.read_queue() == {"items": [], "updated": None}
    q = _queue(tmp_path, monkeypatch, [{"id": "r01"}, {"no": "id"}, "junk"])
    assert [i["id"] for i in ui.read_queue()["items"]] == ["r01"]
    q.write_text("{not json")
    assert ui.read_queue()["items"] == []


def test_start_idea_creates_reel_and_marks_started(tmp_path, monkeypatch):
    _funnel(tmp_path, monkeypatch)
    (tmp_path / "reel_kinds.json").write_text(json.dumps({**KINDS, "goals": {"comments": {"label": "Comments"}},
                                                          "series": {"build_your_own": {"label": "Build your own"}}}))
    item = {"id": "r07", "week": 3, "series": "build_your_own", "person": "dentists",
            "hook": "Dentists, your front desk misses half your calls.", "idea": "Dentist front desk agent built live",
            "type": "explainer", "goal": "comments", "audience": "dentists who own the practice", "offer": "the build",
            "cta_keyword": "FRONTDESK", "on_screen": "the agent answering", "needs": "a demo calendar", "status": "queued"}
    q = _queue(tmp_path, monkeypatch, [item, {"id": "r08", "status": "started", "idea": "x"}])

    result = ui.start_idea("r07")

    plan = result["brief"]["plan"]
    assert result["folder"].endswith("_frontdesk") and plan["series"] == "build_your_own"  # slug = the keyword
    assert plan["cta_keyword"] == "FRONTDESK" and plan["person"] == "dentists" and "needs: a demo calendar" in plan["notes"]
    assert ui.index_status(tmp_path / result["folder"]) == "idea"
    items = {i["id"]: i for i in json.loads(q.read_text())["items"]}
    assert items["r07"]["status"] == "started" and items["r07"]["started_folder"] == result["folder"]
    assert items["r08"]["status"] == "started"
    with pytest.raises(ValueError):
        ui.start_idea("r07")  # already started
    with pytest.raises(ValueError):
        ui.start_idea("r99")


def test_clean_plan_validates_series_when_given():
    kinds = {**KINDS, "series": {"build_your_own": {"label": "b"}}}
    assert ui.clean_plan({"idea": "x", "type": "explainer", "goal": "views", "series": "build_your_own"}, kinds)["series"] == "build_your_own"
    assert ui.clean_plan({"idea": "x", "type": "explainer", "goal": "views"}, kinds)["series"] == ""
    with pytest.raises(ValueError):
        ui.clean_plan({"idea": "x", "type": "explainer", "goal": "views", "series": "nope"}, kinds)


def test_start_idea_copies_deliverable_into_plan(tmp_path, monkeypatch):
    _funnel(tmp_path, monkeypatch)
    (tmp_path / "reel_kinds.json").write_text(json.dumps({**KINDS, "goals": {"comments": {"label": "Comments"}}}))
    item = {"id": "r40", "idea": "Receipts folder fills the sheet", "type": "explainer", "goal": "comments",
            "cta_keyword": "RECEIPTS", "deliverable": "the receipts-to-sheet prompt, one page", "status": "queued"}
    _queue(tmp_path, monkeypatch, [item])

    plan = ui.start_idea("r40")["brief"]["plan"]

    assert plan["deliverable"] == "the receipts-to-sheet prompt, one page"


def _reel(tmp_path, monkeypatch, keyword="RECEIPTS"):
    monkeypatch.setattr(ui, "VIDEOS_DIR", tmp_path)
    folder = tmp_path / "2026-12-01_receipts"
    (folder / "edit").mkdir(parents=True)
    (folder / "edit" / "brief.json").write_text(json.dumps({"plan": {"cta_keyword": keyword}}))
    return folder


def test_append_metrics_adds_post_snapshot_and_lead_and_keeps_history(tmp_path, monkeypatch):
    folder = _reel(tmp_path, monkeypatch)

    ui.append_metrics(folder, "post", {"platform": "instagram", "variant": "a", "url": "https://instagram.com/reel/x", "id": "x"})
    ui.append_metrics(folder, "snapshot", {"platform": "instagram", "variant": "A", "at": "2026-12-02T12:00:00+00:00", "views": "1240", "saves": 18, "completion_rate": "0.31"})
    ui.append_metrics(folder, "snapshot", {"platform": "tiktok", "views": 90})
    data = ui.append_metrics(folder, "lead", {"platform": "instagram", "via": "comment", "file_sent": True, "call_booked": False, "note": "asked about the sheet"})

    assert data["cta_keyword"] == "RECEIPTS"
    assert data["posts"]["instagram:A"]["url"] == "https://instagram.com/reel/x" and data["posts"]["instagram:A"]["variant"] == "A"
    assert [s["platform"] for s in data["snapshots"]] == ["instagram", "tiktok"]
    assert data["snapshots"][0] == {"at": "2026-12-02T12:00:00+00:00", "platform": "instagram", "variant": "A", "views": 1240, "saves": 18, "completion_rate": 0.31}
    assert "variant" not in data["snapshots"][1]
    assert data["leads"][0]["file_sent"] is True and data["leads"][0]["joined"] is False and data["leads"][0]["note"] == "asked about the sheet"
    assert json.loads((folder / "edit" / "metrics.json").read_text())["leads"] == data["leads"]
    assert ui.read_metrics(folder)["snapshots"] == data["snapshots"]


def test_append_metrics_rejects_bad_input(tmp_path, monkeypatch):
    folder = _reel(tmp_path, monkeypatch)
    for kind, row in [("views", {"platform": "tiktok"}), ("snapshot", {"platform": "myspace", "views": 1}),
                      ("snapshot", {"platform": "tiktok"}), ("snapshot", {"platform": "tiktok", "views": "lots"}),
                      ("snapshot", {"platform": "tiktok", "views": -1}), ("lead", {"platform": "tiktok", "via": "fax"}),
                      ("post", {"platform": "tiktok", "variant": "not a label!"})]:
        with pytest.raises(ValueError):
            ui.append_metrics(folder, kind, row)
    assert not (folder / "edit" / "metrics.json").exists()


def test_video_detail_exposes_metrics_and_publish(tmp_path, monkeypatch):
    folder = _reel(tmp_path, monkeypatch)
    (tmp_path / "index.md").write_text("- 2026-12-01 · receipts · idea\n")
    ui.append_metrics(folder, "snapshot", {"platform": "tiktok", "views": 5})
    (folder / "edit" / "publish.json").write_text(json.dumps({"cta_keyword": "RECEIPTS", "variants": {"A": {}}}))

    d = ui.video_detail(folder.name)

    assert d["metrics"]["snapshots"][0]["views"] == 5 and d["publish"]["variants"] == {"A": {}}
    assert d["has"]["metrics.json"] is True and d["has"]["publish.json"] is True


def test_templates_lists_folders_with_template_md_and_clean_plan_validates(tmp_path, monkeypatch):
    _funnel(tmp_path, monkeypatch)
    tdir = tmp_path / "templates"
    (tdir / "metaphor-turn").mkdir(parents=True)
    (tdir / "metaphor-turn" / "template.md").write_text("# metaphor-turn\n\n## Source\n")
    (tdir / "_work").mkdir()
    (tdir / "no-md").mkdir()
    monkeypatch.setattr(ui, "TEMPLATES_DIR", tdir)

    assert ui.templates() == [{"slug": "metaphor-turn", "title": "metaphor-turn"}]
    plan = ui.clean_plan({"idea": "x", "type": "explainer", "goal": "views", "template": "metaphor-turn"}, KINDS)
    assert plan["template"] == "metaphor-turn"
    assert ui.clean_plan({"idea": "x", "type": "explainer", "goal": "views"}, KINDS)["template"] == ""
    with pytest.raises(ValueError):
        ui.clean_plan({"idea": "x", "type": "explainer", "goal": "views", "template": "nope"}, KINDS)
    monkeypatch.setattr(ui, "TEMPLATES_DIR", tmp_path / "missing")
    assert ui.templates() == []


# -------- script verdicts (approve / reject, feedback/scripts.jsonl) ---------


VERDICT_SCRIPT = "# One rule: nothing I can't prove  ·  target 42 s\n\n## Say this (read to camera)\nMy website has one rule.\n"


def _scripted(tmp_path, monkeypatch, name="2026-12-20_proof"):
    _funnel(tmp_path, monkeypatch)
    monkeypatch.setattr(ui, "FEEDBACK_DIR", tmp_path / "feedback")
    monkeypatch.setattr(ui, "IDEAS_DIR", tmp_path / "ideas")
    folder = tmp_path / name
    folder.mkdir()
    (folder / "script.md").write_text(VERDICT_SCRIPT)
    ui.write_plan(folder, {"idea": "proof rule", "type": "opinion", "goal": "saves", "project": "kevara",
                           "series": "building", "hook": "My website has one rule.", "pillar": "judgment"})
    return folder


def _log_lines(tmp_path):
    path = tmp_path / "feedback" / "scripts.jsonl"
    return path.read_text().splitlines() if path.exists() else []


def test_set_verdict_approve_writes_verdict_file_and_one_log_line(tmp_path, monkeypatch):
    folder = _scripted(tmp_path, monkeypatch)

    v = ui.set_verdict(folder, "approved", "")

    saved = json.loads((folder / "edit" / "script_verdict.json").read_text())
    assert saved["verdict"] == "approved" and saved["reason"] == ""
    assert saved["script_sha"] == ui.script_sha(VERDICT_SCRIPT) and saved["title"] == "One rule: nothing I can't prove  ·  target 42 s"
    assert saved["at"] and v["stale"] is False
    rows = [json.loads(ln) for ln in _log_lines(tmp_path)]
    assert len(rows) == 1
    assert {k: rows[0][k] for k in ("folder", "verdict", "project", "series", "type", "goal", "hook", "pillar", "script_sha")} == {
        "folder": folder.name, "verdict": "approved", "project": "kevara", "series": "building", "type": "opinion",
        "goal": "saves", "hook": "My website has one rule.", "pillar": "judgment", "script_sha": ui.script_sha(VERDICT_SCRIPT)}


@pytest.mark.parametrize("reason", ["", "   ", "\n\t"])
def test_set_verdict_reject_needs_a_reason_and_writes_nothing(tmp_path, monkeypatch, reason):
    folder = _scripted(tmp_path, monkeypatch)

    with pytest.raises(ValueError, match="reason"):
        ui.set_verdict(folder, "rejected", reason)

    assert not (folder / "edit" / "script_verdict.json").exists() and _log_lines(tmp_path) == []


def test_set_verdict_rejects_bad_verdict_long_reason_and_missing_script(tmp_path, monkeypatch):
    folder = _scripted(tmp_path, monkeypatch)
    with pytest.raises(ValueError, match="verdict"):
        ui.set_verdict(folder, "maybe", "x")
    with pytest.raises(ValueError, match="characters"):
        ui.set_verdict(folder, "rejected", "x" * (ui.VERDICT_REASON_LIMIT + 1))
    (folder / "script.md").unlink()
    with pytest.raises(ValueError, match="script"):
        ui.set_verdict(folder, "approved", "")
    assert _log_lines(tmp_path) == []


def test_scripts_log_is_append_only_and_verdict_file_holds_the_latest(tmp_path, monkeypatch):
    folder = _scripted(tmp_path, monkeypatch)
    ui.set_verdict(folder, "approved", "")
    first = _log_lines(tmp_path)

    ui.set_verdict(folder, "rejected", "  The hook names nobody.  ")

    lines = _log_lines(tmp_path)
    assert len(lines) == 2 and lines[0] == first[0]
    assert json.loads(lines[1])["reason"] == "The hook names nobody."
    assert ui.read_verdict(folder)["verdict"] == "rejected"


def test_log_row_carries_the_reel_id_from_the_queue(tmp_path, monkeypatch):
    folder = _scripted(tmp_path, monkeypatch)
    _queue(tmp_path, monkeypatch, [{"id": "r40", "status": "started", "started_folder": folder.name}])

    ui.set_verdict(folder, "rejected", "too long")

    assert json.loads(_log_lines(tmp_path)[0])["reel"] == "r40"


def test_verdict_goes_stale_when_script_changes_and_detail_and_scan_show_it(tmp_path, monkeypatch):
    folder = _scripted(tmp_path, monkeypatch)
    (tmp_path / "index.md").write_text("- 2026-12-20 · proof · scripted\n")
    assert ui.read_verdict(folder) is None and ui.video_detail(folder.name)["script_verdict"] is None
    ui.set_verdict(folder, "rejected", "no proof shown")
    assert ui.video_detail(folder.name)["script_verdict"]["stale"] is False

    (folder / "script.md").write_text(VERDICT_SCRIPT + "One more line.\n")

    d = ui.video_detail(folder.name)
    assert d["script_verdict"]["stale"] is True and d["script_verdict"]["reason"] == "no proof shown"
    assert d["verdict"] == {"verdict": "rejected", "stale": True}
    assert next(v for v in ui.scan_videos() if v["folder"] == folder.name)["verdict"] == {"verdict": "rejected", "stale": True}


def test_read_verdict_ignores_broken_json(tmp_path, monkeypatch):
    folder = _scripted(tmp_path, monkeypatch)
    (folder / "edit" / "script_verdict.json").write_text("{nope")

    assert ui.read_verdict(folder) is None


def _post(port, path, body):
    import urllib.error
    import urllib.request
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


@pytest.fixture
def server(tmp_path, monkeypatch):
    import threading
    folder = _scripted(tmp_path, monkeypatch)
    srv = ui.ThreadingHTTPServer(("127.0.0.1", 0), ui.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1], folder
    srv.shutdown()
    srv.server_close()


def test_verdict_endpoint_approves_rejects_and_validates(server, tmp_path):
    port, folder = server

    assert _post(port, f"/api/verdict/{folder.name}", {"verdict": "approved"})[0] == 200
    status, out = _post(port, f"/api/verdict/{folder.name}", {"verdict": "rejected", "reason": "  "})
    assert status == 400 and "reason" in out["error"]
    status, out = _post(port, f"/api/verdict/{folder.name}", {"verdict": "rejected", "reason": "hook too slow"})
    assert status == 200 and out["verdict"]["verdict"] == "rejected" and out["verdict"]["stale"] is False
    for bad in ("../etc", "2026-01-01_missing"):
        status, out = _post(port, f"/api/verdict/{bad}", {"verdict": "approved"})
        assert status == 400 and out["error"]
    assert len(_log_lines(tmp_path)) == 2


@pytest.mark.parametrize("host,origin,ok", [
    ("127.0.0.1:8765", None, True),
    ("localhost:8765", "http://localhost:8765", True),
    ("127.0.0.1:8765", "http://127.0.0.1:8765", True),
    ("127.0.0.1:8765", "https://evil.example", False),
    ("evil.example:8765", None, False),
    ("127.0.0.1:9999", None, False),
    (None, None, False),
])
def test_is_local_request_blocks_other_sites_and_rebinding(host, origin, ok):
    assert ui.is_local_request(host, origin, 8765) is ok
