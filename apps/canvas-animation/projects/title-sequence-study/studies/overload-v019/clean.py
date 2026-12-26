# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy", "scipy", "numba", "soundfile", "python-stretch"]
# ///
"""Two cleaner low ends for the chosen soundtrack, bounce.py level 2.

    uv run --script clean.py ours|suno OUT_DIR

Both keep the opening, claps, hats, ride and rolls of level 2 and take the kick from the Suno song "Bassline 1".
ours: the bass line of level 2, note for note, played by a round synth without distortion.
suno: the bass line of "Bassline 1", moved from 134 to 128 BPM at its own pitch.
Run bounce.py level 2 first. Writes mix.wav and one stem per part.
"""
import subprocess, sys
from pathlib import Path

import numpy as np
import python_stretch
import soundfile as sf

from synth import *

MODE, OUT = sys.argv[1], Path(sys.argv[2])
HERE = Path(__file__).parent
FPS, BAR = 24, 1.875
N, STOP, STEP = 8 * SR, int(180 / FPS * SR), BAR / 16
SONG, DROP = 60 / 134.02, 42.974  # the song: seconds per beat, and the first downbeat of its main part
INSIDE = [(45, 129), (135, 154.7), (163, 180)]  # frames
D, F, G, A = 36.71, 43.65, 49.00, 55.00
TOP = 1.45 if MODE == "ours" else 1.15
KEPT = dict(clap=1.25, hats=TOP, ride=TOP, crash=1.3, roll=1.2)  # from level 2, a little forward: there is no dirt left to cut through


def at(frame):
    return int(round(frame / FPS * SR))


def each(x, f):
    return np.stack([f(x[:, c]) for c in (0, 1)], 1)


def song(stem):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", HERE / "output-music/bassline-1" / f"{stem}.mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "f4").reshape(-1, 2).astype(float)


def put(out, x, second):
    i = int(round(second * SR))
    n = min(len(x), N - i)
    out[i:i + n] += x[:n]


def frames(points):
    return np.interp(np.arange(N) / SR * FPS, *zip(*points))[:, None]


# ------------------------------------------------------------ the kick: one hit that stands alone in the song's drums
x = song("drums-1")[int((DROP + 32 * SONG - 0.012) * SR):][: int(0.24 * SR)].mean(1)
x = x[max(int(np.argmax(np.abs(x) > 0.12 * np.abs(x).max())) - 12, 0):][: int(0.205 * SR)] / np.abs(x).max()
x = band(x, None, 9000, 1) * np.minimum(1, np.linspace(1, 0, len(x)) / 0.3)
kick, bass = np.zeros((N, 2)), np.zeros((N, 2))
#                      BILLIONS         NEXT             KEEP UP, and the fall from the eleventh step
for k, c in enumerate("9...9...9......." "9...9...9...9..." "9...9...9.7.9.77"):
    if c != ".":
        put(kick, int(c) / 9 * x[:, None] * [1, 1], BAR + k * STEP)


# ------------------------------------------------------------ the bass
def note(pitch, length, level, bright):
    """A round low note: a sine with soft overtones, and a saw through a filter that closes like a plucked string. Nothing is clipped."""
    t = secs(length)
    f = np.full(len(t), pitch)
    body = tone(f) + 0.36 * tone(2 * f) + 0.22 * tone(3 * f) + 0.08 * tone(5 * f)
    string = svf(saw(f), 110 + 900 * bright * np.exp(-t / 0.045), 0.8)[0]
    return level * (body + 0.95 * string)[:, None] * [1, 1] * (np.minimum(t / 0.004, 1) * np.minimum((length - t) / 0.018, 1))[:, None]


if MODE == "ours":  # on every beat a short high note, then the long low one that leaves room for the kick
    for bar, roots in enumerate([(D, D, D, A), (G, G, G, F), (D, D, D, A)]):
        for beat, root in enumerate(roots):
            start = (bar + 1) * BAR + beat * BAR / 4
            put(bass, note(2 * root, 0.95 * STEP, 0.42, 0.9), start + STEP)
            put(bass, note(root, 1.95 * STEP, 1.0, 0.6 if bar == 0 else 1.0), start + 2 * STEP)
    bass *= 0.58
else:
    low = song("bass-1")
    for k, bar in ((1, 8), (2, 16), (3, 17)):
        s = python_stretch.Signalsmith.Stretch()
        s.preset(2, SR)
        s.setTimeFactor(SONG * 4 / BAR)
        run = low[int((DROP + (bar - 1) * 4 * SONG) * SR):int((DROP + (bar + 2) * 4 * SONG) * SR)]  # with a bar of run-up on both sides
        put(bass, np.asarray(s.process(run.T.astype("f4"))).T[int(BAR * SR):int(2 * BAR * SR)], k * BAR)
    bass = 1.25 * bass + 0.55 * each(bass, lambda c: band(drive(c, 2.0), 65, 220))  # soft overtones, for speakers that cannot reach 37 Hz

# ------------------------------------------------------------ the door, as in bounce.py
door = np.zeros(N)
for a, z in INSIDE:
    door[at(a):at(z)] = 1
    door[at(a):at(a) + 24] = np.linspace(0, 1, 24)
    door[at(z) - 240:at(z)] = np.linspace(1, 0, 240)
gap = frames([(0, 1), (78.6, 1), (78.8, 0), (89.9, 0), (90, 1), (192, 1)])  # the last beat of BILLIONS has no low end, so that NEXT lands
push = frames([(0, 1), (134, 1), (135, 1.12), (154, 1.12), (163, 1), (192, 1)])  # KEEP UP is the peak
stems = dict(kick=0.86 * kick * push * door[:, None], bass=bass * gap * push * door[:, None])
stems |= {p: g * sf.read(HERE / "output-sound/bounce-2" / f"stem-{p}.wav")[0] for p, g in (KEPT | dict(wall=1.0)).items()}
inside, stems["room"] = stems["kick"] + stems["bass"], np.zeros((N, 2))
for z in (129, 154.7):  # what the room keeps for a moment after the door has shut
    r = room(inside[at(z - 3):at(z)].mean(1), 1.0, 21, 60, 700)[at(3):][: at(5.5)]
    put(stems["room"], 0.09 * r * (np.linspace(1, 0, len(r)) * np.minimum(np.arange(len(r)) / 480, 1))[:, None], z / FPS - 0.005)

# ------------------------------------------------------------ mix
end = np.ones(N)
end[STOP - 58:STOP] = np.linspace(1, 0, 58)
end[STOP:] = 0
stems = {p: x * end[:, None] for p, x in stems.items()}
LOUD = 1.0 if MODE == "ours" else 1.1
mix = limit(LOUD * each(sum(stems.values()), lambda c: band(c, 26)), 0.80, release=0.120) * end[:, None]
OUT.mkdir(parents=True, exist_ok=True)
sf.write(OUT / "mix.wav", mix, SR, subtype="PCM_24")
for p, x in stems.items():
    sf.write(OUT / f"stem-{p}.wav", np.clip(x, -1, 1), SR, subtype="PCM_24")
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
for name, a, z in (("new model", 0, 43), ("billions", 45, 78), ("next", 90, 129), ("keep up", 135, 154), ("fall", 163, 180), ("after", 180, 192)):
    print(f"{name:10s} {db(mix[at(a):at(z)]):6.1f} |", " ".join(f"{p} {db(x[at(a):at(z)]):.0f}" for p, x in stems.items() if db(x[at(a):at(z)]) > -70))
print("limiter works at most %.1f dB" % (20 * np.log10(np.abs(sum(stems.values())).max() / 0.80)))
