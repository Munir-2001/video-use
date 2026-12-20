# The tool that tells you first  ·  target 32 s · vertical · 2026-12-20

## Say this (read to camera)
Five dashboards open on Monday, and you still don't know what (changed). [pause]
Shop owners, accountants, ops leads: the best tool tells you before you (ask). [pause]
My money app, Ledger, writes one row every (night): [pause] what I own, and what I (owe). [pause]
After a few months, the line draws (itself). [pause]
Add one sentence to that job: [pause] what changed, [pause] and the one thing that needs (you). [pause]
It works the same for bookings, [pause] stock, [pause] or overdue (invoices). [pause]
It tells you where to look, and you decide the (rest). [pause]
Follow for more.

(8 sentences, 87 words: about 32 s at my usual pace with the pauses, 35 s at a slow 2.5 words per second. If the take runs past 34 s, cut "on Monday" from line 1 and "My money app," from line 3 first; never cut "you decide the rest" or "the one thing that needs you".)

## Beats → graphics (pre-plan for the planner)
| # | words I say | what appears | card | layout | caption preset |
|---|---|---|---|---|---|
| 1a | "Five dashboards open on Monday," | Frame 1 already moving: in the paper panel a drawn browser window slides up and five tab chips pop in two batches on "Five" and "dashboards" (plain labels: "Sales", "Bank", "Stock", "Bookings", "Ads"; no logos); title above it in the top third "Five tabs open. Still no idea." lands word by word, "Five" counting up 0→5 in 300 ms | kinetic-title-accent-word + window-mockup-slide-up (drawn, tab strip) | split_top | panel |
| 1b | "and you still don't know what changed." | The active tab hops left→right every 0.4 s (each page a different grey placeholder chart); on "(changed)" the hopping stops and a flame "?" pops in the window's centre; "idea" in the title turns flame | window-mockup-slide-up (drawn) | split_top | panel |
| 2 | "Shop owners, accountants, ops leads: the best tool tells you before you ask." | Hard cut to face_full. Title above my head "Before you ask." lands on "before", "before" in flame, on its spoken word; nothing else (the owner types live in the big captions) | kinetic-title-accent-word | face_full | big (captions skip "before you ask" while the title is up) |
| 3a | "My money app, Ledger," | Hard cut to graphic_full. Window slides up with `03_dashboard.png`; push-in on "Good morning" and "Here's where you stand." on "(Ledger)", flame outline 150 ms later; a small ink chip "safe mode · made-up data" pops on the window's top-right | window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 3b | "writes one row every night:" | The window slides left out as a drawn document window "snapshots" slides in: grey rows of earlier nights (dates only, bars for values), then the new row types in JetBrains Mono on "one row": "2026-12-20 · own ▮▮▮ · owe ▮▮"; a moon glyph chip "every night" pops on "(night)" | window-mockup-slide-up (document variant) | graphic_full | paper_full |
| 3c | "what I own, and what I owe." | Inside the same row: the "own" field gets a cobalt band on "own", the "owe" field a flame band on "(owe)"; a soft tick on the second | window-mockup-slide-up (document variant, highlighted row) | graphic_full | paper_full |
| 4 | "After a few months, the line draws itself." | Window swaps to `04_networth_chart.png`; push-in on the "Last 6 months" chart; on "(itself)" a mask wipes left→right over 1.2 s so the line appears to draw itself, month labels ticking in under it | window-mockup-slide-up (screenshot variant, reveal mask) | graphic_full | paper_full |
| 5 | "Add one sentence to that job: what changed, and the one thing that needs you." | Hard cut onto flame colour, my face as a round PiP bottom-left. Title "One line, every morning." with "morning" in white; white card below types the example with my words: "Changed: +£240 owed to you." on "what changed", then "Needs you: invoice 0142, 30 days late." on "needs (you)"; a small "made-up example" tag under the card | prompt-card-on-colour | face_corner (circle PiP) | none (the card is the caption) |
| 6 | "It works the same for bookings, stock, or overdue invoices." | Hard cut to split_top. Drawn document window "morning line" with one highlighted row and a tag pill; on each word the pill and the row swap (old row up 60 px + fade, new row rises, 250 ms): "bookings" → "Tomorrow: two empty slots at 10:00." · "stock" → "Oat milk runs out Thursday." · "(invoices)" → "Three invoices are past 30 days." | window-mockup-slide-up (document variant, swaps) | split_top | panel |
| 7 | "It tells you where to look, and you decide the rest." | Hard cut to face_full. Title above my head "Your call." with "call" in flame, landing on "(decide)" | kinetic-title-accent-word | face_full | big |
| 8 | "Follow for more." | Tighter hard-cut reframe on "Follow"; big words; a flame pill "Follow" slides up once; the last frame hard-cuts back to beat 1a's opening frame (empty panel, first tab chips) for the loop | big-words-cta-caption (follow variant, no keyword) | face_full | big |

Scenery: split_top tabs (0–4.6 s) → face_full (4.6–9.2) → graphic_full Ledger, snapshot row, chart (9.2–18.0, three windows with slide swaps at 11.2 and 15.2) → flame prompt card with PiP (18.0–23.8) → split_top morning-line swaps (23.8–27.9) → face_full "your call" (27.9–31.0) → face_full CTA, tighter crop (31.0–32.5). The graphic_full stretch is 8.8 s but holds three windows, each under 4 s; something changes every 1–3 s, one new element per 3 s (the tab chips, row fields and row swaps are changes inside one element). The promised thing (the nightly row) is on screen by 11 s.

## Assets to capture
Run Ledger **on made-up data only**, from a fresh clone, never from the real folder. `~/Desktop/Website-Business/Spending-Tracker/data/` is your real money, and `.env.local` and `private/` sit beside it.
1. `git clone` the public repo into `~/Desktop/ledger-demo`, `npm install`. Check that the clone has no `data/` folder and no `.env.local` (both are gitignored, so a fresh clone has neither).
2. In the clone only, ask Claude Code to write a made-up data set into the clone's own `data/`: three accounts, one asset, two unpaid invoices, and about 180 daily net-worth snapshots ending today, with a gentle rise and one dip. Never open, copy or read a file from the real `data/`.
3. `npm run dev`, open http://localhost:3000. Turn **safe mode on** and **privacy blur on** (header toggles) before the first shot. The line's shape is what matters, not the figures.
4. Take the shots **before 12:00**. The dashboard greeting reads "Good morning" only in the morning (`dashboard/page.tsx` greeting by hour). The first name in the greeting must be yours or the demo's, nothing else.
5. Light theme, browser about 1440 px wide, 2x (Retina), no bookmarks bar, no other tabs, no extensions in view, no `/Users/...` path anywhere.

| # | file | what | highlight on which word | type |
|---|---|---|---|---|
| 3a | `assets/03_dashboard.png` | `/dashboard`, top of the page: "Good morning, …", "Here's where you stand.", the "Your net worth" hero with its "Last 6 months" chart below. Amounts blurred by privacy mode | "Good morning" and "Here's where you stand." on "Ledger" | screenshot, PNG 2x |
| 4 | `assets/04_networth_chart.png` | the same page, cropped tight to the "Your net worth" hero: the "Last 6 months" label and the full area chart across six months of made-up snapshots, month labels readable along the bottom | the chart line on "itself" (the planner wipes it in left→right) | screenshot, PNG 2x |

Beats 1, 3b, 5 and 6 are drawn (the five tabs, the snapshot row, the morning line and its three examples are illustrations, not Ledger screens). Never in any frame: anything from the real `data/`, `.env.local`, `private/`, a real balance or merchant, the Wrapped card's real month, any account email.

## Recording notes
- framing: beats 1 and 6 are split_top, so keep my face in the lower half, eyes at about 0.62 of the frame height, head top below 0.50. Beats 2, 7 and 8 are face_full with a short title above the head; leave headroom. Beat 5 uses me as a round PiP bottom-left, so keep my head centred in the frame (the crop is a circle).
- pace: brisk, this is the reach reel of the week. Half a second after each line, a little longer after "draws itself" so the wipe has room. Say the hook like you have lived it. Hit "changed", "ask", "night", "itself", "needs you" and "rest" hardest.
- pointing: glance up at the panel on "Five dashboards" and on "It works the same for bookings"; straight into the lens for the owner types line, "you decide the rest" and "Follow for more".
- captions: `panel` in split_top, `big` on face_full lines (above the head if the face fills the lower half), `paper_full` on the Ledger windows, none on the flame card (the card is the text).
- sound: one soft pop when the "?" lands, one whoosh per push-in (2), one tick on "owe", one key-tick when the card starts typing, one pop on the CTA pill; about 6 effects in 32 s. Music −12 dB under speech if brand/music has a track. No template, so no template caption or sound rules.
- screen recording to capture separately: none. Both Ledger shots are stills; the planner draws the line in with a mask.

## CTA
Follow for more. · no keyword (goal `views`: at most "follow for more") · no promise

## Assumptions
- No template (`plan.template` is empty); used the `explainer` rhythm from `reel_kinds.json` (hook, named beats in full sentences, a change every 2–3 s) at the `views` goal's length: 32 s, a little over the 20–30 s line, because the action mode needs the owner types in sentence two. The explainer type's 30–40 s and hooks.md's 15–30 s reach range meet there.
- Series: **How to build it** (`teach`, reach slot) as the plan says, pillar **informational** (queue row r42), project **Ledger** (`projects.md` row 2).
- Hook: the queue's line ("The best tool tells you what changed before you ask.") moved to sentence two. Sentence one is now the owner's moment with a number, from hooks.md's numbers rewrite ("Monday, five tabs open, still no idea how last week went"), because the views goal wants "the owner's moment, a number or a contradiction" in the first 8 words, and the reach slot's patterns are POV and before/after. Pattern: **POV / the moment of pain, with a number** (12 words; "Five dashboards" by word 2, stake "don't know what changed" by word 10; no tool name). The on-screen line is the 6-word "Five tabs open. Still no idea." Hook mode `action`: line 2 names `plan.for` (shop owners, accountants, ops leads).
- What Ledger really does, from the code: a scheduled job writes one snapshot per workspace per day, insert-if-absent and never overwritten (`src/app/api/cron/networth-snapshot/route.ts`); the snapshot is the same "own and owe" figure as the dashboard (`dashboard/page.tsx`: "everything you own and owe"), so line 3 says "what I own, and what I owe"; the dashboard draws the last 6 months from those snapshots (`networth-chart.tsx`, `MONTHS_SHOWN = 6`), so "after a few months, the line draws itself" is true.
- Ledger does **not** write a "what changed / what needs you" sentence today (no digest or note in `src/`). So line 5 tells the viewer to add it ("Add one sentence to that job"), and never claims Ledger does it. The example on the card (+£240 owed, invoice 0142) and the three examples in beat 6 are labelled made-up. If you build that sentence into Ledger before posting, line 5 can become "Mine adds one sentence…" and a screenshot replaces the drawn card.
- Fake data: the plan needs months of snapshots on made-up data. A fresh clone has no `data/`, so the asset steps ask Claude Code to write a made-up set into the clone. This is about 10 minutes tonight and has to be done before the morning shots.
- Safe mode in Ledger relabels one personal spending category ("Personal"); privacy mode blurs amounts. Both on, even on made-up data, so no shot ever depends on remembering which folder is running. STYLE never-show applies (safe mode exists for exactly that reason).
- Rule 1b: the viewer leaves with a way of thinking: a tool earns its place when it reports without being opened, and the judgment ("you decide the rest") stays with the owner. A process fixed (Monday's five tabs), not "how to use AI".
- No price, no programme, no "join", no "book a call", no "HIPAA compliant", none of the banned phrases in `voice.md`. "£" because the example is illustrative; switch to your currency if you prefer.
