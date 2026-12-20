# Eight rules my money app won't break  ·  target 44 s · vertical · 2026-12-20

## Say this (read to camera)
Eight rules my money app won't break. One came from a (bug). [pause]
Here they are on made-up demo data, for accountants, bookkeepers and ops (leads). [pause]
Money is kept in whole (cents), never decimals. [pause]
The AI only proposes, and nothing saves until I (confirm). [pause]
It has to pick one of my (categories). [pause]
A day's net worth is written (once), never rewritten. [pause]
A blank box can't wipe saved data, because once, it (did). [pause]
Transfers, loans and gold don't count as (spending). [pause]
Invoice totals are (recalculated), never trusted as typed. [pause]
And every entry (balances). [pause]
Next, I'm setting up OpenReply, so comments get the file on their (own). [pause]
Comment "honest" and I'll send you all eight on one (page).

(12 sentences, 115 words. The eight rules are short and go quickly, so this is about 44 s. If the take runs past 45 s, cut "never decimals" first, then "never rewritten". Never cut "because once, it did", which pays off the hook.)

## Beats → graphics (pre-plan for the planner)
| # | words I say | what appears | card | layout | caption preset |
|---|---|---|---|---|---|
| 1a | "Eight rules my money app won't break." | Frame 1 is already moving. The title lands word by word in the top third: "8 rules" on **Eight**, with a flame numeral "8" that counts 0→8 over 300 ms. | kinetic-title-accent-word (chapter variant) | face_full | big |
| 1b | "One came from a bug." | Line 2 of the title lands on **bug**: "1 bug.", with "bug" in flame. One soft tick. | kinetic-title-accent-word | face_full | big (never repeats the title words) |
| 2 | "Here they are on made-up demo data, for accountants, bookkeepers and ops leads." | Hard cut to split_top. A window slides up holding `02_dashboard.png`, and a cobalt chip "demo data" pops top-right on **demo data**. A mono chip row under the window highlights one word at a time: **accountants** → **bookkeepers** → **ops leads** (one element, three highlight swaps). | window-mockup-slide-up (screenshot variant) | split_top | panel |
| 3 | "Money is kept in whole cents, never decimals." | Hard cut to graphic_full. Kicker "rule 1 of 8" with the numeral "01" counting in. A document window holds `03_currency_code.png`: a flame band draws on "integer MINOR UNITS … never floats" on **cents**; "never floats" gets a flame underline on **decimals**. | kinetic-title-accent-word (chapter numeral) + window-mockup-slide-up (document variant) | graphic_full | paper_full |
| 4 | "The AI only proposes, and nothing saves until I confirm." | The numeral ticks to "02". The window slides left and `04_proposal.png` slides in: push-in on the proposal card on **proposes**, then pan to the Confirm button with a 3 px flame ring on **confirm**. | window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 5 | "It has to pick one of my categories." | Hard cut to split_top. Numeral "03" in the panel's kicker. `05_categories.png` in the window: push-in on the category list, with a flame ring on **categories**. | window-mockup-slide-up (screenshot variant) | split_top | panel |
| 6 | "A day's net worth is written once, never rewritten." | Numeral "04". The window swaps to `06_networth.png`: push-in on the six-month line. On **once**, a flame dot pops on today's point; on "never rewritten", a mono chip "written once" pops beside it. | window-mockup-slide-up (screenshot variant) | split_top | panel |
| 7 | "A blank box can't wipe saved data, because once, it did." | Hard cut to graphic_full. Numeral "05". A live window plays `07_blank_box.mov`: the account-number field is cleared on **blank box**, then Save is clicked, then the dialog reopens with the number still there. On **did**, a flame chip "real bug" pops above the field. This is the hook's payoff, so hold it 1.5 s. | window-mockup-slide-up (live screen variant, zoom beats) | graphic_full | paper_full |
| 8 | "Transfers, loans and gold don't count as spending." | Hard cut to split_top. Numeral "06". `08_spent.png` in the window: push-in on the "Spent in December €3,404.40" tile, with a flame ring on **spending**. | window-mockup-slide-up (screenshot variant) | split_top | panel |
| 9 | "Invoice totals are recalculated, never trusted as typed." | Numeral "07". The window swaps to `09_invoice.png`: push-in on INV-0002's total "€2,400" on **recalculated**. | window-mockup-slide-up (screenshot variant) | split_top | panel |
| 10 | "And every entry balances." | Hard cut to graphic_full. Numeral "08". `10_ledger.png`: push-in on "Debits = credits €40,913.74" and the green "Balanced" status, with a flame ring on **balances**. One soft tick. | window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 11 | "Next, I'm setting up OpenReply, so comments get the file on their own." | Hard cut to my face. A white comment bubble pops beside my head on **comments**, reading "honest". The quote is the keyword, so it is never a real person's comment. | comment-bubble-chips | face_full | big (captions above the head if the face fills the lower half) |
| 12 | "Comment "honest" and I'll send you all eight on one page." | Tighter hard-cut reframe on "Comment". Big 2–3 word cues with "honest" in flame and in quotes. The pill "Comment "honest"" slides up once. On **page**, the mono tagline "8 rules · 1 page" appears. The last frame hard-cuts back to beat 1a's opening for the loop. | big-words-cta-caption | face_full | big |

Scenery: face (0–5.0 s) → split_top dashboard + roles (5.0–10.2) → graphic_full rules 1–2 (10.2–17.2, a slide swap at about 13.6) → split_top rules 3–4 (17.2–24.4) → graphic_full rule 5, the bug (24.4–29.0) → split_top rules 6–7 (29.0–35.6) → graphic_full rule 8 (35.6–37.4) → face_full teaser (37.4–42.6) → face_full CTA, tighter (42.6–44.0+). A rule lands every 2.5–3.5 s, and inside each one the numeral tick, the push-in and the ring land on separate words. The numeral is one persistent element that changes; the window swaps are changes to one element. That keeps it to one new element per 3 s.

## Assets to capture
Film only `~/Desktop/ledger-demo` (made-up data; read its FILMING.md). Run `node scripts/seed-demo.mjs` on the day you film, then `pnpm dev`. On the first load, click **Show amounts** at the "Hide your numbers?" gate. Use the light theme, a browser about 1440 px wide at 2x, no bookmarks bar, no other tabs or extensions, and Do Not Disturb on. Keep the following out of every frame: the shield (safe mode) icon, the Export button, the ⌘K box, the Budgets top tiles, `/wrapped`, any paywall or pricing screen, `.env.local`, and the real `Website-Business/Spending-Tracker` folder or its path. Beat 4 needs a free `GROQ_API_KEY` in `ledger-demo/.env.local`; never open that file on camera.

| # | file | what | highlight on which word | type |
|---|---|---|---|---|
| 2 | `assets/02_dashboard.png` | `/dashboard` after Show amounts: the net-worth hero, the income/spending/net cards and the sidebar ("You · Local demo"). No Export button in the crop | the whole window on "demo data" | screenshot, PNG 2x |
| 3 | `assets/03_currency_code.png` | `ledger-demo/src/lib/currency.ts` lines 1–8 in the editor at 20 pt or larger, file tree closed, no `/Users/...` path visible | "integer MINOR UNITS … never floats" on "cents"; "never floats" on "decimals" | screenshot, PNG 2x |
| 4 | `assets/04_proposal.png` | Open the assistant (sparkle) and type "coffee 3.40 at Blue Door today". Wait for the reply "Here's what I'll add — check it and tap Confirm." and the proposal card with its Confirm button. Do not press Confirm | the proposal card on "proposes"; the Confirm button on "confirm" | screenshot, PNG 2x. Fallback with no key: `proposal-card.tsx` lines 19–23 ("Nothing is saved until Confirm …") in the editor |
| 5 | `assets/05_categories.png` | `/categories`: the full list of the demo categories (Groceries, Dining, Shopping, Housing …) | the list on "categories" | screenshot, PNG 2x |
| 6 | `assets/06_networth.png` | `/dashboard`: the net-worth hero with the 6-month line (about €30,578.89; live prices move it a little) | the line and today's point on "once" | screenshot, PNG 2x |
| 7 | `assets/07_blank_box.mov` | `/accounts`: open **Rainy-day savings** and edit it. Clear the account-number field and hold 3 s on the empty field. Click Save, then reopen the same account and hold 3 s on the field, which still shows the saved number. Move the mouse slowly | the empty field on "blank box"; the restored number on "did" | screen recording, about 12 s, 2x (the field empties and comes back) |
| 8 | `assets/08_spent.png` | `/dashboard`: the "Spent in December" card showing €3,404.40 (spending this month) | the Spent card on "spending" | screenshot, PNG 2x |
| 9 | `assets/09_invoice.png` | `/invoices`: Oakline Studio (made up), INV-0002 €2,400 sent and due Dec 22, and INV-0001 €1,800 paid | INV-0002's total on "recalculated" | screenshot, PNG 2x |
| 10 | `assets/10_ledger.png` | `/ledger`: the header with debits = credits €40,913.74 and the status "Balanced", plus the first journal entries | "Balanced" and the two totals on "balances" | screenshot, PNG 2x |

## Recording notes
- **Framing:** beats 1, 11 and 12 are face_full, and beats 2, 5–6 and 8–9 are split_top. Keep my face in the lower half, eyes at about 0.62 of frame height, head top below 0.50. Leave room above the head for the comment bubble and the CTA pill. Beat 12 is a tighter hard-cut reframe of the same take.
- **Pace:** this is a list, so say the eight rules briskly, one breath each, with a short half-beat after every payoff word (marked in parentheses). Slow down for the hook's second sentence and for "because once, it did", then let the pause after "did" land. Say the teaser and the CTA straight into the lens.
- **Pointing:** glance up at the panel on "Here they are" and on "It has to pick"; eyes on the lens for everything else.
- **Captions:** `big` on the hook, the teaser and the CTA; `panel` in the split_top stretches; `paper_full` in the graphic_full windows. "honest" shows in flame and in quotes. No template is set, so no template caption or sound rules apply.
- **Sound:** one tick on the hook's "bug", one soft pop on the "real bug" chip, one whoosh per push-in (at most one per rule), one tick on "Balanced" and one pop when the CTA pill lands. That keeps it to about 8 effects in 30 s. Music −12 dB under speech if `brand/music` has a track.
- **Screen recording to capture separately:** `07_blank_box.mov` only (the field clears, Save, reopen, the number is back). Everything else is a still; the planner moves the camera inside the windows.
- **Before recording the CTA:** the one-pager "Money, kept honest" must exist in `videos/2026-12-20_ledger-honest-rules/deliverable/`. Until OpenReply is set up, send the DM by hand.

## CTA
Comment "honest" and I'll send you all eight on one page. · keyword "HONEST" · promise: "Money, kept honest", Ledger's eight money rules, each with one line of why and the bug or risk it prevents, on one page, sent by DM with one question back ("Which rule would you add for your clients?")

## Assumptions
- **Template:** none (`plan.template` is empty). I used the `list` rhythm from `reel_kinds.json`: the hook states the count, each rule is one short full sentence with a payoff word, and there is no filler between items. Comments reels run 30–45 s, so I aimed at 44 s. That is longer than the list range (20–35 s) because there are eight items plus the teaser and the CTA.
- **Series and pillar:** Series **What I'm building** (`building`, build slot r61), pillar authority, project **Ledger** (`projects.md` row 2).
- **Hook:** the plan's own line, as two sentences (12 words). The pattern is **list count**, with an open loop ("one came from a bug") that beat 7 closes. Hook mode is `action`, so there is no profession in line 1, and line 2 names the three owner types from `plan.for`. No tool name in the first line, and nothing from the hooks "Never" list.
- **Feedback:** `feedback/scripts.jsonl` is empty and `feedback/digest.md` has no patterns, so there was no rejected pattern to steer away from. I still kept to STYLE: full sentences with no list labels read aloud. The cards carry the numbers "01–08", not my voice.
- **"Demo data" label:** spoken once, in line 2. Every number on screen is from FILMING.md: €3,404.40, €2,400, €1,800 and €40,913.74. The net-worth figure moves with live prices, so the script never says it aloud.
- **Code checks** (Spending-Tracker, read only; I never opened `data/`, `.env*` or `private/`):
  - Whole cents: `src/lib/currency.ts:4-6` ("integer MINOR UNITS … never floats") and `:46-48`. Non-integer money is rejected at `src/server/validation.ts:25-26`.
  - The AI only proposes: `src/lib/assistant/agent.ts:1-6` (write tools become proposals and are "NEVER executed here") and `:66-74`. Confirm with an idempotency key: `src/components/assistant/proposal-card.tsx:19-42`.
  - It must pick one of my categories: `src/lib/extract-transaction.ts:79-81` (one of the labels, or "Uncategorized"). An unknown category is rejected at `src/lib/assistant/tools.ts:152-153`.
  - Written once: `src/app/api/cron/networth-snapshot/route.ts:23-26` and `:208-211` (insert-if-absent; an existing snapshot is "immutable").
  - The blank box: `src/lib/patch.ts:7-9` ("a blank form field can never silently wipe saved data (the bug that nulled account numbers)"). It is applied to account details in `server/actions.ts` `updateAccount` (lines 842–852 in the demo clone). The git log's messages are not descriptive ("account fixes.", "fixations."), so the commit that fixed the bug is not named. The spoken claim rests on the code comment alone.
  - Not spending: `src/lib/compute.ts:108-126` (transfers and reimbursement settlements are skipped, and the owed-back part is netted). Gold is an asset swap: `src/lib/asset-funding.ts:1-6`.
  - Invoices: `src/lib/schema.ts:355-356` and `server/actions.ts:2272` ("recomputed server-side from the lines; the client total is never trusted").
  - Balances: `src/lib/ledger.ts:1-11` and `:121-147`. The `/ledger` page shows "Balanced" or "Out of balance".
- **Plain words:** "loans" stands for money I fronted for someone else (reimbursements), so a non-technical viewer gets it. "Recalculated" replaces "recomputed on the server" (voice.md: no jargon).
- **Asset swaps for the never-show list:** the plan's "an edit form" became the account edit dialog, because that is where the real bug lived. Beat 8 shows the dashboard Spent card, never the Budgets top tiles, which read wrong by design (FILMING.md). The assistant shot needs a free Groq key in the demo clone, and a code fallback is listed.
- **Ending:** STYLE "## Endings": the teaser says "setting up", never "built". The CTA promises one named file by DM, and the question back is asked in the DM, not in the reel. No price, programme, "join" or "book a call", no "HIPAA compliant", none of `voice.md`'s banned phrases, and no client results.
- **Deliverable:** not written yet (plan note). The CTA can be recorded with the face batch, but the reel should not be published until "Money, kept honest" exists in `deliverable/`.
