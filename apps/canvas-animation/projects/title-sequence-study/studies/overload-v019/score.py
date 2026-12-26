# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy", "scipy", "numba", "soundfile"]
# ///
"""The soundtrack, written against the same frame numbers as film.py.

    uv run --script score.py OUT_DIR

A drum machine and a bass line keep strict time from bar two and do not care what happens on screen. One voice, a
synthesiser with a throat, answers every beat with the same two notes: oo, WAH. Bar two teaches that tune. In bar three
an arrow knocks it off pitch, a pixel font crushes it, frame 118 stretches it and frame 124 chops it up. In bar four a
crowd takes it over, and the last scream is the same tune pulled as far as it goes. A split-flap board sounds every time
the version number changes. Presses, reels and chips belong to the picture. Two generated drum takes add grit above the
low end. Writes mix.wav and one stem per bus. From frame 180 there is digital silence.
"""
import subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf

from film import AI
from synth import *

OUT = Path(sys.argv[1])
MUSIC = Path(__file__).parent / "output-music"
FPS, BAR = 24, 1.875
STEP = BAR / 16
TOTAL, STOP = 192 / FPS, 180 / FPS
N = int(TOTAL * SR)
BUSES = ["hum", "flaps", "drums", "loops", "bass", "machines", "voice", "crowd", "air"]
bus = {b: np.zeros((N, 2)) for b in BUSES}
ROOT = 43.65
SHARP = ROOT * 2 ** (1 / 12)
KICKS = []  # (time, how much everything else makes room)
r = np.random.default_rng(5)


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


def gate(names, a, z, level=0.0, edge=0.0015):
    """Turn buses down between two times."""
    i, j, e = int(a * SR), int(z * SR), int(edge * SR)
    env = np.ones(N)
    env[i:j] = level
    env[max(0, i - e):i] = np.linspace(1, level, min(e, i))
    env[j:j + e] = np.linspace(level, 1, len(env[j:j + e]))
    for b in names:
        bus[b] *= env[:, None]


def take(name, bar, first_beat):
    """One bar of a generated 128 BPM drum take, starting exactly on the click of its first kick."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MUSIC / f"{name}.mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, "f4").reshape(-1, 2).astype(float)
    i = int((first_beat + bar * BAR) * SR)
    click = np.abs(band(x[i - 1440:i + 1440].mean(1), 1500))
    i += int(np.argmax(click > 0.4 * click.max())) - 1440 - 24
    y = x[i:i + int(BAR * SR) + 2400].copy()
    y[:24] *= np.linspace(0, 1, 24)[:, None]
    y = np.stack([band(y[:, c], 170, None, 3) for c in (0, 1)], 1)  # the low end belongs to our own kick and bass
    return y * 0.10 / np.sqrt((y ** 2).mean())


def cutout(x, a, z, fade=0.002):
    """A slice of a take between two sixteenths."""
    y = x[int(a * STEP * SR):int(z * STEP * SR)].copy()
    e = int(fade * SR)
    y[-e:] *= np.linspace(1, 0, e)[:, None]
    return y


def beat(t, gain=1.0, dirt=1.5, length=0.32, base=43, room_=1.0):
    add("drums", t, kick(length, base, 1.0, dirt), gain)
    KICKS.append((t, room_ * min(gain, 1)))


def crack(t, gain=1.0, pitch=190):
    """The backbeat: clap and snare as one dry hit."""
    add("drums", t, clap(0.15, 900, 5200), 0.85 * gain, -0.12)
    add("drums", t + 0.0005, snare(0.12, pitch), 0.95 * gain, 0.12)


def hats(bar, steps, gain=1.0, pitch=1.0):
    """Running sixteenths, open on the off-beat, with quiet thirty-seconds between them."""
    for s in steps:
        if s % 4 == 2:
            add("drums", st(bar, s), hat(0.085, 0.026, pitch), 0.56 * gain, pan=0.15)
        else:
            add("drums", st(bar, s), hat(0.03, 0.008, 1.1 * pitch), (0.36 if s % 2 else 0.22) * gain, pan=-0.28 if s % 2 else 0.05)
        for half in (0.5, 0.75) if s % 4 == 3 else (0.5,):  # and a finer clockwork under it that never lets go
            add("drums", st(bar, s + half), hat(0.020, 0.005, 1.35 * pitch), 0.17 * gain, pan=0.45 * (-1) ** s)


def say(t, length, pitch, mouth, gain=1.0, choke=(), pan=0.0, seed=0, b="voice", root=ROOT, **k):
    """One sound from the voice: pitch in semitones above the root and vowels, both against time 0..1."""
    x = throat(length, [(a * length, root * 2 ** (n / 12)) for a, n in pitch], [(a * length, v) for a, v in mouth], [(a * length, c) for a, c in choke], seed=seed or int(t * 1000) + 7, **k)
    add(b, t, x, 0.34 * gain, pan)
    return x


def oo(length, root=ROOT, cents=0.0, **k):
    """First note of the tune: mouth nearly shut."""
    p = [(0, 3), (0.2, 0), (1, 2)]
    return throat(length, [(a * length, root * 2 ** ((n + cents) / 12)) for a, n in p], [(0, "oo"), (0.6 * length, "oo"), (length, "ow")], **k)


def wah(length, root=ROOT, cents=0.0, **k):
    """Second note: it opens wide and jumps an octave."""
    p = [(0, 5), (0.35, 12), (1, 10)]
    return throat(length, [(a * length, root * 2 ** ((n + cents) / 12)) for a, n in p], [(0, "ow"), (0.35 * length, "aa"), (length, "ah")], **k)


def hook(bar, beat_, gain=1.0, root=ROOT, notes=("oo", "wah"), effort=1.0):
    """The tune answers a beat on its last two sixteenths. More effort is a tighter, dirtier throat."""
    s = 4 * beat_ + 2
    k = dict(size=1.0 / effort ** 0.6, grit=3.0 * effort, rattle=0.12 + 0.25 * effort ** 2, seed=int(70 * effort) + 4 * bar + beat_)
    if "oo" in notes:
        add("voice", st(bar, s) + 0.004, oo(0.74 * STEP, root, **k), 0.34 * 1.10 * gain)
    if "wah" in notes:
        add("voice", st(bar, s + 1), wah(0.86 * STEP, root, **k), 0.34 * 1.10 * gain)


def riff(bar, steps, notes, gain=1.0, root=ROOT):
    """The engine: sixteenths with the kicks left open."""
    for s in steps:
        n = notes[int(s) % len(notes)]
        if n is not None:
            add("bass", st(bar, s), bass(STEP * 0.80, root * 2 ** (n / 12), 0.35 + 0.35 * (n >= 12)), gain)


hard, broken, wall = take("throttled-7", 28, 0.07), take("short-circuit-7", 27, 0.075), take("short-circuit-7", 21, 0.075)
LINE = [None, 0, 0, 12, None, 0, 0, 12, None, 0, 0, 12, None, 0, 3, 12]

# ------------------------------------------------------------ every change of the version number: a split-flap board
shown = sorted(f for f in AI if f > 0)
for i, f in enumerate(shown):
    loud = 0.24 + 0.26 * (f / 44) ** 1.5 if f < 45 else 0.34 if f < 118 else 0.62 if f < 129 else 0.21
    add("flaps", fr(f), flap(r.uniform(0.2, 0.65), r.uniform(0.86, 1.14)), loud, pan=0.18 * (-1) ** i)

# ------------------------------------------------------------ bar 1, NEW MODEL: a machine idles, and the beat is already running behind the wall
h = hum(fr(44), ROOT)
t = np.arange(len(h)) / SR
turning = np.exp(-5 * (t / STEP % 1)) * np.interp(t, [0, 0.5, 1.8], [0, 0.5, 1.4])  # the idle settles into sixteenths
add("hum", 0, h * np.interp(t, [0, 0.06, 0.9, 1.6, 1.83], [0, 0.085, 0.10, 0.16, 0.24]) * (0.85 + turning))
for s, g, top in ((0, 0.26, 130), (4, 0.32, 170), (8, 0.46, 260), (12, 0.66, 600), (14, 0.55, 1500)):
    add("drums", st(0, s), band(kick(), None, top), g)
for s, g, top in ((4, 0.5, 500), (12, 0.9, 1100)):
    add("drums", st(0, s), band(clap(0.15, 250, 2000), 200, top), g)
for s in range(3, 15):
    if s % 4:
        add("bass", st(0, s), band(bass(STEP * 0.8, ROOT * 2 ** (LINE[s] / 12), 0.2), None, 90 * 1.23 ** (s - 3)), 0.12 + 0.045 * (s - 3))
for s in (10, 11, 13, 13.5, 14, 14.25, 14.5, 14.75):
    add("drums", st(0, s), hat(0.03, 0.007, 1.1), 0.05 + 0.03 * (s - 10), pan=0.3 * (-1) ** int(2 * s))
say(fr(38), 0.105, [(0, 7), (1, 0)], [(0, "er"), (1, "oo")], 0.50)  # the red dot
crack(fr(42), 0.75, 230)  # the red sticker
say(fr(42) + 0.008, 0.070, [(0, 12), (0.4, 0), (1, 3)], [(0, "aa"), (1, "ow")], 0.90)
gate(BUSES, st(1, 0) - 0.034, st(1, 0))

# ------------------------------------------------------------ bar 2, BILLIONS
for s in (0, 4, 8, 12):
    beat(st(1, s))
beat(st(1, 10), 0.60)
beat(st(1, 14), 0.70)
crack(st(1, 4), 0.85)
crack(st(1, 12))
hats(1, range(16))
riff(1, range(16), LINE, 0.50)
add("loops", st(1, 0), hard, 1.0)
add("machines", st(1, 0), quake(0.34, 88, 50, 0.11), 0.62)
say(st(1, 0) + 0.010, 1.8 * STEP, [(0, 12), (0.17, 0), (1, -1)], [(0, "ah"), (0.30, "ow"), (1, "oo")], 1.25, seed=3)
hook(1, 0)
for i in range(10):  # the ticker prints, two characters a frame
    add("machines", fr(51 + i / 2), relay(0.05, 1.3 + 0.1 * ((i * 3) % 4)), 0.13, pan=0.8 - 0.16 * i)
for i, (n, vowel) in enumerate(((0, "oo"), (12, "ow"), (24, "aa"))):  # the chart: three steps up, an octave each
    say(fr(56 + 2 * i) + 0.012 * (i == 0), 0.074 - 0.012 * (i == 0), [(0, n), (1, n)], [(0, vowel), (1, vowel)], 1.05 + 0.10 * i, seed=5 + i, rattle=0.0, grit=2.4, size=1.12)
gate(("loops",), fr(57.6), fr(62), 0.25)
gate(("bass", "loops", "drums"), fr(62) - 0.012, st(1, 7), 0.0)  # the press takes one sixteenth for itself, and the beat goes on
add("machines", fr(62), press(), 1.15)
KICKS.append((fr(62), 1.0))
for i in range(22):  # the fresh notes run through a counting machine
    add("machines", fr(63.2) + 0.0085 * i, flap(0.0, 1.45 + 0.012 * i)[: int(0.008 * SR)] * np.linspace(1, 0, int(0.008 * SR)), 0.20, pan=-0.6 + 0.055 * i)
hook(1, 1, notes=("wah",), effort=1.12)
for i, f in enumerate((68, 69, 70, 71, 72)):  # bulbs switching
    add("machines", fr(f), relay(0.2, 1.1 + 0.08 * i), 0.18, pan=0.5 * (-1) ** i)
for i in range(18):  # the reels: a ratchet, then eight stops, then the lock
    add("machines", fr(73) + 0.0062 * i * (1 + 0.012 * i), relay(0.0, 1.5), 0.10, pan=0.6 * (-1) ** i)
for i in range(8):
    add("machines", fr(74 + 0.26 * i), relay(0.35, 0.72 + 0.08 * i)[: int(0.016 * SR)] * np.linspace(1, 0, int(0.016 * SR)) ** 0.5, 0.24 if i % 2 else 0.52, pan=-0.7 + 0.2 * i)
hook(1, 2, notes=("oo",), effort=0.9)  # the lock swallows the second note
gate(BUSES, fr(76) - 0.012, fr(76))
gate(("bass", "loops", "drums"), fr(76) - 0.012, st(1, 12))
add("machines", fr(76), lock(), 1.75)
for i, f in enumerate(range(79, 84)):  # chips stacking up
    add("machines", fr(f) + 0.004, chip(1.0 + 0.09 * i), 0.36, pan=0.5 * (-1) ** i)
for i, s in enumerate((14.5, 15, 15.25, 15.5, 15.75)):
    add("drums", st(1, s), snare(0.07, 200 + 24 * i), 0.26 + 0.08 * i, pan=0.25 * (-1) ** i)
hook(1, 3, effort=1.2)
gate(BUSES, st(2, 0) - 0.032, st(2, 0))

# ------------------------------------------------------------ bar 3, NEXT: the same engine half a step higher, and everything in it gets interrupted
for s in (0, 4, 6, 8):
    beat(st(2, s), base=45)
crack(st(2, 4), 0.90)
crack(st(2, 8), 0.90)
hats(2, range(9), 0.90, 1.05)
riff(2, range(10), LINE, 0.54, SHARP)
add("loops", st(2, 0), cutout(broken, 0, 9.95), 1.05)
add("machines", st(2, 0), quake(0.34, 92, 52, 0.11), 0.66)
say(st(2, 0) + 0.010, 1.8 * STEP, [(0, 24), (0.18, 0), (1, -2)], [(0, "ee"), (0.25, "ow"), (1, "oo")], 1.25, seed=16)
go = fr(2)  # frame 98: the arrow runs into the voice. First the blow, then a gap, then the voice knocked off its pitch
_, rush = svf(noise(int(go * SR)), 300 * 14 ** np.linspace(0, 1, int(go * SR)), 1.3)
add("air", fr(96), rush * np.linspace(0, 1, len(rush)) ** 1.5, 0.50, pan=np.linspace(-0.9, 0.3, len(rush)))
hook(2, 0, 1.0, SHARP, notes=("oo",), effort=1.25)
gate(("bass", "loops"), fr(98) - 0.004, fr(98) + 0.110, 0.0)
add("machines", fr(98), lock(0.72, 0.13), 1.05, pan=0.1)
KICKS.append((fr(98), 0.6))
say(fr(98) + 0.036, 0.100, [(0, -7), (0.3, -7), (0.55, 9), (1, 4)], [(0, "er"), (0.5, "aa"), (1, "ow")], 1.20, seed=19)
for i, f in enumerate((101, 102, 103)):  # the list scrolls
    add("machines", fr(f), flap(1.0, 0.80 + 0.08 * i), 0.32, pan=0.35 * (i - 1))
add("voice", st(2, 5), crush(wah(0.80 * STEP, SHARP * 2, seed=21), 13, 4), 0.24)  # the same voice, in pixels
hook(2, 1, 1.0, SHARP, notes=("oo",), effort=0.88)

gate(BUSES, fr(109), fr(112), 0.0)  # old news inside the new word: two frames of bar two, and one frame of nothing
add("drums", fr(109), kick(0.080), 0.95)
add("loops", fr(109), cutout(hard, 4, 4 + 2 / FPS / STEP), 1.1)
add("voice", fr(109) + 0.022, wah(2 / FPS - 0.024, ROOT, seed=72, rattle=0.25), 0.38)
for i, f in enumerate((115, 116, 117)):
    add("drums", fr(f), snare(0.036, 210 + 40 * i), 0.34 + 0.10 * i, pan=0.2 * (-1) ** i)
beat(fr(117), 0.60, length=0.038, room_=0.4)
gate(("voice",), st(1, 0), fr(118), 0.84)  # in bars two and three the machinery stands in front of the voice
# frames 118-123, NEXT MODEL: the floor goes, the voice is alone and small, and bends upwards while the board keeps turning
gate(BUSES, fr(118) - 0.004, fr(118))
add("machines", fr(118), lock(0.55, 0.09), 0.40)
bend = fr(124) - fr(118) - 0.028
say(fr(118) + 0.022, bend, [(0, 0), (0.30, 0.5), (0.70, 9), (0.86, 13), (1, 19)], [(0, "oo"), (0.35, "ow"), (0.70, "ah"), (1, "aa")], 0.80, seed=30, rattle=0.12, grit=1.7, root=SHARP)
# frames 124-128: every frame another NEXT. Five dry contacts with air between them
for i, (f, accent) in enumerate(zip(range(124, 129), (0.80, 0.62, 0.70, 0.52, 0.60))):
    p = (0, 3, 0, 6, 12)[i]
    beat(fr(f), accent, length=0.016, base=50, room_=0.2)
    add("drums", fr(f), snare(0.015, 220 + 22 * i), 0.50 * accent)
    say(fr(f) + 0.002, 0.018, [(0, p), (1, p + 2)], [(0, ("ow", "aa", "er", "aa", "ee")[i]), (1, "ow")], 1.35 * accent, seed=40 + i, root=SHARP)
# frame 129: the X cancels it. While it comes at us the split-flap board spins up, and then nothing at all before the heaviest hit
add("machines", fr(129), quake(0.10, 84, 62, 0.030), 0.45)
add("machines", fr(129), lock(0.62, 0.10), 0.66)
crack(fr(129), 0.50, 170)
KICKS.append((fr(129), 1.0))
hush = fr(133.2)
spin = 26
for i in range(spin):
    x = (i / spin) ** 0.62
    add("machines", fr(129.7) + x * (hush - fr(129.7)), flap(0.10, 0.80 + 0.030 * i)[: int(0.030 * SR)] * np.linspace(1, 0, int(0.030 * SR)), 0.26 + 0.012 * i, pan=0.55 * (-1) ** i)
gate(BUSES, hush, st(3, 0))

# ------------------------------------------------------------ bar 4, KEEP UP
add("machines", st(3, 0), drive(quake(0.66, 104, 45, 0.23), 2.0), 1.40)  # one enormous ugly note, and nothing bright near it for four frames
KICKS.append((st(3, 0), 1.0))
crack(st(3, 0), 1.0, 165)
chest = throat(0.24, [(0, ROOT * 2), (0.05, ROOT), (0.24, ROOT * 0.97)], [(0, "ah"), (0.06, "ow"), (0.24, "oo")], seed=60, rattle=0.4)
add("voice", st(3, 0) + 0.030, band(chest, None, 1100), 0.52)
blow = clap(0.10, 500, 3000) + 0.6 * kick(0.10, 60, 1, 3)[: int(0.10 * SR)]
add("air", st(3, 0), room(blow, 0.34, 8, 220, 3500), 0.50)
for s in (1, 1.5, 2.5, 3, 3.5):
    add("drums", st(3, s), hat(0.03, 0.008, 1.1), 0.16 + 0.05 * s, pan=0.28 * (-1) ** int(2 * s))
gate(("machines",), st(3, 2) - 0.004, fr(146), 0.0)
for i, at in enumerate((138, 139, 139.5, 140, 140.2, 140.4)):  # the board prints AGAIN once, twice, and then faster than it can
    add("machines", fr(at), flap(1.0, 0.66 + 0.05 * i), 0.30 + 0.04 * i, pan=0.4 * (-1) ** i)
beat(st(3, 2), 0.90)
crack(st(3, 2), 0.70)
add("loops", st(3, 2), cutout(wall, 2, 3.9), 0.9)
add("voice", st(3, 2) + 0.004, oo(0.74 * STEP, seed=71, rattle=0.15), 0.37)  # the tune once more, on its own, so we know what they are all saying
add("voice", st(3, 3), wah(0.86 * STEP, seed=72, rattle=0.15), 0.40)
for i, f in enumerate((143, 144, 145)):  # letters, sides, burst
    add("drums", fr(f), snare(0.030, 170 + 60 * i), 0.26 + 0.09 * i)
gate(BUSES, fr(146) - 0.006, fr(146))
# frames 146-154: the camera pulls back. The beat stays where it was and gets small. The tune at double speed: one mouth, then three, then
# everybody, each with a throat, a register and an opinion of their own
for i, s in enumerate((4, 5, 6)):
    x = i / 2.4
    hit = 0.8 * kick(0.16, 46, 1, 1.6, 0.06) + 0.9 * np.r_[snare(0.12, 200), np.zeros(int(0.04 * SR))]
    add("drums", st(3, s), band(hit, 35 * 5 ** x, 9000 * 0.16 ** x), 0.60 * 0.30 ** x)
    add("crowd", st(3, s), room(hit, 0.45, 20 + i), 0.10 + 0.22 * x)


def mouth(t, vowels, semitones, size, grit, rattle, slow, gain, pan, away, seed):
    """One person in the crowd saying the tune their way."""
    a, z = vowels
    first, second = 0.40 * STEP * slow, 0.54 * STEP * slow
    p = lambda pairs, length: [(u * length, ROOT * 2 ** ((v + semitones) / 12)) for u, v in pairs]
    k = dict(size=size, grit=grit, rattle=rattle)
    one = throat(first, p([(0, 3), (0.2, 0), (1, 2)], first), [(0, a), (0.55 * first, a), (first, "ow")], seed=seed, **k)
    two = throat(second, p([(0, 5), (0.35, 12), (1, 9)], second), [(0, "ow"), (0.30 * second, z), (second, z)], seed=seed + 1, **k)
    x = band(band(np.r_[0.9 * one, two], 180), None, 9000 - 5000 * away)
    add("crowd", t, x, gain, pan)
    add("crowd", t, room(x, 0.40, 50 + seed % 7), gain * (0.05 + 0.45 * away))


me = dict(vowels=("oo", "aa"), semitones=0, size=1.0, rattle=0.1, slow=1.0, pan=0.0)
giant = dict(vowels=("oo", "ah"), semitones=-12, size=1.55, grit=4.5, rattle=0.55, slow=1.15)
child = dict(vowels=("ow", "ee"), semitones=12, size=0.66, grit=1.5, rattle=0.0, slow=0.90)
rasp = dict(vowels=("er", "aa"), semitones=-5, size=1.20, grit=6.0, rattle=0.85, slow=1.05)
nose = dict(vowels=("ee", "er"), semitones=7, size=0.82, grit=2.5, rattle=0.1, slow=0.95)
loud = dict(vowels=("ah", "aa"), semitones=3, size=0.92, grit=3.5, rattle=0.3, slow=1.25)
mouth(st(3, 4) + 0.003, grit=1.8, gain=0.62, away=0.0, seed=900, **me)
mouth(st(3, 5) + 0.003, grit=2.0, gain=0.50, away=0.05, seed=910, **me)
mouth(st(3, 5) + 0.016, gain=0.34, pan=-0.85, away=0.10, seed=920, **giant)
mouth(st(3, 5) + 0.030, gain=0.30, pan=0.85, away=0.10, seed=930, **child)
mouth(st(3, 6) + 0.003, grit=2.2, gain=0.34, away=0.15, seed=940, **me)
for i, (who, late, pan, g) in enumerate(((giant, 0.000, -0.75, 0.30), (child, 0.012, 0.80, 0.26), (rasp, 0.022, -0.35, 0.24), (nose, 0.034, 0.45, 0.25), (loud, 0.045, -0.95, 0.27), (child | dict(semitones=15, size=0.60), 0.056, 0.15, 0.20), (rasp | dict(semitones=0, size=1.0), 0.040, 0.95, 0.20))):
    mouth(st(3, 6) + 0.003 + late, gain=g, pan=pan, away=0.12 + 0.03 * i, seed=950 + 10 * i, **who)
people = [giant, child, rasp, nose, loud]
for j in range(50):  # and thousands more, far away
    who = people[j % 5]
    mouth(st(3, 6) + r.uniform(0, 0.060), gain=0.045, pan=r.uniform(-1, 1), away=r.uniform(0.6, 1), seed=2000 + 10 * j, **(who | dict(semitones=who["semitones"] + r.normal(0, 0.4), size=who["size"] * r.uniform(0.9, 1.1), slow=r.uniform(0.9, 1.4))))
gate(BUSES, fr(155), fr(163), 0.0, 0.001)

# frames 155-162: has it stopped? Only the board is still turning
calm = hum(fr(8), ROOT)
add("hum", fr(155), calm * np.minimum(np.arange(len(calm)) / 300, 1), 0.070)
for i, f in enumerate(f for f in shown if f >= 155):
    add("flaps", fr(f), flap(0.35, 1.0 + 0.05 * i), 0.24, pan=0.18 * (-1) ** i)

# frames 163-179: one long scream over a drum that doubles its speed until it is a tone
fall = fr(180) - fr(163)
n = int(round(fall * SR))
x = np.arange(n) / n
add("machines", fr(163), quake(0.34, 96, 46, 0.11), 0.80)
crack(fr(163), 1.0, 170)
KICKS.append((fr(163), 1.0))
t0, rate, gun = fr(163), 1 / (STEP / 2), []
for hits in (4, 8, 12, 40):
    for _ in range(hits):
        if t0 < fr(180) - 0.002:
            gun.append((t0, 1 / rate))
        t0 += 1 / rate
    rate *= 2
for i, (at, gap) in enumerate(gun):
    share = (at - fr(163)) / fall
    size = min(0.045, gap * 0.58)  # always some air before the next one, so each stays a hit for as long as it can
    k = kick(0.10, 50 + 26 * share, 1, 2.2, 0.040)[: int(size * SR)]
    s = snare(0.07, 200 + 120 * share)[: int(size * SR)]
    edge = np.minimum((len(k) - np.arange(len(k))) / 60, 1)
    add("drums", at, (0.95 * k + (0.95 if i % 2 else 0.40) * s) * edge, (0.74 if i % 4 == 0 else 0.56) - 0.24 * share, pan=0.22 * (-1) ** i * share)
for s, g in ((12, 1.0), (14, 1.0), (15, 0.9)):
    beat(st(3, s), g)
for s in (12, 14, 15, 15.5):
    crack(st(3, s), 0.62, 200)
say(fr(163) + 0.020, fall - 0.020, [(0, 0), (0.12, 0.5), (0.35, 5), (0.60, 12), (0.80, 18), (1, 25)],
    [(0, "oo"), (0.18, "ow"), (0.42, "ah"), (0.72, "aa"), (1, "aa")], 1.10, choke=[(0, 0.80), (0.2, 0.68), (0.70, 0.66), (0.84, 1.05), (1, 1.15)], seed=200, rattle=0.22, grit=2.8)
say(fr(163) + 0.45 * fall, 0.55 * fall, [(0, -12), (0.5, -3), (1, 8)], [(0, "oo"), (0.5, "ow"), (1, "ah")], 0.50, seed=201, pan=-0.55, rattle=0.2, size=1.15)
say(fr(163) + 0.60 * fall, 0.40 * fall, [(0, -5), (0.5, 4), (1, 15)], [(0, "ow"), (0.5, "er"), (1, "aa")], 0.40, seed=202, pan=0.55, rattle=0.2, size=0.88)
sub = tone(ROOT * 2 ** (np.maximum(x - 0.35, 0) * 1.1)) * np.minimum(x / 0.03, 1)
add("bass", fr(163), drive(0.7 * sub, 1.7), 0.42)
for side in (-0.8, 0.8):  # the room itself gets louder
    _, w = svf(noise(n), 500 * 9 ** x, 0.9)
    add("air", fr(163), w * x ** 2.2, 0.26, pan=side)

# ------------------------------------------------------------ mix
cut = np.ones(N)
stop, e = int(STOP * SR), int(0.0012 * SR)
cut[stop - e:stop] = np.linspace(1, 0, e)
cut[stop:] = 0


def follow(v, attack=0.002, release=0.055):
    return envelope(np.abs(v).max(1) if v.ndim == 2 else np.abs(v), np.exp(-1 / (attack * SR)), np.exp(-1 / (release * SR)))


def tame(v, lo, hi, most, start):
    """Pull a band down by up to `most` dB while it is loud."""
    out = v.copy()
    for c in range(2):
        b = band(v[:, c], lo, hi, 1)
        share = np.clip(follow(b, 0.003, 0.050) / start - 1, 0, 1) * (1 - 10 ** (-most / 20))
        out[:, c] -= share * b
    return out


def low_cut(v, hz, order=2):
    return np.stack([band(v[:, c], hz, None, order) for c in (0, 1)], 1)


def make_room(depth, hold):
    """Gain that dips by `depth` dB at every kick and comes back within `hold` seconds."""
    g = np.zeros(N)
    shape = np.exp(-np.arange(int(hold * 3 * SR)) / (hold * SR * 0.55))
    for t, much in KICKS:
        i = max(0, int((t - 0.0015) * SR))
        m = min(len(shape), N - i)
        g[i:i + m] = np.maximum(g[i:i + m], shape[:m] * much)
    return 10 ** (-depth * g / 20)[:, None]


bus["voice"] = tame(tame(low_cut(bus["voice"], 150), 2200, 4700, 4.0, 0.045), 5500, 8500, 3.0, 0.030)
bus["voice"] = tame(bus["voice"], 280, 900, 3.0, 0.20)
bus["crowd"] = tame(low_cut(bus["crowd"], 90), 2200, 4700, 3.0, 0.05)
i, j = int(fr(165) * SR), int(fr(176) * SR)  # the stick of the drum stays audible until the scream swallows it
bus["voice"][i:j] -= 0.35 * np.stack([band(bus["voice"][i:j, c], 1900, 4400, 1) for c in (0, 1)], 1) * np.minimum(np.minimum(np.arange(j - i), np.arange(j - i)[::-1]) / 1500, 1)[:, None]
bus["bass"] *= make_room(12, 0.080)
bus["loops"] *= make_room(5, 0.050)
bus["voice"] *= make_room(6, 0.050)
bus["loops"] *= (1 - 0.30 * np.clip(follow(bus["voice"]) / 0.30, 0, 1))[:, None]
LEVEL = dict(hum=0.90, flaps=0.58, drums=0.52, loops=0.72, bass=0.31, machines=0.46, voice=0.58, crowd=0.62, air=0.30)
bus = {b: LEVEL[b] * v * cut[:, None] for b, v in bus.items()}
mix = low_cut(sum(bus.values()), 28)
mix = np.stack([mix[:, c] - 0.20 * band(mix[:, c], 260, 520, 1) for c in (0, 1)], 1)
mix = limit(np.tanh(mix * 0.95) / np.tanh(0.95) * 0.86, 0.80) * cut[:, None]
OUT.mkdir(parents=True, exist_ok=True)
sf.write(OUT / "mix.wav", mix, SR, subtype="PCM_24")
for b, v in bus.items():
    sf.write(OUT / f"stem-{b}.wav", np.clip(v, -1, 1), SR, subtype="PCM_24")
rms = lambda a, z: 20 * np.log10(np.sqrt((mix[int(fr(a) * SR):int(fr(z) * SR)] ** 2).mean()) + 1e-9)
print("dB  calm %.0f | billions %.0f | next %.0f | next model %.0f | stabs %.0f | keep up %.0f | wall %.0f | clear moment %.0f | scream %.0f | after the stop %.0f | peak %.2f" % (
    rms(0, 22), rms(45, 90), rms(90, 118), rms(118, 124), rms(124, 129), rms(135, 146), rms(146, 155), rms(155, 163), rms(163, 180), rms(180, 192), np.abs(mix).max()))
