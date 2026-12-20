# You know the rules. Build it yourself.  ·  target 44 s · vertical · 2026-12-20

## Say this (read to camera)
You know what a spending report should say. Build it (yourself). [pause]
Accountants, bookkeepers and advisers already know what a client's numbers (need). [pause]
I built this money app with Claude Code, one feature at a (time), shown here on demo data. [pause]
Subscriptions came in (June), a monthly recap in (July), and zakat in (August). [pause]
Voice entry came in (September), trip budgets in (November), and the assistant this (month). [pause]
You already know the (rules) of your trade. [pause]
The app only enforces them, and I can (teach) you to build this. [pause]
Next, I'm setting up OpenReply, so comments get the file on their (own). [pause]
Comment "tracker" for the feature map and the first prompt to start (yours).

(9 sentences, 112 words, about 44 s. If the take runs past 45 s, cut "shown here" first (keep "on demo data"), then shorten the teaser to "Next, I'm setting up OpenReply for these DMs." Never cut "I can teach you to build this" or "The app only enforces them".)

## Beats → graphics (pre-plan for the planner)
| # | words I say | what appears | card | layout | caption preset |
|---|---|---|---|---|---|
| 1a | "You know what a spending report should say." | Frame 1 is already moving. The title lands word by word in the top third: "You know the report." | kinetic-title-accent-word | face_full | big |
| 1b | "Build it yourself." | Line 2 lands on **yourself**: "Build it *yourself*.", with "yourself" in flame. One soft tick. | kinetic-title-accent-word | face_full | big (never repeats the title words) |
| 2 | "Accountants, bookkeepers and advisers already know what a client's numbers need." | Hard cut to split_top. A drawn document card, "client_summary.xlsx", slides up. A chip row in its header highlights one word at a time: **Accountants** → **bookkeepers** → **advisers** (one element, three swaps). On **need**, one row gets the flame band with the mono line "check: transfers ≠ spending". | window-mockup-slide-up (drawn document variant) | split_top | panel |
| 3a | "I built this money app with Claude Code," | Hard cut to graphic_full. A window slides up with `03_dashboard.png`, and a cobalt chip "Claude Code" pops beside it on **Claude Code**. | window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 3b | "one feature at a time, shown here on demo data." | The milestone rail (timeline variant) draws under the window on **one feature**: six empty dots labelled Jun · Jul · Aug · Sep · Nov · Dec. A flame chip "demo data" pops top-right of the window on **demo data**. | milestone-rail (timeline variant) | graphic_full | paper_full |
| 4 | "Subscriptions came in June, a monthly recap in July, and zakat in August." | The rail stays. On each month the dot fills and checks, and the window above hard-cuts to that month's screen: **June** → `04a_subscriptions.png` (push-in on "8 active, €209.29/month"); **July** → `04b_recap.png` (the "You kept 21%" slide); **August** → `04c_zakat.png` (push-in on "Zakat due"). | milestone-rail (timeline variant) + window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 5 | "Voice entry came in September, trip budgets in November, and the assistant this month." | Hard cut to split_top so the scenery changes. The rail moves into the panel. **September** → `05a_voice.png` (the voice dialog); **November** → `05b_events.png` (push-in on "Lisbon weekend €539.60 of €650"); **month** → `05c_assistant.png`, with the last dot in flame. | milestone-rail (timeline variant) + window-mockup-slide-up (screenshot variant) | split_top | panel |
| 6 | "You already know the rules of your trade." | Hard cut to my face. A title lands above my head on **rules**: "Your *rules*.", with "rules" in flame. | kinetic-title-accent-word | face_full | big (captions above the head if the face fills the lower half) |
| 7 | "The app only enforces them, and I can teach you to build this." | Same shot. Line 2 of the title lands on **teach**: "I *teach* the build.", with "teach" in cobalt so there is no second flame word. | kinetic-title-accent-word | face_full | big |
| 8 | "Next, I'm setting up OpenReply, so comments get the file on their own." | A white comment bubble pops beside my head on **comments**, reading "tracker". The quote is the keyword, never a real person. | comment-bubble-chips | face_full | big |
| 9 | "Comment "tracker" for the feature map and the first prompt to start yours." | Tighter hard-cut reframe on "Comment". Big cues with "tracker" in flame and in quotes. The pill "Comment "tracker"" slides up once. On **feature map**, the mono tagline "feature map + first prompt" appears. The last frame hard-cuts back to beat 1a for the loop. | big-words-cta-caption | face_full | big |

Scenery: face (0–4.6 s) → split_top drawn report (4.6–9.0) → graphic_full window + rail (9.0–21.6, changes at 9.0, 10.4, 12.8, 16.2, 18.0, 19.8) → split_top rail, second half (21.6–27.2) → face_full opinion (27.2–33.6) → face_full teaser (33.6–38.8) → face_full CTA, tighter (38.8–44). The graphic_full stretch runs about 12.6 s, longer than the 8 s guideline, but something lands every 1.5–2.5 s (a dot or a screen). If the planner wants to split it, hard-cut it to split_top at "and zakat in August". Note: the milestone-rail card asks for fills ≥3 s apart, and here the months come every ~1.8 s. The month fill and the screen swap land on the same spoken word as one change, which keeps it to one new element per beat.

## Assets to capture
Film only `~/Desktop/ledger-demo` (made-up data; read its FILMING.md). Run `node scripts/seed-demo.mjs` on the day you film, then `pnpm dev`, and click **Show amounts** at the "Hide your numbers?" gate. Use the light theme, a browser about 1440 px wide at 2x, no bookmarks bar, no other tabs or extensions, and Do Not Disturb on. Keep the following out of every frame: the shield (safe mode) icon, Export, the ⌘K box, the Budgets top tiles, any paywall or pricing screen, `.env.local`, and the real `Website-Business/Spending-Tracker` folder. Open the monthly recap **from the dashboard banner**, never by typing `/wrapped`, and never call it a year. The voice and assistant shots need a free `GROQ_API_KEY` in `ledger-demo/.env.local`; never open that file on camera.

| # | file | what | highlight on which word | type |
|---|---|---|---|---|
| 3 | `assets/03_dashboard.png` | `/dashboard`: the net-worth hero with the 6-month line, the income/spending/net cards and the sidebar ("You · Local demo"). No Export button in the crop | the window on "this money app"; the top-right corner on "demo data" | screenshot, PNG 2x |
| 4a | `assets/04a_subscriptions.png` | `/subscriptions` (open by URL): "8 active, €209.29/month, €2,511.48/year" and the list starting with Adobe Creative Cloud | the "8 active" tile on "June" | screenshot, PNG 2x |
| 4b | `assets/04b_recap.png` | From the dashboard banner, open the December recap and step with the arrow keys to the "You kept 21%" slide ("Seriously good.") | "You kept 21%" on "July" | screenshot, PNG 2x |
| 4c | `assets/04c_zakat.png` | `/zakat`: "Zakat due ≈ €764", the zakatable total and the nisab line | "Zakat due" on "August" | screenshot, PNG 2x |
| 5a | `assets/05a_voice.png` | Click the mic in the header so the voice dialog opens empty, with the example placeholder visible. Do not record anything | the round mic button on "September" | screenshot, PNG 2x |
| 5b | `assets/05b_events.png` | `/events`: the Lisbon weekend card, "€539.60 of €650", 6 expenses, €110.40 left | "€539.60 of €650" on "November" | screenshot, PNG 2x |
| 5c | `assets/05c_assistant.png` | Open the assistant (sparkle) and type "how much did I spend on coffee this month?". Wait for the answer | the reply on "month" | screenshot, PNG 2x. Fallback with no key: the sheet open on its empty state |

The drawn document card in beat 2 and the timeline rail are drawn by the motion agent; no asset is needed for them.

## Recording notes
- **Framing:** this is an opinion reel, so the face carries beats 1, 6, 7, 8 and 9 (face_full); beats 2 and 5 are split_top. Keep my face in the lower half, eyes at about 0.62 of frame height, head top below 0.50, and leave room above the head for the titles, the bubble and the pill. Beat 9 is a tighter hard-cut reframe of the same take.
- **Pace:** warm and direct, like talking to an accountant friend across a table. Say the hook as two sentences with a full beat between them, and land "yourself". Read the six months as two even sentences with a tiny lift on each month, so the rail has words to land on. Slow down for "You already know the rules of your trade" and for "I can teach you to build this", which is the line of the reel.
- **Pointing:** glance up at the panel on "this money app"; eyes on the lens from "You already know" to the end.
- **Captions:** `big` on the hook, the opinion lines, the teaser and the CTA; `panel` in split_top; `paper_full` in graphic_full. "tracker" shows in flame and in quotes. No template is set.
- **Sound:** one tick on "yourself", one soft tick per rail check (6, kept quiet), and one pop on the CTA pill. Drop the per-check ticks to every other month if that goes over 8 effects in 30 s. Music −12 dB under speech if `brand/music` has a track.
- **Screen recording to capture separately:** none. Every beat is a still; the planner moves the camera inside the windows.
- **Before recording the CTA:** the feature map plus the first prompt (tested on an empty folder) must exist in `videos/2026-12-20_ledger-build-your-own/deliverable/`. Until OpenReply is set up, send the DM by hand.

## CTA
Comment "tracker" for the feature map and the first prompt to start yours. · keyword "TRACKER" · promise: the Ledger feature map (every screen, the month it was built and the one rule behind it) plus the first prompt to start your own version, on one page, sent by DM with one question back ("Which report do you rebuild for every client?")

## Assumptions
- **Template:** none (`plan.template` is empty). I used the `opinion` rhythm: the hook is the claim, the reasons are spoken sentences, and the proof is one card (the dated rail with real demo screens). The plan wants a dated timeline and the brief wants a change every 2–3 s, so the proof card is longer than a usual opinion reel. Comments goal: 30–45 s, so I aimed at 44 s.
- **Series and pillar:** Series **How to build it** (`teach`), pillar marketing (r62), project **Ledger**. It uses the public label "AI coach" line from `positioning.md`: "I can teach you to build this."
- **Hook:** the plan's own line (11 words, two sentences). The pattern is **call-out by situation** (hooks.md rule 6: the situation, not the profession), and "Build it yourself" carries the contradiction to "hire a developer". Hook mode is `action`, so there is no profession in the first sentence, and sentence two names the three types from `plan.for`. No tool name in line 1; Claude Code arrives in sentence three.
- **Feedback:** `feedback/scripts.jsonl` is empty and `digest.md` has no patterns, so there was nothing rejected to avoid. I kept to STYLE: the months are inside full sentences ("Subscriptions came in June …"), never read as a bare list.
- **Dates:** checked against the commit log (`.git/logs/HEAD` of Spending-Tracker, read only). There are 46 commits; the first is 2026-06-05 and the last ("ai quotas") is 2026-12-16. Four dates are confirmed by the commit message: "privacy gate" 2026-08-31, "ai transcriptions" (voice) 2026-09-20, "events" 2026-11-08 and "ai quotas" 2026-12-16. Commits exist on the other three dates (06-28 "major fx", 07-11 "core changes.", 12-13 "prod"), but the messages do not name subscriptions, the recap or the assistant. Those three months come from the main session's research. Check them with `git log --stat` before recording, as the plan's "needs" line says. The script says months, never days, so a slip of a few days stays true.
- **Wording:** "a monthly recap" for Wrapped (never "year", never the slides' full name). "Trip budgets" for Events (the Lisbon weekend has a €650 budget). "The assistant this month" means December 2026, the filming month. If this reel is published in January, change it to "the assistant in December".
- **Judgment line:** "The app only enforces them" is the plan's "the rules of the trade are theirs; the tool only enforces them", said in plain words. The code backs it with examples: write tools become proposals (`src/lib/assistant/agent.ts:1-6`), and the AI must pick one of your categories (`src/lib/extract-transaction.ts:79-81`).
- **Claims:** "I built this money app with Claude Code" is about my own build (`projects.md` row 2). There are no client results, no "you'll save X hours", no price and no programme. "I can teach you" stops at the line itself; the programme is only named in the DM conversation (pillars rule 3).
- **Never list:** no receipt scanner, no safe mode, no Export or ⌘K, no Budgets tiles, no `/wrapped` direct load, no paywall, and none of my real numbers. Every number on screen is from FILMING.md (€209.29, 21%, ≈ €764, €539.60 of €650).
- **Ending:** STYLE "## Endings": the teaser says "setting up OpenReply", never "built". The CTA is one keyword and one named file, with the question back asked in the DM. No "HIPAA compliant" and none of `voice.md`'s banned phrases.
- **Deliverable:** not written yet. The face lines can be recorded now, but do not publish until the feature map and the tested first prompt are in `deliverable/`.
