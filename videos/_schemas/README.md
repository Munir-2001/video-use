# The contract between this repo and the Postiz side

Two files per reel, both inside `videos/<folder>/edit/`. This repo writes `publish.json`;
the Postiz side reads it, posts, and writes `metrics.json` back. `helpers/registry.py`
builds `videos/registry.json` (keyword → reel) from every brief and publish file, so a
comment or DM that says the keyword can be traced to the reel it came from.

Folders under `videos/` whose name starts with `_` are not reels; the studio skips them.

## edit/publish.json (written here, after the final render)
See `publish.example.json`. One block per platform; a platform missing from `platforms`
means "do not post there". `cta_keyword` is unique across reels (the registry refuses a
duplicate). Every link carries `?src=<keyword>` so the room's join form knows the reel.

## edit/metrics.json (written by the Postiz side, appended over time)
See `metrics.example.json`. `posts` holds the id and URL per platform once posted.
`snapshots` is append-only: one row per platform per pull (daily is enough), with the
numbers the platform gives. `leads` counts people who said the keyword, with no names or
handles stored here (the Postiz side keeps those). `joined_room` is set when the person
joins the free community with the same `src`.

The performance agent reads all of these and writes `edit/outcome.md` per reel plus
dated lines in `LESSONS.md`.
