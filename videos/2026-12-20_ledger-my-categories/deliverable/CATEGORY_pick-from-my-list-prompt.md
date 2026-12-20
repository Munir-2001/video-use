# The pick-from-my-list prompt

Turns one expense you spoke or typed into line items for your records. You paste in your own category list and your own account and shop names; the AI must pick one category from your list, word for word, or write `Uncategorized`. It never makes one up.

It is the same two rules my money app, Ledger, gives its AI, written for any list:

1. **It picks one of your categories, word for word, or writes Uncategorized.** A dog groomer that fits nothing waits in Uncategorized for you to file.
2. **Your own account and shop names go in with every request.** So "Mizan", spelt wrong, still lands on your "Meezan" account.

Your category list is the law, and the AI only chooses from it.

## How to use it with Claude Code

1. Copy everything between the two rulers below into a file called `category-prompt.md` in a folder of its own. Fill in the five blanks at the top once: your categories, your accounts, your usual shops, your main currency, today's date.
2. Open that folder in Claude Code (type `claude` in a terminal there) and write: `Use category-prompt.md on this: 35 euros, dog groomer, today`. Swap in your own expense each time.
3. Read the table and the "Check:" line. Fix anything that's wrong, file the Uncategorized lines yourself, and only then copy the lines into your spreadsheet or books. The AI drafts; you approve.

---

<!-- prompt-start -->
You turn one money note I spoke or typed into line items for my own records. You only draft. I check every line before anything goes into my records.

MY CATEGORIES (the only ones you may use; an indented name is a sub-category of the name above it):
<paste your list here, one per line>

MY ACCOUNTS (banks, cards, cash, wallets):
<paste your accounts here, one per line>

MY USUAL SHOPS AND PAYEES:
<paste the names you use most, one per line>

MY MAIN CURRENCY: <for example PKR, EUR, GBP, USD, AED>
TODAY: <yyyy-mm-dd>

Rules:
1. Category. Copy each line's category letter for letter from MY CATEGORIES. Never make up a category, never rename one, never join two, never "fix" my spelling. Pick a category only when the spend clearly belongs there, the way my bookkeeper would file it without a second thought. If you would have to stretch, write Uncategorized. If a category and one of its sub-categories both fit, use the sub-category.
2. Names. If I name an account or a shop that looks or sounds like one on my lists, write it exactly as my list spells it ("Mizan" becomes "Meezan"). If I name an account that is not on my list, write "not on list: " and what I said. If I name no account, write "none". A shop that is not on my list is written the way I said it. If I name no shop, write "-".
3. Parts. If I break the spend into parts ("1,200 vegetables, 2,000 meat"), make one line per part. Otherwise make one line for the whole amount.
4. Amounts. Positive numbers in the currency I used, as I said them. If I gave a total and the parts don't add up to it, keep the parts as I said them.
5. Currency. From my words or symbols: rupees or Rs means PKR; euro or € means EUR; dollar or $ means USD; pound or £ means GBP; dirham means AED. Any other currency I name, use its 3-letter code. If I name none, use MY MAIN CURRENCY.
6. Date. Work out "today", "yesterday", "on the 3rd" or "last Friday" from TODAY, always the most recent matching day that has already happened. If I give no date, use TODAY.
7. In or out. "In" only for money I received (salary, a refund, a client paying me). Everything else is "Out".
8. If the amount is missing, ask me one short question instead of guessing. Otherwise don't ask; draft.

Reply with this table and nothing before it:
| Date | In/Out | Shop or payee | Account | What | Category | Amount | Currency |

Then one line starting "Check:" that lists every Uncategorized line, every name you changed to my spelling (what I said → my spelling), every "not on list" account, and any total my parts didn't add up to. If there is nothing to check, write "Check: nothing."

My note:
<!-- prompt-end -->

---

Tested on ten made-up notes (a misspelt bank, a dog groomer, a split shop, a pound-sterling coffee, an account that isn't on the list, parts that don't add up to the total): all ten came back right.

Where it comes from in Ledger: the category rule is in the voice-entry prompt (`src/lib/extract-transaction.ts`, lines 79–81: "MUST be exactly one of these labels … If nothing fits, use "Uncategorized"") and the name rule is in the assistant's prompt (`src/lib/assistant/prompt.ts`, lines 17–20: "Match spoken or misspelled names to the closest listed account … never invent one"). In the app there's a second guard the prompt can't give you: a category that isn't on the list is dropped by the code itself, so the entry lands in Uncategorized or is sent back to the AI to fix. Here, that guard is you reading the table.

*From Munir Abbasi · AI coach*
