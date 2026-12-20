# Money, kept honest

The eight rules my money app, Ledger, won't break, each with why it's there and where it lives in the code. Use them as a checklist for any spreadsheet, tool or app that touches your clients' money.

## The eight rules

**1. Money is kept in whole cents, never decimals.**
Computers store decimals with tiny rounding errors, so a column of 0.10s can drift off by a cent; whole numbers (12.50 stored as 1250) always add up exactly.
<sub>`src/lib/currency.ts` lines 4–6 · `src/server/validation.ts` line 25</sub>

**2. The AI only proposes, and nothing saves until I confirm.**
An AI can mishear "15" as "50", so it can only draft an entry; you see every line and press Confirm, and pressing it twice never saves it twice.
<sub>`src/lib/assistant/agent.ts` lines 1–6 · `src/components/assistant/proposal-card.tsx` lines 19–42</sub>

**3. It has to pick one of my categories.**
If the AI could make up names you'd end up with "Food", "Groceries" and "Grocery shopping" for the same thing and no honest monthly total; anything that fits nothing waits in Uncategorized for you.
<sub>`src/lib/extract-transaction.ts` lines 79–81 · `src/lib/assistant/tools.ts` lines 152–153</sub>

**4. A day's net worth is written once, never rewritten.**
Exchange rates and gold prices move every day, and re-working old days with today's prices would quietly change your history; each day's figure stays what it was that day.
<sub>`src/app/api/cron/networth-snapshot/route.ts` lines 22–26 and 208–211</sub>

**5. A blank box can't wipe saved data, because once, it did.**
When you edit something and leave a box empty, that means "leave it as it is", never "delete what was there".
<sub>`src/lib/patch.ts` lines 7–9 · `src/server/actions.ts` lines 843–846</sub>

**6. Transfers, loans and gold don't count as spending.**
Moving money between your own accounts, paying for someone who will pay you back, and buying gold change where your money sits, not how much you spent, so they stay out of "spent this month".
<sub>`src/lib/compute.ts` lines 108–126 · `src/lib/asset-funding.ts` lines 1–6</sub>

**7. Invoice totals are recalculated, never trusted as typed.**
The total is added up again from the invoice lines every time it's saved, so a typo in the total box can't bill a client the wrong amount.
<sub>`src/lib/schema.ts` lines 355–356 · `src/server/actions.ts` line 2272</sub>

**8. And every entry balances.**
Every entry is written twice, once where the money came from and once where it went, and the two sides must be equal; if they ever aren't, the Ledger page says "Out of balance" instead of hiding it.
<sub>`src/lib/ledger.ts` lines 1–11 and 121–147</sub>

## The one that came from a bug

Rule 5. Editing an account sent every box on the form back to be saved, including the ones left empty. An empty account-number box was saved as "nothing", and saved account numbers disappeared. The fix, in September 2026: an empty box is now skipped, so an edit only changes the boxes that have something in them. The code comment still names it: "a blank form field can never silently wipe saved data (the bug that nulled account numbers)".

The same check is worth doing on any form you use for client data: open a saved record, clear one box, save, open it again. If the old value is gone and you didn't mean to delete it, you've found the same bug.

## How to use it with Claude Code

1. Open Claude Code in the folder of the tool or spreadsheet scripts you want to check (type `claude` in a terminal there).
2. Paste: `Check this project against these eight rules. For each one, tell me in plain English whether it holds, and show me the file and line that proves it:` and then paste the eight bold rules above.
3. For every rule that fails, ask for the smallest fix and a test that proves it, one rule at a time, and read each change before you accept it.

*From Munir Abbasi · AI coach*
