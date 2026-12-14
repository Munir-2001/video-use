# The four-pile call-outcome sheet

How Rose sorts every outbound call, taken from its own code. Rose is the dashboard; an AI voice makes the calls; a model (Groq, Llama-class) reads the transcript afterwards and names a pile. Two rules run *before* the model and cannot be overruled by it. File paths are inside the Rose repo (`src/`).

## The one rule that always wins

**"Stop calling" beats the model.** Before any model sees the transcript, Rose scans the *customer's* lines for these exact phrases: `remove me`, `take me off`, `stop calling`, `don't call`, `do not call`, `unsubscribe`, `opt me out` (`lib/classify.ts:5-6`). One hit and the call is `opted_out`, full stop; the model is never asked (`classify.ts:171-178`). The same instant the number goes on the workspace's do-not-call table (`app/api/webhook/route.ts:329-336`). A text message saying `STOP`, `UNSUBSCRIBE`, `QUIT`, `CANCEL`, `END` or `OPTOUT` does the same (`app/api/sms/inbound/route.ts:15, 65-80`).

## The piles

| Pile | What Rose looks for | What happens next |
|---|---|---|
| **Opted out** | Any of the exact phrases above in a customer line. No judgment involved. (`classify.ts:5-12`) | Number added to the do-not-call table; lead marked `opted_out`; never dialled by this workspace again. Nobody calls back. (`webhook/route.ts:329-336`, `lib/agent/dialer.ts:330-345`) |
| **Voicemail** | Second rule, also before the model: a recorded greeting. Phrases: `leave a message`, `after the tone/beep`, `you've reached`, `please record`, `sorry I missed your call`, `can't take your call right now`. The code comment says it plainly: a recording that promises "I'll call you right back" fools the model into `callback`, so Rose forces `voicemail` instead. (`classify.ts:14-26, 180-187`) | Rose's AI redials later: 4 hours after the first try, 27 hours after the second, 45 after the third, until `max_attempts` (default 2) is used up. (`lib/agent/retry-policy.ts:13, 23`; `supabase/full_setup.sql:48`) An optional "sorry I missed you" email goes out only when the phone network itself said a machine answered. (`webhook/route.ts:363-382`) |
| **Callback** | The model's rule: "a LIVE person asked to be called at a specific later time" and the time is written down as a real timestamp in the customer's own timezone ("Monday morning" = 9:00 local). (`classify.ts:42-43, 50`) | **Rose's AI calls back, not you.** The lead is parked until the requested time, then redialled by the agent. (`retry-policy.ts:47-50`; `dialer.ts:283-285`) A callback is deliberately *not* counted as a win and does not appear in the interested queue. (`webhook/route.ts:16-19`) |
| **Interested** | "Genuine interest AFTER understanding the offer": asked about rates or amounts, said they'd like to learn more, or agreed to a next step. A bare "yes", "yeah?", "hello" or "who is this?" is *not* interest, and when in doubt the model must never pick this pile. (`classify.ts:51, 54`) | The only "warm" pile. The customer gets a welcome email, your team gets an alert with the summary, and the lead sits in the Interested queue for **you** to ring back. (`webhook/route.ts:19, 411-471`) |
| Not interested | The customer declined or brushed the call off. (`classify.ts:52`) | Terminal. Not redialled. (`retry-policy.ts:13`) |
| No answer | Nothing meaningful happened: a greeting, confusion, silence, hang-up. Also the safe default when the classifier itself cannot run. (`classify.ts:53, 190-197, 237-242`) | Redialled on the same 4 h / 27 h / 45 h spacing as voicemail. |
| Bad number | Toll-free and out-of-territory numbers are retired by the dialler before any call. (`dialer.ts:311-321`) | Never dialled. |

The meeting-booking campaign type has three more (`meeting_booked`, `not_decision_maker`, `needs_review`); a receptionist taking a message is explicitly *not* interest (`classify.ts:58-69`).

## The three guards (checked on every tick, before every call)

1. **Calling window, in the customer's timezone.** Rose works out the timezone from the business's state first, then the phone's area code, then falls back to Eastern (`lib/timezone.ts:109-115`). A call is allowed only Monday to Friday between the configured start and end hour *in that zone*, default 09:00-18:00 (`timezone.ts:173-194`; `full_setup.sql:44-45`). If an area code straddles two zones, the window must be open in both (`timezone.ts:122-126`; `dialer.ts:146-152`). The "Call now" button can widen the window, but only to the legal 8 am-9 pm band, never past it (`dialer.ts:31-32, 212-213`). If the customer says where they are on a call, that overrides the guess (`webhook/route.ts:341`).
2. **Daily cap.** Default 30 calls per day per workspace (`full_setup.sql:47`), counted from the calls actually placed since the start of the business day in New York time, so the counter resets at midnight Eastern and not on the server's clock (`dialer.ts:37, 215-221`; `timezone.ts:210-222`). The cap is spread evenly across the window, at most `calls_per_tick` (default 3) per minute, and each lead is tried at most `max_attempts` times (`dialer.ts:223-250, 349`). Manual "Call now" is still capped.
3. **Do-not-call list.** Every number about to be dialled is checked against the workspace's suppression table; anything on it is dropped even if the lead row looks eligible. If the list cannot be read, Rose places **no calls at all** rather than risk one ("fail closed") (`dialer.ts:330-345`).

Two things an owner might not expect: the do-not-call list is **per workspace**, so an opt-out on one campaign does not protect the number on another (`webhook/route.ts:330`); and Rose pauses the whole campaign by itself when the phone-line balance runs low (`dialer.ts:193-204`).

## Consent

AI-voice outbound calls need the person's prior consent in many countries (the US TCPA, the UK PECR, most of the EU). Rose stores a `consent_source` per lead (`lib/types.ts:48`) but cannot know whether that consent is real. Check your own rules before dialling anyone.
