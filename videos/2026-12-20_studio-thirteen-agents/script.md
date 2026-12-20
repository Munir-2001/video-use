# Thirteen agents, zero send buttons  ·  target 43 s · vertical · 2026-12-20

## Say this (read to camera)
Thirteen agents edit my reels, and none of them can (publish). [pause]
If you coach, consult or run a clinic, one clip can eat your whole (weekend). [pause]
So I built a studio with Claude Code, and here's one reel going (through) it. [pause]
It starts in my (queue), and a writer agent turns it into this (script). [pause]
A script critic (roasts) it before I record a word. [pause]
After I film, an editor cuts my takes and a planner lays out every (graphic). [pause]
Then a final critic checks the render, and on my last reel it said "fix (first)". [pause]
It runs free on my laptop, and the final cut and the post button stay (mine). [pause]
Follow, and next week I'll show you the one file every agent reads (first).

(9 sentences, 125 words: about 43 s at my usual pace of ~2.9 words per second, 45 s if slower. If the take runs past 45 s, cut "whole" from line 2 and "on my last reel" from line 7 first.)

## Beats → graphics (pre-plan for the planner)
| # | words I say | what appears | card | layout | caption preset |
|---|---|---|---|---|---|
| 1 | "Thirteen agents edit my reels, and none of them can publish." (0–3.8 s) | Frame 1 already moving: chapter numeral "13" counts 0→13 in flame on "Thirteen" (300 ms, one tick); kicker "WHAT I'M BUILDING · 01" above; on "none" the headline lands word by word: "Zero send buttons." with "Zero" in flame (no word shared with the captions) | kinetic-title-accent-word (chapter variant) | face_full (title above the head) | big |
| 2 | "If you coach, consult or run a clinic, one clip can eat your whole weekend." (3.8–9.0 s) | Panel: three chips pop one per word, "coaches" on "coach", "consultants" on "consult", "clinics" on "clinic" (~0.8 s apart); on "clip" a "before" panel slides up: a greyed, blurred editing-app timeline with the "before" tag; on "weekend" a flame stamp "Sat + Sun" lands over the panel (the payoff) | two-panel-compare-counter ("before" variant) + chips from window-mockup-slide-up | split_top | panel |
| 3 | "So I built a studio with Claude Code, and here's one reel going through it." (9.0–14.2 s) | Hard cut to full paper. Window slides up with `03_agents.png` (the 13 agent files); push-in on the list on "studio", flame ring on the line count "13" as the file names tick down (cursor sweeps them) on "Claude Code"; on "through" the window shrinks to the top half and a milestone rail with six dashed slots draws in below it: queue · script · roast · cut · check · post (the "post" slot has a small lock glyph) | window-mockup-slide-up (screenshot variant) + milestone-rail | graphic_full | paper_full |
| 4 | "It starts in my queue, and a writer agent turns it into this script." (14.2–18.7 s) | Hero above the rail hard-cuts to `04_queue.png`; push-in on a Start button on "queue", slot 1 fills + check; hero hard-cuts to `04b_script.mov` (this very script appearing in the Plan tab / the writer finishing in the terminal), ring on the line "Thirteen agents edit my reels" on "script", slot 2 fills + check | milestone-rail + window-mockup-slide-up (screenshot → live screen) | graphic_full | paper_full |
| 5 | "A script critic roasts it before I record a word." (18.7–22.2 s) | Hero hard-cuts to `05_review.png`; push-in on "VERDICT: FIX FIRST" on "roasts", pan 250 ms to fix line 1 on "record"; slot 3 "roast" fills with a flame fill instead of cobalt (it pushed back) | milestone-rail + window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 6 | "After I film, an editor cuts my takes and a planner lays out every graphic." (22.2–27.4 s) | Hard cut to split: window with `06_timeline.png` (Cut tab), push-in on the take ranges on "takes"; slides out left as `06b_scenes.png` (Scenes tab) slides in, ring on the stretch list (face_full · split_top · graphic_full rows) on "graphic"; rail is off in this stretch (the panel is too small) | window-mockup-slide-up (screenshot variant, slide swap) | split_top | panel |
| 7 | "Then a final critic checks the render, and on my last reel it said "fix first"." (27.4–32.9 s) | Hard cut to full; rail returns with slots 1–4 filled; hero `07_critic.png` (Critic tab, scrapling reel); push-in on "VERDICT: FIX FIRST" on "fix first", flame ring 150 ms later; slot 5 "check" fills with a flame "!" first, then the check pops on "first" + 400 ms (show the mess: it sent the reel back) | milestone-rail + window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 8 | "It runs free on my laptop, and the final cut and the post button stay mine." (32.9–38.4 s) | Hard cut to my face; big captions, "free" and "mine" in flame; on "post button" a small inset of the rail's last slot (the lock) pops beside my face, empty side, and on "mine" the lock turns into a flame "you" chip | big-words-cta-caption (payoff, no pill) + caption-card-beside-face position for the inset | face_full | big |
| 9 | "Follow, and next week I'll show you the one file every agent reads first." (38.4–43.2 s) | Big captions, no comment pill; mono tagline "next week: the file every agent reads" hard-appears on "file"; last frame hard-cuts back to the beat 1 numeral frame for the loop | big-words-cta-caption (follow variant, no pill) | face_full | big |

Scenery (at ~2.9 words per second): face_full hook (0–3.8) → split_top chips + before panel (3.8–9.0) → graphic_full agents window + rail, queue, script, roast (9.0–22.2: the rail gives continuity, the hero changes every 2–3 s) → split_top timeline + scenes (22.2–27.4) → graphic_full critic + rail (27.4–32.9) → face_full payoff (32.9–38.4) → face_full follow (38.4–43.2). Something visible changes every 1.5–3 s; one new element per 3 s (push-ins, rings and slot fills are changes inside an element).

## Assets to capture
Set-up for every shot: open the studio once (`.venv/bin/python helpers/studio_ui.py` → http://127.0.0.1:8765) in a clean browser window, no bookmarks bar, no other tabs, zoom 125 % so text reads on a phone, notifications off. Terminal: `PS1='$ '`, large font (~20 pt), window ~70 columns, same theme every shot. Never a full `/Users/…` path, the account email, or a frame of raw footage.

| # | file | what | highlight on which word | type |
|---|---|---|---|---|
| 3 | `assets/03_agents.png` | Terminal in the studio repo: `ls -1 .claude/agents \| sed 's/.md//'` then `ls .claude/agents \| wc -l` so the 13 names and the number 13 are on one screen. Path shortened by `PS1`; no other folders listed. | the name list on "studio"; the "13" on "Claude Code" | screenshot, PNG 2x |
| 4 | `assets/04_queue.png` | Studio home, the Ideas queue panel open on any week, at least three queued rows and their Start buttons visible. Nothing else expanded. | one Start button on "queue" | screenshot, PNG 2x |
| 4 | `assets/04b_script.mov` | The Plan tab of `2026-12-20_studio-thirteen-agents`, scrolled to "Say this", slow scroll from the title down through line 3, hold 3 s on line 1. (If you would rather show the writer live: in Claude Code type `write a script for videos/2026-12-20_<any reel you will not post this week>` and record the last 10 s as the file is written; crop the status line.) | the line "Thirteen agents edit my reels…" on "script" | screen recording, ~10 s, 2x |
| 5 | `assets/05_review.png` | After you run "review the script for videos/2026-12-20_studio-thirteen-agents": the Plan tab's review box (or `edit/script_review.md` in a plain editor, no path bar) with the VERDICT line and TOP FIXES 1–2 in one view. If the verdict is RECORD, capture it as it is and tell the planner: the push-in then lands on the first nitpick, and line 5 still holds ("roasts it"). | VERDICT on "roasts"; fix 1 on "record" | screenshot, PNG 2x |
| 6 | `assets/06_timeline.png` | Reel `2026-11-17_scrapling`, Cut tab: the timeline with the take ranges. If the timeline shows video thumbnails of the raw take, crop them out so only the range lanes and labels remain (raw clips never on screen). | the take ranges on "takes" | screenshot, PNG 2x |
| 6 | `assets/06b_scenes.png` | Same reel, Scenes tab: the list of 8 stretches with their layouts visible. | the stretch list on "graphic" | screenshot, PNG 2x |
| 7 | `assets/07_critic.png` | Same reel, Critic tab: "VERDICT: FIX FIRST" and TOP 5 FIXES item 1 (the caption re-wrap) in one view. | "VERDICT: FIX FIRST" on "fix first" | screenshot, PNG 2x |

Never in any frame: anything under `videos/` other than the studio tabs above (no raw clips, no preview video frames of the take), `.env*`, `.env.meta`, Meta tokens, the Postiz screens, the account email, `/Users/munirabbasi`, notifications, other tabs or chats, anything on the STYLE.md never-show list.

## Recording notes
- framing: lines 2 and 6 are split_top, so keep my face in the lower half with the eyes at about 0.62 of the frame height and the head top below 0.50; lines 1, 8 and 9 are face_full (the hook title sits above my head, so leave headroom). Portrait, plain background, same framing for the whole session.
- pace: quick and steady (~2.9 words per second) with a half-second pause after each line; lines 4–7 are a relay, so keep the same rhythm on each agent name. Hit "publish", "weekend", "roasts", "fix first" and "mine" hardest. Quote "fix first" in a flatter voice, like reading a verdict.
- pointing: on "here's one reel going through it" glance up at the panel; on "this script" a small nod down at the camera (you are reading it); look straight into the lens on lines 8 and 9.
- captions (from the cards): `big` on lines 1, 8, 9; `panel` in the split_top stretches; `paper_full` on the graphic_full stretches; captions never repeat "Zero send buttons" while the hook title is up.
- sound: one tick when "13" lands, one soft pop per rail fill (5), one whoosh per push-in (max 4 per window), no pill pop (no pill). About 8 effects across 43 s. Music −12 dB under speech if brand/music has a track.
- screen recording to capture separately: only `04b_script.mov` (the script on the Plan tab, or the writer finishing live); everything else is a still so the push-ins have sharp targets.
- template: none, so no template captions or sound section applies.

## CTA
"Follow, and next week I'll show you the one file every agent reads first." · keyword: none (goal follows) · promise: the next episode of the series (r40, the memory file), no file by DM.

## Assumptions
- No template (`plan.template` is empty): `screen_demo` rhythm from `reel_kinds.json` (each beat names what is on screen, one asset per beat, 35–45 s) with the `follows` goal (series framing, an open loop, CTA = follow with the reason).
- Series: **What I'm building** (`building`, series slot), pillar **authority** (queue row r33). Project: **the video studio** (row 3 of `projects.md`); only the studio UI, the agent folder listing and text reports are shown, never `videos/` raw clips (the never-show column).
- Hook mode `action`: line 1 names the moment (agents doing the edit, nobody publishing), never a profession or the tool; line 2 names the owner types from `plan.for` (coaches, consultants, clinic owners) as a situation call-out; the tool arrives in line 3 (`hooks.md` rule 5). Hook pattern: **contradiction** carried by a **number** (series-slot rows in `hooks.md`); 11 spoken words, stake ("none… can publish") by word 6. On-screen line: "13 · Zero send buttons." (shorter, no word shared with the captions).
- Facts checked today: `.claude/agents/` holds 13 files (captions, critic, designer, editor, ideas, motion, performance, planner, proofreader, publisher, script_critic, sound, writer); the publisher "never posts anything" (it writes `publish.json`, Munir posts from Postiz), so "none of them can publish" is true; the scrapling reel's last critic round returned "VERDICT: FIX FIRST" (caption re-wrap), so line 7 is true and shows the mess. "Runs free on my laptop": everything renders locally, no paid APIs (CLAUDE.md, STYLE.md). The 120 tests from the plan were counted (120 `def test_` across 14 files, not run in this session) but are not spoken: cut for length, one idea per reel.
- "This script" (line 4) is literal: the writer agent wrote this file; the asset is this file on the Plan tab. Line 5 depends on running the script critic on this reel before capturing `05_review.png`; the sentence holds whatever the verdict.
- The batch angle (you know your field, I know how to build) sits in the judgment line: the agents do the craft, the decisions (plan, final cut, post) stay with the owner. No line claims the owner could build this in a day.
- Open loop: next week's reel r40 (`2026-12-20_ai-memory-file`) shows LESSONS.md, the file the studio's CLAUDE.md tells every session to read first; the CTA tease is worded to match that reel.
- No client results, no price, no "join", no "book a call", no "HIPAA compliant", none of `voice.md`'s banned phrases. Rule 1b: the viewer leaves with a way of thinking (one job per helper, a strict checker at the end, the decisions stay yours), shown as a process fixed.
