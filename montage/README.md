# montage/ — the Montage lane

Fast-cut, beat-locked edits from my own photos and clips, in a chosen vibe. A separate product from the talking reels in `videos/`: nothing here reads or writes `videos/`, `templates/`, `cards/` or `brand/`, and nothing there reads this folder. It reuses the repo's libraries (ffmpeg with libass, librosa, Pillow, numpy) and imports a few pure functions from `helpers/` (never edits them).

**I add the music myself in Instagram.** Every render is silent by default (`edit/final.mp4`). The cut still needs a beat grid: it comes from a reference track I drop in `music/` (used for timing only, never put in the file) or from a BPM I type. The reel starts on a downbeat so the in-app sound lines up by its first beat.

## Layout
```
montage/
  README.md        this file (the contract)
  STYLE.md         montage rules, one per line; the talking-reel STYLE.md does not apply here
  kinds.json       intentions (personal / travel / flex / event / marketing) → default vibe, length, text mode
  vibes/           <slug>.json one vibe each (cap 8), index.md, <slug>.jpg = sheet of OUR first render in it
  samples/         reference reels (media git-ignored), links.md, <stem>.measure.json (kept) + sheets (local only, git-ignored: frames of someone else's reel)
  tools/           the montage helpers (execute only, never choose)
  tests/           pytest for tools/
  projects/<YYYY-MM-DD_slug>/
    brief.json     what I asked for (written by the studio wizard or by chat)
    media/         my photos and clips (git-ignored)
    music/         optional reference track for the beat grid (git-ignored, never muxed)
    edit/          media_index.json, sheets/, media_tags.json, beat_grid.json, montage.json,
                   critic.md, feedback.json, preview.mp4, final.mp4, variants/<X>/montage.json
  projects/index.md  one line per project: `- folder · intention · vibe · status`
```

## brief.json
```json
{"name": "Dubai weekend", "slug": "dubai-weekend", "created": "2026-12-20T13:00:00",
 "intention": "travel", "vibe": "travel", "length_s": 18, "text": "none",
 "grid": {"source": "track", "file": "music/ref.mp3", "in_s": null, "bpm": null},
 "lyrics": "", "notes": "", "status": "media"}
```
`grid.source`: `"track"` (beat grid from `grid.file`; `in_s` null = the agent picks the loudest window) or `"bpm"` (synthetic grid at `grid.bpm`, first beat at 0). `text` ∈ `kinds.json` → `text_modes`. `lyrics`: the words to show for `lyric_words` (I paste them; the editor places them on the beat), or the statement for `kinetic_cards`. `status` ∈ `kinds.json` → `statuses`.

## edit/media_index.json (tools/probe.py; measured only)
```json
{"updated": "...", "sheets": ["edit/sheets/photos_01.jpg", "edit/sheets/clip_media_clip03.jpg"],
 "items": [
  {"file": "media/IMG_0032.jpg", "kind": "photo", "w": 3024, "h": 4032, "orientation": "portrait",
   "sharpness": 412.5, "luma": 0.31, "sat": 0.22, "dhash": "a1b2c3d4e5f60718", "dup_of": null,
   "sheet": "edit/sheets/photos_01.jpg", "sheet_index": 7},
  {"file": "media/clip03.mov", "kind": "clip", "w": 1080, "h": 1920, "fps": 30.0, "duration_s": 8.4,
   "orientation": "portrait", "motion": [{"t": 0.0, "v": 0.02}], "peak_motion_s": 4.2,
   "sharpness": 380.1, "luma": 0.4, "sat": 0.3, "dhash": "...", "dup_of": null,
   "sheet": "edit/sheets/clip_media_clip03.jpg", "sheet_times": [0.53, 1.58]}]}
```
`sheet_index` is 1-based (the number printed on the tile). `sheet_times` (clips) are the 8 tile timestamps. `dup_of` points at the sharpest member of a near-duplicate group (dHash hamming ≤ 6).

## edit/media_tags.json (montage_curator agent, from the sheets)
```json
{"items": {"media/IMG_0032.jpg": {"tags": ["watch", "close-up", "indoor"], "people": "me", "hero": true, "note": "money shot"},
           "media/clip03.mov": {"tags": ["walking", "street", "night"], "people": "me", "best": {"in_s": 4.2, "why": "turns to camera"}}},
 "drop": [{"file": "media/IMG_0040.jpg", "why": "blurry duplicate of 0032"}]}
```

## edit/beat_grid.json (tools/beat_grid.py; measured only)
```json
{"source": "track", "file": "music/ref.mp3", "duration_s": 182.3, "bpm": 92.1,
 "beats": [0.31, 0.96], "half_beats": [0.31, 0.635, 0.96], "downbeats": [0.31, 2.92], "onsets": [],
 "energy": [{"t": 0.31, "rms": 0.12}], "drops": [{"t": 24.6, "rise": 0.35}],
 "sections": [{"start": 0.0, "end": 24.6, "energy": 0.3}], "loud_windows": [{"start": 24.6, "length_s": 15, "energy": 0.82}]}
```
A `bpm` grid has the same keys (`file` null, `onsets`/`energy`/`drops` empty, `downbeats` every 4th beat, `duration_s` = max(60, 2 × length_s)). Track `loud_windows` are the 3 loudest non-overlapping windows starting on a downbeat, loudest first, `energy` normalised to the track's loudest beat.

## edit/montage.json (montage_editor agent; the renderer's only input)
Times are OUTPUT seconds from 0. `in_s` on `music` is where the grid's time 0 of the reel sits in the track (grid times minus `in_s` = output times).
```json
{"version": 1, "vibe": "low-key", "intention": "personal",
 "width": 1080, "height": 1920, "fps": 30, "total_duration_s": 15.0,
 "music": {"grid": "edit/beat_grid.json", "in_s": 24.6, "mux": false},
 "grade": "vibe",
 "shots": [
  {"id": "s01", "start": 0.0, "end": 0.93, "kind": "photo", "src": "media/IMG_0032.jpg",
   "frame": {"fit": "cover", "x": 0.5, "y": 0.4}, "motion": {"type": "punch_in", "from": 1.0, "to": 1.06},
   "fx": [{"type": "bw", "contrast": 1.3}], "why": "hook: the watch"},
  {"id": "s02", "start": 0.93, "end": 1.67, "kind": "clip", "src": "media/clip03.mov", "in_s": 4.2,
   "frame": {"fit": "cover", "x": 0.55, "y": 0.5}, "fx": [], "why": "turn to camera on beat 2"},
  {"id": "s03", "start": 1.67, "end": 2.1, "kind": "clip", "src": "media/clip05.mov", "in_s": 1.0,
   "frame": {"fit": "window", "window_fraction": 0.62}, "fx": [{"type": "stutter", "repeats": 3, "frames": 2}], "why": "..."},
  {"id": "s04", "start": 2.1, "end": 2.3, "kind": "cutout", "src": "media/clip01.mov", "in_s": 2.0, "fx": [], "why": "silhouette on the drop"},
  {"id": "t01", "start": 2.3, "end": 2.7, "kind": "text_card",
   "text": {"small": ["I am"], "big": "DIFFERENT"}, "why": "..."}],
 "cut_fx": [{"t": 0.93, "type": "flash", "frames": 2}, {"t": 2.1, "type": "whip", "frames": 4}],
 "words": [{"start": 0.4, "end": 0.9, "text": "some"}, {"start": 0.9, "end": 1.6, "text": "bands", "accent": true}],
 "free": []}
```
- `kind`: `photo` | `clip` | `cutout` (subject as a solid silhouette on the vibe's bg) | `text_card` (black card, small + big words in the vibe's `text` style).
- `frame.fit`: `cover` (crop to 9:16 at `x`,`y` 0–1 centre) | `window` (the source, scaled to `window_fraction` of the width, centred on the vibe's `frame.bg`).
- `motion.type` (photos): `punch_in` (scale from→to, centred on x,y) | `ken_burns` (scale from→to plus a drift `dx`,`dy` in fractions of the frame) | `none` (only if the shot is ≤ `never_static_over_s`).
- `fx[]`: `bw` (`contrast`), `stutter` (`repeats` × `frames`: the first `frames` frames repeat `repeats` times, then the shot plays on), `glitch` (`frames`: rgb shift + noise on the first n frames), `light_leak` (`frames`: overexposed warm bloom fading in/out).
- `cut_fx[]` at a seam `t`: `flash` (`frames` of the vibe's flash colour replacing the first frames after `t`), `whip` (`frames` of directional blur across the seam).
- `words[]`: `lyric_words` captions burned last as one cue each (vibe `text` style; `accent: true` → the vibe's accent colour).
- `free[]`: shot ids whose start is allowed off the grid; each needs a `why` on the shot.
- Optional: `text.big_color` on a `text_card` overrides the big word's colour; `color` on a `flash` overrides the vibe's flash colour; `grade` may be `"none"` or an explicit ffmpeg chain instead of `"vibe"`. A `cutout` may take a photo as `src`.

## tools/ (execute only)
| file | does |
|---|---|
| `probe.py <project>` | media → `edit/media_index.json` + `edit/sheets/` |
| `beat_grid.py <project> [--bpm N \| --file F]` | brief grid → `edit/beat_grid.json` |
| `render.py <project> --check \| --preview \| --final [--variant B] [--force]` | `--check` validates `montage.json` (exit 1 on errors). `--preview` = 1080x1920 CRF 22 veryfast (~10 s for 15 s), `--final` = 1080x1920 CRF 18. Output `edit/preview.mp4` / `edit/final.mp4`, variants `preview_B.mp4` / `final_B.mp4`, silent; `*_with_ref.mp4` only with `music.mux`. Refuses to render with check errors unless `--force`. Sets `brief.status` to `preview` / `done` (not for variants). |
| `check.py` | the rules `--check` runs (grid within 1 frame on the vibe's snap lines, gapless, files, 1.5x cover limit, shot lengths, photo motion, two photos > 1 s, budgets scaled per 15 s, words/cards only from `brief.lyrics`, `music.in_s` on a downbeat) |
| `fx.py` · `captions.py` · `frames.py` | filter strings · the `.ass` words · text cards and cutout frames |
| `measure.py <sample.mp4>` | sample → `samples/<stem>.measure.json` + `<stem>_2fps.jpg` + `<stem>_hook_8fps.jpg` |

Cutouts use mediapipe selfie segmentation (installed in `.venv`; the model, a free public file, is cached in `~/.cache/montage/`); a frame where it finds no person, or a machine without mediapipe, falls back to a high-threshold luma key and the render says so. Text uses Inter from `brand/fonts/` (read-only, the one exception to "nothing here reads brand/"), else Helvetica. Tests: `.venv/bin/python -m pytest montage/tests -q`.

## Commands (said in chat, from the repo root)
- **"make a montage for montage/projects/<folder>"** (or "cut the montage") — `tools/probe.py` → **montage_curator** → `tools/beat_grid.py` → **montage_editor** writes `edit/montage.json` → `tools/render.py --check` then `--preview` → **montage_critic** → fix loop (max 3) → preview. Variant B (another hook shot, same grid) when asked.
- **"apply my notes on montage/projects/<folder>"** — `edit/feedback.json` → montage_editor changes `montage.json` → re-render → critic.
- **"final for montage/projects/<folder>"** — `tools/render.py --final` → `edit/final.mp4` (silent) and, if `music.mux` is true, `edit/final_with_ref.mp4`.
- **"learn a vibe from <file|url> [as <slug>]"** — sample into `samples/` (yt-dlp for a public url, no cookies) → `tools/measure.py` → **montage_vibe** writes or merges `vibes/<slug>.json` and the index line.
- **"open the studio"** — Home → **Montage**: wizard (intention → name → media → grid → vibe → words/notes), project page (preview, beat timeline, media, notes).

## Agents (`.claude/agents/`)
| agent | model | does |
|---|---|---|
| montage_curator | sonnet | reads the sheets + media_index, writes `edit/media_tags.json` (tags, hero shots, best moment per clip, what to drop) |
| montage_editor | opus | the vibe + grid + tags + brief → `edit/montage.json`, every shot on the grid, punctuation inside the vibe's budgets |
| montage_critic | opus | checks the render against the vibe, the grid and `montage/STYLE.md`; ranked fixes |
| montage_vibe | opus | measure.json + sample sheets → `vibes/<slug>.json` |
