# Lending isn't spending  ·  target 36 s · vertical · 2026-12-20

## Say this (read to camera)
Lending a friend money isn't spending. Neither is buying (gold). [pause]
Shop owners, consultants and tradespeople, your bank app shows both as money (out). [pause]
On made-up demo data, my app leaves three things out of my spending (total). [pause]
Money I move to my own savings is still (mine). [pause]
Alex paid back half of dinner, so the trip counts only my (share). [pause]
Gold sits in assets, because the money only changed (shape). [pause]
I set that rule (once), and every screen follows it. [pause]
Next, I'm setting up OpenReply, so comments turn into (DMs). [pause]
Follow for (more).

(10 sentences, 93 words, about 36 s. If the take runs long, first say "Money I move to savings is still mine" (drop "my own"), then drop "only" in line 5. Keep the three owner types in line 2, and never cut line 7, the judgment line.)

## Beats → graphics (pre-plan for the planner)
| # | words I say | what appears | card | layout | caption preset |
|---|---|---|---|---|---|
| 1a | "Lending a friend money isn't spending." | Frame 1 is already moving. The title lands word by word in the top third: "Lending ≠ spending." with "≠" in flame. | kinetic-title-accent-word | face_full | big |
| 1b | "Neither is buying gold." | Line 2 lands on **gold**: "Neither is *gold*.", with "gold" in cobalt so there is only one flame mark. One soft tick. | kinetic-title-accent-word | face_full | big (never repeats the title words) |
| 2 | "Shop owners, consultants and tradespeople, your bank app shows both as money out." | Hard cut to split_top. A drawn "bank app" card slides up (no real bank, no logo) with three grey outflow rows: "To savings", "Dinner, Lisbon", "Gold bar". A chip row in its header highlights **Shop owners** → **consultants** → **tradespeople** (one element, three swaps). On **money out**, all three rows turn flame with a "−" in front. | window-mockup-slide-up (drawn document variant) | split_top | panel |
| 3 | "On made-up demo data, my app leaves three things out of my spending total." | Hard cut to graphic_full. The step-card row enters with three outlined cards: "transfer", "money lent", "gold". The row's small kicker "on demo data" lands on **demo data**. On **three things**, the three outlines pulse once. | step-icon-card-row (3 steps) | graphic_full | paper_full |
| 4 | "Money I move to my own savings is still mine." | Hard cut to split_top. Step card 1 ("transfer") fills flame in a mini row at the top of the panel. The window below it holds `04_transfer.png`: push-in on the "Monthly saving" €600 row with its transfer mark on **savings**, then a flame ring on **mine**. | window-mockup-slide-up (screenshot variant) | split_top | panel |
| 5 | "Alex paid back half of dinner, so the trip counts only my share." | Hard cut to graphic_full. Card 2 ("money lent") fills cobalt. The window shows `05a_reimbursements.png`, with a push-in on "Alex · Taberna da Rua · €59 refunded" on **Alex**. It slides left and `05b_events.png` slides in: push-in on "Lisbon weekend €539.60 of €650" with a flame ring on **share**. | window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 6 | "Gold sits in assets, because the money only changed shape." | Hard cut to split_top. Card 3 ("gold") fills flame. The window shows `06a_gold.png`: push-in on the Family gold row (3 lots, +9.2%) on **assets**. It slides to `06b_paid_from.png`, with a flame ring on the "Paid from" field on **shape**. | window-mockup-slide-up (screenshot variant) | split_top | panel |
| 7 | "I set that rule once, and every screen follows it." | Hard cut to graphic_full. `07_spent.png`: push-in on "Spent in December €3,404.40"; on **once**, the figure lifts out as a big flame counter (counts up in 300 ms, one soft tick) and everything else dims. This is the payoff, a single number. | two-panel-compare-counter (counter only) + window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 8 | "Next, I'm setting up OpenReply, so comments turn into DMs." | Hard cut to my face. A title above my head lands on **DMs**: "comment → *DM*", with "DM" in flame. | kinetic-title-accent-word | face_full | big (captions above the head if the face fills the lower half) |
| 9 | "Follow for more." | Tighter hard-cut reframe. Big cues. The pill "Follow · What I'm building" slides up on **Follow**. The last frame hard-cuts back to beat 1a for the loop. | big-words-cta-caption | face_full | big |

Scenery: face (0–4.0 s) → split_top bank card (4.0–9.2) → graphic_full three cards (9.2–14.8) → split_top transfer (14.8–18.8) → graphic_full Alex + Lisbon (18.8–24.0, a slide swap at about 20.4) → split_top gold (24.0–28.0, a swap at about 26.0) → graphic_full Spent counter (28.0–32.0) → face_full teaser (32.0–35.0) → face_full follow, tighter (35.0–36.2). Something changes every 1.5–3 s. The step-card fills are changes to one persistent element. The step-icon-card-row card wants fills ≥3 s apart, and here they are 4–5 s apart.

## Assets to capture
Film only `~/Desktop/ledger-demo` (made-up data; read its FILMING.md). Run `node scripts/seed-demo.mjs` on the day you film, then `pnpm dev`, and click **Show amounts** at the "Hide your numbers?" gate. Use the light theme, a browser about 1440 px wide at 2x, no bookmarks bar, no other tabs or extensions, and Do Not Disturb on. Keep the following out of every frame: the shield (safe mode) icon, Export, the ⌘K box, the Budgets top tiles, `/wrapped`, any paywall or pricing screen, `.env.local`, and the real `Website-Business/Spending-Tracker` folder. No beat needs an AI key.

| # | file | what | highlight on which word | type |
|---|---|---|---|---|
| 4 | `assets/04_transfer.png` | `/transactions`, filtered to December: the "Monthly saving" pair on Dec 3 (−€600 Current, +€600 Rainy-day savings), shown as a transfer, with the Money-out total in the header | the −€600 row on "savings"; its transfer mark on "mine" | screenshot, PNG 2x |
| 5a | `assets/05a_reimbursements.png` | `/reimbursements`: Alex, Taberna da Rua, Nov 15, €59 refunded | Alex's row on "Alex" | screenshot, PNG 2x |
| 5b | `assets/05b_events.png` | `/events`: the Lisbon weekend card, "€539.60 of €650", 6 expenses, €110.40 left | "€539.60 of €650" on "share" | screenshot, PNG 2x |
| 6a | `assets/06a_gold.png` | `/assets`: Family gold (4.36 tola over 3 lots, Rs 1,590,428 now vs Rs 1,457,000 paid, +9.2%) and the total | the gold row and "+9.2%" on "assets" | screenshot, PNG 2x |
| 6b | `assets/06b_paid_from.png` | `/assets` → Family gold → **Add purchase**: the dialog open with the "Paid from" picker visible. Do not save | the "Paid from" field on "shape" | screenshot, PNG 2x |
| 7 | `assets/07_spent.png` | `/dashboard`: the "Spent in December" card at €3,404.40, with the income card (€4,300) beside it | the Spent figure on "once" | screenshot, PNG 2x |

The bank-app card in beat 2 and the step-card row in beat 3 are drawn by the motion agent; no asset is needed for them.

## Recording notes
- **Framing:** beats 1, 8 and 9 are face_full; beats 2, 4 and 6 are split_top. Keep my face in the lower half, eyes at about 0.62 of frame height, head top below 0.50, with room above the head for the title and the pill. Beat 9 is a tighter hard-cut reframe of the same take.
- **Pace:** quick and conversational, a reach reel. Say the hook as two crisp sentences with a beat between them, and lean on "isn't" and "gold". Give each of lines 4–6 one breath and a small pause after the payoff word so the window swaps land. Say line 7 slower, into the lens.
- **Pointing:** glance up at the panel on "your bank app" and on "Gold sits in assets"; eyes on the lens for the rest.
- **Captions:** `big` on the hook, the teaser and the follow; `panel` in split_top; `paper_full` in graphic_full. No template is set.
- **Sound:** one tick on "gold" in the hook, one soft pop per step-card fill (3), one whoosh on the Lisbon slide-in, one tick on the counter and one pop on the follow pill. That is 7 effects in 36 s. Music −12 dB under speech if `brand/music` has a track.
- **Screen recording to capture separately:** none. Every beat is a still, and the planner moves the camera inside the windows.
- **Check before recording** (plan "needs"): the Spent card must read €3,404.40 with the €600 "Monthly saving" transfer in the same month. Re-seed on the filming day.

## CTA
Follow for more. · no keyword (goal `views`) · promise: more of the Ledger build in the "What I'm building" series

## Assumptions
- **Template:** none (`plan.template` is empty). I used the `explainer` rhythm: the hook, then three named beats in full sentences (transfer, money lent, gold), a payoff number, and one idea per reel. The `views` goal wants 20–30 s, and the brief's teaser line plus the follow push this to about 36 s. That is inside the explainer range (30–40 s) and under the 45 s ceiling in hooks.md. If you want it under 30 s, dropping line 2's owner types would do it, but that breaks action-mode rule 1, so I kept them.
- **Series and pillar:** Series **What I'm building** (`building`, reach slot r66), pillar informational, project **Ledger**.
- **Hook:** the plan's own line (10 words, two sentences). The pattern is **contradiction / myth**: it pushes back on the common reading of "money out". Hook mode is `action`: the first line names the moment, never a profession or a tool, and sentence two names the three owner types from `plan.for`. "Trades" became "tradespeople" so it reads as people when spoken.
- **Feedback:** `feedback/scripts.jsonl` is empty and `digest.md` has no patterns, so there was nothing rejected to avoid. STYLE: every named thing is inside a full sentence, and there are no list labels read aloud ("First, …"). The cards carry "transfer / money lent / gold".
- **One idea:** what counts as spending. The plan also mentions the repayment rate locked when you lend (`src/lib/reimbursement.ts:4-9`, 2% settle tolerance at `:20`) and "a refund is never income". I left both out of the spoken script to keep one idea per reel and to stay near the reach length. "A refund is never income" is also only true when you flag it (`notIncome`, a user flag at `src/lib/schema.ts:94`), so saying it flatly would overclaim.
- **Code checks** (Spending-Tracker, read only):
  - True spending: `src/lib/compute.ts:108-126` skips transfers and reimbursement settlements and nets the owed-back part.
  - The same rule runs in events (`src/lib/events.ts:41`) and on the transactions page ("Money out is real expenditure"). That is what "every screen follows it" means.
  - Gold: `src/lib/asset-funding.ts:1-6` ("an asset swap, not spending … never shows up in Money out or category spend").
  - The add-transaction dialog in the demo clone says "Buying gold or crypto? Use Add purchase on the asset and pick Paid from." (`add-transaction-dialog.tsx:652`), and the picker is `components/assets/paid-from-field.tsx:45`.
- **Demo data:** spoken once, in line 3. Every number on screen comes from FILMING.md (€600 to savings on the 3rd; Alex €59 refunded; Lisbon €539.60 of €650; gold +9.2%; Spent in December €3,404.40). I also checked the seed (`ledger-demo/scripts/seed-demo.mjs:216` for the monthly transfer, `:332-347` for the dinner and Alex's repayment). The seed's gold lots have no "Paid from" outflow (`funding_txn_id: null`, `:499`), so the reel shows the gold in Assets and the "Paid from" picker, never a gold row being excluded from a specific month. Do not save a purchase on camera, because that would change the demo numbers.
- **"Lending":** in Ledger this is a reimbursement, money I fronted for a friend. "Alex paid back half of dinner" is the made-up demo case.
- **"I set that rule once":** I wrote the rule into the code once, and every view uses it. This is the plan's judgment line ("what counts as spending is a rule the owner sets once").
- **Ending:** STYLE "## Endings": the teaser says "setting up OpenReply", never "built". The goal is `views`, so the CTA is only "Follow for more". There is no keyword, file, price, programme, "HIPAA compliant" or banned phrase, and no client result.
