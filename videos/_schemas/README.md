# The contract between this repo and the Postiz side

Two files per reel, both inside `videos/<folder>/edit/`. This repo writes `publish.json`;
the Postiz side reads it, posts, and writes `metrics.json` back. `helpers/registry.py`
builds `videos/registry.json` (keyword → reel) from every brief and publish file, so a
comment or DM that says the keyword can be traced to the reel it came from.

Folders under `videos/` whose name starts with `_` are not reels; the studio skips them.

## edit/publish.json (written here, after the final render)
See `publish.example.json`. Written by the **publisher** agent ("publish videos/<folder>")
from `script.md`, the plan and the brand playbooks. One block per platform; a platform
missing from `platforms` means "do not post there". `cta_keyword` is unique across reels
(the registry refuses a duplicate); `deliverable` names the file the keyword sends by DM.
Every link carries `?src=<keyword>` so a bio-link click can be traced to the reel.
Instagram says "Comment WORD"; TikTok has no comment-to-DM, so it says "DM me WORD".

**Variants.** One folder is one build. When the three critic hooks were all recorded, the
editor writes `edit/variants/<X>/edl.json` for each extra opener and each renders to
`edit/final_<X>.mp4`; `variants` lists them with the hook as spoken. The variants share
the keyword and the deliverable, so the registry stays one keyword per folder.

## edit/metrics.json (written by the Postiz side, appended over time)
See `metrics.example.json`. Instagram and Facebook rows are pulled by `helpers/meta_stats.py`
(Meta Graph API, own accounts, token in `.env.meta`); TikTok rows, posts and leads are typed in the
studio's **Numbers** tab (`POST /api/metrics/<folder>`, kinds `post`, `snapshot`, `lead`). `posts` holds the id and URL
per platform once posted, keyed `platform` or `platform:VARIANT`. `snapshots` is
append-only: one row per platform (and variant) per pull, daily is enough, with the
numbers the platform shows. `leads` counts people who said the keyword, with no names or
handles stored here: `file_sent`, `call_booked` (the "which job first" call) and `joined`
(the programme) are the three steps of the funnel. The performance agent compares
variants inside a folder to say which opener won.

The performance agent reads all of these and writes `edit/outcome.md` per reel plus
dated lines in `LESSONS.md`.
