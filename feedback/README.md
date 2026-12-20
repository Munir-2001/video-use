# feedback/ — what I said about the work, kept where the agents read it

One file per kind of verdict, append-only. The studio writes the raw lines; the "learn from my reviews" command rolls them up; the agents read the roll-up and the newest lines before they write.

| file | what it is | written by | read by |
|---|---|---|---|
| `scripts.jsonl` | one line per script verdict from the Plan tab: `folder`, `reel` (queue id, e.g. r40), `pillar`, `project`, `series`, `type`, `goal`, `hook` (from `edit/brief.json` → `plan`), `verdict` (`approved` / `rejected`), `reason`, `script_sha` (sha256 of `script.md` when judged), `at`, `title`. Never rewritten, only appended; a second verdict on the same reel is a new line. | the studio (`POST /api/verdict/<folder>`) | writer, ideas, script_critic (last 30 lines); "learn from my reviews" (all of it) |
| `digest.md` | the repeated rejection reasons rolled up into patterns, with counts and the reels they came from, plus the STYLE.md lines proposed from them | "learn from my reviews" | writer, ideas, script_critic (before every script, plan or review) |

The latest verdict per reel also lives next to the script: `videos/<folder>/edit/script_verdict.json` (`verdict`, `reason`, `script_sha`, `at`, `title`). When `script.md` no longer hashes to `script_sha`, the verdict is **stale**: the script changed since I judged it, and the Plan tab says so. "rewrite the rejected scripts" rewrites every reel whose verdict is `rejected` and not stale.

Later kinds go here in the same shape when they are needed, not before: `ideas.jsonl` (keep / drop on queue rows), `edits.jsonl` (verdicts on a cut or a preview).
