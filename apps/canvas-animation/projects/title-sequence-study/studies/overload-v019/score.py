# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy", "scipy", "numba", "soundfile"]
# ///
"""The soundtrack, written against the same frame numbers as film.py.

    uv run --script score.py OUT_DIR

Three things sound: a machine (hum, relays, latches), a beat cut from two generated drum takes, and one voice, a
synthesiser with a throat. The voice barks in bar two, stammers in bar three and screams at the end.
Writes mix.wav and one stem per bus. From frame 180 there is digital silence.
"""
import subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf

from synth import *

OUT = Path(sys.argv[1])
MUSIC = Path(__file__).parent / "output-music"
FPS, BAR = 24, 1.875
STEP = BAR / 16
TOTAL, STOP = 192 / FPS, 180 / FPS
N = int(TOTAL * SR)
BUSES = ["hum", "relays", "beat", "hits", "voice", "air"]
bus = {b: np.zeros((N, 2)) for b in BUSES}
ROOT = 43.0


def fr(f):
    return f / FPS


def st(bar, step):
    return bar * BAR + step * STEP


def add(b, t, x, gain=1.0, pan=0.0):
    """Place mono or stereo x at t seconds. pan runs from -1 to 1 and may move during the sound."""
    i = int(round(t * SR))
    n = min(len(x), N - i)
    if n <= 0:
        return
    if x.ndim == 1:
        p = np.broadcast_to(pan, (len(x),))
        x = np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * 1.414
    bus[b][i:i + n] += x[:n] * gain


def gate(b, a, z, level=0.0, edge=0.0015):
    """Turn a bus down between two times."""
    i, j, e = int(a * SR), int(z * SR), int(edge * SR)
    env = np.ones(N)
    env[i:j] = level
    env[max(0, i - e):i] = np.linspace(1, level, min(e, i))
    env[j:j + e] = np.linspace(level, 1, len(env[j:j + e]))
    bus[b] *= env[:, None]


def take(name, bar, first_beat):
    """One bar of a generated 128 BPM drum take, starting exactly on the click of its first kick."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MUSIC / f"{name}.mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, "f4").reshape(-1, 2).astype(float)
    i = int((first_beat + bar * BAR) * SR)
    near = x[i - 1440:i + 1440].mean(1)
    click = np.abs(band(near, 1500))
    i += int(np.argmax(click > 0.4 * click.max())) - 1440 - 24
    y = x[i:i + int(BAR * SR) + 2400].copy()
    y[:24] *= np.linspace(0, 1, 24)[:, None]
    return y * 0.16 / np.sqrt((y ** 2).mean())


def cutout(x, a, z, fade=0.002):
    """A slice of a take between two sixteenths."""
    y = x[int(a * STEP * SR):int(z * STEP * SR)].copy()
    e = int(fade * SR)
    y[-e:] *= np.linspace(1, 0, e)[:, None]
    return y


def say(t, length, pitch, mouth, gain=1.0, choke=(), pan=0.0, seed=0, **k):
    """One sound from the voice: pitch in semitones above the root and vowels, both against time 0..1."""
    x = throat(length, [(a * length, ROOT * 2 ** (b / 12)) for a, b in pitch], [(a * length, v) for a, v in mouth], [(a * length, b) for a, b in choke], seed=seed or int(t * 1000) + 7, **k)
    add("voice", t, x, 0.42 * gain, pan)


hard, broken, wall = take("throttled-7", 28, 0.07), take("short-circuit-7", 27, 0.075), take("short-circuit-7", 21, 0.075)

# ------------------------------------------------------------ bar 1, NEW MODEL: an idling machine, relays, a heartbeat
h = hum(fr(44.6), ROOT)
t = np.arange(len(h)) / SR
add("hum", 0, h * np.interp(t, [0, 0.05, 1.0, 1.7, 1.86], [0, 0.075, 0.085, 0.16, 0.30]))
for f in (11, 17):
    gate("hum", fr(f), fr(f + 1), 0.10)
changes = [0, 11, 12, 17, 18, 22, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 39, 40, 41, 43, 44]
for i, f in enumerate(changes):
    x = f / 44
    add("relays", fr(f), relay(0.2 + 0.9 * x ** 2, 1 + 0.07 * ((i * 7) % 5 - 2)), 0.34 + 0.30 * x ** 1.5, pan=0.4 * ((i * 3) % 3 - 1) * x)
add("hits", st(0, 8), kick(0.3, 43, 0.4, 1.6), 0.34)
add("hits", st(0, 12), kick(0.3, 43, 0.6, 1.8), 0.50)
add("beat", st(0, 14), cutout(hard, 14, 16), 0.45)
say(fr(38), 0.105, [(0, 7), (1, 0)], [(0, "er"), (1, "oo")], 0.60)  # the red dot
say(fr(42), 0.118, [(0, 12), (0.3, 0), (1, 3)], [(0, "aa"), (1, "ow")], 0.95)  # the red sticker
add("air", BAR - 0.30, suck(0.30, 250, 8000, 2.6), 0.42)

# ------------------------------------------------------------ bar 2, BILLIONS: the beat, and the voice barks
add("beat", st(1, 0), hard, 1.0)
add("hits", st(1, 0), boom(), 0.62)
say(st(1, 0), 2.5 * STEP, [(0, 12), (0.15, 0), (1, 0)], [(0, "ah"), (0.35, "ow"), (1, "oo")], 1.0, seed=3)
for i in range(10):  # the ticker prints, two characters a frame
    add("relays", fr(51 + i / 2), relay(0.05, 1.5 + 0.12 * ((i * 3) % 4)), 0.17, pan=0.8 - 0.16 * i)
rise = fr(62) - fr(56)
say(fr(56), rise - 0.012, [(0, 0), (0.45, 2), (0.75, 10), (1, 26)], [(0, "oo"), (0.4, "ow"), (0.75, "aa"), (1, "ee")], 1.0, seed=5)  # the chart goes through the roof
add("hits", fr(62), press(), 0.95)
for f in (64, 66):
    add("relays", fr(f), relay(0.8, 0.8), 0.36)
for i, f in enumerate((68, 69, 70, 71, 72)):
    add("relays", fr(f), relay(0.3, 1.1 + 0.1 * i), 0.30, pan=0.5 * (-1) ** i)
gate("beat", fr(75) + 0.018, st(1, 11), 0.15)
for i in range(16):  # the reels run down
    add("relays", fr(73) + 0.112 * (i / 16) ** 1.5, tick(0.9), 0.55, pan=0.6 * (-1) ** i)
add("hits", st(1, 11), latch(), 1.0)
say(st(1, 12), 1.9 * STEP, [(0, 0), (0.5, 5), (1, 19)], [(0, "er"), (0.5, "aa"), (1, "ee")], 0.95, seed=8)
for i, (a, n, p, v) in enumerate([(14, 0.5, 0, "ow"), (14.5, 0.5, 3, "aa"), (15, 0.33, 0, "ow"), (15.33, 0.33, 5, "aa"), (15.66, 0.33, 10, "ee")]):
    say(st(1, a), n * STEP * 0.9, [(0, p), (1, p - 2)], [(0, v), (1, "oo")], 0.80, seed=11 + i)
add("air", st(2, 0) - 0.22, suck(0.22, 400, 9000, 2.2), 0.40)

# ------------------------------------------------------------ bar 3, NEXT: every new version cuts off the last
gate("beat", st(2, 0) - 0.020, st(2, 0))
add("beat", st(2, 0), broken, 1.05)
add("hits", st(2, 0), boom(0.7), 0.70)
say(st(2, 0), 2.7 * STEP, [(0, 24), (0.16, 0), (1, -1)], [(0, "ee"), (0.25, "ow"), (1, "oo")], 1.1, seed=16)
go = fr(100) - fr(96)  # the arrow: a push, then a dead stop
_, rush = svf(noise(int(go * SR)), 260 * 24 ** np.linspace(0, 1, int(go * SR)), 1.3)
add("air", fr(96), rush * np.linspace(0, 1, len(rush)) ** 1.6, 0.75, pan=np.linspace(-0.9, 0.7, len(rush)))
say(fr(96), go - 0.004, [(0, -5), (0.55, 0), (1, 14)], [(0, "oo"), (0.5, "er"), (1, "aa")], 0.75, seed=18)
add("hits", fr(100), latch(0.8), 0.90)
for i, f in enumerate((101, 102, 103)):  # the list scrolls
    add("relays", fr(f), relay(0.6, 0.9 + 0.12 * i), 0.46, pan=0.3 * (i - 1))
say(st(2, 5), 0.9 * STEP, [(0, 3), (1, 0)], [(0, "aa"), (1, "oo")], 0.85, seed=21)
say(st(2, 6), 1.6 * STEP, [(0, 1), (1, -5)], [(0, "ee"), (1, "oo")], 0.80, seed=22)
gate("beat", fr(109), fr(111), 0.0)  # old news inside the new word: two frames of the last bar
add("beat", fr(109), cutout(hard, 4, 4 + 2 / FPS / STEP), 0.9)
say(st(2, 8), 0.8 * STEP, [(0, 0), (1, 7)], [(0, "oo"), (1, "aa")], 0.85, seed=23)
say(st(2, 9), 0.8 * STEP, [(0, 7), (1, 12)], [(0, "er"), (1, "ee")], 0.85, seed=24)
for i, f in enumerate((107, 113, 115, 116, 117)):
    add("relays", fr(f), relay(0.7, 0.85 + 0.1 * (i % 3)), 0.46, pan=0.4 * (-1) ** i)
# frames 118-123: NEXT MODEL. The beat drops out and the voice bends upwards alone
gate("beat", fr(118), fr(124))
add("hits", fr(118), latch(1.2), 0.60)
say(fr(118), fr(6) - 0.004, [(0, 0), (0.30, 1), (0.75, 13), (1, 24)], [(0, "oo"), (0.3, "ow"), (0.65, "aa"), (1, "ee")], 1.25, seed=30, rattle=0.65)
for f in range(119, 124):
    add("relays", fr(f), tick(1 + 0.04 * (f - 119)), 0.30)
# frames 124-134: strips of everything so far, two frames each, then one
gate("beat", fr(124), fr(135))
cuts = [(124, 2, broken, 12), (126, 2, broken, 4), (128, 1, broken, 14), (129, 1, wall, 0), (130, 1, broken, 6), (131, 1, wall, 4), (132, 1, wall, 12), (133, 1, wall, 4)]
for i, (f, n, src, step) in enumerate(cuts):
    size = n / FPS / STEP
    parts = 2 if n == 2 else 1 + (i > 5)
    for p in range(parts):
        add("beat", fr(f) + p * n / FPS / parts, cutout(src, step, step + size / parts), 1.15 - 0.1 * p)
    add("relays", fr(f), relay(0.9, 0.9 + 0.06 * i), 0.42, pan=0.5 * (-1) ** i)
gargle = [(124, 1.6, 12, 0, "aa", "oo"), (126, 0.9, 0, 3, "ow", "ee"), (127, 0.9, 1, -4, "er", "oo"), (128, 0.9, 0, 10, "oo", "aa"), (129, 0.9, -2, 5, "ow", "er"),
          (130, 0.45, 7, 7, "aa", "aa"), (130.5, 0.45, 7, 3, "ee", "ow"), (131, 0.45, 5, 12, "ow", "aa"), (131.5, 0.45, 12, 5, "aa", "oo"), (132, 0.9, 0, 19, "er", "ee"), (133, 0.5, 0, 24, "ow", "ee")]
for i, (f, n, p, q, v, w) in enumerate(gargle):
    say(fr(f), n / FPS * 0.94, [(0, p), (1, q)], [(0, v), (1, w)], 0.95, seed=40 + i, pan=0.25 * (-1) ** i)
add("air", fr(129), suck(fr(134.2) - fr(129), 200, 7000, 2.4), 0.55)
for b in ("beat", "voice", "relays", "air"):  # a breath before the heaviest hit
    gate(b, fr(134.4), fr(135))

# ------------------------------------------------------------ bar 4, KEEP UP
add("beat", st(3, 0), cutout(wall, 0, 13 * 2.8125 / 2.8125), 1.12)
add("hits", st(3, 0), boom(0.9), 1.0)
add("hits", st(3, 0), kick(0.36, 41, 1.2, 3.6, 0.15), 0.95)
add("hits", st(3, 0), clap(0.24, 700, 3600), 0.55)
say(st(3, 0), 1.0 * STEP * 1.9, [(0, 12), (0.18, 0), (1, 0)], [(0, "aa"), (0.3, "ow"), (1, "oo")], 1.15, seed=60)
for i, (a, n, p, q, v, w) in enumerate([(2, 0.85, 0, 5, "oo", "aa"), (3, 0.85, 12, 3, "ee", "ow"), (4, 0.42, 7, 7, "aa", "aa"), (4.5, 0.42, 8, 3, "aa", "oo")]):
    say(st(3, a), n * STEP, [(0, p), (1, q)], [(0, v), (1, w)], 0.95, seed=62 + i)
for i, f in enumerate((138, 141, 143, 146)):
    add("relays", fr(f), relay(1.0, 0.9 + 0.1 * i), 0.46, pan=0.4 * (-1) ** i)
# frames 148-154: the camera pulls back; one voice becomes a crowd and the beat runs together
gate("beat", fr(148), fr(155))
away = fr(155) - fr(148)
add("beat", fr(148), roll([(0, 17), (away * 0.5, 40), (away, 210)], away, cutout(wall, 4, 5)), 1.05)
r = np.random.default_rng(5)
for i in range(7):
    for j in range(2 ** min(i, 4)):
        p = r.choice([0, 3, 5, 7, 10, 12, 15, 19, 24]) + r.uniform(-0.4, 0.4)
        v, w = r.choice(["oo", "ow", "ah", "aa", "er", "ee"], 2, replace=False)
        size = 0.95 / FPS * r.uniform(0.5, 1.0)
        say(fr(148 + i) + r.uniform(0, 0.4) / FPS * min(i, 1), size, [(0, p), (1, p + r.uniform(-4, 6))], [(0, v), (1, w)], 1.0 / (2 ** min(i, 4)) ** 0.62, seed=100 + 20 * i + j, pan=r.uniform(-1, 1) * min(1, i / 3))
for b in BUSES:
    gate(b, fr(155), fr(163), 0.0, 0.001)

# frames 155-162: the opening again, only the counter is running
calm = hum(fr(8), ROOT)
add("hum", fr(155), calm * np.minimum(np.arange(len(calm)) / 300, 1), 0.075)
for i, f in enumerate((155, 158, 159, 160, 161, 162)):
    add("relays", fr(f), relay(0.15, 1 + 0.05 * i), 0.36)

# frames 163-179: the scream, over the beat being wound up until it is a tone
fall = fr(180) - fr(163)
n = int(round(fall * SR))
x = np.arange(n) / n
add("hits", fr(163), boom(0.7), 0.95)
add("hits", fr(163), kick(0.36, 41, 1.2, 3.6, 0.15), 1.0)
say(fr(163), fall, [(0, 0), (0.18, 0), (0.30, 7), (0.40, 3), (0.62, 15), (0.72, 12), (1, 31)],
    [(0, "oo"), (0.16, "ow"), (0.34, "ah"), (0.55, "er"), (0.75, "aa"), (1, "ee")], 1.45, seed=200, rattle=0.6, grit=3.6)
say(fr(163) + 0.30 * fall, 0.70 * fall, [(0, -12), (0.4, 0), (1, 19)], [(0, "ow"), (0.5, "aa"), (1, "ee")], 0.55, seed=201, pan=-0.7)
say(fr(163) + 0.45 * fall, 0.55 * fall, [(0, 0), (0.5, 7), (1, 27)], [(0, "er"), (0.5, "ah"), (1, "ee")], 0.55, seed=202, pan=0.7)
wind = roll([(0, 8.5), (0.30, 17), (0.52, 48), (fall, 260)], fall, cutout(wall, 4, 5))[:n]
add("beat", fr(163), wind * (0.75 + 0.35 * x[:, None]), 1.0)
sub = tone(43 * 2 ** (np.maximum(x - 0.55, 0) * 1.6)) * np.minimum(x / 0.02, 1)
add("hits", fr(163), drive(0.6 * sub * (0.75 + 0.25 * np.sin(2 * np.pi * np.cumsum(np.interp(x, [0, 1], [8.5, 40])) / SR)), 1.8), 0.42)
_, wind_up = svf(noise(n), 900 * 9 ** x, 1.2)
add("air", fr(163), wind_up * x ** 2.2, 0.45)

# ------------------------------------------------------------ mix
cut = np.ones(N)
stop, e = int(STOP * SR), int(0.0012 * SR)
cut[stop - e:stop] = np.linspace(1, 0, e)
cut[stop:] = 0
bus = {b: v * cut[:, None] for b, v in bus.items()}
LEVEL = dict(hum=1.0, relays=1.0, beat=1.0, hits=0.50, voice=1.15, air=0.70)


def follow(v, attack=0.002, release=0.055):
    """Loudness of a bus over time, for making room."""
    y = np.abs(v).max(1)
    a, r = np.exp(-1 / (attack * SR)), np.exp(-1 / (release * SR))
    return envelope(y, a, r)


voice = np.clip(follow(bus["voice"]) / 0.30, 0, 1)
hits = np.clip(follow(bus["hits"]) / 0.6, 0, 1)
room = dict(hum=1 - 0.6 * voice, beat=(1 - 0.38 * voice) * (1 - 0.35 * hits), voice=1 - 0.35 * hits, air=1 - 0.3 * hits)
PARTS = [(0, 0.95), (44, 0.95), (45, 0.72), (89, 0.75), (90, 0.80), (117, 0.82), (118, 0.80), (123, 0.85), (124, 0.88), (134, 0.98), (135, 0.98), (147, 0.95), (148, 0.95), (154, 1.35), (155, 0.80), (162, 0.80), (163, 0.90), (179, 1.15), (192, 1.15)]
ride = np.interp(np.arange(N) / SR * FPS, [p[0] for p in PARTS], [p[1] for p in PARTS])
mix = sum(LEVEL[b] * v * (room[b][:, None] if b in room else 1) for b, v in bus.items()) * ride[:, None]


def tone_shape(v):
    """Tidy the lowest octave, take a little box out around 300 Hz, add bite around 3 kHz."""
    y = band(v, 33, None, 4)
    y = y - 0.35 * band(y, 33, 62, 1)
    return y - 0.18 * band(y, 220, 420, 1) + 0.28 * band(y, 2200, 5200, 1)


mix = np.stack([tone_shape(mix[:, c]) for c in (0, 1)], 1)
mix = limit(np.tanh(mix * 1.15) / 1.0) * cut[:, None]
OUT.mkdir(parents=True, exist_ok=True)
sf.write(OUT / "mix.wav", mix, SR, subtype="PCM_24")
for b, v in bus.items():
    sf.write(OUT / f"stem-{b}.wav", np.clip(LEVEL[b] * v, -1, 1), SR, subtype="PCM_24")
rms = lambda a, z: 20 * np.log10(np.sqrt((mix[int(fr(a) * SR):int(fr(z) * SR)] ** 2).mean()) + 1e-9)
print("dB  calm %.0f | billions %.0f | next %.0f | next model %.0f | cut-ups %.0f | keep up %.0f | crowd %.0f | clear moment %.0f | scream %.0f | after the stop %.0f | peak %.2f" % (
    rms(0, 22), rms(45, 90), rms(90, 118), rms(118, 124), rms(124, 134), rms(135, 148), rms(148, 155), rms(155, 163), rms(163, 180), rms(180, 192), np.abs(mix).max()))
