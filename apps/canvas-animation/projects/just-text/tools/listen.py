# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "soundfile", "matplotlib"]
# ///
"""Measure the song once, so a picture can follow any part of it: uv run --script tools/listen.py studies/NAME

Writes song.json: `frames` holds one value from 0 to 1 per film frame for each part of the music (a picture shows what sounds while it is on screen),
`hits` the exact beat and strength of every attack. Also draws output-review/song.png. The parts are Suno's stems of the uncut song, laid out as cut 2a.
"""
import json, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

STUDY = Path(sys.argv[1])
SONG = Path("/Users/olof/git/music-harness/studies/lullaby")
FPS, START, BEAT, FRAMES = 24, 0.413, 60 / 135, 2275
ROUND = [32, 33, 34, 35, 36, 37, 34, 35]
PIECES = [(0, 32), *[(b, b + 1) for b in ROUND * 2], (38, 41.98)]  # bars, as in cut2.py


def cut(x, sr):
    at = lambda bar: round((START + bar * 4 * BEAT) * sr)
    return np.concatenate([x[: at(32)]] + [x[at(a):at(b)] for a, b in PIECES[1:]])


def load(name):
    x, sr = sf.read(SONG / name, always_2d=True)
    return x.mean(1), sr


def band(x, sr, lo=None, hi=None):
    kind, w = ("bandpass", (lo, hi)) if lo and hi else ("lowpass", hi) if hi else ("highpass", lo)
    return sosfiltfilt(butter(4, w, kind, fs=sr, output="sos"), x)


def level(x, sr):
    """Loudness per frame, 0 at 45 dB below the loudest moment."""
    edge = (np.arange(FRAMES + 1) / FPS * sr).astype(int)
    x = np.pad(x, (0, max(0, edge[-1] - len(x))))
    db = np.array([10 * np.log10(np.mean(x[a:b] ** 2) + 1e-12) for a, b in zip(edge, edge[1:])])
    return np.clip((db - db.max() + 45) / 45, 0, 1)


def hits(x, sr, floor=0.12, apart=0.09):
    """Attacks: where the energy of 5 ms steps rises fastest, as (beat, strength)."""
    hop = round(0.005 * sr)
    e = np.sqrt(np.mean(x[: len(x) // hop * hop].reshape(-1, hop) ** 2, 1))
    rise = np.maximum(0, e - np.array([e[max(0, i - 8):max(1, i)].mean() for i in range(len(e))]))
    rise /= np.percentile(rise, 99.9)
    found, gap = [], round(apart / 0.005)
    for i in np.argsort(-rise):
        if rise[i] < floor:
            break
        if all(abs(i - j) >= gap for j, _ in found):
            found.append((i, min(1, rise[i])))
    return [[round((i * 0.005 - START) / BEAT, 2), round(float(s), 2)] for i, s in sorted(found)]


song, sr = load("song.wav")
whole, _ = load("cut-2a.wav")
names = [p.stem for p in sorted((SONG / "stems").glob("*.wav"))]
stems, total = {}, 0
for n in names:
    x, r = load(f"stems/{n}.wav")
    assert r == sr
    stems[n], total = x, total + x[: len(song)]
a, b = band(total, sr, hi=4000)[: 60 * sr], band(song, sr, hi=4000)[: 60 * sr]
lag = np.fft.irfft(np.fft.rfft(b, 2 * len(b)) * np.conj(np.fft.rfft(a, 2 * len(a))))
lag = int(np.argmax(lag)); lag -= 2 * len(b) if lag > len(b) else 0
print(f"stems lag the song by {lag / sr * 1000:.1f} ms")
stems = {n: cut(np.roll(x, lag), sr) for n, x in stems.items()}

drums = stems["drums"] + stems["percussion"]
parts = {
    "kick": band(drums, sr, hi=110), "snare": band(drums, sr, 180, 2500), "hat": band(drums, sr, lo=6000),
    "bass": stems["bass"], "voice": stems["vocals"] + stems["backing_vocals"], "synth": stems["synth"] + stems["keyboard"],
    "pluck": stems["guitar"] + stems["strings"] + stems["woodwinds"] + stems["brass"], "fx": stems["fx"], "all": whole,
}
frames = {n: level(x, sr) for n, x in parts.items()}
spec = []
for f in range(FRAMES):
    x = whole[int(f / FPS * sr): int(f / FPS * sr) + 2048]
    m = np.abs(np.fft.rfft(np.pad(x, (0, 2048 - len(x))) * np.hanning(2048))) ** 2
    spec.append((m * np.fft.rfftfreq(2048, 1 / sr)).sum() / (m.sum() + 1e-9))
frames["bright"] = np.clip(np.log2(np.array(spec) / 100 + 1e-9) / 6, 0, 1)
found = {n: hits(parts[n], sr) for n in ("kick", "snare", "hat", "bass", "voice", "synth", "pluck", "fx")}
out = {"fps": FPS, "start": START, "beat": BEAT, "frames": {n: [round(float(v), 3) for v in x] for n, x in frames.items()}, "hits": found}
(STUDY / "song.json").write_text(json.dumps(out))

(STUDY / "output-review").mkdir(exist_ok=True)
fig, ax = plt.subplots(len(frames), 1, figsize=(26, 15), sharex=True)
beat = ((np.arange(FRAMES) + 0.5) / FPS - START) / BEAT
for x, (n, v) in zip(ax, frames.items()):
    x.fill_between(beat, v, lw=0); x.set_ylabel(n, rotation=0, ha="right"); x.set_ylim(0, 1); x.set_yticks([])
    for s in (16, 48, 56, 84, 104, 120, 128, 184, 192): x.axvline(s, color="red", lw=1)
    x.vlines([h[0] for h in found.get(n, [])], 0, [h[1] for h in found.get(n, [])], color="black", lw=0.8)
ax[-1].set_xticks(range(0, 212, 4)); ax[-1].set_xlim(-1, 212); plt.tight_layout(); plt.savefig(STUDY / "output-review/song.png", dpi=70)
for lo, hi in ((0, 16), (16, 48), (48, 56), (56, 84), (84, 104), (104, 120), (120, 128), (128, 144), (144, 160), (160, 184), (184, 192), (192, 212)):
    print(lo, hi, {n: (sum(lo - 0.1 <= h[0] < hi - 0.1 for h in found[n])) for n in found}, "loud", round(float(np.median(frames["all"][(beat >= lo) & (beat < hi)])), 2))
for n in ("kick", "snare", "voice", "synth", "bass"): print(n, [h for h in found[n] if 127.8 <= h[0] < 136.2])
