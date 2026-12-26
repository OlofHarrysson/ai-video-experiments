# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy", "scipy", "numba", "soundfile"]
# ///
"""The soundtrack: one hard club track, and a door that opens and shuts on it.

    uv run --script bounce.py LEVEL OUT_DIR        # LEVEL is the energy of the beat: 1, 2 or 3

The picture is frantic, so the track never reacts to a cut; what changes is whether we are in the room. NEW MODEL hears it
through a wall. BILLIONS opens the door. The red X shuts it, KEEP UP throws it open on the first beat of a new phrase, the
clear moment on the wall is outside once more, and the falling words are back inside. From frame 180 there is digital
silence.

The bass line and the tail of the kick are a generated take (see README). What drives the beat is ours and written out in
BEAT below: a hard front on every kick, a TR-909 on top, and heat on the bass. BILLIONS has kick, clap and bass and loses
its low end for the last beat, so that NEXT lands; NEXT adds the sixteenths, the ride and a roll into the red X; KEEP UP has
everything. Writes mix.wav and one stem per part.
"""
import subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt

from synth import *

LEVEL, OUT = int(sys.argv[1]), Path(sys.argv[2])
MUSIC = Path(__file__).parent / "output-music"
FPS, BAR = 24, 1.875
N, STOP = 8 * SR, int(180 / FPS * SR)
D, G = 36.71, 49.00
FIRST = 0.0765  # the take's first downbeat, in seconds
QUIET, PEAK = 25, 81  # the same four bars of bass, early in the take and at its peak
SPLIT_FROM = 140.0  # where in the take the split excerpt starts
INSIDE = [(45, 129), (135, 154.7), (163, 180)]  # frames
CUTOFF = [(0, 140), (22, 200), (43.6, 600), (43.7, 150), (192, 150)]  # what the wall lets through, in Hz
WALL = [(0, 0.22), (22, 0.34), (43.6, 0.55), (43.7, 0), (129, 0), (129.1, 0.24), (133.4, 0.24), (133.5, 0), (154.7, 0), (154.8, 0.42), (161.9, 0.42), (162, 0), (192, 0)]


def pick(*by_level):
    return by_level[LEVEL - 1]


# How hard each drum is struck, from 1 to 9. One line has the three bars after NEW MODEL, in sixteenths; the roll is in thirty-seconds.
# Level 1 is kick, clap and off-beat hat. Level 2 drives sixteenths and a ride from NEXT on. Level 3 claps on every beat of KEEP UP.
#        BILLIONS           NEXT               KEEP UP, and the fall from the eleventh step
REST = "................"
BEAT = dict(
    kick="8...8...8.......   9...9...9...9...   " + pick("9...9...9.6.9.6.", "9...9...9.6.9.66", "9...9...9.6.9.66"),
    clap="....7.......7...   ....9.......9...   " + pick("....9.......9...", "....9.......9...", "7...9...7...9..."),
    open="..5...5...5...5.   ..9...9...9...9.   ..9...9...9...9.",
    shut=REST + pick(REST + REST, "58.858.858.858.8   68.868.868.868.8", "69.969.969.969.9   69.969.969.969.9"),
    ride=REST + pick(REST + REST, "5.7.5.7.5.7.5.7.   7.9.7.9.7.9.7.9.", "6.8.6.8.6.8.6.8.   7.9.7.9.7.9.7.9."),
    crash="3...............   7...............   9.........5.....",
    roll="........................" + pick("3.4.6.8.", "3.4.6.88", "3.4.6788") + "   " + pick("........................4.6.8...", "................3.4.5.6.7.8.9...", "................3.4.5.6.778899..") + "   " + pick("............................6.9.", "........................5.6.7.9.", "........................45566789"),
)


def at(frame):
    return int(round(frame / FPS * SR))


def curve(points):
    return np.interp(np.arange(N) / SR * FPS, *zip(*points))


def each(x, f):
    return np.stack([f(x[:, c]) for c in (0, 1)], 1)


# ------------------------------------------------------------ the take
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MUSIC / "concrete-7.mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
raw = np.frombuffer(raw, "f4").reshape(-1, 2).astype(float)
SCALE = 0.20 / np.sqrt((raw[30 * SR:60 * SR] ** 2).mean())


def bars(x, second):
    i = int(second * SR)
    y = np.zeros((N, 2))
    y[:STOP] = SCALE * x[i:i + STOP]
    return y


def split(name):
    return bars(resample_poly(sf.read(MUSIC / "concrete-7-split" / f"{name}.wav")[0], 160, 147), FIRST + PEAK * BAR - SPLIT_FROM)


quiet = bars(raw, FIRST + QUIET * BAR)
take = bars(raw, FIRST + PEAK * BAR) - split("other") - split("vocals")  # without its bleeping arpeggio
bass = split("bass")

# ------------------------------------------------------------ our drums
KIT = {}
for k in ("bd", "sd", "cp", "hh", "oh", "rd", "cr"):
    x, sr = sf.read(MUSIC / "kit" / f"{k}.wav", always_2d=True)
    x = resample_poly(x.mean(1), 160, 147) if sr == 44100 else x.mean(1)
    KIT[k] = x[np.argmax(np.abs(x) > 0.03 * np.abs(x).max()):] / np.abs(x).max()  # every sound starts on its first sample


def front(phase, hard=pick(2.0, 3.0, 4.5)):
    """The first 75 ms of a kick: the pitch of the take's own kick from 40 ms on, but a far steeper start, with grit and a click."""
    t = secs(0.075)
    f = 43 + 114 * np.exp(-t / 0.030) + 520 * np.exp(-t / 0.0040)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR + phase) * np.minimum(t / 0.0004, 1)
    stick = band(noise(len(t)), 1800, 7000) * np.exp(-t / 0.0030) + 0.5 * band(KIT["bd"], 900)[: len(t)]
    grit = band(drive(body + 0.3 * stick, 9), 800, 4500) * np.exp(-t / 0.025)
    fade = 0.5 + 0.5 * np.cos(np.pi * np.clip((t - 0.035) / 0.040, 0, 1))
    return (drive(band(body, None, 1200), hard) + pick(0.22, 0.32, 0.42) * grit + pick(0.34, 0.44, 0.54) * stick) * fade


weight = sosfiltfilt(butter(2, 250, fs=SR, output="sos"), take, axis=0)  # the take's low end
own = np.mean([weight[int(k * BAR / 4 * SR):][: int(0.075 * SR)].mean(1) for k in range(12)], 0)  # its kick, averaged
join = slice(int(0.040 * SR), int(0.065 * SR))
KIT["kick"] = front(max(np.linspace(0, 2 * np.pi, 48, endpoint=False), key=lambda phase: (front(phase)[join] * own[join]).sum()))

# the take's own kick is soft and slow to arrive: it steps aside for the front and comes in under it as the tail
aside = np.ones(N)
wait = np.r_[np.linspace(1, 0, 192), np.zeros(int(0.030 * SR)), 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, int(0.040 * SR)))]
for beat in range(4, 16):
    i = int(round(beat * BAR / 4 * SR)) - 192
    aside[i:i + len(wait)] = np.minimum(aside[i:i + len(wait)], wait)
gap = curve([(0, 1), (78.6, 1), (78.9, 0.08), (89.8, 0.08), (90, 1), (192, 1)])  # the last beat of BILLIONS has no low end
take -= weight * (1 - aside * gap)[:, None]


def play(row, sound, length=0.6, speed=1.0, rise=0.0, early=0.0, sway=0.0):
    """A line of BEAT. rise: the harder, the higher. early: seconds before the grid. sway: how far the hits move left and right."""
    out, row = np.zeros((N, 2)), BEAT[row].replace(" ", "")
    for k, strength in enumerate(row):
        if strength == ".":
            continue
        g = int(strength) / 9
        x = np.interp(np.arange(0, len(KIT[sound]) - 1, speed * (1 + rise * g)), np.arange(len(KIT[sound])), KIT[sound])
        n = min(len(x), int(length * SR))
        x = x[:n] * np.minimum((n - np.arange(n)) / (0.35 * n), 1)
        i = int(round((BAR + k * 3 * BAR / len(row) - early) * SR))
        n, pan = min(n, N - i), sway * (-1) ** k
        out[i:i + n] += g * x[:n, None] * np.sqrt([1 - pan, 1 + pan])
    return out


swell = np.zeros((N, 2))  # a crash played backwards into NEXT
swell[at(78.75):at(90)] = 0.8 * KIT["cr"][: at(90) - at(78.75)][::-1, None] * np.linspace(0, 1, at(90) - at(78.75))[:, None] ** 2
part = dict(
    kick=play("kick", "kick"),
    clap=each(play("clap", "cp", early=0.014) + pick(0.5, 0.8, 1.0) * play("clap", "sd", speed=0.94), lambda c: band(drive(c, pick(1.8, 2.6, 3.0)), None, 9000, 1)),
    hats=play("open", "oh", length=pick(0.11, 0.13, 0.15)) + 0.8 * play("shut", "hh", sway=0.3),
    ride=play("ride", "rd", length=0.30),
    crash=play("crash", "cr", length=0.55) + swell,
    roll=play("roll", "sd", rise=0.20, sway=0.15),
)
for p in ("hats", "ride", "crash"):  # dark cymbals
    part[p] = each(part[p], lambda c: band(c, 600, pick(8000, 7000, 6000), 1))
for p, much in (("clap", 0.20), ("roll", 0.20), ("hats", 0.08), ("ride", 0.08)):  # all of it in one small hard room
    part[p] += much * room(part[p].mean(1), 0.35, 5, 400, 7000)[:N]

# ------------------------------------------------------------ the bass again: heat on its low notes, and gravel that moves with them
duck = np.zeros(N)
shape = np.exp(-np.maximum(np.arange(int(0.22 * SR)) / SR - 0.055, 0) / 0.030)
for beat in range(16):
    i = int(beat * BAR / 4 * SR)
    n = min(len(shape), N - i)
    duck[i:i + n] = shape[:n]
breath = ((1 - duck) * curve([(0, 0.5), (89, 0.5), (90, 1), (192, 1)]))[:, None]
follow = np.maximum(band(np.abs(bass.mean(1)), None, 25), 0)
pluck = np.minimum(follow / np.percentile(follow, 90), 1) ** 2  # short notes, so the kick keeps its room
part["heat"] = each(bass, lambda c: svf(band(drive(5 * band(c, 40, 400), pick(2, 3, 5), 0.1), 180, None, 2), pick(1000, 1200, 1400), 0.6)[0]) * breath * pluck[:, None]
part["gravel"] = np.stack([band(noise(N), 1200, 5500) * follow * 6 for _ in range(2)], 1) * breath

GAIN = dict(kick=pick(.64, .76, .88), clap=pick(.30, .43, .55), hats=pick(.20, .24, .28), ride=pick(0, .11, .14), crash=pick(.12, .14, .16), roll=pick(.26, .36, .42),
            heat=pick(.14, .28, .42), gravel=pick(.015, .035, .045))
part = {"take": take} | {p: GAIN[p] * x for p, x in part.items()}

# ------------------------------------------------------------ the door
door = np.zeros(N)
for a, z in INSIDE:
    door[at(a):at(z)] = 1
    door[at(a):at(a) + 24] = np.linspace(0, 1, 24)
    door[at(z) - 240:at(z)] = np.linspace(1, 0, 240)
push = dict(take=(1.05, 1.22, 1.22)) | {p: (1.05, pick(1.55, 1.47, 1.38), pick(1.20, 1.05, 0.95)) for p in GAIN}  # KEEP UP is the peak, the fall is not
where = np.searchsorted([at(135), at(160)], np.arange(N), "right")


def muffled(c, fc):
    """The low end of the next room, with enough grit above it that a small speaker can play it too."""
    low = svf(svf(c, fc, 0.7)[0], fc, 0.8)[0]
    return 0.8 * low + 0.45 * band(drive(4 * low, 2.0), 110, 420)


stems = {p: x * (door * np.array(push[p])[where])[:, None] for p, x in part.items()}
stems["wall"] = each(quiet, lambda c: muffled(c, curve(CUTOFF))) * curve(WALL)[:, None]
stems["room"], stems["hits"] = np.zeros((N, 2)), np.zeros((N, 2))
for z in (129, 154.7):  # what the room keeps for a moment after the door has shut
    r = room(stems["take"][at(z - 3):at(z)].mean(1), 1.0, 21, 60, 700)[at(3):][: at(5.5)]
    r *= (np.linspace(1, 0, len(r)) * np.minimum(np.arange(len(r)) / 480, 1))[:, None]
    stems["room"][at(z) - 240:at(z) - 240 + len(r)] += 0.09 * r


def hit(frame, pitch, gain, length=0.75, decay=0.30, crack=0.5):
    """The deep hit under an opening door. It carries the low end until it fades, so two basses never add up."""
    t = secs(length)
    body = tone(pitch * (1 + 2.2 * np.exp(-t / 0.030))) * np.exp(-((t / decay) ** 1.3)) * np.minimum(t / 0.001, 1)
    above = 0.40 * tone(2 * pitch * (1 + np.exp(-t / 0.02))) * np.exp(-t / (0.6 * decay))
    dull = band(noise(len(t)), 120, 1500) * (np.exp(-t / 0.008) + 0.25 * np.exp(-t / 0.06))
    x = (drive(1.1 * body + above, 2.2) + crack * drive(dull, 1.6)) * np.minimum((length - t) / 0.05, 1)
    i, n = at(frame), int(1.1 * decay * SR)
    m = min(len(x), N - i)
    stems["hits"][i:i + m] += 0.55 * gain * x[:m, None]
    r = room(x, 1.1, 8, 70, 900)[: N - i]
    stems["room"][i:i + len(r)] += 0.18 * gain * r
    stems["take"][i:i + n] -= 0.9 * each(stems["take"][i:i + n], lambda c: band(c, None, 110)) * (np.linspace(1, 0, n) ** 0.5)[:, None]


hit(45, D, 0.42)
hit(90, G, pick(0.70, 0.74, 0.78))
hit(135, D, 0.80, 0.8, 0.34, 0.7)
hit(163, D, 0.70, 0.7, 0.26, 0.6)
stems["hits"] *= door[:, None]

# ------------------------------------------------------------ mix
cut = np.ones(N)
cut[STOP - 58:STOP] = np.linspace(1, 0, 58)
cut[STOP:] = 0
stems = {p: x * cut[:, None] for p, x in stems.items()}
record = sum(stems[p] for p in ("take", "wall", "room", "hits"))
mix = each(record, lambda c: band(c, 26) + 0.40 * band(c, 125, 270, 1))  # the part of the bass that small speakers can play
mix += sum(stems[p] for p in GAIN)
mix = limit(0.95 * mix / (1 + np.abs(0.95 * mix) ** 4) ** 0.25, 0.80, release=0.120) * cut[:, None]
OUT.mkdir(parents=True, exist_ok=True)
sf.write(OUT / "mix.wav", mix, SR, subtype="PCM_24")
for p, x in stems.items():
    sf.write(OUT / f"stem-{p}.wav", np.clip(x, -1, 1), SR, subtype="PCM_24")
rms = lambda a, z: 20 * np.log10(np.sqrt((mix[at(a):at(z)] ** 2).mean()) + 1e-9)
print("level", LEVEL, "dB  new model %.0f | billions %.0f | next %.0f | red X %.0f | keep up %.0f | clear moment %.0f | fall %.0f | after the stop %.0f | peak %.2f" % (
    rms(0, 43), rms(45, 90), rms(90, 129), rms(129.5, 133), rms(135, 154), rms(155.5, 162), rms(163, 180), rms(180, 192), np.abs(mix).max()))
