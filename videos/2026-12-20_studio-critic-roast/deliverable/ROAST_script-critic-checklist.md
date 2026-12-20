# The script-critic checklist

The checks my AI script critic runs on every reel script before I film, rewritten so you can run them on your own drafts: a quote, a client letter, a proposal, a script. It roasts the draft; it never writes it.

## The three it checks first

1. **Does the first line name a real moment?** Not "I hope this finds you well." The reader's situation, in 12 words or fewer: the late invoice, the deadline next Friday, the question they asked you on the call.
2. **Does something change every few lines?** In a video, the picture changes every few seconds. On paper, every paragraph must move the reader forward. Mark any stretch that repeats itself or explains what they already know.
3. **Does any claim go past what you can prove?** Every number, result, client name or promise: could you show the evidence tomorrow if asked? If not, cut it or soften it to what is true.

## The rest of the list

4. **Is it one idea?** If it asks for two things or explains two things, which one goes?
5. **Does it fit the kind of document it is?** Your quotes have lines a quote must have (scope, price, what is not included, the date it runs out). Name them for each kind of document, and check they are all there.
6. **Is there one clear ask at the end?** One action, one named thing. Not "let me know your thoughts, and also we could book a call, and here's a link."
7. **Does it break your own rules?** Words you never use, things you never promise, anything from your never-share list (another client's name, internal prices, private files).
8. **Does it read aloud?** Read every sentence out loud. Flag the ones you would never say to the person's face.
9. **Is everything you mention delivered?** Every item named in the text has a line, an attachment or a section. Nothing promised and then missing.

## What it gives back

- **A verdict:** send it, fix first, or rewrite.
- **Numbered fixes**, most important first. Each one quotes the line, says what is wrong, and suggests a concrete change.
- **Three new opening lines** to pick from, each built a different way (the result first, a before and after, the reader's moment).

**It only flags. You decide.** The critic never rewrites the draft. You read the fixes, keep the ones you agree with, and pick an opening or keep your own. Your judgment is the part it cannot do.

## How to use it with Claude Code

1. **Write your own list.** Copy the nine questions above into a file called `my-checklist.md`. Change them to fit your work: add the lines every quote must have, the words you never use, the claims you can prove.
2. **Turn it into an agent.** Open Claude Code in that folder and paste: *"Make a sub-agent called draft-critic in .claude/agents/draft-critic.md. It reads the draft I name and my-checklist.md, checks every item and quotes the line for each, then writes a verdict (send / fix first / rewrite), numbered fixes, and three new opening lines. It never rewrites the draft and never asks me questions."*
3. **Run it before you send anything.** Save the draft in the same folder and say: *"Use draft-critic on proposal-acme.md."* Read the fixes, decide, edit the draft yourself, and run it again until it says send.

## Example: the checklist run on one of my own scripts

I ran it on my reel script "Read everything, never press send" (the read-only agent reel, same batch as this one).

- **Verdict: fix first** (one fix).
- **Passed:** first line names the moment in 10 words ("Let the agent read everything. Never let it press send."); something new on screen every two or three seconds; one idea; one ask at the end (comment one word, get one named file); every rule it mentions is on the checklist card.
- **Fix 1:** "Every decision goes into a log nobody can (edit)." My proof says the log is *append-only*: entries can only be added. "Nobody can edit" goes a step past that. Fix: "a log that can only be added to", or keep the line and make sure the file I send says exactly that.
- **Note, not a fix:** at 43 seconds it runs longer than my usual opinion reels. I kept it, because five rules need the room. That was my call, not the critic's.

What would you check first? Reply and tell me.

---
From Munir Abbasi · AI coach
