# Three times is a tool  ·  target 35 s · vertical · 2026-12-20

## Say this (read to camera)
You've pasted the same prompt three times, so it should be a (tool). [pause]
Bookkeepers do it with invoices, office managers with forms, and consultants with (reports). [pause]
Three things turn that chat into a (tool). [pause]
The first is your instruction, written once and saved as a file that Claude Code runs with one (command). [pause]
The second is one folder it works on, so you just drop the new PDFs (in). [pause]
The third is a fixed output: every file renamed, sorted by month, and listed in one (spreadsheet). [pause]
Anything it can't read, it lists, and that list is the one you check (yourself). [pause]
Follow for more like this.

(8 sentences, 104 words: about 35 s at my usual pace. If the take runs past 36 s, cut "and consultants with reports" from line 2 first, then "written once and" from line 4. Never cut the last full line before the CTA: it is the judgment of the reel.)

## Beats → graphics (pre-plan for the planner)
| # | words I say | what appears | card | layout | caption preset |
|---|---|---|---|---|---|
| 1 | "You've pasted the same prompt three times, so it should be a tool." | Frame 1 already moving: the title lands in the top third, "Pasted 3 times? Make it a tool.", with "tool" in flame; the "3" counts up 0→3 in 300 ms on **three** with one soft tick | kinetic-title-accent-word | face_full | big (never repeats the title's words while it is up) |
| 2a | "Bookkeepers do it with invoices," | Hard cut to split_top: a drawn chat window slides up and a sent-message bubble "Rename these invoices by date and supplier" pops on **invoices**, with a mono chip "×1" | window-mockup-slide-up (drawn variant, chat window) | split_top | panel |
| 2b | "office managers with forms," | The same bubble pops again under the first, slightly faded copy, chip "×2", on **forms** | window-mockup-slide-up (drawn variant, chat window) | split_top | panel |
| 2c | "and consultants with reports." | A third copy, chip "×3" in flame, on **reports**; the three bubbles dim to 40 % except the flame chip | window-mockup-slide-up (drawn variant, chat window) | split_top | panel |
| 3 | "Three things turn that chat into a tool." | Hard cut to graphic_full: title "Three things" at the top, three empty step cards slide up as one row ("step 1 of 3", "step 2 of 3", "step 3 of 3"), outlines only; on **tool** the row settles | step-icon-card-row (3 cards, 1 column x 3 rows) | graphic_full | paper_full |
| 4a | "The first is your instruction, written once and saved as a file" | Card 1 floods flame with the label "file" on **first** (0.6 s), then hard cut to a window with `04a_command.png`: push-in on the file tab `invoices.md` on **file**, pan to the prompt's first line on **instruction**; mono kicker "[ 01 / 03 ]" above the window | step-icon-card-row → window-mockup-slide-up (screenshot variant) | split_top | panel |
| 4b | "that Claude Code runs with one command." | The window slides to `04b_run.mov`: the terminal, `/invoices` typed on **one command** (push-in on the typed line, flame ring), Enter, the first "Reading …" lines start scrolling | window-mockup-slide-up (live screen variant, zoom beats) | split_top | panel |
| 5 | "The second is one folder it works on, so you just drop the new PDFs in." | Kicker swaps to "[ 02 / 03 ]"; the window slides to `05_folder_before.png` (Finder, messy names): push-in on the folder name on **folder**, pan across the messy filenames (scan_0034.pdf, Invoice (2).pdf…) on **PDFs**; a drawn PDF icon drops into the folder on **in** | window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 6a | "The third is a fixed output: every file renamed," | Kicker swaps to "[ 03 / 03 ]"; the window slides to `06a_folder_after.png`: push-in on one renamed file `2026-10-04_…_212.50.pdf` on **renamed** | window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 6b | "sorted by month," | Pan up to the month folders (2026-10, 2026-11, 2026-12), flame ring on them on **month** | window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 6c | "and listed in one spreadsheet." | The window slides to `06b_index.png`: `index.csv` open, push-in on the header row (new name, supplier, date, total) on **spreadsheet**; a cobalt chip "same every month" pops beside it | window-mockup-slide-up (screenshot variant) | graphic_full | paper_full |
| 7a | "Anything it can't read, it lists," | The window slides to `07_cannot_read.png`: push-in on the end of the reply, flame ring on the one file it could not read, on **lists** | window-mockup-slide-up (screenshot variant) | split_top | panel |
| 7b | "and that list is the one you check yourself." | The step row from beat 3 returns small above the window with all three cards filled; a fourth chip "you check" pops in cobalt on **yourself** | step-icon-card-row (recap state) | split_top | panel |
| 8 | "Follow for more like this." | Hard cut to my face, tighter; big cues; a flame pill "Follow" slides up on **Follow**; the last frame hard-cuts back to beat 1's opening title for the loop | big-words-cta-caption | face_full | big |

Scenery: face (0–4.0 s) → split_top chat bubbles (4.0–8.5) → graphic_full three empty cards (8.5–11.3) → split_top command file + run (11.3–17.4, a slide swap at about 14.6) → graphic_full messy folder (17.4–22.0) → graphic_full output, three views (22.0–27.8) → split_top "could not read" + recap (27.8–33.0) → face_full CTA (33.0–35.0). Something changes every 1–2 s; one new element per 3 s, since the bubbles, kicker swaps, pans and rings are changes inside one window.

## Assets to capture
First make the demo folder (it does not exist yet; none survive from the old terminal reel): `videos/2026-12-20_chat-to-tool/demo/invoices/` with 8 made-up invoice PDFs from made-up suppliers ("Harbour Print", "Northgate Stationery", "Bluewater Cleaning"…), dates across October to December, messy names (`scan_0034.pdf`, `Invoice (2).pdf`, `IMG_2231.pdf`, `final FINAL.pdf`…), plus **one image-only scan with no text layer** so the run has something it cannot read. No real company, person, address or bank detail on any of them. Copy the folder to a neutral path like `~/Desktop/invoices-demo/` so no `/Users/...` path with your name shows. Save the first-job prompt (the code block only, without the "keyword TERMINAL" header) as `~/Desktop/invoices-demo/.claude/commands/invoices.md`, so typing `/invoices` in Claude Code runs it. Run it once off camera to check it works, then reset the folder and record. Terminal and editor fonts at 20 pt or larger, dark or light theme matching the paper panels, no other tabs, no notifications, no account email in the Claude Code header.

| # | file | what | highlight on which word | type |
|---|---|---|---|---|
| 4a | `assets/04a_command.png` | The editor with `.claude/commands/invoices.md` open: the tab name and the whole prompt readable | the file tab on "file"; the first line of the prompt on "instruction" | screenshot, PNG 2x |
| 4b | `assets/04b_run.mov` | Terminal in `~/Desktop/invoices-demo`, Claude Code open; type `/invoices`, hold 1 s, press Enter, let it start reading files; hold 3 s on the first lines of output | the typed `/invoices` on "one command" | screen recording, about 8 s, 2x (the typing and the output move) |
| 5 | `assets/05_folder_before.png` | Finder, list view, the `invoices-demo` folder before the run: the 8 messy PDF names | the folder name on "folder"; the filenames on "PDFs" | screenshot, PNG 2x |
| 6a | `assets/06a_folder_after.png` | Finder, list view, after the run: the month folders expanded, the renamed files (`YYYY-MM-DD_supplier_total.pdf`), `index.csv`, and the one unread scan left where it was | a renamed file on "renamed"; the month folders on "month" | screenshot, PNG 2x |
| 6b | `assets/06b_index.png` | `index.csv` opened in Numbers or Quick Look: the header row and the 7 rows | the header row on "spreadsheet" | screenshot, PNG 2x |
| 7 | `assets/07_cannot_read.png` | The end of Claude Code's reply in the terminal, where it lists the file it could not read | the unread file's name on "lists" | screenshot, PNG 2x |

Never in any frame: a real invoice, a real supplier or client name, your home folder path, an API key, the account email, other terminal tabs, notifications, a real ChatGPT or Claude chat history (the chat in beat 2 is drawn).

## Recording notes
- framing: beats 1 and 8 are face_full; beats 2, 4 and 7 are split_top, so keep the face in the lower half, eyes at about 0.62 of frame height and the head top below 0.50. Beat 8 is a tighter hard-cut reframe of the same take, with room above the head for the pill.
- pace: a bit quicker than the build reels; this is the reach slot. A short beat after "three times", after each profession in line 2, and after "first", "second" and "third", so the kicker swaps land on them. Say "check yourself" slowly; it is the judgment line.
- pointing: glance up at the panel on "Bookkeepers" and on "Anything it can't read"; eyes on the lens for the hook and "Follow".
- captions: `big` on the hook and the CTA; `panel` in split_top; `paper_full` in graphic_full. No template is set, so no template caption or sound rules apply.
- sound: one tick on the "3" counter, one soft pop per chat bubble (3), one whoosh per push-in (max 4 per window), one pop when the follow pill lands; about 8 effects in 35 s. Music −12 dB under speech if `brand/music` has a track.
- screen recording to capture separately: only `04b_run.mov` (typing `/invoices` and the first output). Everything else is a still; the planner moves the camera inside the windows.

## CTA
Follow for more like this. · no keyword (goal `views`) · no promise beyond more of the same

## Assumptions
- Followed no template (`plan.template` is empty). I used the `explainer` rhythm (hook, then three named beats, each a card, a change every 2–3 s) and the `views` goal (no tool name in the first line, broad wording, CTA at most "follow for more").
- Pillar **informational** (queue row r35). Series **How to build it** (`teach`), project **tools** (Claude Code and the start-here files), reach slot.
- Hook: rewritten from the plan's "Pasted the same prompt three times? That's a tool, not a chat." The original opens on a fragment, and "Have you pasted…" would be too close to `hooks.md`'s banned "Have you ever…". Pattern: **call-out by situation** ("if you still…" family, one of the reach-slot options), with the stake by word 5. 12 spoken words. On-screen line: "Pasted 3 times? Make it a tool." Hook mode `action`: no profession in line 1, and line 2 names the three types from `plan.for`. "Claude Code" first appears in line 4.
- "Runs with one command": the reel saves the first-job prompt as a Claude Code custom command (`.claude/commands/invoices.md`, run as `/invoices`). That is the plainest real way to show "the instruction saved as a file". The prompt text is `brand/files/start-here/first-job-prompt.md`, unchanged; only its old "TERMINAL" header is left out, because r51 retitles it FIRST.
- Every output claim comes from that prompt: renamed to `YYYY-MM-DD_supplier_total.pdf`, moved into month folders, `index.csv` with new name, supplier, date and total, and unreadable files left in place and listed at the end. The reel says nothing the prompt does not ask for.
- The demo folder needs to be made tonight: 8 made-up PDFs plus one image-only scan, so the "could not read" list is real and not staged in post. The plan's `needs` line says none survive from the old reel. I did not build them; that is a deliverable/demo job, not the script's.
- The chat in beat 2 is drawn, not a screenshot of a real chat app, so no chat history or third-party logo appears.
- Line 2 is said as a general habit of each owner type, not as a claim about anyone's results. `proof.md` holds none, and the script claims none.
- No price, no programme, no "join", no "book a call", no "HIPAA compliant", and none of `voice.md`'s banned phrases. Rule 1b: the viewer leaves with a test (three pastes means a tool) and the three parts of a tool (a saved instruction, a folder, a fixed output). The judgment stays with them: they write the instruction and they check the list.
