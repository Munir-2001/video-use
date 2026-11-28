# HOW_IT_WORKS.md — one video, start to finish

| # | I say / it does | File produced |
|---|---|---|
| 0a | **Studio → “＋ New reel”**: idea → type (explainer / list / screen demo / opinion / story) → goal (views / follows / comments / clicks / saves) → audience + offer → review. Creates the folder and the `plan` block; the library shows it as `idea`. | `videos/<date>_<slug>/edit/brief.json` (`plan`), `videos/index.md` line |
| 0b | **"write a script for videos/<folder>"** — the **writer** reads the plan, `brand/reel_kinds.json` and the brand repo (`munirabbasibrand/brand/`: positioning, pillars, voice, proof) (what each type and goal means for the hook, rhythm, length and CTA) and writes `script.md`: a hook, named beats (each one maps to a card and a layout), the CTA, recording notes, and the **assets to capture** (screenshots/recordings, one per beat). Natural spoken sentences, never fragments. Index line → `scripted`. | `script.md` |
| 0b2 | **"review the script for videos/<folder>"** — the **script_critic** audits the script before anything is filmed (hook, reason to stay, pattern changes, type/goal contract, CTA → free room, proof boundary, banned phrases) and writes three hook variants. The Plan tab shows the verdict, the fixes and the hooks; I pick one (`plan.hook_choice`) and say **"apply the review for videos/<folder>"**: the writer rewrites the script with it. Loop until RECORD. | `edit/script_review.md`, `edit/script_review.json`, `edit/brief.json` (`plan.hook_choice`) |
| 0c | **Studio → Plan tab**: the script and the assets checklist; I drop each screen on its row (status `assets` when complete). The planner uses them as real screens with camera moves. | `assets/<file>`, `assets/manifest.json` |
| 1 | I drop clips into `videos/2026-11-16_first-reel/` and add a line to `videos/index.md` (status: `raw`). | — |
| 1a | A laptop (16:9) clip for a reel is reframed first: `reframe.py --to vertical --x <face>` crops a 9:16 column around my face (soft above 1.5x upscale, the helper warns). | `<clip>_vertical.mp4` |
| 1b | Or upload from the studio (“New video”): clips land at the folder top level, recordings in `voice/`, and `edit/brief.json` records the mode (voiceover / commentary / clips), the offset and my notes. | `edit/brief.json`, `videos/index.md` line |
| 2 | **"edit videos/2026-11-16_first-reel"** — inventory: ffprobe each clip, `transcribe_batch.py`, `pack_transcripts.py`, `fix_transcript.py` (vocabulary), **proofreader** (Haiku) → `fix_transcript.py --proposals`. | `edit/transcripts/*.json` (fixed; raw copy in `transcripts/raw/`), `edit/takes_packed.md`, `edit/proofread.json` |
| 3 | Pre-scan: slips, repeats, must-avoid phrasings listed. Then it describes what it sees and asks 2–4 questions shaped by the footage. | — |
| 4 | Strategy in 4–8 sentences. **It waits. I say "yes" (or change it).** | — |
| 5 | **editor** picks takes and cut ranges from `takes_packed.md`. | `edit/edl.json` |
| 6 | **planner** decides what is on screen per stretch, which motion card each graphic uses, and the beats (spoken words) on which each graphic builds and changes (`brand/motion.md`). | `edit/scenes.json` |
| 6b | Voice files? `voiceover.py transcribe` ran at inventory; in **voiceover** mode the editor cut the voice and the planner put `footage` under every stretch, so `voiceover.py build` renders the footage track under the cut voice. | `edit/voice_master.mp4`, `edit/edl_master.json` |
| 7 | **motion** ×N in parallel (one per slot) + **captions** + **sound** run together. | `edit/animations/slot_<id>/render.*` + `reasoning.md`, `edit/master.ass` (lower band on vertical, under the chin), `edit/sound.json` + mixed audio |
| 8 | `render.py --preview --no-loudnorm` composites: segments → overlays → captions last. Then `sound_mix.py --mux` adds the mix. | `edit/preview.mp4`, `edit/mix.wav`, `edit/sound_report.json`, `edit/preview_mixed.mp4` |
| 9 | **critic** checks every cut, caption occlusion, overlay timing, levels, readability, STYLE.md. Verdict + ranked fixes. Fix loop, max 3 passes. | `edit/critic.md` |
| 10 | I see the preview, EDL, scenes.json and verdict, in chat or in the dashboard (**"open the studio"**). I give notes in chat or pin them to timecodes in the dashboard. | `edit/feedback.json` (from the dashboard) |
| 11 | **"apply my notes"** — notes to `edit/feedback.json`, EDL/scenes updated, only changed scenes re-rendered, critic again. | `edit/feedback.json`, new `edit/preview.mp4` |
| 12 | I say "final". Full-res render, loudnorm pass. | `edit/final.mp4` |
| 13 | Persist: session appended to `edit/project.md`, approved EDL copied to `examples/`, `videos/index.md` status → `done`, commit. | `edit/project.md`, `examples/<slug>.edl.json` |

Side loops: **"process the inbox"** turns `cards/_inbox/` drops into `cards/*.md`. **"learn from my reviews"** proposes STYLE.md lines from repeated notes. **"where are we?"** = this table in 5 lines + last 3 decisions + `videos/index.md`.
