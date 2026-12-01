# metaphor-turn

## Source
Instagram reel `DgU9uOyM83N` by @khianeys, posted 2026-11-29, 40,015 likes / 104 comments
at capture (2026-12-01), 20 s, 1080×1920, 30 fps. Caption: "Lock in bro! #motivation".
Speech: "If you throw an axe at a wooden target, it might get stuck. Where you don't want
to get stuck is in the same place you were last year." Speech ends at 7.3 s; the last
12.7 s are footage under music. Frames: `frames/0-8s_4fps.jpg`, `frames/0-20s_2fps.jpg`.

## Shape (what it does to the viewer)
1. **A literal metaphor** the viewer can picture, shown as an animation while the sentence
   is spoken. Nothing abstract yet; the eye follows an object.
2. **The turn on one word.** The payoff word ("stuck") is the only red caption, the camera
   is tightest on the object at that moment, and the next sentence reuses the same word
   for the viewer's life. The metaphor becomes the message with no new vocabulary.
3. **The sentence that matters goes huge.** Cut to black; one word at a time, giant,
   italic, white, centred. No picture competes with it.
4. **Then the real thing, no talking.** Footage of the person doing the work, under
   music, for longer than the spoken part. The reel ends on a wide shot of the room.
   The silence is the proof.

Total 20 s. Speech 7 s, words-on-black 2 s, footage 11 s.

## Beats (timing from the source; keep the proportions, not the seconds)
| # | t | spoken | on screen | motion |
|---|---|---|---|---|
| 1 | 0.0–1.3 | "If you throw an axe at a" | 3D figure, axe, target on a blue grid world | figure winds up; the camera already drifting toward the target |
| 2 | 1.3–2.5 | "wooden target," | the axe in flight, target fills the frame | camera follows the object; everything else leaves the frame |
| 3 | 2.5–3.5 | "it might get **stuck**." | extreme close-up: axe head buried in wood; "stuck" in red | the one hard hold of the reel; the object stops, the camera stops |
| 4 | 3.5–5.3 | "Where you don't wanna get stuck" | pull back and tilt down: the figure bent over, small, on the empty grid | the scale flips: the person is now the object |
| 5 | 5.3–7.3 | "is in the same place you were last year." | black; IS · THE · SAME · PLACE · YOU · WERE · LAST · YEAR, one word per frame | each word lands with the voice, nothing else moves |
| 6 | 7.3–20 | (music only) | the creator at a desk from behind, "DO MORE" posters; then a wide of the room | slow push, then a cut to the wide; let it breathe |

## Visual grammar
- One world, one colour: a blue grid plane, one object, one figure. The grid makes the
  camera's movement legible. Faces are never seen; the figure is anyone.
- The camera is the editor: it follows the object, lands on the payoff and stops. No cuts
  inside the metaphor; the turn (beat 4) is a continuous move.
- Scale flip at the turn: object huge → person small. That is the "but".
- Words-on-black is a separate visual mode, not a caption style. Enter it with a hard cut.
- The footage is the opposite of the animation: real, dim, still, long.

## Captions
- Metaphor beats: one word at a time, small (≈ 3% of frame height), bold sans with a
  dark outline, bottom-centre at 85% height, white; the payoff word red; the word changes
  on the voice.
- Words-on-black: one word per frame, ≈ 8% height, heavy italic sans, white, centred.
- Footage: no captions at all.

## Sound
Voice over the metaphor and the words; music starts under the voice and carries the
footage alone. The red word gets the one sound hit if any.

## Swap for us (our jobs, never the tool name first)
The sentence shape is: *"If you [do the physical thing], it might [consequence]. Where you
don't want to [same consequence] is [the viewer's situation]."* Then the real thing: a
screen of the tool running, or the owner's desk, under music.
- memory: "If you write a client's name on a sticky note, it might fall off. Where you
  don't want it to fall off is the chat that forgets by Monday." Footage: the client
  folder filling itself.
- inbox: "If you leave a tap running, the sink fills. Where you don't want the sink to
  fill is your inbox at 8 am." Footage: the drafts folder, seven replies waiting.
- documents: "If you post a letter with the wrong name on it, it comes back. Where you
  don't want it coming back is a client's engagement letter." Footage: the form filling the PDF.
- repetitive: "If you tie a knot the same way a hundred times, your hands learn it. Where
  you don't want your hands doing the learning is the admin a script could do." Footage: the folder sorting itself.
Slot: series (the message) or reach (the metaphor). Length 15–25 s; the footage can be 8 s.

## Cards it uses
Caption card for word-per-beat (bottom, red payoff); a "words on black" caption card (to
add); the motion card for camera-follows-object; sound card for the single hit.

## Engine notes
- The 3D world is not ours to make. Our version of beats 1–4 is a 2.5D HyperFrames scene:
  flat SVG object and figure on a CSS grid plane, camera = transform on a wrapper
  (translate + scale), the hold on the payoff word is a transform freeze, the scale flip
  is one eased transform. Or: a real object on a desk filmed top-down with a phone
  (cheaper, more honest for our brand).
- Beat 5 is a `graphic_full` stretch with word-per-frame captions on black; beat 6 is a
  `screen_window` or raw clip with captions off.
- The planner marks the payoff word at the end of beat 3; the red caption and the camera
  stop share that timestamp.
