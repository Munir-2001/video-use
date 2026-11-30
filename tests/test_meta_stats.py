"""Unit tests for helpers/meta_stats.py: matching, metric mapping and the pull loop with a fake Graph."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))

import meta_stats as ms  # noqa: E402
import studio_ui as ui  # noqa: E402


def test_parse_env_ignores_comments_and_quotes():
    env = ms.parse_env('# c\nMETA_ACCESS_TOKEN="abc"\nMETA_PAGE_ID = 123\n\nbad line\n')
    assert env == {"META_ACCESS_TOKEN": "abc", "META_PAGE_ID": "123"}


def test_save_env_value_replaces_or_appends(tmp_path):
    p = tmp_path / ".env.meta"
    p.write_text("META_ACCESS_TOKEN=old\nMETA_APP_ID=1\n")
    ms.save_env_value(p, "META_ACCESS_TOKEN", "new")
    ms.save_env_value(p, "META_PAGE_ID", "9")
    assert p.read_text() == "META_ACCESS_TOKEN=new\nMETA_APP_ID=1\nMETA_PAGE_ID=9\n"


def test_match_media_prefers_recorded_post_then_keyword():
    media = [{"id": "1", "permalink": "https://www.instagram.com/reel/AbC123/", "caption": "Comment FRONTDESK and I'll DM", "timestamp": "2026-12-01"},
             {"id": "2", "permalink": "https://www.instagram.com/reel/XyZ/", "caption": "FRONTDESK again, newer", "timestamp": "2026-12-03"},
             {"id": "3", "permalink": "https://www.instagram.com/reel/Qq/", "caption": "frontdesky is not the word", "timestamp": "2026-12-04"}]
    # recorded by url (query string + www ignored) with a variant key
    posts = {"instagram:B": {"url": "https://instagram.com/reel/AbC123?igsh=1"}}
    assert ms.match_media(media, posts, "instagram", "FRONTDESK") == [("B", media[0])]
    # recorded by id
    assert ms.match_media(media, {"instagram": {"id": "2"}}, "instagram", "FRONTDESK") == [("", media[1])]
    # nothing recorded: newest caption with the whole-word keyword wins; "frontdesky" does not match
    assert ms.match_media(media, {}, "instagram", "FRONTDESK") == [("", media[1])]
    assert ms.match_media(media, {}, "instagram", "NOPE") == []
    # a facebook record does not match instagram media
    assert ms.match_media(media, {"facebook": {"id": "1"}}, "instagram", "") == []


def test_ig_and_fb_rows_map_metric_names_and_units():
    ig = ms.ig_row({"views": 1240, "reach": 1100, "likes": 61, "comments": 9, "saved": 18, "shares": 7,
                    "ig_reels_avg_watch_time": 14200, "follows": 5, "profile_visits": 23, "junk": "x"})
    assert ig == {"views": 1240, "reach": 1100, "likes": 61, "comments": 9, "saves": 18, "shares": 7, "avg_watch_s": 14.2,
                  "follows": 5, "profile_visits": 23}
    fb = ms.fb_row({"blue_reels_play_count": 300, "post_impressions_unique": 250, "post_video_avg_time_watched": 9000,
                    "post_video_likes_by_reaction_type": {"like": 4, "love": 1}, "post_video_social_actions": {"SHARE": 2, "COMMENT": 3}})
    assert fb == {"views": 300, "reach": 250, "avg_watch_s": 9.0, "likes": 5, "shares": 2, "comments": 3}
    assert ms.fb_row({"total_video_views": 10, "total_video_views_unique": 8, "total_video_avg_time_watched": 500}) == {"views": 10, "reach": 8, "avg_watch_s": 0.5}


def _fake_graph(calls):
    media = {"data": [{"id": "m1", "caption": "Your front desk misses calls. Comment FRONTDESK and I'll DM you the notes.",
                       "media_product_type": "REELS", "permalink": "https://www.instagram.com/reel/AbC/", "timestamp": "2026-12-02T10:00:00+0000",
                       "like_count": 3, "comments_count": 2}]}

    def graph(path, **params):
        calls.append(path)
        if path.endswith("/media"):
            return media
        if path == "m1/insights" and params["metric"].startswith("views"):
            return {"data": [{"name": "views", "values": [{"value": 410}]}, {"name": "reach", "total_value": {"value": 390}},
                             {"name": "saved", "values": [{"value": 9}]}, {"name": "shares", "values": [{"value": 2}]},
                             {"name": "ig_reels_avg_watch_time", "values": [{"value": 12500}]}]}
        if path == "m1/insights":
            raise ms.GraphError("profile_visits not supported")
        if path.endswith("/video_reels") or path.endswith("/videos"):
            return {"data": []}
        raise AssertionError(path)
    return graph


def test_pull_matches_by_keyword_records_post_and_one_snapshot_per_day(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "VIDEOS_DIR", tmp_path)
    folder = tmp_path / "2026-11-28_frontdesk"
    (folder / "edit").mkdir(parents=True)
    (folder / "edit" / "brief.json").write_text(json.dumps({"plan": {"cta_keyword": "FRONTDESK"}}))
    (tmp_path / "_schemas").mkdir()
    (tmp_path / "2026-11-29_other").mkdir()  # no brief, no keyword: skipped
    calls: list[str] = []
    graph = _fake_graph(calls)
    ids = {"ig_id": "ig1", "page_id": "pg1"}

    rows = ms.pull(graph, ids, tmp_path, days=30, log=lambda *_: None)

    assert rows == [{"folder": "2026-11-28_frontdesk", "platform": "instagram", "variant": "", "views": 410, "reach": 390,
                     "likes": 3, "comments": 2, "saves": 9, "shares": 2, "avg_watch_s": 12.5}]
    data = json.loads((folder / "edit" / "metrics.json").read_text())
    assert data["posts"]["instagram"]["url"] == "https://www.instagram.com/reel/AbC/" and data["posts"]["instagram"]["id"] == "m1"
    assert len(data["snapshots"]) == 1 and data["snapshots"][0]["views"] == 410

    # second run the same day: matched by the recorded id, no new snapshot
    again = ms.pull(graph, ids, tmp_path, days=30, log=lambda *_: None)
    assert again == [] and len(json.loads((folder / "edit" / "metrics.json").read_text())["snapshots"]) == 1
    # --force appends; --dry-run writes nothing
    assert len(ms.pull(graph, ids, tmp_path, force=True, log=lambda *_: None)) == 1
    assert len(json.loads((folder / "edit" / "metrics.json").read_text())["snapshots"]) == 2
    ms.pull(graph, ids, tmp_path, force=True, dry_run=True, log=lambda *_: None)
    assert len(json.loads((folder / "edit" / "metrics.json").read_text())["snapshots"]) == 2
