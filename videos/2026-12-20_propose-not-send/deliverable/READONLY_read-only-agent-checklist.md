# The read-only agent checklist

Five rules for your first AI agent: let it read everything, never let it press send. They come from a supplier agent I built for a client. Each rule has why it matters and one way to enforce it.

## 1. It reads everything, but it never writes to the business system.

**Why:** reading can't break anything. Writing can: a wrong delivery date, a changed order, a deleted record. If the agent can only read, the worst it can do is suggest something wrong.

**Enforce it:** give the agent its own login to your business system that can view but not change anything. Don't rely on telling it "don't write"; take away the ability.

## 2. It proposes, and a person approves every action.

**Why:** the agent is fast; you know the context it doesn't. Every email, change or reply waits as a proposal until someone who knows the business says yes.

**Enforce it:** the agent has no "send" button of its own. It writes proposals to a list, and only a person clicking Approve makes anything happen.

## 3. Every decision goes into a log that can only be added to.

**Why:** when someone asks "why did this happen?", you can answer: what the agent read, what it proposed, who approved it, and when. Nothing can be quietly tidied up afterwards.

**Enforce it:** store the log where the agent and the app can add new lines but cannot change or delete old ones (an append-only file or table), and keep a copy outside the agent's reach.

## 4. A guard refuses real data in tests.

**Why:** tests get copied, shared and left lying around. Real customer emails, supplier names or prices in a test file are a leak waiting to happen.

**Enforce it:** a check that runs before every save or commit and stops it if it finds real data (real email addresses, customer files, a live connection). Tests only point at the made-up folder.

## 5. Every demo runs on made-up data.

**Why:** demos end up on screens, in recordings and in slides. Made-up suppliers and orders show exactly how it works without showing anyone's business.

**Enforce it:** one switch that loads a folder of invented data and puts a visible "Synthetic data" badge on the screen. No badge, no demo.

## Where it stops is your call

You know which action can't be undone in your business. That is where the agent stops and a person takes over. Draw that line before anything is built.

## How to use it with Claude Code

1. **Put the rules in the project.** Paste the five rules above into the `CLAUDE.md` file of your agent's project, so Claude Code reads them every session.
2. **Check what you have.** Ask: *"Go through these five rules one by one. For each, show me exactly where it's enforced in this project, or tell me it isn't."*
3. **Close the gaps.** For each rule marked missing, ask Claude Code to add the enforcement from this sheet plus a test that fails if the rule is ever broken. Run the tests before anything touches real data.

Which inbox would you let an agent read first, and what must it never do on its own?

---
From Munir Abbasi · AI coach
