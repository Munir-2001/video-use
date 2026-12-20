# Plan: the Montage lane (fast-cut photo/clip edits in a chosen vibe)

Planned by Fable 2026-12-20 from four sample reels (S1 low-key, S2 flexy travel, S3 hype/kinetic type, S4 night-city travel). Status: **proposed, not built.**

## 0. What exists and what the plan reuses

- **Studio server** `helpers/studio_ui.py` (1038 lines, stdlib, Host+Origin write check, `scan_video()`, `create_reel()` + `clean_plan()` against `brand/reel_kinds.json`, `templates()`). Already over the 400-line norm, so all montage endpoints go in a **new module** `helpers/studio_montage.py` with 6–8 glue lines in `do_GET`/`do_POST`.
- **Front-end** `studio/app.js` (hash router), `studio/index.html`, `studio/style.css` (timeline track CSS reusable for the beat timeline).
- **Footage-under-a-timeline renderer** `helpers/voiceover.py` (`plan_video_track`, `video_filter`, `segment_command` handles images with `-loop 1`). Closest ancestor of the montage renderer; copy its segment-then-concat shape.
- **Upstream, do not edit**: `helpers/render.py` (import `subtitles_filter()` for `.ass` burning), `helpers/grade.py` (vibe grades live in the vibe JSON as ffmpeg filter strings, not new `PRESETS`).
- **Installed already**: librosa, numpy, scipy, soundfile, Pillow, yt_dlp, parakeet-mlx; ffmpeg-full with `zoompan tblend tmix gblur monochrome rgbashift noise vignette curves colorbalance freezeframes loop tpad xfade drawtext subtitles`. Not installed: anything for faces/cutouts.
- **Conventions kept**: Claude edits, helpers execute; agents never ask; `videos/<date>_<slug>/` + `edit/`; `edit/brief.json`; `edit/feedback.json`; caps; DECISIONS + HOW_IT_WORKS in the same commit.

## 1. Home page and the two lanes

`#/` becomes **Home**: two lane cards. "Talking reel" → existing wizard `#/new` and library (moved to `#/reels`; every existing route and endpoint stays). "Montage" → `#/montage/new`, with intention chips (personal · travel · flex · event · marketing) that pre-fill the wizard. Below: last 8 reels of both lanes with a lane pill. `scan_video()` adds `"lane": brief.get("lane", "talking")`; library gets a lane filter.

Intentions live in **`brand/montage_kinds.json`** (same role as `reel_kinds.json`):

```json
{"intentions": {
  "personal": {"label": "Just a personal reel", "hint": "a day, a look, no ask", "defaults": {"vibe": "low-key", "length_s": 15, "text": "lyric_words", "end_card": false, "bias": "me"}},
  "travel":   {"label": "Travel", "hint": "a city or a trip, pure music", "defaults": {"vibe": "travel", "length_s": 18, "text": "none", "end_card": false, "bias": "places"}},
  "flex":     {"label": "Flex", "hint": "the good stuff, saturated", "defaults": {"vibe": "flexy", "length_s": 15, "text": "lyric_words", "end_card": false, "bias": "things"}},
  "event":    {"label": "Event", "hint": "people first, bright", "defaults": {"vibe": "happy", "length_s": 18, "text": "none", "end_card": false, "bias": "faces"}},
  "marketing":{"label": "Marketing", "hint": "a hook line, brand end card with the keyword", "defaults": {"vibe": "hype", "length_s": 14, "text": "kinetic_cards", "end_card": true, "bias": "product"}, "then": "publisher"}},
 "statuses": ["media", "indexed", "cut", "preview", "notes", "done"],
 "vibe_cap": 8}
```

Intention = *why* (defaults, end card, extra agents). Vibe = *how it feels* (overridable).

## 2. Vibe system

**Where:** `brand/vibes/<slug>.json` + `README.md`, `index.md`, `<slug>.jpg` (contact sheet of *our* first render, never a sample frame). Cap 8. Samples in `brand/vibes/_samples/` (git-ignored except `links.md`). Not in `templates/` (prose script shapes, cap 12) or `cards/` (atoms).

**Schema** (`brand/vibes/low-key.json`, numbers from S1: median shot 0.77 s, p10–p90 0.27–3.4 s):

```json
{"slug": "low-key", "label": "Low-key", "feel": "quiet luxury, moody, unbothered",
 "learned_from": [{"file": "snapgram.io_1wg93u3wzydi.mp4", "date": "2026-12-20",
   "measured": {"duration_s": 14.8, "median_shot_s": 0.77, "shot_s_p10_p90": [0.27, 3.4], "cuts_on_grid_pct": 0.86, "mean_luma": 0.21, "mean_sat": 0.18, "flash_frames": 1, "bw_shots": 1, "cutout_shots": 1}}],
 "length_s": {"min": 12, "ideal": 15, "max": 18}, "profile": "vertical",
 "frame": {"treatment": "cover", "bg": "#000000", "window_fraction": null},
 "rhythm": {"shot_s": {"min": 0.4, "typ": [0.6, 1.0], "max": 3.4}, "snap": "beat", "holds_per_15s": [1, 2], "hold_s": [2.5, 3.4], "stutter": false},
 "hook": {"max_s": 1.0, "rule": "the money shot first (close-up or a face), something moving inside the first second"},
 "grade": {"filter": "eq=contrast=1.18:brightness=-0.04:saturation=0.55,curves=master='0/0 0.2/0.14 0.8/0.84 1/1',colorbalance=bs=0.04:bh=-0.03,vignette=PI/5", "photos_same": true},
 "photo_motion": {"allowed": ["punch_in", "ken_burns"], "scale": [1.0, 1.08], "never_static_over_s": 0.6},
 "punctuation": {"flash": {"per_15s": [1, 2], "frames": 2, "color": "#FFFFFF", "on": ["drop", "section_start"]},
                 "bw":    {"per_15s": [1, 2], "contrast": 1.3},
                 "cutout":{"per_15s": [0, 1], "frames": 6, "fill": "#FFFFFF", "bg": "#000000", "needs": "person"},
                 "stutter": {"per_15s": [0, 0]}, "whip": {"per_15s": [0, 0]}, "glitch": {"per_15s": [0, 0]}, "light_leak": {"per_15s": [0, 0]}},
 "text": {"mode": "lyric_words", "words_per_cue": [1, 2], "font": "body", "size_px": 54, "color": "#FFFFFF", "accent": null, "y_fraction": 0.5, "case": "lower"},
 "transitions": ["hard_cut"], "sound": {"music": "user", "sfx": "none"},
 "never": ["crossfade", "scale on a face above 1.08", "two photos in a row longer than 1 s each"],
 "notes": "walking, car, mirror, watch, desk, window: everyday things shot like a trailer"}
```

**Initial set (6, cap 8):**
- `low-key` (S1) — above.
- `flexy` (S2) — sat 1.25 teal/orange, snap `half_beat`, shots 0.45–0.9 s, flash 2–3, whip 1–2, cutout 1, lyric words with one accent colour.
- `hype` (S3) — `text.mode: kinetic_cards`, clip↔card alternation ≈0.4 s, glitch 1, light_leak 2, red caps keyword.
- `travel` (S4) — shots 0.25–0.4 s, stutter bursts (2–3 × 2 frames), `window_in_black` for horizontal sources, no text, bw 2–3.
- `happy` (derived) — warm bright grade, faces first, snap beat, whip 1, no bw.
- `brand` (marketing) — brand palette for text cards and end card, `hype` rhythm.

## 3. Learn a vibe from a sample

Command **"learn a vibe from <file|url> [as <slug>]"** (mirrors "make a template from <url>"):
1. url → yt-dlp (public, no cookies) into `brand/vibes/_samples/`; file → copied there; line in `_samples/links.md`.
2. `helpers/vibe_measure.py <sample>` → `<stem>.measure.json` + `<stem>_2fps.jpg` + `<stem>_hook_8fps.jpg`. Measures only: cut times (scene detect), per-shot luma/sat, flash frames (luma > 0.95), B&W shots (sat < 0.05), stutters (dHash), the sample's beat grid + `cuts_on_grid_pct`, aspect/duration. Text presence is read by the agent from the sheets.
3. **`vibe` agent** (new, opus) reads measure.json + sheets, writes or merges `brand/vibes/<slug>.json`, adds the index line. Patterns only. At cap: merge into the closest vibe or name one to retire.

## 4. Media intake

**Folder layout:** `videos/<date>_<slug>/media/` (photos + clips), `music/`, `edit/`. Inputs stay out of the top level so `scan_video()` doesn't treat them as talking takes. `.gitignore`: `videos/**/media/*`, `videos/**/music/*`, `brand/vibes/_samples/*`, `!brand/vibes/_samples/links.md`. HEIC → JPEG on upload via macOS `sips`.

`edit/brief.json` gains:
```json
{"lane": "montage", "mode": "clips", "footage": [], "voice": [],
 "montage": {"intention": "personal", "vibe": "low-key", "music": "music/track.mp3", "music_in_s": null,
             "length_s": 15, "lyrics": "", "export_without_music": true, "notes": "...", "updated": "..."}}
```

**`helpers/media_probe.py videos/<folder>`** → `edit/media_index.json` + `edit/sheets/` (8-frame sheet per clip; 24-thumb numbered photo grids). Measured only: size, orientation, duration, fps, sharpness (Laplacian variance), luma/sat, per-second motion + `peak_motion_s`, dHash + `dup_of`, (phase 3) faces at 1 fps.

```json
{"updated": "...", "sheets": ["edit/sheets/photos_01.jpg", "edit/sheets/clip_03.jpg"],
 "items": [
  {"file": "media/IMG_0032.jpg", "kind": "photo", "w": 3024, "h": 4032, "orientation": "portrait", "sharpness": 412.5, "luma": 0.31, "sat": 0.22, "dhash": "a1b2…", "dup_of": null, "sheet": "edit/sheets/photos_01.jpg", "sheet_index": 7},
  {"file": "media/clip_03.mov", "kind": "clip", "w": 1080, "h": 1920, "fps": 30, "duration_s": 8.4, "orientation": "portrait", "motion": [{"t": 0, "v": 0.02}], "peak_motion_s": 4.2, "sharpness": 380.1, "luma": 0.4, "sat": 0.3, "faces": [{"t": 1.0, "n": 1, "box": [0.3, 0.1, 0.4, 0.5]}], "sheet": "edit/sheets/clip_03.jpg"}]}
```

Semantic tags come from the **`curator` agent** (new, sonnet, vision), not a local model — it reads the sheets and writes `edit/media_tags.json`:
```json
{"items": {"media/IMG_0032.jpg": {"tags": ["watch", "close-up", "indoor"], "people": "me", "hero": true, "note": "money shot"},
           "media/clip_03.mov": {"tags": ["walking", "street", "night"], "people": "me", "best": {"in_s": 4.2, "why": "turns to camera"}}},
 "drop": [{"file": "media/IMG_0040.jpg", "why": "blurry duplicate of 0032"}]}
```

## 5. The edit pipeline

Command **"make a montage for videos/<folder>"**:

1. `media_probe.py` → index + sheets.
2. `helpers/beat_grid.py music/<track>` (librosa: beats, onsets, RMS per beat, downbeats, HPSS for vocal onsets; `--lyrics` best-effort Parakeet) → `edit/beat_grid.json`:
```json
{"file": "music/track.mp3", "duration_s": 182.3, "bpm": 92.1, "beats": [0.31, 0.96], "half_beats": [], "downbeats": [0.31, 2.92], "onsets": [],
 "energy": [{"t": 0.31, "rms": 0.12}], "drops": [{"t": 24.6, "rise": 0.35}], "sections": [{"start": 0, "end": 24.6, "energy": 0.3}],
 "loud_windows_15s": [24.6, 52.1], "vocal_onsets": [], "lyrics": "edit/lyrics.json"}
```
3. **curator** → `media_tags.json`.
4. **`montage_editor` agent** (new, opus) writes `edit/montage.json`: music in-point, hook shot per vibe rule, every shot on grid lines, punctuation within budgets, photo motion, text words, `why` per shot. No strategy gate (the vibe is the strategy; 15 s renders are cheap); critic still runs before you see it.

```json
{"version": 1, "lane": "montage", "vibe": "low-key", "intention": "personal",
 "profile": "vertical", "width": 1080, "height": 1920, "fps": 30, "total_duration_s": 15.0,
 "music": {"file": "music/track.mp3", "in_s": 24.6, "grid": "edit/beat_grid.json", "fade_out_s": 1.0, "export_without_music": true},
 "grade": "vibe",
 "shots": [
  {"id": "s01", "start": 0.0, "end": 0.93, "kind": "photo", "src": "media/IMG_0032.jpg", "frame": {"fit": "cover", "x": 0.5, "y": 0.4}, "motion": {"type": "punch_in", "from": 1.0, "to": 1.06}, "fx": [{"type": "bw", "contrast": 1.3}], "why": "hook: the watch, the money shot"},
  {"id": "s02", "start": 0.93, "end": 1.67, "kind": "clip", "src": "media/clip_03.mov", "in_s": 4.2, "frame": {"fit": "cover", "x": 0.55}, "fx": [], "why": "turn to camera on beat 2"},
  {"id": "s07", "start": 6.5, "end": 6.7, "kind": "cutout", "src": "media/clip_01.mov", "in_s": 2.0, "fx": [], "why": "silhouette on the drop"},
  {"id": "s09", "start": 7.4, "end": 7.9, "kind": "clip", "src": "media/clip_05.mov", "in_s": 1.0, "frame": {"fit": "window_in_black", "window_fraction": 0.62}, "fx": [{"type": "stutter", "repeats": 3, "frames": 2}], "why": "..."},
  {"id": "t01", "start": 9.43, "end": 9.83, "kind": "text_card", "text": {"small": ["I am", "supposed to be"], "big": "DIFFERENT", "big_color": "#D7263D"}, "why": "..."}],
 "cut_fx": [{"t": 6.5, "type": "flash", "frames": 2}, {"t": 9.43, "type": "whip", "frames": 4}],
 "text": {"mode": "lyric_words", "words": [{"start": 0.4, "end": 0.9, "text": "some"}, {"start": 0.9, "end": 1.6, "text": "bands", "color": "#B388FF"}]},
 "end_card": null}
```

5. **`helpers/montage_render.py videos/<folder> --preview`**: `--check` first (cuts within one frame of a grid line unless `"free": true` with a `why`; gapless to `total_duration_s`; files exist; budgets ≤ vibe). Per-shot segments (photo → `zoompan`; clip → `-ss` + cover crop via `reframe.crop_box` or window-in-black pad; `bw` → `monochrome`+`eq`; `stutter` → frame loop; `cutout` → phase-3 mask; vibe grade per segment); `cut_fx` as 1–2-frame white segments (flash) or `gblur`+`tblend` (whip); lossless concat; lyric words as `.ass` burned last; `text_card` as PIL frames. Music trimmed from `in_s`, faded, two-pass loudnorm via `sound_mix`, muxed → `edit/preview.mp4`, plus `edit/preview_nomusic.mp4`. Split: `montage_fx.py` (pure filter builders), `montage_render.py`, `montage_captions.py`.
6. **critic** gets a "Montage" section: cut-to-grid (≤33 ms), punctuation counts vs vibe, hook rule, no two static photos in a row, duration, LUFS/TP, word readability, never-show list.
7. Fix loop ≤ 3.
8. Variants: `edit/variants/B/montage.json` = different hook shot, same grid → `final_B.mp4`. Marketing intention then runs the publisher.

## 6. UI for the montage lane

`studio/montage.js` (new, routed from `app.js` for `#/montage/*`):
- **Wizard** `#/montage/new` — intention → name → media drop (many files, HEIC ok) → music (upload, or "I'll add the sound in the IG app" + optional reference track for the grid only) → vibe picker → lyric line + notes → Create.
- **Montage page** `#/montage/<folder>` — preview player; beat timeline (grid ticks, shot blocks with thumbnails, flash/bw/cutout marks, word marks) reusing `.track/.seg/.mark` CSS; media grid (thumb, tags, sharpness/dup flags); notes at timecodes → `edit/feedback.json`; **Swap shot** writes a structured note (`"swap s07 for media/IMG_0041.jpg"`) that "apply my notes" executes; "Regenerate" shows the chat command.
- Back-end `helpers/studio_montage.py`: `create_montage()`, `save_media_upload()`, `read_montage()`, `vibes()`, `montage_kinds()`; endpoints `POST /api/montage/new`, `POST /api/montage/media/<folder>`, `POST /api/montage/brief/<folder>`, `GET /api/montage/<folder>`.
- MVP = wizard + page with timeline and notes. Later = swap-shot, vibe previews, lane filter.

## 7. Phases

**Phase 0 — contracts (half a day).** `brand/montage_kinds.json`, `brand/vibes/README.md`, `index.md`, `low-key.json`, `.gitignore` lines, CLAUDE.md Layout, DECISIONS entry. Test: `tests/test_vibes.py` (required keys, budgets are pairs).

**Phase 1 — MVP: one 15 s low-key montage from a folder (2–3 days).** `media_probe.py` (no faces), `beat_grid.py`, `montage_fx.py`, `montage_render.py`, `montage_captions.py`, agents `montage_editor.md` + `curator.md`, critic "Montage" section, CLAUDE.md / HOW_IT_WORKS / DECISIONS. Tests: beat grid on a synthetic 120 bpm click track; probe on generated PNGs (sharpness order, dHash dups, sheet layout); fx filter strings and geometry; `--check` rejects off-grid cuts, gaps, missing files, over-budget punctuation. **Acceptance:** ~20 photos + 5 clips + a track → 14–16 s `edit/preview.mp4`, every seam within one frame of the grid, 1–2 flashes, 1 B&W shot, −14 LUFS / −1 dBTP, critic PASS, and you say the rhythm reads like S1.

**Phase 2 — UI lane (1–2 days).** `studio/montage.js`, `helpers/studio_montage.py`, Home + `#/reels`, lane in `scan_video`. Tests in `tests/test_studio_montage.py`; existing tests stay green. **Acceptance:** the Phase 1 folder can be created and reviewed from the browser; old wizard and library unchanged.

**Phase 3 — people and more vibes (2 days).** mediapipe face detection + selfie segmentation (`--faces`, `cutout` shots); `flexy`, `travel`, `happy`; window-in-black, stutter, whip; lyric placement on vocal onsets. **Acceptance:** a travel montage from mixed 16:9 + 9:16 sources with stutter bursts and windows.

**Phase 4 — learning and marketing (2 days).** `vibe_measure.py`, `vibe` agent, "learn a vibe from" (re-run on the four samples to replace hand numbers), `hype` + `brand` with `text_card` shots, end card, publisher hookup, swap-shot UI, variants, vibe preview jpgs.

## 8. Risks and recommendations

- **Music licensing.** Trending IG sounds can't be embedded legally. Always write `final.mp4` (your own track) and `final_nomusic.mp4` (same cut, silent), cut starting on a downbeat so you can align the in-app sound by its first beat; "reference track for the grid only" builds the grid from a track that is never muxed. Default `export_without_music: true`.
- **STYLE.md conflicts (your call).** Montage grammar breaks three talking-lane rules: palette ("never another accent colour"), captions (sentence case, 2–3 words, lower band), "nothing changes on a word I did not say". Recommendation: one dated STYLE line — "Montage lane: the vibe's grade, text colour and word placement apply; brand palette only for the marketing end card." Hard cuts, flash, whip are compatible with "hard cuts only".
- **Photo-heavy inputs.** Every photo moves (enforced by `--check`), duplicates dropped, never two photos > 1 s back to back, clips get the holds.
- **Vertical vs horizontal sources.** Output always 9:16; cover-crop at an agent-chosen `x` by default; `window_in_black` only where the vibe says; critic flags upscale > 1.5x.
- **Faces/cutouts.** mediapipe (faces + segmentation, fast on M-series). Risk: no wheel for Python 3.13 — check at Phase 3; fallback OpenCV Haar faces and no cutout, then rembg (170 MB model).
- **Lyric words.** Transcribing a mixed track is unreliable — you paste the lyric line in the wizard, the agent places words on vocal onsets.
- **Scene detection on samples** under-counts similar-shot cuts and over-counts flashes — the vibe agent corrects against the 8 fps hook sheet.
- **Performance.** ~25 segments per 15 s; expect < 60 s per preview.
- **Context cost.** The editor reads sheets and JSON only, never raw media.

### Critical files
- `helpers/studio_ui.py` — glue, `scan_video` lane, `state()` additions
- `helpers/voiceover.py` — segment→concat model for `montage_render.py`
- `studio/app.js` — router, upload form, timeline markup
- `.claude/agents/planner.md`, `editor.md` — agent file shape
- `brand/reel_kinds.json` — one-source-of-truth pattern
