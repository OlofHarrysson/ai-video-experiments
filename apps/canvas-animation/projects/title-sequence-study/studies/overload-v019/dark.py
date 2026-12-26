# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy", "scipy", "numba", "soundfile"]
# ///
"""Dark, bass-led soundtracks for the same picture, written against the frame numbers of film.py.

    uv run --script dark.py club|bounce|slow OUT_DIR

The picture is frantic, so the music is implacable. Four bars of one record play from the first frame to the last without
a splice and ignore the fast cuts; what changes is whether we are in the room. NEW MODEL hears it through a wall. BILLIONS
opens the door. The red X shuts it, KEEP UP throws it open again on the first beat of a new phrase, the clear moment on the
wall is outside once more, and the falling words are back inside. Our own layer is only a deep hit under each opening. From
frame 180 there is digital silence. Writes mix.wav and one stem per bus.
"""
import subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf

from synth import *

VERSION, OUT = sys.argv[1], Path(sys.argv[2])
MUSIC = Path(__file__).parent / "output-music"
FPS, BAR = 24, 1.875
N, STOP = 8 * SR, int(180 / FPS * SR)
FIRST = {"concrete-11": 0.0474, "concrete-7": 0.0765, "basement-7": 0.0742}  # the first downbeat of each take, in seconds
D, F, G = 36.71, 43.65, 49.00
INSIDE = [(45, 129), (135, 154.7), (163, 180)]  # frames
CUTOFF = [(0, 140), (22, 200), (43.6, 600), (43.7, 150), (192, 150)]  # what the wall lets through, in Hz
WALL = [(0, 0.22), (22, 0.34), (43.6, 0.55), (43.7, 0), (129, 0), (129.1, 0.24), (133.4, 0.24), (133.5, 0), (154.7, 0), (154.8, 0.42), (161.9, 0.42), (162, 0), (192, 0)]
bus = {b: np.zeros((N, 2)) for b in ("inside", "wall", "hits", "room")}


def at(frame):
    return int(round(frame / FPS * SR))


def curve(points):
    return np.interp(np.arange(N) / SR * FPS, *zip(*points))[:, None]


def each(x, f):
    return np.stack([f(x[:, c]) for c in (0, 1)], 1)


def take(name, bar, a, z):
    """Film frames a to z of a take, with its bar number `bar` starting at frame a. All takes play at the same loudness."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MUSIC / f"{name}.mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, "f4").reshape(-1, 2).astype(float)
    i = int((FIRST[name] + bar * BAR) * SR)
    y = np.zeros((N, 2))
    y[at(a):at(z)] = x[i:i + at(z) - at(a)] * 0.20 / np.sqrt((x[30 * SR:60 * SR] ** 2).mean())
    return y


def boom(pitch, length, decay, crack):
    """One deep hit: a body that falls onto the note and stays there, and a dull crack to say when."""
    t = secs(length)
    body = tone(pitch * (1 + 2.2 * np.exp(-t / 0.030))) * np.exp(-((t / decay) ** 1.3)) * np.minimum(t / 0.001, 1)
    above = 0.40 * tone(2 * pitch * (1 + np.exp(-t / 0.02))) * np.exp(-t / (0.6 * decay))  # the octave small speakers can play
    dull = band(noise(len(t)), 120, 1500) * (np.exp(-t / 0.008) + 0.25 * np.exp(-t / 0.06))
    return (drive(1.1 * body + above, 2.2) + crack * drive(dull, 1.6)) * np.minimum((length - t) / 0.05, 1)


def hit(frame, pitch, gain, length=0.75, decay=0.30, crack=0.5):
    """Our hit carries the low end until it fades, so two basses never add up."""
    x, i, n = boom(pitch, length, decay, crack), at(frame), int(1.1 * decay * SR)
    m = min(len(x), N - i)
    bus["hits"][i:i + m] += gain * x[:m, None]
    r = room(x, 1.1, 8, 70, 900)[: N - i]
    bus["room"][i:i + len(r)] += 0.6 * gain * r
    bus["inside"][i:i + n] -= 0.9 * each(bus["inside"][i:i + n], lambda c: band(c, None, 110)) * (np.linspace(1, 0, n) ** 0.5)[:, None]


def muffled(c, fc):
    """The low end of the next room, with enough grit above it that a small speaker can play it too."""
    low = svf(svf(c, fc, 0.7)[0], fc, 0.8)[0]
    return 0.8 * low + 0.45 * band(drive(4 * low, 2.0), 110, 420)


def shade(x, db, spare):
    """Everything above the bass steps back, except the backbeats at the frames in spare."""
    amount = np.full(N, 1 - 10 ** (db / 20))
    for f in spare:
        amount[at(f) - 200:at(f + 3)] = 0
    return x - each(x, lambda c: band(c, 500, None, 1)) * amount[:, None]


def score(name, first, notes, db=0, spare=()):
    """Four bars of a take from bar `first`. notes are the pitches of the four hits."""
    playing = shade(take(name, first, 0, 180), db, spare)
    door = np.zeros(N)
    for a, z in INSIDE:
        door[at(a):at(z)] = 1
        door[at(a):at(a) + 24] = np.linspace(0, 1, 24)
        door[at(z) - 240:at(z)] = np.linspace(1, 0, 240)
    fc = curve(CUTOFF)[:, 0]
    bus["inside"] += playing * (door * np.where(np.arange(N) < at(135), 1.05, 1.22))[:, None]  # BILLIONS holds something back for KEEP UP
    bus["wall"] += each(playing, lambda c: muffled(c, fc)) * curve(WALL)
    for z in (129, 154.7):  # what the room keeps for a moment after the door has shut
        r = room(bus["inside"][at(z - 3):at(z)].mean(1), 1.0, 21, 60, 700)[at(3):][: at(5.5)]
        r *= (np.linspace(1, 0, len(r)) * np.minimum(np.arange(len(r)) / 480, 1))[:, None]
        bus["room"][at(z) - 240:at(z) - 240 + len(r)] += 0.30 * r
    hit(45, notes[0], 0.42)
    hit(90, notes[1], 0.40)
    hit(135, notes[2], 0.80, 0.8, 0.34, 0.7)
    hit(163, notes[3], 0.70, 0.7, 0.26, 0.6)
    bus["hits"] *= door[:, None]


if VERSION == "club":
    score("concrete-11", 13, (D, D, D, D))
elif VERSION == "bounce":
    score("concrete-7", 25, (D, G, D, D))
elif VERSION == "slow":
    score("basement-7", 17, (F, G, D, D), -4, (67.5, 112.5))

# ------------------------------------------------------------ mix
cut = np.ones(N)
cut[STOP - 58:STOP] = np.linspace(1, 0, 58)
cut[STOP:] = 0
LEVEL = dict(inside=1.0, wall=1.0, hits=0.55, room=0.30)
bus = {b: LEVEL[b] * v * cut[:, None] for b, v in bus.items()}
mix = each(sum(bus.values()), lambda c: band(c, 26) + 0.40 * band(c, 125, 270, 1))  # the part of the bass that small speakers can play
mix = limit(0.95 * mix / (1 + np.abs(0.95 * mix) ** 4) ** 0.25, 0.80, release=0.120) * cut[:, None]
OUT.mkdir(parents=True, exist_ok=True)
sf.write(OUT / "mix.wav", mix, SR, subtype="PCM_24")
for b, v in bus.items():
    sf.write(OUT / f"stem-{b}.wav", np.clip(v, -1, 1), SR, subtype="PCM_24")
rms = lambda a, z: 20 * np.log10(np.sqrt((mix[at(a):at(z)] ** 2).mean()) + 1e-9)
print(VERSION, "dB  new model %.0f | billions %.0f | next %.0f | red X %.0f | keep up %.0f | clear moment %.0f | fall %.0f | after the stop %.0f | peak %.2f" % (
    rms(0, 43), rms(45, 90), rms(90, 129), rms(129.5, 133), rms(135, 154), rms(155.5, 162), rms(163, 180), rms(180, 192), np.abs(mix).max()))
