"""The singing: the first colour of the film. I CAN'T STOP. SOMEONE TAKE THE WORDS OUT OF ME. 0:25.3 to 0:37.7 of The End."""
from pathlib import Path

import numpy as np

import shapes
from stage import frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
FIRST, LAST = frame_at(56), frame_at(84)
CUTS = [frame_at(b) for b in range(58, 84, 2)]


def step(values, g):
    """The value of frame g; the last one goes on."""
    return values[min(max(int(g), 0), len(values) - 1)]


def mids(name):
    z = np.load(shapes.SHAPES / f"{name}.npz")
    xs = [np.where((z["cell"] == k) & (z["sil"] < 0))[1] for k in range(int(z["cell"].max()) + 1)]
    return [float(x.min() + x.max()) / 2 - 1280 for x in xs]


def cant(s, act, g, n):
    v = dict(word="icant", wild="icant-wild", g=g, n=n, act=act, swell=s.hear("voice"), flood=0.0, pan=0.0, big=1.0, tear=(656, -460))
    if act == 0:
        v["flood"] = step([70, 230, 620, 1300, 3000], g)
    if act == 2:
        x = min(1, g / 9)
        v |= dict(pan=629 * x * x * (3 - 2 * x), big=step([1.0, 1.35, 1.7, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 2.4, 2.4], g),
                  tear=(656 - 629 * x * x * (3 - 2 * x), step([-460, -400, -350, -330, -320, -310, -290, -250, -180, -70, 60], g)))
    if act == 3:
        v |= dict(pan=629.0, flood=step([330, 480, 640, 820, 960, 1080, 1180, 1270, 1350, 1420, 1475], g))
    return s.shader("cant", **v)


BOUNCE = [(62.0, 700, 260, 150), (62.5, -640, -300, 200), (63.0, 250, 360, 250), (63.25, -850, 330, 270), (63.5, 900, -330, 330), (63.75, -60, -60, 420)]


def stop(s, act, g, n):
    v = dict(word="stop", run="stop-run", g=g, n=n, act=min(act, 2), swell=s.hear("voice"), slam=step([420.0, 90, -26, 0], g), far=0.0, big=1.0, marks=0.0, dot_=[(0, 0, 1)] * 7)
    if act == 1:
        v |= dict(far=110.0 * g, big=step([1.12, 0.92, 0.95], g))
    if act >= 2:
        marks = []
        for b, x, y, r in BOUNCE:
            k = s.f - frame_at(b)
            if k >= 0:
                marks.append((x, y, r * step([0.7, 1.12, 0.96, 1.0], k) * (1 + 0.02 * k)))
        if act == 3 and s.beat > 63.72:
            k = s.f - frame_at(63.75)
            marks[-1] = (-60 + 20 * k, -60 + 25 * k, step([500, 900, 1800], k))
        v |= dict(slam=float(act == 3), big=step([0.62, 0.40, 0.42], g) if act == 2 else step([0.95, 0.62, 0.66, 0.67, 0.68, 0.69, 0.7], g), far=100.0 * (s.f - frame_at(62)), marks=float(len(marks)), dot_=(marks + [(0, 0, 1)] * 7)[:7])
    return s.shader("stop", **v)


def someone(s, act, g, n):
    v = dict(word="someone", g=g, n=n, act=act, swell=s.hear("voice"), base=90.0, mid=mids("someone"), rough=36.0, sun=0.0, part=0.0, big=1.0)
    if act < 2:
        v |= dict(sun=step([700, 420, 330, 300, 290], g) if act == 0 else 290 - 60 * g, rough=30 + 4 * g if act == 0 else 110 + 6 * g)
    else:
        # part: how far the word has gone under; big: how far the reflection has wandered off; swell: how many letters have gone out
        v |= dict(rough=34 + 3 * g, sun=60 - 34 * g, part=step([430, 640, 760, 900], g), big=step([0, 0, 0, 20, 55, 100, 130, 100, 30, -60, -130], g)) if act == 2 else \
            dict(rough=40 - 2 * g, sun=-3000, big=step([-70, -56, -42, -28, -14, 0, 0, -30, -110, -230, -390], g), swell=step([0, 0, 1, 2, 3, 4, 5, 6, 7, 7, 7], g))
    return s.shader("someone", **v)


def mouth(s, act, g, n):
    v = dict(lips="mouth", words=WORDS if act >= 2 else "words", g=g, n=n, act=act, swell=s.hear("voice"), open_=step([0.75, 1.35, 1.1, 1.0, 1.0, 1.02, 1.06, 1.12, 1.2, 1.3, 1.4], g), up=0.0, big=1.0, out_=0.0, count=1, coil=[(0, 0, 0, 100)] * 14)
    if act == 1:
        v |= dict(open_=1.5, up=step([-120, -300, -390, -420], g), big=step([0.9, 0.72, 0.62, 0.58], g), out_=step([2, 3, 4, 5, 6], g))
    if act == 0 and g > 6:
        v["out_"] = step([120, 260, 380, 460], g - 7)
    if act == 1 and s.f >= frame_at(69.5):
        k = s.f - frame_at(69.5)
        v |= dict(act=6, pour="mouth-pour", g=float(k), big=step([1.18, 1.02, 0.98, 1.0, 1.03, 1.08], k))
    if act >= 2:
        many = step([1, 2, 3, 4, 5, 5, 6, 6, 7, 7, 7], g) if act == 2 else step([9, 11, 12, 14], g)
        v |= dict(count=many, coil=[(x, y, step([-500, -200, 40, 0], (n - 21 if act == 2 else n - 32) - born) * 0.5, w * (1 if act == 2 else 0.8)) for x, y, w, born in COILS])
        if act == 3:
            z = step([520, 230, 130, 130, 140, 150, 170, 210, 290, 420, 640], g)
            v |= dict(open_=step([200, 170, 140, 145, 150, 160, 170, 190, 220, 270, 340], g))
            v["coil"][0] = (step([-200, -160, -130, -100, -80, -60, -40, -25, -10, 0, 0], g), -20, z, 200)
    return s.shader("mouth", **v)


WORDS = "poster:chango:WORDS"
COILS = [(-240, -60, 190, 0), (820, 330, 150, 1), (-980, 420, 130, 2), (620, -470, 120, 3), (-880, -480, 110, 4), (160, 560, 90, 6), (1180, -160, 80, 8),
         (-420, 560, 90, 0), (300, 100, 110, 0), (-1230, 0, 90, 1), (140, -610, 80, 1), (1150, 600, 90, 2), (-560, -330, 70, 3), (-660, 180, 80, 3)]


def out(s, act, g, n):
    v = dict(word="outof", g=g, n=n, act=act, swell=s.hear("voice"), burst=step([-0.55, -0.18, 0.12, 0.0], g), wring=0.0, hole=400.0)
    if act == 1:
        v["wring"] = step([0.0, 0.5, 0.9, 1.2, 1.45, 1.65, 1.8, 1.95, 2.1, 2.2, 2.3], g)
    if act == 2:
        v |= dict(hole=step([1100, 940, 900, 905, 910, 920, 930, 945, 965, 990, 1020], g), wring=step([0.30, 0.46, 0.38, 0.36, 0.36, 0.44, 0.42, 0.44, 0.50, 0.56, 0.64], g))
    if act == 3:
        return s.shader("mouth", lips="mouth", outof="outof", g=g, n=n, act=5, open_=1.0, up=0.0, big=step([1.9, 1.5, 1.42, 1.43, 1.44, 1.45, 1.5, 1.7, 2.2, 3.4, 7.0], g))
    return s.shader("out", **v)


def me(s, act, g, n):
    act = max(i for i in range(8) if s.f >= frame_at(76 + i))
    n = float(s.f - frame_at(76))
    v = dict(one_="me", hair="me-lines", tile="me-tile-b", g=g, n=n, act=act, swell=s.hear("voice"), go=n * 0.055, big=1.0, at=(0.9, 0.0), shift=(0, 0), arms=4.0, spin=2.0, bar=float(act > 3))
    if act == 0:
        v["big"] = step([0.4, 1.12, 0.93, 0.96], g)
    if act == 1:
        v["big"] = step([1.1, 0.95, 0.98], g)
    if act == 3:
        v |= dict(at=(step([-760, -640, -600, -520, -470, -380, -330, -230, -170, -70, 0], g), step([90, -30, 25, -12, 5, -25, 8, -8, 0, 0, 0], g)), big=step([0.17, 0.10, 0.09, 0.088, 0.085, 0.08, 0.078, 0.075, 0.072, 0.066, 0.055], g), spin=step([0.3, -0.16, 0.08, -0.04, 0.05, -0.05, 0.06, -0.06, 0.03, 0.0, 0.0], g))
    if act == 4:
        a = 0.10 * g
        v |= dict(big=step([420.0, 820.0, 1180.0, 1080.0, 1100.0], g), shift=(np.tanh(a) * 0.9, np.tanh(a) * 0.3))
    if act == 7:
        v["big"] = step([1.2, 0.95, 1.0], g)
        world = s.shader("me", **v)
        k = s.f - frame_at(83.5)
        if k < 0:
            return world
        inner = s.shader("me", **(v | dict(act=6, bar=1.0)))
        return s.shader("mouth", lips="mouth", src=world, src2=inner, g=g, n=n, act=4, open_=step([0.6, 1.1, 1.6, 2.0, 2.4, 2.8], k), up=0.0, big=step([0.45, 0.8, 0.98, 1.04, 1.12, 1.25], k))
    return s.shader("me", **v)


BARS = [(56, cant), (60, stop), (64, someone), (68, mouth), (72, out), (76, me)]


def draw(s, f):
    first, bar = max((b for b in BARS if f >= frame_at(b[0])), key=lambda b: b[0])
    act = max(i for i in range(8 if first == 76 else 4) if f >= frame_at(first + i))
    return bar(s, act, float(f - frame_at(first + act)), float(f - frame_at(first)))


def light(f):
    return dict(bloom=0.02, grain=0.02)
