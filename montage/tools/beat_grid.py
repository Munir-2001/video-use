"""Beat grid for a montage → edit/beat_grid.json (measured only).

Usage:
    .venv/bin/python montage/tools/beat_grid.py montage/projects/<folder>
    .venv/bin/python montage/tools/beat_grid.py montage/projects/<folder> --bpm 96
    .venv/bin/python montage/tools/beat_grid.py --file some.wav --length 15 --out grid.json

brief.json → grid: `track` analyses grid.file with librosa (beats, half beats,
onsets, RMS per beat, downbeats = the beat phase mod 4 with the strongest mean
onset, drops = biggest RMS rises, sections between drops, loud windows of
length_s starting on downbeats). `bpm` writes a synthetic grid (first beat at 0,
downbeat every 4th beat). The reference track is for timing only; it is never
muxed unless montage.json says music.mux.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import MontageError, inside, project_dir, read_json, write_json  # noqa: E402

SR = 22050
HOP = 512
DROP_WINDOW = 4            # beats either side when measuring an energy rise
MAX_DROPS = 5
MIN_DROP_RISE = 0.08       # rise in normalised RMS that counts as a drop
MAX_WINDOWS = 3
MAX_ONSETS = 2000


# -------- pure grid maths --------------------------------------------------


def r3(values) -> list[float]:
    return [round(float(v), 3) for v in values]


def synthetic_beats(bpm: float, duration: float, first: float = 0.0) -> list[float]:
    if bpm <= 0:
        raise MontageError(f"bpm must be positive, got {bpm}")
    step = 60.0 / bpm
    n = int(np.floor((duration - first) / step + 1e-9)) + 1
    return r3(first + step * np.arange(max(n, 0)))


def half_beats(beats: list[float]) -> list[float]:
    out: list[float] = []
    for a, b in zip(beats, beats[1:]):
        out += [a, (a + b) / 2.0]
    return r3(out + beats[-1:])


def downbeat_phase(strengths: list[float], meter: int = 4) -> int:
    """The beat phase (0..meter-1) whose beats carry the strongest mean onset."""
    if not strengths:
        return 0
    means = [float(np.mean(strengths[p::meter])) if strengths[p::meter] else -1.0 for p in range(meter)]
    return int(np.argmax(means))


def per_beat_energy(beats: list[float], rms_times: np.ndarray, rms: np.ndarray, duration: float) -> list[dict]:
    """Mean RMS between each beat and the next (last beat runs to the end)."""
    edges = list(beats) + [duration]
    out = []
    for a, b in zip(edges, edges[1:]):
        mask = (rms_times >= a) & (rms_times < max(b, a + 1e-3))
        val = float(rms[mask].mean()) if mask.any() else 0.0
        out.append({"t": round(float(a), 3), "rms": round(val, 4)})
    return out


def find_drops(energy: list[dict], window: int = DROP_WINDOW, max_drops: int = MAX_DROPS,
               min_rise: float = MIN_DROP_RISE) -> list[dict]:
    """Beats where the mean normalised RMS of the next `window` beats rises most
    over the previous `window`; at least 2*window beats apart."""
    vals = np.array([e["rms"] for e in energy], dtype=np.float64)
    if len(vals) < 2 * window or vals.max() <= 0:
        return []
    norm = vals / vals.max()
    rises = [(float(norm[i:i + window].mean() - norm[i - window:i].mean()), i)
             for i in range(window, len(norm) - window + 1)]
    picked: list[tuple[float, int]] = []
    for rise, i in sorted(rises, reverse=True):
        if rise < min_rise or len(picked) >= max_drops:
            break
        if all(abs(i - j) >= 2 * window for _, j in picked):
            picked.append((rise, i))
    return sorted(({"t": energy[i]["t"], "rise": round(r, 3)} for r, i in picked), key=lambda d: d["t"])


def sections(drops: list[dict], energy: list[dict], duration: float) -> list[dict]:
    cuts = [0.0] + [d["t"] for d in drops if 0.0 < d["t"] < duration] + [duration]
    peak = max((e["rms"] for e in energy), default=0.0) or 1.0
    out = []
    for a, b in zip(cuts, cuts[1:]):
        vals = [e["rms"] for e in energy if a <= e["t"] < b]
        out.append({"start": round(a, 3), "end": round(b, 3),
                    "energy": round(float(np.mean(vals)) / peak, 3) if vals else 0.0})
    return out


def loud_windows(downbeats: list[float], energy: list[dict], length_s: float, duration: float,
                 n: int = MAX_WINDOWS) -> list[dict]:
    """The n loudest windows of length_s that start on a downbeat, loudest first,
    not overlapping each other."""
    scored = []
    for start in downbeats:
        if start + length_s > duration + 1e-6:
            continue
        vals = [e["rms"] for e in energy if start <= e["t"] < start + length_s]
        if vals:
            scored.append((float(np.mean(vals)), start))
    picked: list[tuple[float, float]] = []
    for score, start in sorted(scored, reverse=True):
        if all(abs(start - s) >= length_s for _, s in picked):
            picked.append((score, start))
        if len(picked) >= n:
            break
    peak = max((e["rms"] for e in energy), default=0.0) or 1.0
    return [{"start": round(s, 3), "length_s": length_s, "energy": round(sc / peak, 3)} for sc, s in picked]


def bpm_grid(bpm: float, length_s: float) -> dict:
    duration = round(max(60.0, 2.0 * length_s), 3)
    beats = synthetic_beats(bpm, duration)
    return {"source": "bpm", "file": None, "duration_s": duration, "bpm": round(float(bpm), 2),
            "beats": beats, "half_beats": half_beats(beats), "downbeats": beats[::4], "onsets": [],
            "energy": [], "drops": [], "sections": [{"start": 0.0, "end": duration, "energy": 0.0}],
            "loud_windows": [{"start": 0.0, "length_s": length_s}]}


# -------- audio analysis ---------------------------------------------------


def track_grid(path: Path, length_s: float, rel: str | None = None) -> dict:
    import librosa  # slow import; only for track grids

    if not path.exists():
        raise MontageError(f"reference track not found: {path}")
    y, sr = librosa.load(str(path), sr=SR, mono=True)
    duration = float(len(y) / sr)
    if duration < 2.0:
        raise MontageError(f"track too short for a grid ({duration:.1f} s)")
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP)
    tempo, frames = librosa.beat.beat_track(onset_envelope=env, sr=sr, hop_length=HOP)
    beats = r3(librosa.frames_to_time(frames, sr=sr, hop_length=HOP))
    if len(beats) < 4:
        raise MontageError("fewer than 4 beats found; use grid.source bpm instead")
    strengths = [float(env[min(int(f), len(env) - 1)]) for f in frames]
    phase = downbeat_phase(strengths)
    onsets = r3(librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=HOP, units="time"))[:MAX_ONSETS]
    rms = librosa.feature.rms(y=y, hop_length=HOP)[0]
    rms_t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=HOP)
    energy = per_beat_energy(beats, rms_t, rms, duration)
    drops = find_drops(energy)
    downbeats = beats[phase::4]
    bpm = float(np.atleast_1d(tempo)[0]) or 60.0 / float(np.median(np.diff(beats)))
    return {"source": "track", "file": rel or str(path), "duration_s": round(duration, 3),
            "bpm": round(bpm, 2), "beats": beats, "half_beats": half_beats(beats),
            "downbeats": downbeats, "onsets": onsets, "energy": energy, "drops": drops,
            "sections": sections(drops, energy, duration),
            "loud_windows": loud_windows(downbeats, energy, length_s, duration)}


# -------- CLI --------------------------------------------------------------


def grid_from_brief(project: Path, bpm_override: float | None = None) -> dict:
    brief = read_json(project / "brief.json")
    length = float(brief.get("length_s") or 15)
    grid = brief.get("grid") or {}
    if bpm_override:
        return bpm_grid(bpm_override, length)
    if grid.get("source") == "bpm":
        if not grid.get("bpm"):
            raise MontageError("brief.json grid.source is bpm but grid.bpm is empty")
        return bpm_grid(float(grid["bpm"]), length)
    if grid.get("source") == "track":
        if not grid.get("file"):
            raise MontageError("brief.json grid.source is track but grid.file is empty")
        return track_grid(inside(project, grid["file"]), length, rel=grid["file"])
    raise MontageError(f"brief.json grid.source must be 'track' or 'bpm', got {grid.get('source')!r}")


def summary(grid: dict) -> str:
    return (f"{grid['source']} grid: {grid['bpm']} bpm, {len(grid['beats'])} beats, "
            f"{len(grid['downbeats'])} downbeats, {len(grid['drops'])} drops, "
            f"loud windows {[w['start'] for w in grid['loud_windows']]}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("project", nargs="?", help="montage/projects/<folder>")
    ap.add_argument("--bpm", type=float, help="override: synthetic grid at this BPM")
    ap.add_argument("--file", help="override: analyse this audio file instead of brief.grid.file")
    ap.add_argument("--length", type=float, default=15.0, help="window length when no project is given")
    ap.add_argument("--out", help="output path (default <project>/edit/beat_grid.json)")
    args = ap.parse_args(argv)
    try:
        if args.project:
            project = project_dir(args.project)
            length = float(read_json(project / "brief.json").get("length_s") or args.length)
            grid = (track_grid(Path(args.file).resolve(), length) if args.file
                    else grid_from_brief(project, args.bpm))
            out = Path(args.out) if args.out else project / "edit" / "beat_grid.json"
        elif args.bpm or args.file:
            grid = bpm_grid(args.bpm, args.length) if args.bpm else track_grid(Path(args.file).resolve(), args.length)
            out = Path(args.out) if args.out else None
        else:
            raise MontageError("give a project folder, or --bpm / --file")
    except MontageError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if out is None:
        print(json.dumps(grid, indent=2))
    else:
        write_json(out, grid)
        print(f"wrote {out}")
    print(summary(grid), file=sys.stderr if out is None else sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
