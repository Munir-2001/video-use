# Your own money tracker: the feature map and the first prompt

Every screen in Ledger, the money app I built with Claude Code one feature at a time, with the month it went in and the one rule behind it. Then the order I'd build them in, and the first prompt to start yours.

You already know the rules of your trade. The app only enforces them.

## The feature map

**Track: getting money in**

| Screen | What it does | Built | The rule behind it |
|---|---|---|---|
| Transactions | Every payment in and out, with date, account, category and shop; one purchase can be split across categories | June | Money is stored in whole cents, never decimals |
| Accounts | Your banks, cards and cash, each in one currency | June | A blank box in an edit can't wipe what was saved |
| Categories | Your own list of what money goes on | June | Entries can only use a category from your list |
| Reimbursements | Money you paid for someone who'll pay you back | June | Paying it back is never counted as income |
| Voice entry | Say "35 euros, dog groomer, today"; it drafts the entry and you approve it | September | The AI drafts; nothing saves until you approve |
| Assistant | Type a request in plain words; it proposes entries and you confirm them | December | Nothing saves until you press Confirm |

**Understand: seeing where it went**

| Screen | What it does | Built | The rule behind it |
|---|---|---|---|
| Dashboard | Net worth, six months of income against spending, bills due in the next 14 days, top spending | July | Each day's net worth is written once and never rewritten |
| Insights | Where your money goes, all in one currency | June | Transfers between your own accounts are not spending |
| Reports | Income statement for any period | June | Transfers and money paid back are left out of income and spending |
| Monthly recap | A short slideshow of your month: what came in, what went out, what you kept | July | Transfers and money paid back are left out, so "what you kept" is real |
| Ledger | Every entry shown as both sides of the books | June | Every entry balances, or the page says "Out of balance" |

**Plan: what's coming**

| Screen | What it does | Built | The rule behind it |
|---|---|---|---|
| Budgets | A monthly limit per category | June | Transfers and money paid back never eat into a budget |
| Goals | Saving toward something | June | A goal tracks progress; it never moves your account balances |
| Recurring | Bills and income on a schedule | June | Auto-post ones are created when due; the rest wait as reminders |
| Subscriptions | Finds repeat charges in your own entries | June | Only flags the same shop, a steady amount, two or more months running |
| Events | Group expenses under a trip or occasion with its own budget ("Lisbon weekend, €650") | November | An event is a tag on normal entries, not a separate pot of money |

**Wealth: what you own**

| Screen | What it does | Built | The rule behind it |
|---|---|---|---|
| Assets | Property, vehicles, gold, crypto, investments, counted in net worth | June | Buying gold from your bank is a swap, not spending |
| Zakat | Estimates zakat from your accounts and assets against the nisab | August | It's an estimate you can adjust, shown as one |

**Work: if you bill clients**

| Screen | What it does | Built | The rule behind it |
|---|---|---|---|
| Invoices | Create and send invoices; a paid invoice counts as income on its own | September | The total is added up again from the lines, never trusted as typed |
| Clients | Who you bill | September | Deleting a client keeps the invoices already sent |
| Payment methods | Your bank details, printed on invoices | September | An invoice already sent keeps the details it was sent with |

One more piece that isn't a screen: every time the app opens it asks "Hide your numbers?" before showing any amount, so nobody reads your balance over your shoulder (August).

## The order I'd build them in

This is the order Ledger was built in, and I'd keep it. Each step works on its own before the next one starts.

1. **Core tracking** (June): transactions, accounts, categories, the ledger, budgets, reports. Get the money maths right first; everything else reads from it.
2. **Subscriptions** (June): find the repeat charges you forgot about.
3. **Monthly recap** (July): a short look back at each month.
4. **Privacy gate** (August): hide amounts until you say so.
5. **Voice entry** (September): the first AI feature, and the first place the "AI only drafts" rule matters.
6. **Events** (November): trip and occasion budgets.
7. **Assistant** (December): ask in plain words, confirm what it proposes.

Zakat (August) and the invoicing screens (September) slot in whenever you need them.

## The first prompt

Paste this into Claude Code in an empty folder:

---

<!-- prompt-start -->
I want to build a small money tracker for myself, one step at a time. I'm not a programmer, so explain every choice in plain English and keep it as simple as it can be.

Rules that never change, in this step or any later one:
- It runs on my own computer. My money data lives in plain files in a `data` folder inside this project. No sign-up, no online database, no outside service.
- Money is stored as whole cents (or paisa), never as decimals: 12.50 is stored as 1250. Convert only when showing it on screen.
- Categories and accounts come from my own lists, which I can edit. An entry can only use a category from my list, or Uncategorized.
- If we ever add an AI feature, the AI only drafts. Nothing is saved until I've seen it and pressed OK.
- When I edit something and leave a box empty, keep what was saved there. An empty box never deletes anything.
- Moving money between my own accounts is not spending.

Step 1 only: one page where I can add, see, edit and delete entries (date, amount, currency, account, category, shop, note), edit my category list and my account list, and see the total I spent this month by category. Write tests for the money maths. Tell me the one command to start it.

Before writing any code, tell me in plain English what you'll build and which files you'll create, then wait for my OK.
<!-- prompt-end -->

---

## How to use it with Claude Code

1. Make an empty folder (for example `my-tracker`), open a terminal in it and type `claude`.
2. Paste the prompt. Read the plan it gives you back; if anything sounds off, say so in your own words, then say OK.
3. Start it with the command it gives you, add a week of your real spending, and only when step 1 feels right, ask for the next feature on the list above, one per session, repeating the rules at the top each time.

*From Munir Abbasi · AI coach*
