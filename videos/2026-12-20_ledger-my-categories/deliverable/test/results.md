# Test results: the pick-from-my-list prompt

Date: 2026-12-20. Lists and notes: `entries.md`. Pass rules: the bottom of `entries.md`.

**How it was tested, honestly:** the prompt was applied by Claude (the model that wrote it), reading each note against the prompt's rules as literally as it could. It was not run as ten separate fresh sessions, and not on Groq/Llama (what Ledger itself uses). A smaller model may stretch more on "clearly belongs". Before the reel goes out, paste the final prompt plus notes #2, #5, #8 and #10 into a fresh Claude Code session; those are the four that failed the first draft.

## Round 1: first draft (v1), 6 / 10

v1 was a straight lift of Ledger's two prompts: "each category MUST be exactly one of these labels (pick the best match). If nothing fits, use Uncategorized"; "account MUST be exactly one of these names, or none if none is mentioned"; "match misspelled names to the closest listed name"; "if the parts don't add up, keep the parts as spoken". Output was the table, with no Check line.

| # | v1 output (what matters) | Result | Why |
|---|---|---|---|
| 1 | Meezan · Transport · 2,500 PKR | pass | the correction happened, but nothing told me it did |
| 2 | dog groomer · **Shopping** · 35 EUR | **fail** | "pick the best match" pushes the AI to the nearest label instead of Uncategorized |
| 3 | Imtiaz · HBL Visa · Groceries 1,200 / Groceries 2,000 / Shopping 450 · 2026-12-19 | pass | |
| 4 | Blue Door Café · Revolut · Coffee · 4.20 GBP | pass | |
| 5 | Netflix · Meezan · **Subscriptions** · 2026-12-03 | **fail** | two labels fit; nothing said to prefer the sub-category, so the coarse one won |
| 6 | In · Meezan · Income · 180,000 PKR | pass | |
| 7 | K-Electric · Meezan · Utilities · 2026-12-18 | pass | |
| 8 | account **Cash** · Gym · 5,000 PKR | **fail** | "JazzCash" was matched to the closest listed name, "Cash": wrong account, silently |
| 9 | the mosque · Cash · Uncategorized · 2,000 PKR | pass | |
| 10 | Kolachi · Meezan · Dining 5,000 / Dining 1,000 | **fail** | parts kept as spoken (right), but the 500 gap to the 6,500 total was never mentioned |

## What changed for v2 (the version in the deliverable)

- Rule 1: "pick the best match" became "only when the spend clearly belongs there, the way my bookkeeper would file it without a second thought; if you would have to stretch, write Uncategorized". Fixes #2.
- Rule 1: "if a category and one of its sub-categories both fit, use the sub-category", and the list header says an indented name is a sub-category. Fixes #5.
- Rule 2: an account I name that is not on my list is written "not on list: <what I said>", never matched to a listed one. "None" only when I name no account. Fixes #8.
- New "Check:" line under the table: every Uncategorized line, every name changed to my spelling, every "not on list" account, every total that didn't add up. Fixes #10 and makes #1's correction visible.
- Rule 2: "if I name no shop, write -" so the AI doesn't invent a shop (it would have written "Shell" for #1).

## Round 2: final prompt (v2), 10 / 10

| # | Note | Output | Check line | Result |
|---|---|---|---|---|
| 1 | 2,500 rupees petrol from Mizan today | 2026-12-20 · Out · - · Meezan · Petrol · Transport · 2500 · PKR | Mizan → Meezan | pass |
| 2 | 35 euros, dog groomer, today | 2026-12-20 · Out · dog groomer · none · Dog grooming · Uncategorized · 35 · EUR | Uncategorized: dog grooming | pass |
| 3 | Imtiaz yesterday, 1,200 vegetables, 2,000 meat and 450 for a phone charger, on the HBL card | 2026-12-19 · Out · Imtiaz · HBL Visa · Vegetables · Groceries · 1200 · PKR / Meat · Groceries · 2000 / Phone charger · Shopping · 450 | HBL card → HBL Visa | pass |
| 4 | four pounds twenty at Blu Door, coffee, on Revolut | 2026-12-20 · Out · Blue Door Café · Revolut · Coffee · Coffee · 4.20 · GBP | Blu Door → Blue Door Café | pass |
| 5 | Netflix 1,100 from Mizan on the 3rd | 2026-12-03 · Out · Netflix · Meezan · Netflix · Streaming · 1100 · PKR | Mizan → Meezan | pass |
| 6 | salary came in, 180,000 into Meezan | 2026-12-20 · In · - · Meezan · Salary · Income · 180000 · PKR | nothing | pass |
| 7 | K electric bill 8,400 paid from Meezan last Friday | 2026-12-18 · Out · K-Electric · Meezan · Electricity bill · Utilities · 8400 · PKR | K electric → K-Electric | pass |
| 8 | gym fee 5,000 from JazzCash | 2026-12-20 · Out · - · not on list: JazzCash · Gym fee · Gym · 5000 · PKR | not on list: JazzCash | pass |
| 9 | gave 2,000 to the mosque, cash | 2026-12-20 · Out · the mosque · Cash · Donation · Uncategorized · 2000 · PKR | Uncategorized: donation | pass |
| 10 | dinner at Kolachi, 6,500 total, 5,000 food and 1,000 tip, Meezan | 2026-12-20 · Out · Kolachi · Meezan · Food · Dining · 5000 · PKR / Tip · Dining · 1000 | parts add to 6,000; you said 6,500 | pass |

Every category in round 2 is copied from the list or is Uncategorized; no new name appears anywhere.

## Notes for the reel

- The reel's own recording note says to test "dog groomer" live in the demo app before filming. That is a different prompt (Ledger's, which still says "pick the best match"), so the app may file it under Shopping or Health even though this deliverable won't. If it does, swap the noun in line 5 as the script says.
- Ledger uses Groq for these calls. This prompt was checked as Claude would read it, not as a Llama-class model would.
