# STYLE.md — my rules

One rule per line. Each line ends with `(date · origin)`. Origins: `seed` = initial setup, `review` = from my notes on a video, `rule` = I said "make this a rule". Newest at the bottom of each section. Agents read this every session and the critic checks every line.

## Captions
- Sentence case, never ALL CAPS. (2026-11-16 · seed)
- 2–3 words per cue. (2026-11-16 · seed)
- Word-synced highlight: the word being spoken is brighter and slightly larger than the rest of the cue. (2026-11-16 · seed)
- Vertical (9:16): captions sit in the lower band, centre ≈ 68 % down, just under the chin: never over my face, never in the bottom 20 %. (2026-11-16 · rule)
- Catchy text is its own layer: a new idea opens with a 2–4 word title, heavy sans, exactly one accent word in flame. Captions never repeat the title's words while it is on screen. (2026-11-16 · seed)
- Text beside my face goes in a card in the empty side of the frame, never across the face. (2026-11-16 · seed)
- Captions are applied last, after every overlay, so nothing hides them. (2026-11-16 · seed)
- Captions are big (96 px at 1080x1920, 80 px at 1080p) and they move: the spoken word pops in and each cue rises into place. Static subtitles are wrong. (2026-11-16 · rule)
- Caption look: on the paper panel plain ink, no outline, no shadow; over my face white with a 2 px edge and a soft shadow, never a heavy black outline. (2026-11-17 · review)
- Two layout exceptions to the size and band lines above: in a `split_top` stretch the captions are a smaller line (64 px) at the panel's bottom edge (y ≈ 0.465); a hook or call-to-action stretch may use the `big` preset, still 2–3 words per cue, at 120 px, y 0.64, with the CTA pill under it. One word per cue is never used. (2026-11-16 · rule)
- When my face fills the lower half of a face_full shot (head top below y 0.45), the hook/CTA captions and the CTA pill go above my head (captions y ≈ 0.24, pill ≈ 0.34), never across the face. (2026-11-17 · review)

## Framing and safe areas
- Vertical: the bottom 20% and the right edge stay clear of captions and graphics (platform UI lives there). (2026-11-16 · seed)
- Graphics never cover my mouth or eyes when I am on screen. (2026-11-16 · seed)
- The scenery changes every 5–8 s. My face is for the personal lines (hook, an opinion, the CTA), a couple of seconds each; the informational parts drop my video and show the animation alone (graphic_full, up to ~8 s, a change every ≤ 3 s). (2026-11-17 · review)

## Cuts and pacing
- Hard cuts only between shots. No crossfades, no dissolves, no wipes. Elements inside a shot may slide, pop and fade (brand/motion.md). (2026-11-16 · seed; clarified 2026-11-17)
- Cut on word boundaries, pad 30–200 ms, prefer silences ≥ 400 ms. (2026-11-16 · seed)
- When I repeat a sentence, the last complete attempt wins. (2026-11-16 · seed)
- Never more than one new graphic element per 3 seconds. (2026-11-16 · seed)
- Every named thing gets a visible mark on its own spoken word (box, flash, band, fill); nothing on screen changes on a word I did not say. (2026-11-17 · review)
- Windows never sit still: they drift while holding, slide when one replaces another, and the cursor moves between targets. (2026-11-17 · review)
- Use the shots where I'm looking into the lens. Between takes of the same line, the one with my eyes on the camera wins, even over a later take. When I look down to read mid-line and no clean take exists, cover that stretch with a screen or a graphic instead of my face. (2026-12-20 · rule)
- My face is never static: every face shot (face_full, and my half of split_top) slowly pushes in for focus (about 1.00 → 1.08 over the shot, linear, barely noticeable). On an interrupt (a "But…", "So…", a question or a turn: the RE-HOOK, a contradiction) the frame zooms out fast (about 1.12 → 1.00 in 300–400 ms, ease-out) on that word, then the slow push-in starts again. Never a zoom on a word I did not say. (2026-12-20 · rule)

## Sound
- Music sits about −12 dB under speech. (2026-11-16 · seed)
- At most ~8 sound effects per 30 s, each tied to a visible event on screen. (2026-11-16 · seed)
- Final mix: −14 LUFS integrated, true peak ≤ −1 dBTP. (2026-11-16 · seed)
- No audio pops at cuts: 30 ms fades at every boundary. (2026-11-16 · seed)

## Palette
- One palette, always: paper #F3EEE4 panels with ink #141418 text, flame #F4502A as the only accent (cobalt #1F5BFF for a second emphasis), near-black #0B0B0F only for full-frame cards. Never another accent colour. (2026-11-16 · rule)

## Never show
- Cigarettes. (2026-11-16 · seed)
- Private screens (notifications, chats, passwords, unblurred desktops). (2026-11-16 · seed)
- Confidential client data or Innova data. (2026-11-16 · seed)
- Other people's faces without their consent. (2026-11-16 · seed)

## Process
- No paid APIs. Everything renders locally. (2026-11-16 · seed)
- Nothing is shown to me before the critic has passed it. (2026-11-16 · seed)
- Scripts are complete, natural spoken sentences; no telegraphic fragments, no dropped words; every named thing sits inside a sentence. (2026-11-17 · review)
- Every script ends with the list of assets (screenshots, recordings) to capture into videos/<folder>/assets/ before I record. (2026-11-17 · review)

## Simplicity
- Scripts are simple to say and simple to follow: one engaging hook, one simple story told in order (a moment → what happened → what it means), everyday words, short sentences I can say from memory after one read. No lists of three-plus rules, no stacked facts, no numbers I have to recite. If a line needs the screen to make sense, it is too complex. (2026-12-20 · review, after recording the true-spending reel)

## Retention
- Every script gives the viewer a reason to watch to the end: a hook that promises value or intrigue, an open loop by ~5 s answered only at the end, a mid-reel re-hook (an attention-grabbing question or turn) at 40–60% of the runtime, and the payoff before the teaser and the CTA. Every reel leaves the viewer something usable even if they never comment. (2026-12-20 · rule)

## Endings
- Every reel ends with one spoken line teasing the next system I'm working on, then the CTA. This week: the "comment a word, get a DM" system on my own Instagram (OpenReply, open source, self-hosted, free). I didn't write OpenReply, so say "setting up", never "I built". (2026-12-20 · rule)
