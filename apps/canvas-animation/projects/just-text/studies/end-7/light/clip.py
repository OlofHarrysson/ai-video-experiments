"""Beats 22 to 28 as light on black: why am I still talking? / be quiet. Thin lines, neon, water, sound; the full stop is the only red thing."""
from math import cos, exp, pi, sin
from pathlib import Path

import cv2
import numpy as np

import shapes
from stage import flight, frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)

F = frame_at
FIRST, LAST, CUTS = F(22), F(28), []
W, K, RED = "#FFFFFF", "#000000", "#FF2A1F"


def light(f):
    return dict(bloom=0.10, grain=0.05)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def glide(n, *keys):
    """A value that goes from key to key, (frame, value) in order; it leaves fast and arrives slowly."""
    n = min(max(n, keys[0][0]), keys[-1][0])
    a, b = next((a, b) for a, b in zip(keys, keys[1:]) if a[0] <= n <= b[0])
    u = (n - a[0]) / (b[0] - a[0])
    return a[1] + (b[1] - a[1]) * (1 - (1 - u) ** 2.2)


# ---- the letterings, as distances
def mask(take):
    return cv2.imread(str(HERE / f"output-takes/{take}.png"), 0)


def far(gray):
    big = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) > 127
    return cv2.resize(shapes.distance(big) / 2, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)


def word(s, take):
    if take not in s.images:
        s.images[take] = s.table(far(mask(take)))
    return s.images[take]


def letters(s, take):
    """The distances to its three letters, from left to right."""
    key = take + "/3"
    if key not in s.images:
        g = mask(take)
        n, lab, stat, mid = cv2.connectedComponentsWithStats((g > 127).astype(np.uint8))
        order = sorted((k for k in range(1, n) if stat[k][4] > 400), key=lambda k: mid[k][0])
        assert len(order) == 3, order
        near = lambda k: cv2.dilate((lab == k).astype(np.uint8), np.ones((5, 5))) * g
        s.images[key] = s.table(np.dstack([far(near(k)) for k in order]))
        s.images[key + "half"] = [float(-far(near(k)).min()) for k in order]
    return s.images[key], s.images[key + "half"]


# ---- the pictures
GATE = (62, -40)  # inside the H


def why(s, n, hold=False, r=None):
    """The word stands. Through it we see it again and again, back to a point, and all of these come at us. The full stop comes through the H, which is a door."""
    phase = n * .34 if n < 5 or hold else 1.7 + .46 * (n - 5)
    p = s.shader("regress", word=word(s, "why-tall-2"), vanish=GATE, phase=phase, twist=.014, shrink=.87, size=pick(n, 1.10, .985, 1.0, 1.0, 1.0, 1.04, .99, 1.0), wide=4.6, lit=pick(n, 1.9, 1.2, 1.0, 1.0, 1.0, 1.4, 1.1, 1.0), hatch=12.5, glint=-1300 + 330 * n,
                 near_="#D9F7FF", mid_="#12B7FF", deep_="#5A22FF", far_="#B0146A")
    return dot(s, p, *GATE, r or (15 if hold else pick(n, 13, 14, 15, 16, 18, 30, 44, 66, 104, 190, 360)))


def lines(*strokes):
    """The straight pieces of the letters, and which letter each belongs to."""
    out = [(*p, *q, k) for k, points in strokes for p, q in zip(points, points[1:])]
    return [e[:4] for e in out] + [(0, 0, 1, 1)] * (24 - len(out)), [float(e[4]) for e in out] + [0.0] * (24 - len(out)), len(out)


AM_I = lines((0, [(-1120, 430), (-1120, -290), (-990, -430), (-640, -430), (-510, -290), (-510, 430)]), (0, [(-1120, 40), (-510, 40)]),
             (1, [(-330, 430), (-330, -430), (-250, -430), (20, 200), (290, -430), (370, -430), (370, 430)]),
             (2, [(740, -430), (1080, -430)]), (2, [(910, -430), (910, 430)]), (2, [(740, 430), (1080, 430)]))


def am_i(s, n, text=AM_I, way=None, i=None, hand=None):
    """An old screen says who is there. The full stop hits the I, and the I goes out; what is left in the phosphor fades, and there is a hand on the glass."""
    ends, who, count = text
    x, y, r = way or pick(n, (200, -60, 430), (600, -40, 230), (820, -10, 140), (910, 20, 100), (884, 52, 96), (910, 36, 96), (906, 50, 96), (910, 46, 96))
    i = pick(n, 1.0, .95, 1.1, 2.0, .25, .9, .0, .30, .0, .0, .0) if i is None else i
    hand = pick(n, 0, 0, .1, .35, .4, .5, .8, 1.0, 1.15, 1.25, 1.3) if hand is None else hand
    left = pick(n, 1.0, 1.0, 1.0, 1.0, 1.3, 1.1, 1.1, .85, .70, .52, .38)
    p = s.shader("tube", glass=s.image(HERE / "output-takes/glass-1.png"), ends=ends, who=who, count=count, clock_=n / 24, bulge=.055, shake=pick(n, 60, 10, 0, 140, 60, 20, 30, 0), lit=pick(n, 1.6, 1.1, 1.0), power=(pick(n, 1.5, 1.05, 1.0, .8, 1.05, 1.0), pick(n, 1.5, 1.05, 1.0, .75, 1.1, 1.0), i), stay=(.35, .35, left),
                 fresh="#5FB4FF", old_="#B8FF1E", grid="#0E3A2A", coalLight=RED, coal=(x, y, r, pick(n, .5, .7, .9, 1.4, 1.1, 1.2, 1.3, 1.3)), hand=hand)
    return dot(s, p, x, y, r, glow=.7)


SHORE = 150


def still(s, n, r=62, I=(-30, -330)):
    """Nothing moves. The full stop hangs at I and is its dot. Then it falls, and that is the end of it."""
    y = pick(n, *[I[1]] * 5, -290, 20)
    gone = n >= 7
    p = s.shader("sea", word=word(s, "still-serif-3"), shore=SHORE, clock_=max(n - 6, 0) / 24, side=I[0] + 30., rise=SHORE - 219., coal=(I[0], y, 0 if gone else r, 1), drop=(I[0] * 302 / 330, 302, (n - 7) / 24 if gone else -1), face="#FFF3DC", edge="#FF9A5A", cool="#4C8DFF", one=RED,
                 swell=.10 if not gone else .5, lit=pick(n, 1.7, 1.15, 1.0))
    if gone:
        k = n - 7
        return dot(s, p, I[0], SHORE + 40 + pick(k, 0, 8, 2, 6), pick(k, 40, 34, 36), pick(k, 1.9, 1.5, 1.7, 1.6))
    return p


ASK = (1085, 560)  # the dot of the question mark


def talking(s, n, whole=False, text=None, rows=1, ask=ASK, r=None):
    """The word stands up out of the trace of a voice. One loud place runs through it in reading order, and the full stop, the dot of its question mark, gets thrown up by it."""
    x = 0 if whole else pick(n, 0, -1000, -560, -100, 380, 900, 1250)
    loud, wide = (1.0, 1900) if whole or rows > 1 else pick(n, (1.15, 2200), (1.5, 420), (1.5, 420), (1.5, 420), (1.5, 420), (1.7, 420))
    up = 0 if whole or rows > 1 else pick(n, 40, 0, 0, 0, 20, 90)
    p = s.shader("voice", word=text or word(s, "talking-block-1"), gap=25., lift=70., loud=(x, wide, loud), clock_=n / 24, top_=-560. if rows == 1 else -760., foot_=735., wide=3.6, lit=pick(n, 1.5, 1.15, 1.0), low="#0C6B4A", high="#34E88E", tip="#F4FFD9", calm=(*ask, 150, 0))
    return dot(s, p, ask[0], ask[1] - up, r or pick(n, 130, 112, 112, 112, 116, 138, 116), *((1.18, pi / 2) if up > 60 else (1.0, 0.0)))


ENDLESS = "why am i still talking why am i still talking "  # 46 characters of 64: 1766.4 wide, so it repeats after half of that


def be(s, n, stop=(1130, 500), r=None, open_=None):
    """Everything it has ever said, and a silence in it that has the form of a word."""
    open_ = pick(n, -70, -22, 0, 6, 2, 26, 12, 10, 60, 190) if open_ is None else open_
    x, y, r = *stop, r or pick(n, 96, 118, 108, 104, 104, 128, 112, 108, 108, 108)
    p = s.shader("wall", word="poster:anton:BE", row="mono:64:" + ENDLESS, period=46 * 64 * .6 / 2, open_=open_, clock_=n / 24, lit=pick(n, 1.6, 1.15, 1.0), speed=1500., ember=pick(n, 2.4, 1.6, 1.0, .9, .9, 1.8, 1.1), hot="#FFF2C8", mid_="#FFA51F", low="#9A3A12", stop=(x, y, r + 54, 0), place=(-75, -20, .93, 0), reach=9000.)
    return dot(s, p, x, y, r)


def dot(s, p, x, y, r, long=1.0, lean=0.0, glow=1.0):
    return s.shader("dot", src=p, at=(x, y, r, long), lean=lean, glow=glow, one=RED)


def strokes():
    """QUIET as plain lines: the pieces (x, y, x, y) and how far along the word each begins."""
    q = [(-815 + 265 * sin(2 * pi * i / 56), -400 * cos(2 * pi * i / 56)) for i in range(57)]
    u = [(-400, -400), (-400, 200), *[(-215 - 185 * cos(pi * i / 24), 200 + 200 * sin(pi * i / 24)) for i in range(1, 24)], (-30, 200), (-30, -400)]
    lines = [q, [(-770, 190), (-540, 430)], u, [(170, -400), (170, 400)], [(640, -400), (365, -400), (365, 400), (640, 400)], [(365, 0), (590, 0)], [(765, -400), (1165, -400)], [(965, -400), (965, 400)]]
    parts, along, far_ = [], [], 0.0
    for points in lines:
        for p, r in zip(points, points[1:]):
            parts.append((*p, *r)); along.append(far_)
            far_ += ((p[0] - r[0]) ** 2 + (p[1] - r[1]) ** 2) ** .5
        far_ += 100
    return parts + [(0, 0, 1, 1)] * (112 - len(parts)), along + [0.0] * (112 - len(along)), len(parts)


STROKES = strokes()


def quiet(s, n, stop=(1165, 395), r=None, text=None, loud=None, core=None):
    """The word is shouted, and gets quieter, until it is only a thin line."""
    parts, along, count = text or STROKES
    p = s.shader("hushed", seg=parts, along=along, count=count, loud=pick(n, 980, 520, 360, 280, 340, 190, 130, 160, 70, 26, 0) if loud is None else loud, core=core or pick(n, 40, 36, 33, 31, 31, 26, 23, 21, 15, 9, 5), clock_=n / 24, lit=1., near_="#9BE8FF", mid_="#2A6BFF", tip="#A02BFF", white=W)
    x, y, r = *stop, r or pick(n, 74, 96, 84, 80, 90, 80, 78, 84, 78, 76, 74)
    return dot(s, p, x, y, r)


def question(s, n):
    """All of it at once: why / am I / still / talking?"""
    p = s.shader("strips", a=why(s, 2 + n % 2, True, r=1), b=am_i(s, 7 + n, way=(910, 46, 1), i=1.1, hand=.5), c=still(s, 4, r=1), d=talking(s, n, True, r=1), zoom=(3.6, 2.9, 1.75, 3.9), mid_=(-40, 0, -70, 10), slide=pick(n, (260, -200, 160, -120), (40, -30, 26, -20), (0, 0, 0, 0)), gap=5.)
    return dot(s, p, ASK[0] + pick(n, 120, 20, 0), 656, pick(n, 74, 52, 56, 54))


SCENES = [(22, why), (23, am_i), (24, still), (25, talking), (26, be), (27, quiet)]
SAID = "why am i still talking?", "be quiet"
TYPED = {22: (0, 3), 23: (0, 8), 24: (0, 14), 25: (0, 23), 26: (1, 2), 27: (1, 8)}  # which line, and how much of it stands there
SIZE = 66


def caption(b, n):
    """The line that is being typed; the one before it stays, paler, above it."""
    which, chars = TYPED[b]
    before = TYPED[b - 1][1] if b - 1 in TYPED and TYPED[b - 1][0] == which else 0
    chars = min(chars, before + 3 * (n + 1))
    wide, line = SIZE * .6, SAID[which]
    return dict(typed=f"mono:{SIZE}:{line}", said=f"mono:{SIZE}:{SAID[0]}", chars=chars, wide_=wide, left_=-len(line) * wide / 2, half_=(len(SAID[0]) if which else len(line)) * wide / 2, base=636, cursor=float(n % 6 < 4), old_=float(which))


def draw(s, f):
    b, scene = next((b, x) for b, x in reversed(SCENES) if s.beat >= b - 1e-9)
    n = f - F(b)
    whole = b == 25 and n >= 6
    p = question(s, n - 6) if whole else scene(s, n)
    line = caption(b, n)
    p = s.shader("last", src=p, before=s.last("glow"), stay=.42 if n < 4 else .15, stain="#5B3BFF", line_=0., **line)
    s.keep("glow", p)
    return p if whole else s.shader("last", src=p, before=p, stay=0., stain="#000000", line_=1., **line)
