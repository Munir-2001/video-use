"""keyword → reel registry (helpers/registry.py)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "helpers"))
import registry  # noqa: E402


def _reel(root, name, keyword=None, publish=None, metrics=None, **plan):
    edit = root / name / "edit"
    edit.mkdir(parents=True)
    if keyword is not None or plan:
        (edit / "brief.json").write_text(json.dumps({"plan": {"cta_keyword": keyword, **plan}}))
    if publish is not None:
        (edit / "publish.json").write_text(json.dumps(publish))
    if metrics is not None:
        (edit / "metrics.json").write_text(json.dumps(metrics))


def test_registry_maps_keywords_skips_underscore_folders_and_flags_duplicates(tmp_path):
    _reel(tmp_path, "2026-11-28_frontdesk", "frontdesk", job="phone", series="build_your_own", hook_mode="person",
          metrics={"posts": {"tiktok": {"id": "1"}}})
    _reel(tmp_path, "2026-11-29_redact", None, publish={"cta_keyword": "REDACT"})
    _reel(tmp_path, "2026-11-30_dupe", "FRONTDESK")
    _reel(tmp_path, "2026-12-01_nokeyword", job="inbox")
    _reel(tmp_path, "_schemas", "SCHEMA")
    (tmp_path / "2026-12-02_broken" / "edit").mkdir(parents=True)
    (tmp_path / "2026-12-02_broken" / "edit" / "brief.json").write_text("{nope")

    reg = registry.write_registry(tmp_path)

    assert set(reg["keywords"]) == {"FRONTDESK", "REDACT"}
    fd = reg["keywords"]["FRONTDESK"]
    assert fd["folder"] == "2026-11-28_frontdesk" and fd["job"] == "phone" and fd["posts"] == {"tiktok": {"id": "1"}}
    assert fd["published"] is False and reg["keywords"]["REDACT"]["published"] is True
    assert reg["duplicates"] == [{"keyword": "FRONTDESK", "folders": ["2026-11-28_frontdesk", "2026-11-30_dupe"]}]
    assert json.loads((tmp_path / "registry.json").read_text())["keywords"]["REDACT"]["folder"] == "2026-11-29_redact"


def test_cli_check_exits_nonzero_on_duplicates_and_writes_nothing(tmp_path, capsys):
    _reel(tmp_path, "2026-11-28_a", "X")
    _reel(tmp_path, "2026-11-29_b", "x")

    assert registry.main(["--videos", str(tmp_path), "--check"]) == 1
    assert "DUPLICATE keyword X" in capsys.readouterr().err
    assert not (tmp_path / "registry.json").exists()
    assert registry.main(["--videos", str(tmp_path)]) == 1 and (tmp_path / "registry.json").exists()


def test_waitlist_keyword_can_be_shared_but_not_mixed_with_a_file_keyword(tmp_path):
    _reel(tmp_path, "2026-12-20_a", keyword="LEDGER", cta_kind="waitlist")
    _reel(tmp_path, "2026-12-20_b", keyword="ledger", cta_kind="waitlist")
    _reel(tmp_path, "2026-12-20_c", keyword="LEDGER")
    reg = registry.build_registry(tmp_path)
    assert reg["keywords"]["LEDGER"]["waitlist"] is True
    assert reg["keywords"]["LEDGER"]["folders"] == ["2026-12-20_a", "2026-12-20_b"]
    assert reg["duplicates"] == [{"keyword": "LEDGER", "folders": ["2026-12-20_a", "2026-12-20_c"]}]
