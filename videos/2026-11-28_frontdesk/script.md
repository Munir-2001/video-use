# Your front desk misses calls  ·  target 42 s · vertical · 2026-12-11

## Say this (read to camera)
Dentists, your front desk misses (calls).
Watch one get (answered). [pause]
I had Claude Code build a missed-call text-back for a (made-up) practice. [pause]
Now a second phone calls it, and (nobody) picks up. [pause]
Within thirty seconds, a text comes back with two open (slots). [pause]
The caller replies with a (two). [pause]
And that slot lands in the (booking sheet) for the desk to confirm. [pause]
Everything lives in that sheet; the program just reads the slots and (writes back). [pause]
Only a first name and a time go through it, nothing (clinical). [pause]
Comment "FRONTDESK" and I'll send you the text-back prompt and the booking-sheet (template).
How many calls does yours miss in a (week)?

(~109 words · ~42 s with the pauses)

## Beats → graphics (pre-plan for the planner)
| # | words I say | what appears | card | layout | caption preset |
|---|---|---|---|---|---|
| 1 | "Dentists, your front desk misses calls." | title above my head, words landing on speech: "Nobody *answered*." (different words from the captions, accent on "answered") | kinetic-title-accent-word | face_full | big |
| 2 | "Watch one get answered." | title holds; on "answered" the accent word flashes flame; hard cut out on the sentence end | kinetic-title-accent-word | face_full | big |
| 3 | "I had Claude Code build a missed-call text-back for a made-up practice." | window slides up with the Claude Code session playing (asset 01); push-in on the typed prompt on "Claude Code", second push-in on the folder name `maple-street-dental` on "made-up practice" | window-mockup-slide-up (live screen) | split_top | panel |
| 4 | "Now a second phone calls it, and nobody picks up." | phone window (asset 02, portrait screen inside the window) shows "Calling Maple Street Dental…"; push-in on the call screen on "calls", ring-out / "Call ended" on "nobody" | window-mockup-slide-up (live screen) | graphic_full | paper_full |
| 5 | "Within thirty seconds, a text comes back with two open slots." | same window: the text arrives; a small counter "0:30" ticks up in the corner on "thirty seconds"; push-in on the two slot times with flame ring on "slots" | window-mockup-slide-up (live screen) + counter from two-panel-compare-counter | graphic_full | paper_full |
| 6 | "The caller replies with a two." | same window: "2" typed and sent; ring on the sent bubble on "two" | window-mockup-slide-up (live screen) | graphic_full | paper_full |
| 7 | "And that slot lands in the booking sheet for the desk to confirm." | sheet window slides in from the right as the phone window slides out left (asset 03); the new row appears; flame outline on the row on "booking sheet", push-in on the "to confirm" status cell on "confirm" | window-mockup-slide-up (live screen) | split_top | panel |
| 8 | "Everything lives in that sheet; the program just reads the slots and writes back." | screenshot of the whole sheet (asset 04); push-in on the "Free slots" column on "slots", pan 250 ms to the "Reply" / "Booked" column on "writes back"; drawn cursor moves between them | window-mockup-slide-up (screenshot) | split_top | panel |
| 9 | "Only a first name and a time go through it, nothing clinical." | editorial card on paper: checklist rows tick in on their words, "first name ✓" on "first name", "time ✓" on "time", "clinical notes ✗" (cobalt strike) on "clinical"; small mono footnote under it: "reference build · use at your own risk · your vendors sign BAAs" | kinetic-title-accent-word (editorial / checklist variant) | graphic_full | paper_full |
| 10 | "Comment "FRONTDESK" and I'll send you the text-back prompt and the booking-sheet template." | hard cut to my face; big captions with "Frontdesk" in flame and quotes; pill "Comment “Frontdesk”" enters with the first cue; mono tagline "text-back prompt + booking-sheet template" on "template" | big-words-cta-caption | face_full | big |
| 11 | "How many calls does yours miss in a week?" | pill and tagline hold; captions only; last frame hard-cuts to the opening frame for the loop | big-words-cta-caption | face_full | big |

Rhythm check: face 0–6 s (beats 1–2), screens 6–37 s with a push-in, ring or swap every 2–3 s and a layout change every 5–8 s (split_top → graphic_full → split_top → graphic_full), face 37–42 s for the CTA. The promised thing (the call ringing out) is on screen by ~11 s.

## Assets to capture
Drop these into `videos/2026-11-28_frontdesk/assets/`. Everything uses the made-up practice "Maple Street Dental" and made-up names; no real patient, no real phone numbers visible, no notifications, no API keys.

| # | file | what | highlight on which word | type |
|---|---|---|---|---|
| 3 | `01_claude-code-build.mp4` | Terminal in a folder named `maple-street-dental`, Claude Code open. Type the one-sentence prompt (it is the prompt you will DM), press enter, let it write the text-back program and the sheet connection. Hold 3 s on the prompt line, 3 s on the folder name in the header, 3 s on the finished file list. Before recording: close `.env`, never `cat` a key, hide the account phone number. Speed is fixed in the edit; record it real-time. | prompt line on "Claude Code"; folder name on "made-up practice" | screen recording (moves: typing, code appearing) |
| 4–6 | `02_phone-call-and-text.mp4` | Phone screen recording on the second phone (Do Not Disturb on, notification previews off). The test number is saved as a contact named "Maple Street Dental" so its digits never show. Dial it, let it ring out until "Call ended", go to Messages, wait for the text (keep the status-bar clock visible so the under-30-seconds gap is real), hold 3 s on the text with the two slots, type "2", send, hold 3 s on the sent bubble. | call screen on "calls"; "Call ended" on "nobody"; the two slot times on "slots"; the sent "2" on "two" | screen recording (moves: call, text arriving, typing) |
| 7 | `03_sheet-new-row.mp4` | The booking sheet "Maple Street Dental · bookings" open in the browser, zoomed so the columns read at phone size (browser at 125–150 %, bookmarks bar and other tabs hidden). Start recording before you send the "2" in asset 02, hold until the new row appears (first name "Sam", the slot time, status "to confirm"), then hold 3 s on the row and 3 s on the status cell. | the new row on "booking sheet"; the "to confirm" cell on "confirm" | screen recording (moves: the row appears) |
| 8 | `04_sheet-columns.png` | The same sheet after the booking, full width, columns visible in this order: Free slots · First name · Time · Status (or Booked). Two or three made-up rows. No other columns, nothing clinical, no phone numbers. | "Free slots" column on "slots"; Status/Booked column on "writes back" | screenshot (PNG, 2x) |

Beats 1, 2, 9, 10, 11 are face or drawn cards; no asset needed.

## Recording notes
- framing: vertical, portrait camera if you can (the scrapling laptop take was soft after the 9:16 reframe). Beats 3, 7 and 8 are split_top, so keep the head in the lower half with headroom: eyes at ~0.62 of frame height, top of the hair below 0.52 (last time the panel edge sliced the hair). Hook and CTA reuse the same framing; the title and the CTA pill sit above your head.
- pace: one take, ~2.6 words per second, a real half-second pause at every [pause] so the editor can cut and the windows can land on the next word. Lean on the word in (parentheses). Say "FRONTDESK" as one word, clearly, then a beat before "and I'll send you".
- where to look: to camera throughout; on beats 3–9 your face is mostly off screen (graphic_full) or below the panel, so no pointing needed; a small upward glance on "booking sheet" helps the split_top cut.
- the hook: say it flat and certain, not as a question; "Watch one get answered" slightly slower.
- the last line is a real question; say it like you want the number, then hold your face still for one second after "week" for the loop cut.
- screen recordings to capture separately: assets 01–03 above. Do assets 02 and 03 together (two devices, start the sheet recording first) so the row really appears after the "2". Record each at least twice; the editor picks the clean run.
- captions (no template set): standard rules; "Frontdesk" in flame with quotes on beat 10, sentence case on screen even though it is typed in caps in the comment.
- sound (no template set): one soft whoosh per push-in (max 4 per window), one tick when the sheet row appears, one pop when the CTA pill lands; keep it under ~8 effects for 42 s. Optional: the real ring-out tone from the phone recording, ducked under speech, on beat 4.

## CTA
Comment "FRONTDESK" and I'll send you the text-back prompt and the booking-sheet template. How many calls does yours miss in a week? · keyword "FRONTDESK" · promise: the missed-call text-back prompt plus the booking-sheet template (first name and time only, nothing clinical), sent by DM, plus one question back (how many calls a week the desk misses)

## Assumptions
- No `plan.template` set, so the script follows the screen_demo type (real screens, one asset per beat, 35–45 s) and the comments goal (keyword in quotes + the named file); target 42 s, inside the 30–45 s build range from `hooks.md` 4c.
- Series: **Build your own** (`plan.series` build_your_own); job: phone & bookings; slot: build.
- Hook mode: **person** (from the queue row r01 and pillars rule 1: the build is specific to a two-person dental front desk). The hook is the queue's line kept word for word: "Dentists, your front desk misses calls. Watch one get answered." Pattern: **call-out** (person + situation), with the demo promise of **I built X, shown first** in sentence two; the stake ("misses calls") lands by word 5; 9 spoken words; no tool name until sentence three; nothing from the "Never" list. The on-screen title is the shorter line "Nobody answered." so it never repeats the captions.
- The practice is made up: "Maple Street Dental", caller "Sam". Swap both freely; they only appear on screen, not in the spoken script.
- "Within thirty seconds" is said only because the phone recording shows it with the status-bar clock; if your build takes longer, change the line to the time it actually takes (proof boundary: nothing said that the screen does not show).
- I did not say "in one afternoon" or any build time: it is not in `proof.md` and not on screen. Add it only if the Claude Code recording shows it.
- Regulated-profession rule (pillars 7): the reel says which data never goes in (beat 9) and carries the "reference build · use at your own risk · your vendors sign BAAs" footnote on that card; the same note belongs at the top of the DM file. The words "HIPAA compliant" appear nowhere.
- Rule 1b (system, not fact): beat 8 is the way of thinking: the sheet is the memory and the program only reads it and writes back.
- CTA follows pillars rule 3: one keyword, one named file pair by DM, one question back; no price, no programme, no "join", no "book a call".
- The text-back itself needs a phone number that can send texts (a trial account with an SMS provider on a test number). That is your build's setup, not a studio tool; the studio side uses no paid API.
- `plan.links` is empty, so there was nothing to read beyond the brief and queue row r01.
- Voice check: no banned phrases from `voice.md`; "missed-call text-back" is the only coined term and it explains itself.
