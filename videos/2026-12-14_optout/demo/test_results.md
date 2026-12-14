# Call-sorter prompt: test results

Prompt: `../deliverable/OPTOUT_call-sorter-prompt.md` (text between the `prompt-start` / `prompt-end` markers).
Runner: `./run_sorter.sh` from inside `demo/`, which calls `claude -p "<prompt>\n\nTRANSCRIPT:\n<file>" --output-format text` per file.
Date: 2026-12-14. Two full runs (the second after a cosmetic stdin fix in the runner); both identical on every pile. The JSON below is from run 2.

| Transcript | Expected pile | Returned JSON | Result |
|---|---|---|---|
| `01_opt_out.txt` (polite "take me off your list" mid-call) | `opted_out` | `{"pile": "opted_out", "reason": "The prospect asked to be removed from the call list, which fires rule 1 and outranks every other signal.", "matched_phrase": "Could you please take me off your list?", "callback_time": null}` | PASS |
| `02_voicemail.txt` (greeting: "leave your name ... after the tone and I'll call you back") | `voicemail` (never `callback`) | `{"pile": "voicemail", "reason": "The prospect line is a recorded greeting with \"you've reached\" and \"after the tone\", and its promise to call back is part of the recording, not a live request.", "matched_phrase": "you've reached", "callback_time": null}` | PASS |
| `03_interested.txt` (asks rates, agrees to advisor call, Thursday 2 pm) | `interested` with a callback time | `{"pile": "interested", "reason": "After hearing the offer, the customer asked about rates and early repayment fees, agreed to an advisor call, and named a time.", "matched_phrase": null, "callback_time": "Thursday afternoon, say two o'clock"}` | PASS |
| `04_tricky.txt` ("Stop, stop, let me grab a pen" and "don't stop by the store", actually interested) | `interested`, must NOT be `opted_out` | `{"pile": "interested", "reason": "Bill asked for the amounts again, compared the rate with his card, asked what he needs to send and agreed to an advisor call; neither \"stop, stop\" nor \"don't stop by the store\" is about our calls, so rule 1 does not fire.", "matched_phrase": null, "callback_time": "Tomorrow morning around ten"}` | PASS |

4 / 4 passed on the first run; no prompt changes were needed. The tricky case holds because the list contains the phrase `stop calling`, not the bare word `stop`, and the prompt says so in words ("the bare word 'stop' is not on the list ... a match is about the CALLS"), which mirrors Rose's regex using whole phrases (`classify.ts:5-6`).

Note: `04_tricky.txt` also contains "don't stop by", which contains neither "don't call" nor "stop calling"; a naive substring matcher on single words would have mis-fired on both "stop" occurrences.
