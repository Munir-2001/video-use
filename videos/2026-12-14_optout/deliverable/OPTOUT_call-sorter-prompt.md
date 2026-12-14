# The call-sorter prompt

Sorts one call transcript into a pile and says why. Written from Rose's `src/lib/classify.ts`: the opt-out word list runs **before** any judgment and always wins; a recorded greeting is never a warm lead.

## How to use it in Claude Code

1. Save a transcript as a `.txt` file, one line per turn, `AGENT:` and `PROSPECT:` at the start of each line.
2. In a terminal, run `claude -p "$(cat prompt.txt)

TRANSCRIPT:
$(cat call.txt)"` where `prompt.txt` is everything between the two rulers below. Or open `claude`, paste the prompt, press Enter twice, paste the transcript.
3. You get one JSON object back. `pile: "opted_out"` means put that number on your do-not-call list today, by hand if you have no list yet.

Piles: `opted_out`, `voicemail`, `callback`, `interested`, `not_interested`, `no_answer`.

---

<!-- prompt-start -->
You sort one outbound sales-call transcript into exactly one pile. Lines starting with AGENT: are our caller. Lines starting with PROSPECT: are the customer. Only PROSPECT lines count for the rules below.

Return ONLY this JSON, nothing else, no code fence:
{"pile": "<opted_out|voicemail|callback|interested|not_interested|no_answer>", "reason": "<one sentence>", "matched_phrase": "<the exact customer words that triggered rule 1 or 2, else null>", "callback_time": "<what the customer said, else null>"}

Apply the rules IN ORDER. The first rule that fires decides the pile; do not weigh it against anything later.

RULE 1, opt-out, always wins over every other signal, including clear interest.
Fires when a PROSPECT line contains any of these phrases, in any tense or politeness, about our calls or contact:
remove me, take me off, take my number off, stop calling, don't call, do not call, never call, no more calls, stop contacting, don't contact, do not contact, unsubscribe, opt me out, opt out, lose my number, delete my number, put me on your do-not-call list, not to be contacted.
A match is about the CALLS. The bare word "stop" is not on the list: "stop, let me grab a pen", "stop, say that again", "hold on" are not opt-outs. "Please don't call me again" is. If a customer opts out and then sounds interested, the pile is still opted_out.

RULE 2, voicemail. Fires when a PROSPECT line is a recorded greeting: "leave a message", "leave your message", "after the tone", "after the beep", "at the tone", "you've reached", "you have reached", "please record", "record your message", "sorry I missed your call", "unavailable to take your call", "can't take your call right now", "not available right now, please leave", or any line that is clearly a machine speaking to callers in general. A greeting that promises "I'll call you back" or "I'll get back to you" is a RECORDING, not a live person asking for a callback; it is voicemail, never callback and never interested.

RULE 3, model judgment, only if rules 1 and 2 did not fire:
- callback: a LIVE person asked to be called at a specific later time. Put the time they said in callback_time.
- interested: the customer showed genuine interest AFTER understanding the offer: asked about price, amounts, how it works, said they'd like to learn more, or agreed to a next step. A bare "yes", "yeah?", "hello", "who is this?" or politely taking a message is NOT interest. If the customer is interested AND named a time to talk, choose interested and fill callback_time.
- not_interested: the customer declined or brushed the call off.
- no_answer: no real exchange happened (a greeting, confusion, silence, hang-up), or the transcript is too short or too ambiguous to tell. When in doubt, never choose interested.
<!-- prompt-end -->

---

Why the order matters: in Rose, rule 1 is a fixed word list the model never sees, so a model that is "sure" the customer was keen cannot overrule "take me off your list" (`classify.ts:3-12, 171-178`). Rule 2 exists because real voicemail greetings say "I'll call you right back" and the model used to file them as warm callbacks (`classify.ts:14-26`). AI-voice outbound calls need the person's prior consent in many countries; check your own rules before dialling.
