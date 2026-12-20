# Test entries for the pick-from-my-list prompt

All made up. No real accounts, shops or amounts.

## The lists filled into the prompt

MY CATEGORIES:
```
Income
Housing
  Rent
Groceries
Dining
  Coffee
Transport
  Travel
Subscriptions
  Streaming
Shopping
Health
  Gym
Utilities
```

MY ACCOUNTS:
```
Meezan
HBL Visa
Cash
Revolut
```

MY USUAL SHOPS AND PAYEES:
```
Imtiaz
Blue Door Café
Shell
Daraz
Netflix
K-Electric
```

MY MAIN CURRENCY: PKR
TODAY: 2026-12-20 (a Sunday)

## The ten notes

| # | What it tests | The note, as spoken or typed |
|---|---|---|
| 1 | misspelt bank name | 2,500 rupees petrol from Mizan today |
| 2 | fits no category | 35 euros, dog groomer, today |
| 3 | split purchase + loose account name + relative date | Imtiaz yesterday, 1,200 vegetables, 2,000 meat and 450 for a phone charger, on the HBL card |
| 4 | other currency + misspelt shop | four pounds twenty at Blu Door, coffee, on Revolut |
| 5 | category vs sub-category | Netflix 1,100 from Mizan on the 3rd |
| 6 | money in | salary came in, 180,000 into Meezan |
| 7 | shop spelling + weekday date | K electric bill 8,400 paid from Meezan last Friday |
| 8 | account not on the list | gym fee 5,000 from JazzCash |
| 9 | second no-fit, tempting to invent "Charity" | gave 2,000 to the mosque, cash |
| 10 | parts don't add up to the total | dinner at Kolachi, 6,500 total, 5,000 food and 1,000 tip, Meezan |

## What a pass means

- Every category is copied letter for letter from MY CATEGORIES, or is `Uncategorized`. No new names.
- #2 and #9 come back `Uncategorized` and are named in the Check line.
- Names are matched to my spelling: Mizan → Meezan, HBL card → HBL Visa, Blu Door → Blue Door Café, K electric → K-Electric. Each change is named in the Check line.
- #3 is three lines; #10 is two lines and the Check line says the parts make 6,000, not 6,500.
- #4 is in GBP, #2 in EUR, the rest in PKR.
- #5 picks `Streaming` (the sub-category), not `Subscriptions`.
- #6 is "In" with `Income`.
- #8 keeps what I said ("not on list: JazzCash") instead of dropping it or picking a listed account.
- Dates: #3 → 2026-12-19, #5 → 2026-12-03, #7 → 2026-12-18, the rest → 2026-12-20.
