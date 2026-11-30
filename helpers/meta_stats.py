"""Pull Instagram and Facebook numbers for every published reel into edit/metrics.json.

Free: Meta's Graph API on your own accounts, with the Meta app in development mode (no
review needed for the app's own admin). Nothing here decides anything: it reads what the
platforms report and appends one snapshot per reel, platform and day through
studio_ui.append_metrics (same validation as the Numbers tab).

    .venv/bin/python helpers/meta_stats.py --check          # token, page, IG account; exchanges a short token for a 60-day one
    .venv/bin/python helpers/meta_stats.py --dry-run        # show what would be appended
    .venv/bin/python helpers/meta_stats.py                  # append today's snapshots
    .venv/bin/python helpers/meta_stats.py --days 30 --folder 2026-11-28_frontdesk

Secrets live in `.env.meta` at the repo root (git-ignored), never in chat:
    META_ACCESS_TOKEN=...      # from Graph API Explorer: your app, "User token", the permissions below
    META_APP_ID=...            # optional, with the secret: --check turns a 1-hour token into a 60-day one
    META_APP_SECRET=...
    META_PAGE_ID=...           # optional: discovered from /me/accounts when missing
    META_IG_USER_ID=...        # optional: discovered from the page when missing
    META_GRAPH_VERSION=        # optional, e.g. v23.0; empty = the API's default version
Permissions to tick in the Explorer: pages_show_list, pages_read_engagement, read_insights,
instagram_basic, instagram_manage_insights, business_management.

A reel is matched to a platform post by the URL or id recorded in metrics.json (Numbers tab
or a previous run), or, failing that, by its keyword in the caption (the publisher puts it
there). TikTok is not pulled: its stats need the video.list scope the app does not hold.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_ui  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
ENV_PATH = REPO / ".env.meta"
GRAPH = "https://graph.facebook.com"
IG_METRICS_REEL = ("views", "reach", "likes", "comments", "saved", "shares", "ig_reels_avg_watch_time")
IG_METRICS_FEED = ("views", "reach", "likes", "comments", "saved", "shares")
IG_METRICS_EXTRA = ("profile_visits", "follows")  # not every media type returns them; tolerated
FB_METRICS_REEL = ("blue_reels_play_count", "post_impressions_unique", "post_video_avg_time_watched",
                   "post_video_social_actions", "post_video_likes_by_reaction_type")
FB_METRICS_VIDEO = ("total_video_views", "total_video_views_unique", "total_video_avg_time_watched")
SHORTCODE = re.compile(r"instagram\.com/(?:reel|reels|p)/([A-Za-z0-9_-]+)")


# ---------- env ----------
def parse_env(text: str) -> dict:
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def load_env(path: Path = ENV_PATH) -> dict:
    if not path.exists():
        raise SystemExit(f"{path.name} missing. Copy .env.meta.example to {path.name} and paste the token there (never in chat).")
    env = parse_env(path.read_text())
    if not env.get("META_ACCESS_TOKEN"):
        raise SystemExit("META_ACCESS_TOKEN is empty in .env.meta")
    return env


def save_env_value(path: Path, key: str, value: str) -> None:
    lines = path.read_text().splitlines() if path.exists() else []
    done = False
    out = []
    for line in lines:
        if line.split("=", 1)[0].strip() == key:
            out.append(f"{key}={value}")
            done = True
        else:
            out.append(line)
    if not done:
        out.append(f"{key}={value}")
    path.write_text("\n".join(out) + "\n")


# ---------- graph ----------
class GraphError(RuntimeError):
    pass


def make_graph(token: str, version: str = ""):
    """Return graph(path, **params) -> dict. One place for the token and the version prefix."""
    base = f"{GRAPH}/{version.strip('/')}" if version else GRAPH

    def graph(path: str, **params) -> dict:
        query = urllib.parse.urlencode({**params, "access_token": token})
        url = f"{base}/{path.lstrip('/')}?{query}"
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310 (fixed host)
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            body = exc.read().decode(errors="replace")
            try:
                msg = json.loads(body).get("error", {}).get("message", body)
            except ValueError:
                msg = body
            raise GraphError(f"{path}: {msg}") from None
    return graph


def paged(graph, path: str, **params) -> list[dict]:
    """Follow `paging.next` until done (max 20 pages)."""
    out, page, data = [], 0, graph(path, **params)
    while True:
        out.extend(data.get("data", []))
        nxt = (data.get("paging") or {}).get("next")
        page += 1
        if not nxt or page >= 20:
            return out
        with urllib.request.urlopen(nxt, timeout=30) as resp:  # noqa: S310
            data = json.loads(resp.read().decode())


def exchange_long_lived(graph, app_id: str, app_secret: str, token: str) -> str:
    data = graph("oauth/access_token", grant_type="fb_exchange_token", client_id=app_id, client_secret=app_secret,
                 fb_exchange_token=token)
    return str(data.get("access_token") or "")


def discover(graph, env: dict) -> dict:
    """Page id + IG business account id, from env or /me/accounts."""
    me = graph("me", fields="id,name")
    page_id, ig_id, page_name, ig_name = env.get("META_PAGE_ID", ""), env.get("META_IG_USER_ID", ""), "", ""
    pages = paged(graph, "me/accounts", fields="id,name,instagram_business_account{id,username}")
    for p in pages:
        if page_id and p.get("id") != page_id:
            continue
        page_id, page_name = p.get("id", ""), p.get("name", "")
        ig = p.get("instagram_business_account") or {}
        if ig.get("id") and not ig_id:
            ig_id, ig_name = ig["id"], ig.get("username", "")
        if ig_id:
            break
    return {"user": me.get("name", ""), "page_id": page_id, "page_name": page_name, "ig_id": ig_id, "ig_name": ig_name,
            "pages": [p.get("name", "") for p in pages]}


# ---------- matching ----------
def norm_url(url: str) -> str:
    url = str(url or "").split("?", 1)[0].split("#", 1)[0].rstrip("/").lower()
    return url.replace("https://www.", "https://").replace("http://", "https://")


def shortcode(url: str) -> str:
    m = SHORTCODE.search(str(url or ""))
    return m.group(1) if m else ""


def keyword_in(text: str, keyword: str) -> bool:
    return bool(keyword) and re.search(rf"(?<![A-Za-z0-9]){re.escape(keyword)}(?![A-Za-z0-9])", text or "", re.I) is not None


def match_media(media: list[dict], posts: dict, platform: str, keyword: str) -> list[tuple[str, dict]]:
    """[(variant, media)] for one reel: recorded posts first (url or id), then the keyword in the caption."""
    found: list[tuple[str, dict]] = []
    recorded = {k: v for k, v in posts.items() if k == platform or k.startswith(platform + ":")}
    for key, post in recorded.items():
        variant = key.split(":", 1)[1] if ":" in key else str(post.get("variant", "") or "")
        for m in media:
            same_id = post.get("id") and str(post["id"]) == str(m.get("id"))
            same_url = post.get("url") and (norm_url(post["url"]) == norm_url(m.get("permalink") or m.get("permalink_url") or "")
                                            or (shortcode(post["url"]) and shortcode(post["url"]) == shortcode(m.get("permalink") or "")))
            if same_id or same_url:
                found.append((variant, m))
                break
    if found:
        return found
    hits = [m for m in media if keyword_in(m.get("caption") or m.get("description") or "", keyword)]
    hits.sort(key=lambda m: str(m.get("timestamp") or m.get("updated_time") or ""), reverse=True)
    return [("", hits[0])] if hits else []


# ---------- rows ----------
def _insight_values(data: dict) -> dict:
    """{metric: value} from a /insights response (total_value or the last values[] entry)."""
    out = {}
    for item in data.get("data", []):
        name = item.get("name")
        if "total_value" in item:
            out[name] = item["total_value"].get("value")
        elif item.get("values"):
            out[name] = item["values"][-1].get("value")
    return out


def ig_row(values: dict) -> dict:
    row = {}
    for src, dst in (("views", "views"), ("reach", "reach"), ("likes", "likes"), ("comments", "comments"),
                     ("saved", "saves"), ("shares", "shares"), ("profile_visits", "profile_visits"), ("follows", "follows")):
        if isinstance(values.get(src), (int, float)):
            row[dst] = values[src]
    if isinstance(values.get("ig_reels_avg_watch_time"), (int, float)):
        row["avg_watch_s"] = round(values["ig_reels_avg_watch_time"] / 1000, 2)
    return row


def fb_row(values: dict) -> dict:
    row = {}
    views = values.get("blue_reels_play_count", values.get("total_video_views"))
    reach = values.get("post_impressions_unique", values.get("total_video_views_unique"))
    avg = values.get("post_video_avg_time_watched", values.get("total_video_avg_time_watched"))
    if isinstance(views, (int, float)):
        row["views"] = views
    if isinstance(reach, (int, float)):
        row["reach"] = reach
    if isinstance(avg, (int, float)):
        row["avg_watch_s"] = round(avg / 1000, 2)
    likes = values.get("post_video_likes_by_reaction_type")
    if isinstance(likes, dict):
        row["likes"] = sum(v for v in likes.values() if isinstance(v, (int, float)))
    actions = values.get("post_video_social_actions")
    if isinstance(actions, dict):
        if isinstance(actions.get("SHARE"), (int, float)):
            row["shares"] = actions["SHARE"]
        if isinstance(actions.get("COMMENT"), (int, float)):
            row["comments"] = actions["COMMENT"]
    return row


def fetch_ig_media(graph, ig_id: str, since: datetime) -> list[dict]:
    media = paged(graph, f"{ig_id}/media", fields="id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count", limit=50)
    return [m for m in media if str(m.get("timestamp", ""))[:10] >= since.strftime("%Y-%m-%d")]


def fetch_ig_values(graph, m: dict) -> dict:
    reel = m.get("media_product_type") == "REELS"
    values = _insight_values(graph(f"{m['id']}/insights", metric=",".join(IG_METRICS_REEL if reel else IG_METRICS_FEED)))
    try:
        values.update(_insight_values(graph(f"{m['id']}/insights", metric=",".join(IG_METRICS_EXTRA))))
    except GraphError:
        pass
    if "likes" not in values and isinstance(m.get("like_count"), int):
        values["likes"] = m["like_count"]
    if "comments" not in values and isinstance(m.get("comments_count"), int):
        values["comments"] = m["comments_count"]
    return values


def fetch_fb_videos(graph, page_id: str, since: datetime) -> list[dict]:
    out = []
    for edge in ("video_reels", "videos"):
        try:
            items = paged(graph, f"{page_id}/{edge}", fields="id,description,permalink_url,updated_time", limit=50)
        except GraphError:
            continue
        for v in items:
            if str(v.get("updated_time", ""))[:10] >= since.strftime("%Y-%m-%d") and v.get("id") not in {o.get("id") for o in out}:
                v["permalink"] = "https://www.facebook.com" + v["permalink_url"] if str(v.get("permalink_url", "")).startswith("/") else v.get("permalink_url", "")
                out.append(v)
    return out


def fetch_fb_values(graph, v: dict) -> dict:
    for metrics in (FB_METRICS_REEL, FB_METRICS_VIDEO):
        try:
            values = _insight_values(graph(f"{v['id']}/video_insights", metric=",".join(metrics)))
            if values:
                return values
        except GraphError:
            continue
    return {}


# ---------- pull ----------
def snapshot_exists(data: dict, platform: str, variant: str, day: str) -> bool:
    return any(s.get("platform") == platform and str(s.get("variant", "") or "") == variant and str(s.get("at", ""))[:10] == day
               for s in data.get("snapshots", []))


def pull(graph, ids: dict, videos_dir: Path, days: int = 60, only: str | None = None, dry_run: bool = False,
         force: bool = False, log=print) -> list[dict]:
    """Append one snapshot per reel, platform and day. Returns the rows appended (or that would be)."""
    since = datetime.now(timezone.utc) - timedelta(days=days)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    ig_media = fetch_ig_media(graph, ids["ig_id"], since) if ids.get("ig_id") else []
    fb_videos = fetch_fb_videos(graph, ids["page_id"], since) if ids.get("page_id") else []
    log(f"instagram: {len(ig_media)} posts since {since:%Y-%m-%d} · facebook: {len(fb_videos)} videos")
    appended = []
    for folder in sorted(p for p in videos_dir.iterdir() if p.is_dir() and not p.name.startswith("_")):
        if only and folder.name != only:
            continue
        data = studio_ui.read_metrics(folder)
        keyword = data.get("cta_keyword", "")
        if not keyword and not data["posts"]:
            continue
        for platform, items, fetch_values, to_row in (("instagram", ig_media, fetch_ig_values, ig_row),
                                                      ("facebook", fb_videos, fetch_fb_values, fb_row)):
            for variant, m in match_media(items, data["posts"], platform, keyword):
                key = f"{platform}:{variant}" if variant else platform
                if key not in data["posts"]:
                    post = {"platform": platform, "variant": variant, "id": m.get("id", ""), "url": m.get("permalink", ""),
                            "at": m.get("timestamp") or m.get("updated_time") or ""}
                    log(f"  {folder.name} · {key}: matched by keyword {keyword} → {post['url']}")
                    if not dry_run:
                        data = studio_ui.append_metrics(folder, "post", post)
                if snapshot_exists(data, platform, variant, today) and not force:
                    log(f"  {folder.name} · {key}: already has a snapshot for {today}")
                    continue
                row = {"platform": platform, "variant": variant, **to_row(fetch_values(graph, m))}
                if len(row) <= 2:
                    log(f"  {folder.name} · {key}: no numbers returned")
                    continue
                appended.append({"folder": folder.name, **row})
                log(f"  {folder.name} · {key}: " + ", ".join(f"{k} {v}" for k, v in row.items() if k not in ("platform", "variant")))
                if not dry_run:
                    data = studio_ui.append_metrics(folder, "snapshot", row)
    return appended


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Pull Instagram + Facebook numbers into edit/metrics.json")
    ap.add_argument("--check", action="store_true", help="validate the token, find the page and IG account, exchange a short token")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="append even if today's snapshot exists")
    ap.add_argument("--days", type=int, default=60, help="how far back to look for posts")
    ap.add_argument("--folder", help="one reel folder only")
    ap.add_argument("--videos", type=Path, default=studio_ui.VIDEOS_DIR)
    args = ap.parse_args(argv)
    env = load_env()
    graph = make_graph(env["META_ACCESS_TOKEN"], env.get("META_GRAPH_VERSION", ""))
    try:
        if args.check:
            dbg = graph("debug_token", input_token=env["META_ACCESS_TOKEN"]).get("data", {})
            expires = dbg.get("expires_at") or 0
            hours = (expires - datetime.now(timezone.utc).timestamp()) / 3600 if expires else None
            print(f"token: valid={dbg.get('is_valid')} scopes={','.join(dbg.get('scopes', []))} expires_in_h={round(hours) if hours is not None else 'never'}")
            if hours is not None and hours < 48 and env.get("META_APP_ID") and env.get("META_APP_SECRET"):
                new = exchange_long_lived(graph, env["META_APP_ID"], env["META_APP_SECRET"], env["META_ACCESS_TOKEN"])
                if new:
                    save_env_value(ENV_PATH, "META_ACCESS_TOKEN", new)
                    graph = make_graph(new, env.get("META_GRAPH_VERSION", ""))
                    print("token: exchanged for a 60-day token and saved to .env.meta")
            ids = discover(graph, env)
            print(f"user: {ids['user']} · pages: {ids['pages']} · page_id: {ids['page_id']} ({ids['page_name']}) · ig: {ids['ig_id']} (@{ids['ig_name']})")
            for k, v in (("META_PAGE_ID", ids["page_id"]), ("META_IG_USER_ID", ids["ig_id"])):
                if v and not env.get(k):
                    save_env_value(ENV_PATH, k, v)
                    print(f"saved {k} to .env.meta")
            if not ids["ig_id"]:
                print("no Instagram business account linked to a page you manage: link it in the Page settings → Linked accounts", file=sys.stderr)
                return 1
            return 0
        ids = discover(graph, env)
        rows = pull(graph, ids, args.videos, days=args.days, only=args.folder, dry_run=args.dry_run, force=args.force)
        print(f"{'would append' if args.dry_run else 'appended'} {len(rows)} snapshot(s)")
        return 0
    except GraphError as exc:
        print(f"graph error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
