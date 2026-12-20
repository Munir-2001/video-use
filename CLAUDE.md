# Video studio (fork of browser-use/video-use)

Conversation-driven video editing, everything local and free. No paid APIs, ever.

## Read every session
- `STYLE.md` — my rules, one per line. Non-negotiable.
- `SKILL.md` — the editing process, hard rules, EDL format, and the "Studio additions" orchestration section.
- `brand/style.json` — fonts, colors, handle, caption style, PiP sizes, vocabulary fix-list.
- `LESSONS.md` — what worked and failed, one dated line each with evidence. Agents read it; the performance agent and I append to it.

## Read only when needed
- `HOW_IT_WORKS.md` — one video through the system. Read when asked "where are we?" or when lost.
- `DECISIONS.md` — why things are the way they are. Read before changing any tool, helper, agent or folder.
- `ROADMAP.md` — my review feedback as a list with status. Read before a new reel and after any review.
- `cards/` — style/motion/caption/sound cards. Read when planning graphics or matching a style. `cards/_inbox/` is raw drops; never read it except via "process the inbox".
- `templates/` — whole-video shapes (beats, timing, visual grammar, captions, sound, what to swap), one folder each with the reference frames; `templates/index.md` lists them. The plan names one (`plan.template`); the writer, planner and critic follow it. Max 12. `templates/_work/` is scratch, never read.
- `examples/` — approved EDLs. Read only when writing a new EDL.
- `studio/` — the local dashboard (HTML/JS/CSS) served by `helpers/studio_ui.py`. Read only when changing the UI.
- `helpers/` — the scripts. Run with `.venv/bin/python helpers/<name>.py` after `source .envrc.studio` (libass ffmpeg on PATH, telemetry off).
- `.agents/skills/hyperframes*` — read inside the motion agent only.
- `/Users/munirabbasi/Desktop/munirabbasibrand/brand/` — positioning, pillars (series + reel rules + funnel), voice, proof. The writer reads it before every script; read it yourself before proposing reel ideas or CTAs. Edit it only when I change the positioning in chat.

## Never
- Never scan `videos/` or open raw clips unprompted. Inventory only the folder named in the command.
- Never call a paid API (HeyGen, ElevenLabs, any cloud model). Stop and say so if something needs one.
- Never edit upstream files except: `helpers/transcribe.py`, `helpers/render.py` (.ass only), `install.md`, `SKILL.md` (studio section), `.env.example`, `.gitignore`.

## Layout
- `videos/YYYY-MM-DD_slug/` raw clips at top level, `edit/` inside (upstream layout). `videos/index.md` one line per video.
- `videos/<folder>/deliverable/` the file(s) the keyword sends by DM (prompt, sheet, checklist), built and tested before the reel is recorded; `videos/<folder>/demo/` the made-up data the build runs on (never real client data; `_run*` scratch is ignored).
- `videos/<folder>/assets/` screenshots/recordings the script asked for (real screens in the windows, camera moves on the named thing); `assets/manifest.json` maps script beat → file (written by the studio's Plan tab).
- `videos/<folder>/edit/brief.json` → `plan` block from the studio's New-reel funnel (idea, type, goal, audience, offer, cta_keyword, links, notes). `brand/reel_kinds.json` defines the types and goals and what the writer and planner do with each; edit it there, never in the UI or an agent file.
- `videos/_schemas/` the contract with the Postiz side (`publish.json` written here after the final render; `metrics.json` written back by Postiz, snapshots + leads, no names). `videos/registry.json` keyword → reel, built by `helpers/registry.py` (a keyword is unique per reel; duplicates fail `--check`). Folders under `videos/` starting with `_` are not reels.
- `ideas/queue.json` the reel queue (ideas agent writes, studio reads; `status` queued | started | dropped, `started_folder`; `slot` reach | build | series; `project` a slug from the brand repo's `brand/projects.md`, the only source of builds; `deliverable` the file the keyword sends); `ideas/<date>_<slug>.md` the readable plan. `videos/<folder>/edit/outcome.md` what worked and failed for that reel after publishing; `edit/metrics.json` numbers written by the Postiz side; `edit/publish.json` caption/hashtags/keyword for it.
- `videos/<folder>/voice/` separate recordings + `edit/brief.json` (mode voiceover | commentary | clips, offset, notes). Voiceover: cut the voice, clips are footage, `helpers/voiceover.py build`. Commentary: clip keeps its sound, voice rides on top.
- `montage/` the **Montage lane**: fast-cut photo/clip edits in a vibe. A separate product: its own `README.md` (contract, schemas, commands, agents), `STYLE.md`, `kinds.json`, `vibes/`, `samples/`, `tools/`, `tests/`, `projects/<date>_<slug>/`. Read `montage/README.md` before any montage work; never mix montage files with `videos/`, `templates/`, `cards/` or `brand/`. Output is silent (I add music in Instagram).
- `brand/` style.json, `motion.md` (how things move: build / hold / change / exit; read by planner, motion, designer, critic), `fonts/`, `sfx/` (palette in its README), `music/`.
- `cards/` max 12 cards; `cards/_inbox/` drops + `links.md`.
- `examples/` max 10 approved EDLs, one-line note each in `examples/index.md`.
- `feedback/` my verdicts, append-only, read by the agents (`README.md` says who writes and reads what). `scripts.jsonl` one line per script Approve / Reject from the Plan tab (reject needs a reason); `digest.md` the patterns "learn from my reviews" rolls up. The latest verdict per reel is `videos/<folder>/edit/script_verdict.json` (stale when `script.md` changed since). Writer, ideas and script_critic read the digest and the last 30 lines before they write.

## Sub-agents (`.claude/agents/`)
| agent | model | does |
|---|---|---|
| writer | opus | writes `videos/<folder>/script.md` before I record: hook, named beats → cards, CTA, recording notes |
| editor | sonnet | picks takes, writes EDL ranges from takes_packed.md |
| planner | opus | decides layout per stretch, writes edit/scenes.json |
| motion | sonnet | builds one animation slot (HyperFrames or PIL+ffmpeg), parallel per slot |
| captions | sonnet | word-synced .ass captions, applied last |
| sound | sonnet | sfx placement + music duck + loudnorm, writes edit/sound.json |
| designer | opus | turns cards/_inbox drops into brand cards |
| critic | opus | final QC, roasts, ranks fixes |
| proofreader | haiku | proposes word-for-word transcript fixes the vocabulary missed |
| ideas | opus | drafts the reel queue from `projects.md` (real projects only, never an invented build), the brand pillars, the research, LESSONS.md and any metrics: `ideas/<date>_<slug>.md` + `ideas/queue.json`; the studio starts a reel from a queued idea with one click |
| performance | sonnet | learns from the numbers: reads every `edit/metrics.json`, writes `edit/outcome.md` per reel, appends evidence-backed lines to `LESSONS.md`, writes the weekly note + re-weight block the ideas agent reads |
| script_critic | opus | pre-record audit of `script.md` against the brand rules and the hook research; writes `edit/script_review.md` + `.json` with three hooks the Plan tab shows for picking |
| publisher | sonnet | after the final render: writes `edit/publish.json` (per-platform captions, hashtags, first comment, the keyword and the file it sends, the variants) from the script, the plan and the brand playbooks; runs the registry check |
Sub-agents never ask questions; they pick the obvious option and say so.
**Claude edits; helpers only execute.** Every creative decision (cuts, layouts, beats, cue grouping, effects, music placement) is made by an agent and written to a JSON/MD the helper consumes (`edl.json`, `scenes.json`, `captions_plan.json`, `sound.json`, `brief.json`). A helper never chooses; if a helper has to guess, that is a bug: give the agent a knob instead.

## Standing commands
- **"plan the week"** — performance agent first (metrics → `edit/outcome.md`, `LESSONS.md`, the weekly note with a re-weight block), then the ideas agent re-weights the queue from it. Weekly, never 30/60/90.
- **"plan ideas"** (or "plan 30 reels") — ideas agent reads the brand pillars, the research, `LESSONS.md`, `ideas/queue.json` and any `edit/metrics.json`, writes the dated plan and the queue. In the studio library, **Start** on a queued idea creates the reel folder with the plan filled in (same as the wizard), then "write a script for videos/<folder>".
- **"write a script for videos/<folder>"** (or "for <topic>") — writer agent reads `edit/brief.json` → `plan` (from the studio's New-reel wizard) or the topic from chat, writes `script.md` (hook, beats mapped to cards, assets to capture, CTA, recording notes) and sets the index line to `scripted`. I drop the screens on the Plan tab, record from it, upload the take, then "edit videos/<folder>".
- **"review the script for videos/<folder>"** — script_critic agent audits `script.md` (hook names one person type, reason to stay past 3 s, a change every 5–8 s, type/goal contract, CTA = keyword → one named file, proof boundary, banned phrases) and writes `edit/script_review.md` + `script_review.json` with three hook variants. I pick one on the Plan tab (→ `plan.hook_choice` in `brief.json`), then **"apply the review for videos/<folder>"** — the writer rewrites `script.md` with the chosen hook and the fixes. Review again until RECORD, then capture assets and record.
- **"edit videos/<folder>"** — inventory → pre-scan → converse → strategy → WAIT for my yes → editor → planner → motion (parallel) + captions + sound → render → critic → fix loop (max 3) → preview. If the other two critic hooks were recorded, the editor also writes `edit/variants/<X>/edl.json` and each renders to `edit/final_<X>.mp4` (same cut, different opener).
- **"publish videos/<folder>"** — publisher agent writes `edit/publish.json` and refreshes `videos/registry.json`. I post from Postiz. Numbers: **"pull the numbers"** = `.venv/bin/python helpers/meta_stats.py` appends today's Instagram and Facebook snapshot per reel (Meta Graph API on my own accounts, token in `.env.meta`, never in chat; `--check` first). TikTok, leads and anything the API does not give go into the studio's **Numbers** tab (posts, snapshots, leads with file sent / call booked / joined) → `edit/metrics.json`.
- **"apply my notes"** — read `edit/feedback.json` or my message; update EDL/scenes; re-render only changed scenes; critic again.
- **"process the inbox"** — run the designer agent on `cards/_inbox/`.
- **"make a template from <url>"** — download the public reel with yt-dlp (no login, no cookies) into `templates/_work/`, pull frames with ffmpeg (2 fps sheet of the whole, 4 fps sheet of the hook), transcribe locally, then write `templates/<slug>/template.md` (Source · Shape · Beats · Visual grammar · Captions · Sound · Swap for us · Cards it uses · Engine notes) and add the index line. Patterns only, never assets. Pick it in the wizard (Type step) or set `template` on a queue row.
- **"learn from my reviews"** — read every `edit/feedback.json` and all of `feedback/scripts.jsonl`, group repeated rejection reasons into patterns and write them to `feedback/digest.md` (count, reels, last seen); propose dated STYLE.md lines from repeated notes or "make this a rule"; apply only what I approve.
- **"rewrite the rejected scripts"** — writer agent rewrites every reel whose `edit/script_verdict.json` is `rejected` and not stale (the script has not changed since), applying the reason, and lists what changed under Assumptions. I judge the new version on the Plan tab (Approve, or Reject with a reason).
- **"make a montage for montage/projects/<folder>"**, **"learn a vibe from <file|url>"** — the Montage lane; steps and agents (montage_curator, montage_editor, montage_critic, montage_vibe) in `montage/README.md`.
- **"where are we?"** — HOW_IT_WORKS.md in 5 lines, last 3 DECISIONS entries, status of every video from `videos/index.md`.
- **"open the studio"** — `.venv/bin/python helpers/studio_ui.py` → http://127.0.0.1:8765 (New-reel wizard: idea → type → goal → audience → review; per-reel Plan tab with the script, the assets checklist and drop zones; library, timeline, cards, rules, decisions; notes saved to `edit/feedback.json`). The studio only writes files; the agents run from chat.
- Any change to tools, helpers, agents, folders or workflow: DECISIONS.md entry + HOW_IT_WORKS.md update in the same commit.
- Commit with clear messages. Never push unless told.
