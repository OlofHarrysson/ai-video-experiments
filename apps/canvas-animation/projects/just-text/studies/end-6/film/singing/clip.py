"""Beats 56 to 84: the singing. I CAN'T STOP. SOMEONE TAKE THE WORDS OUT OF ME.

One new picture on every kick, and in each of them something happens on the notes of the singing synth. The full stop hides: it is the sun, an
apostrophe, a pill, a drop, and at last the whole picture."""
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

import shapes
from film import solid
from stage import frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
FIRST, LAST = frame_at(56), frame_at(84)
CUTS = [frame_at(b) for b in range(57, 84)]
CREAM, PLUM, RED = "#FFF1D3", "#2B0A45", "#FF2A1F"
PINK, ORANGE, LEMON, TEAL, VIOLET, BLUE, CYAN, LILAC = "#FF1E9E", "#FF8A00", "#FFE000", "#00B8A9", "#6500CC", "#2010FF", "#00E5FF", "#C58BFF"
W, K = "#FFFFFF", "#000000"


def light(f):
    return dict(bloom=0.0, grain=0.012)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def ago(s, b):
    return s.f - frame_at(b)


def bar(x1, y1, x2, y2, w, c):
    return dict(look="flat", colours=[c], clipBox=((x1 + x2) / 2, (y1 + y2) / 2, np.hypot(x2 - x1, y2 - y1) / 2, w / 2), clipRot=float(np.arctan2(y2 - y1, x2 - x1)))


# ---- I CAN'T STOP
def howl(s, n):
    """It gets up and howls; the howl winds out of it on both sides."""
    a = ago(s, 56.74)
    inks = (PLUM, CREAM, VIOLET, ORANGE, RED) if a < 0 else (PLUM, LEMON, PINK, VIOLET, RED)
    return s.press("i-howl", inks, pivot=(0, 720), zoom=(pick(n, 1.3, .96, 1.0), pick(n, .60, 1.10, .96, 1.0) if a < 0 else pick(a, 1.08, 1.02, 1.04)),
                   swirl=(-823, 84, -345, -.06 * n), swirl2=(823, 84, -345, .06 * n), bulge=(0, -270, 260, 0 if a < 0 else pick(a, .45, .25, .3)))


FOOT = (5, -203)


def shadow(s, n):
    """A small I before a sun that is the full stop. Its shadow falls towards us, and the shadow says the rest."""
    a = ago(s, 57.49)
    if a < 0:
        ground = s.press("i-shadow", (ORANGE, RED, LEMON, ORANGE, RED), pivot=FOOT, zoom=pick(n, 1.25, .97, 1.0))
        ground = s.shader("cast", src=ground, foot=FOOT, half_=(26, pick(n, 60, 190, 170, 175)), one=PLUM)
    else:
        ground = s.press("i-shadow", (PLUM, RED, LEMON, ORANGE, RED), pivot=FOOT, zoom=(1.0, pick(a, 1.35, .95, 1.02, 1.0)))
    x, y = FOOT
    up = pick(n, 120, 250, 226, 232)
    return s.over(ground, s.layers([bar(x, y + 4, x, y - up, 58, PLUM), bar(x - 66, y - up, x + 66, y - up, 40, PLUM), bar(x - 74, y - 12, x + 74, y - 12, 40, PLUM)], ground=None))


def jacket(s, n):
    """Belted up. The belts are pulled on the note, and pulled again."""
    a = ago(s, 58.23)
    tight = pick(n, .16, .05, .08) if a < 0 else pick(a, -.10, -.40, -.30, -.33, -.32, -.46, -.42, -.43)
    return s.press("cant-jacket", (LEMON, CREAM, TEAL, RED, PLUM), at=(0 if a < 0 else pick(a, 22, -18, 12, -6, 0), 0), zoom=pick(n, 1.14, .97, 1.0), bulge=(0, 0, 640, tight))


def knot(s, n):
    """The same word, tied up in itself. On the note somebody pulls both ends."""
    a = ago(s, 59.48)
    if a < 0:
        return s.press("cant-knot", (PLUM, VIOLET, LEMON, RED, LEMON), zoom=pick(n, 1.14, .97, 1.0))
    return s.press("cant-knot", (PLUM, VIOLET, LEMON, RED, LEMON), zoom=(pick(a, 1.12, 1.06, 1.08), pick(a, .84, .92, .90)), bulge=(40, 120, 420, pick(a, -.42, -.30, -.34)), rot=pick(a, .03, -.02, .012, 0))


def dam(s, n):
    """A dam with holes in it. On the note the water comes through."""
    a = ago(s, 60.74)
    hard = a >= 0
    return s.press("stop-dam", (LEMON, CREAM, RED, CYAN if not hard else CREAM, BLUE), at=(0, pick(n, -160, 24, -8, 0) if not hard else pick(a, 34, 22, 30)), zoom=1.06 if hard else 1.0,
                   wave=(pick(a, 70, 96, 120) if hard else 24, 300, -1.2 * n, 0), grows=(60, 420))


def thumb(s, n):
    """Somebody presses the O. Twice."""
    a = ago(s, 61.49)
    lift = pick(n, 560, 150, -30, 0) if a < 0 else pick(a, 210, -34, -8, 0)
    hop = pick(n, 0, 0, 90, 34, -14, 0) if a < 0 else pick(a, 0, 74, 30, -10, 0)
    return s.shader("thumb", src=s.image(HERE / "output-plates/stop-thumb.png"), k_=PLUM, w_=CREAM, r_=PINK, g_=LEMON, b_=ORANGE, eye_=RED, lift=float(lift), hop=float(hop))


def drain(s, n):
    """STOP goes down the drain, and the full stop goes round and round after it."""
    turns = pick(n, 0, .02, .04, .16, .22, .36, .50, .70, 1.0, 1.4)
    small = pick(n, 1.12, .98, 1.0, 1.0, .98, .95, .88, .76, .60, .42)
    hole = pick(n - 6, 262, 380, 760, 1560) if n > 5 else 0
    p = s.press("stop-drain", (PLUM, CREAM, PINK, LEMON, TEAL), pivot=(-9, 0), zoom=small, swirl=(-9, 0, 700, turns))
    if hole:
        p = s.shader("disc", src=p, at=(-9, 0, hole), one=PLUM)
    r, a = pick(n, 1010, 930, 840, 730, 620, 520, 410, 280, 120, 0), -2.3 + pick(n, 0, .35, .75, 1.2, 1.75, 2.4, 3.2, 4.2, 5.4, 6)
    return s.ball(p, -9 + r * cos(a), r * sin(a) * .7, pick(n, 104, 104, 100, 96, 92, 88, 82, 72, 56, 34), 1.2 if 0 < n < 8 else 1.0, a + pi / 2)


def hand(s, n):
    """Out of the dark, straight at us."""
    a = ago(s, 63.49)
    if a < 0:
        side = PLUM if n == 0 else VIOLET
        return s.press("stop-hand", (PLUM, LEMON, PLUM if n == 0 else PINK, side, PLUM), pivot=(-40, 60), zoom=pick(n, .30, .80, 1.12, .98, 1.0))
    return s.press("stop-hand", (PLUM, CREAM, VIOLET, ORANGE, PINK), pivot=(-60, -60), zoom=pick(a, 1.46, 1.30, 1.34, 1.37, 1.40), rot=pick(a, -.05, .03, 0))


# ---- SOMEONE
DARK = "#4B2380"


FLATS = [(-1250, -893), (-893, -543), (-543, -135), (-135, 210), (210, 560), (560, 925), (925, 1280)]  # from where to where the lights of each letter reach


def house(s, n):
    """A block of flats at night, every window lit. The full stop hops over the roof and looks for somebody; the flat under it answers."""
    a = ago(s, 64.74)
    x, up = -1330 + 262 * n, pick(n, 640, 70, -26, 0)
    l, r = next(((l, r) for l, r in FLATS if l <= x < r), (5000, 5001))
    p = s.press("someone-house", (PLUM, DARK if a == 0 else LEMON, PLUM, CREAM, VIOLET), at=(0, up), zone=((l + r) / 2, 0, (r - l) / 2, 3000), inks2=(PLUM, PINK, PLUM, CREAM, VIOLET))
    return s.ball(p, x, -566 + up - pick(n % 4, 0, 56, 74, 50), 92, 1.16, 0)


def phone(s, n):
    """Somebody calls. It rings on the note."""
    a = ago(s, 65.49)
    ring = a >= 0
    return s.press("someone-phone", (PLUM, CREAM, TEAL, LEMON, PINK), at=((-1) ** n * 26 if ring else 0, 0), rot=(-1) ** n * .03 if ring else pick(n, -.10, .03, 0), zoom=1.05 if ring else pick(n, 1.2, .97, 1.0))


def shore(s, n):
    a = ago(s, 66.23)
    under = pick(a, 60, 260, 520, 760, 900) if a >= 0 else 0
    b = ago(s, 66.49)
    off = pick(b, 24, 90, 170, 260, 370) if b >= 0 else 0
    return s.shader("shore", word="someone", n=float(n), under=float(under), off=float(off), sun=pick(n, 250, 120, 90, 80, 60, 40, 20, 0, -30, -60, -90), rough=30. + 3 * n, base=90., sky=ORANGE, sea=VIOLET, sea2="#4A00A8", sun_=RED, glow=PINK, face=CREAM, twin=LEMON, dark=PLUM)


def alone(s, n):
    """The house again. SOME goes to sleep. ONE stays up, and then its lights go out one by one."""
    a = ago(s, 67.48)
    near = n >= 2
    left, right = 212, 1275
    if a >= 0:
        right = pick(a, 925, 925, 560, 560, 212, 212)
    lit = (1000, 0, 3000, 3000) if n == 0 else ((left + right) / 2, 0, max((right - left) / 2, .01), 3000)
    k = pick(n - 2, 2.05, 2.24, 2.18) if near else 1.0
    p = s.press("someone-house", (PLUM, DARK, PLUM, PLUM, VIOLET), zone=lit, inks2=(PLUM, LEMON, PLUM, PLUM, VIOLET), pivot=(740, 0), at=(-740, 0) if near else (0, 0), zoom=(k, pick(n - 2, 1.6, 1.42, 1.46) if near else 1.0))
    return p


# ---- TAKE THE WORDS
def take(s, n):
    a = ago(s, 68.74)
    shut = pick(a, .5, .36, .40) if a >= 0 else 0
    return s.press("take-hand", (PLUM, CREAM, PINK, LEMON, TEAL), at=(pick(n, -1100, -170, 46, 0) if a < 0 else pick(a, -70, -130, -200), 0), bulge=(1060, 0, 330, -shut))


def tongue(s, n):
    """The full stop between the teeth, like a pill. It is bitten on the note, and gone."""
    a = ago(s, 69.51)
    p = s.press("words-tongue", (PLUM, CREAM, PINK, VIOLET, ORANGE), pivot=(0, -340), zoom=(pick(n, 1.16, .97, 1.0), pick(n, .82, 1.05, 1.0) if a < 0 else pick(a, .92, 1.0, 1.06, 1.02, 1.04)), wave=(0 if a < 1 else 26, 700, 1.1 * n, 0), grows=(-200, 300))
    if a >= 1:
        return p
    x, y = pick(n, (0, -660), (0, -420), (0, -345), (0, -345)) if a < 0 else (0, -335)
    return s.ball(p, x, y, 118, pick(n, 1.3, 1.25, .84, .96, 1.0) if a < 0 else 1.75, pi / 2 if a < 0 else 0)


def scarf(s, n):
    """Pulled out of a mouth like a conjurer's scarves, one tug on every note."""
    a, b = ago(s, 70.24), ago(s, 70.49)
    f = pick(b, 1.66, 1.50, 1.54, 1.60, 1.70, 1.85) if b >= 0 else pick(a, 1.32, 1.20) if a >= 0 else pick(n, .60, 1.05, .98)
    return s.press("words-scarf", (PLUM, PINK, LEMON, TEAL, VIOLET), pull=(-1170, f, -110, (f - 1) * .22 if f > 1 else 0))


STRIP = "poster:chango:WORDSWORDSWORDS"
LETTERS = [(-1224, -1011), (-994, -840), (-823, -693), (-676, -547), (-534, -416), (-404, -191), (-174, -20), (-3, 127), (144, 273), (286, 404), (416, 629), (646, 800), (817, 947), (964, 1093), (1106, 1224)]  # left and right edge of every letter in it


def strip(s, n):
    """The word runs past so often that another one comes to light in it."""
    a = ago(s, 71.51)
    wide, home = 2.86, -20 - 2.86 * (LETTERS[4][0] + LETTERS[8][1]) / 2  # five letters fill the frame
    x = home + (pick(n, 2500, 1750, 1050, 500, 120) if a < 0 else 0)
    size = dict(stretch=(wide, pick(n, .80, .74) if a < 0 else pick(a, .94, .82, .86)))
    if a < 0:
        return s.layers([solid(STRIP, ORANGE, pos=(x, 0), **size)], ground=PLUM)
    return s.layers([solid(STRIP, DARK, cellBits=0b111111000001111, pos=(x, 0), **size), solid(STRIP, LEMON, cellBits=0b111110000, pos=(x, 0), **size)], ground=PLUM)


def sword(s, n):
    """That one. It is drawn, and on the note it thrusts."""
    a = ago(s, 72.75)
    if a < 0:
        return s.press("sword", (PLUM, CREAM, TEAL, RED, PINK), pivot=(-1280, 0), at=(pick(n, -1300, -220, 0), 0), zoom=(pick(n, 1.0, 1.0, 1.06, .985, 1.0), 1.0))
    return s.press("sword", (TEAL, CREAM, PLUM, RED, PINK), pivot=(-1280, 60), zoom=(pick(a, 1.30, 1.20, 1.24), pick(a, 1.0, 1.05, 1.04)))


# ---- OUT OF ME
def gum(s, n):
    a = ago(s, 73.51)
    x, y = pick(n, (.74, 1.14), (1.06, .96), (.99, 1.0), (1.0, 1.0)) if a < 0 else pick(a, (1.30, .74), (1.20, .84), (1.24, .80), (1.28, .76), (1.34, .72))
    return s.press("out-gum", (PLUM, PINK, VIOLET, LEMON, ORANGE), pivot=(-1220, -90), zoom=(x, y))


def arm(s, n):
    """An arm comes out of the O. Two pulls."""
    a, b = ago(s, 74.24), ago(s, 74.49)
    k = pick(b, 1.0, .82, .86, .9, .95) if b >= 0 else pick(a, .5, .36, .40) if a >= 0 else 0
    return s.press("of-arm", (PLUM, CREAM, VIOLET, LEMON, PINK), pivot=(-1280, 300), at=(-200 * k, 60 * k), rot=-.10 * k, zoom=((pick(n, .42, 1.10, .98, 1.0) if a < 0 else 1.0) + .16 * k, (pick(n, 1.2, .97, 1.0) if a < 0 else 1.0) + .10 * k))


SPOUT = (790, 190)


def tap(s, n):
    """The last drop. It swells, and on the note it falls."""
    a = ago(s, 75.48)
    jump = 0 if a < 2 else pick(a - 2, 60, 26, 10, 0)
    p = s.press("of-tap", (PLUM, CREAM, ORANGE, TEAL, BLUE), zone=(790, 379, 190, 201), inks2=(TEAL, TEAL, TEAL, TEAL, TEAL), zoom=pick(n, 1.12, .97, 1.0), wave=(jump, 640, 1.3 * n, 1), grows=(440, 640))
    r = pick(n, 40, 66, 90, 112, 130, 142)
    if a < 0:
        return s.ball(p, SPOUT[0], SPOUT[1] + r * .9, r, 1.12, pi / 2)
    y = pick(a, 380, 560, 830, 1000)
    return s.ball(p, SPOUT[0], y, 142, pick(a, 1.2, 1.35), pi / 2)


def full(s, n):
    """ME is full of words. Then they fall out."""
    rows, high, g = [], 236, max(0, n - 3)
    for i in range(7):
        t = max(0.0, g - (6 - i) * .22)
        rows.append(solid("poster:chango:WORDS", PLUM, scale=.17, tile=(476, 1e6, 0, 0), scroll=((-1) ** i * 34 * n + 190 * i, (i - 3) * high + 104 * t * t)))
    words = s.layers(rows if n < 8 else [], ground=CREAM if n < 8 else LEMON)
    z = pick(n, 1.14, .96, 1.0) if n < 8 else pick(n - 8, .92, 1.03, 1.0)
    return s.shader("fill", word="me", src=words, ground=PINK if n < 8 else VIOLET, rim=PLUM, wide=30., zoom=(1.02 * z, 1.02 * z))


def peel(s, n):
    a = ago(s, 77.49)
    if a < 0:
        return s.press("me-peel", (PLUM, CREAM if n % 4 < 2 else ORANGE, ORANGE if n % 4 < 2 else CREAM, LEMON, TEAL), zoom=pick(n, 1.14, .97, 1.0))
    return s.press("me-peel-b", (PLUM, CREAM, ORANGE, LEMON, VIOLET), zoom=pick(a, 1.12, .98, 1.0), wave=(16, 900, 1.2 * n, 1))


def between(s, n):
    a = ago(s, 78.24)
    g = n * .055 + (0 if a < 0 else pick(a, .10, .16, .20, .23, .25))
    return s.shader("between", tile="me-tile-b", at=(.9, 0.), arms=4., spin=2., go=g + 1.3, ink=[CREAM, PLUM, LEMON, PINK], under=[PINK, ORANGE, PLUM, CREAM])


def field(s, n):
    """The full stop is as big as the world, and there is a small me in it."""
    a = ago(s, 79.49)
    x, y = pick(n, -760, -640, -600, -590, -585) if a < 0 else pick(a, -380, -240, -140, -60, -20, 0), pick(n, 90, -30, 25, -12, 0) if a < 0 else pick(a, -40, 12, -8, 0)
    size = pick(n, .17, .10, .09, .088, .086) if a < 0 else pick(a, .080, .074, .070, .066, .060, .055)
    return s.layers([solid("me", CREAM, scale=size, pos=(x, y), rot=pick(n, .3, -.16, .08, -.04, .03) if a < 0 else pick(a, -.10, .06, -.04, .02, 0))], ground=RED)


WATER = dict(word="me", foot=640., size=(.90, .50), sky=LEMON, sea=TEAL, sea2="#00A093", me=PLUM, we=CREAM)


def mirror(s, n):
    """ME, and what the water makes of it. On the note the reflection moves, and ME does not."""
    a = ago(s, 80.76)
    return s.shader("mewe", **WATER, look=(0, 0, 1, 1), drift=float(pick(a, 170, 120, 150) if a >= 0 else 0), tall=pick(n, .5, 1.08, .98, 1.0), ripple=26. - 2 * n, run=n * .9)


def turned(s, n):
    """The eye dives after it: there is only WE. On the note the water stands still."""
    a = ago(s, 81.49)
    close = pick(n, .35, .92, 1.05, .98, 1.0) if a < 0 else pick(a, 1.10, .99, 1.02)
    look = (pick(n, 60, 0), 362 * min(close, 1), 1 + .08 * close, 1 + .93 * close)
    colours = WATER if a < 0 else WATER | dict(sea=PINK, sea2=PINK, we=PLUM)
    return s.shader("mewe", **colours, look=look, drift=0., tall=1.0, ripple=pick(n, 30, 24, 20, 17, 14, 12) if a < 0 else 0., run=9 + n * .9)


ROW = 62.0


def knit(s, n):
    """It was knitted, and somebody has the thread."""
    a, b = ago(s, 82.24), ago(s, 82.5)
    level, upto = (pick(b, 330, 60, -210, -450, -660, -800), pick(b, -300, 700, -900, 400, -1000, -1280)) if b >= 0 else (pick(a, 620, 480), pick(a, 200, -800)) if a >= 0 else (720, 640)
    return s.shader("knit", src=s.image(HERE / "output-plates/me-knit.png"), k_=PLUM, w_=CREAM, r_=TEAL, thread=CREAM, level=float(level), upto=float(upto), run=1.4 * n, slack=30. if a < 0 else 14., away=70.)


def curve(points, count=160):
    """A smooth line through the points, as `count` pieces of the same length."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t = np.linspace(0, 1, 60, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    q = np.vstack(out + [p[-2:-1]])
    far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    at = np.linspace(0, far[-1], count + 1)
    return np.stack([np.interp(at, far, q[:, 0]), np.interp(at, far, q[:, 1])], 1)


SCRIPT = curve([(-1290, 70), (-980, 190), (-800, 180), (-660, -60), (-590, -180), (-540, -120), (-560, 80), (-575, 215), (-540, 60), (-420, -150), (-330, -180), (-290, -100), (-310, 80), (-325, 215), (-290, 60), (-170, -150),
                (-80, -180), (-40, -100), (-50, 60), (-20, 190), (90, 200), (230, 110), (380, -20), (430, -130), (360, -200), (260, -130), (230, 20), (290, 170), (430, 220), (620, 160), (900, 80), (1290, 70)])
CURSOR = (-775, -95)  # where the typing goes on


def level(left, right, y):
    return np.stack([np.linspace(left, right, len(SCRIPT)), np.full(len(SCRIPT), float(y))], 1)


def line(s, n):
    """What is left is a thread. It still tries to write me; then it is pulled straight."""
    a = ago(s, 83.5)
    if a < 0:
        p = level(-1290, 1290, 70) + (SCRIPT - level(-1290, 1290, 70)) * pick(n, .55, 1.12, .96, 1.0)
    else:
        p = level(-1290, 1290, CURSOR[1]) + (SCRIPT - level(-1290, 1290, 70)) * pick(a, .34, -.10, .04, 0) if a < 4 else level(CURSOR[0] - 260, CURSOR[0] + 260, CURSOR[1])
    return s.shader("thread", seg=np.hstack([p[:-1], p[1:]]), count=len(p) - 1, wide=pick(a, 13, 9, 6, 4, 3) if a >= 0 else 13., ground=PLUM if a < 1 else K, ink=CREAM if a < 1 else W)


SCENES = [howl, shadow, jacket, knot, dam, thumb, drain, hand, house, phone, shore, alone, take, tongue, scarf, strip, sword, gum, arm, tap, full, peel, between, field, mirror, turned, knit, line]


def draw(s, f):
    k = max(i for i in range(28) if f >= frame_at(56 + i))
    return SCENES[k](s, f - frame_at(56 + k))
