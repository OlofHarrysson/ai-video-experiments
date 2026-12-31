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
VOICE = []


def throat(s, n):
    """The full stop falls into an open throat, and is its tongue. Then the voice comes out, and on the note everything has its colour."""
    a, out = ago(s, 56.74), pick(n, 0, 0, 0, .10, .26, .48, .78)
    move = dict(pivot=(-703, 720), zoom=(pick(n, 1.18, 1.0, 1.05, .98, 1.0), pick(n, .80, 1.04, .94, 1.02, 1.0)))
    if a >= 0:
        return s.press("i-throat", (PLUM, LEMON, RED, VIOLET, PINK), **move, bulge=(-703, -200, 330, pick(a, .42, .30)))
    p = s.press("i-quiet", (PLUM, CREAM, PLUM if n < 2 else RED, VIOLET, VIOLET), **move)
    if out:
        VOICE[:] = VOICE or [s.table(np.load(HERE / "output-plates/i-voice.npy"))]
        p = s.over(p, s.shader("spread", src=s.press("i-throat", (None, None, None, ORANGE, None), **move), way=VOICE[0], done=out))
    return s.ball(p, -703, pick(n, -430, -60), 104, 1.28, pi / 2) if n < 2 else p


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


# where C, A and N of that drawing are cut apart; each keeps the shadow on its left
WALL = [[(-1280, -1320), (-306, -1320), (-306, -720), (-730, 140), (-878, 584), (-1026, 720), (-1026, 1280), (-1280, 1280)],
        [(-300, -1320), (-300, -720), (-724, 140), (-872, 584), (-1020, 720), (-1020, 1280), (-206, 1280), (-206, 720), (-164, 140), (114, -720), (114, -1320)],
        [(120, -1320), (120, -720), (-158, 140), (-200, 720), (-200, 1280), (320, 1280), (640, -290), (570, -360), (636, -640), (640, -1320)]]


def wall(s, n):
    """CAN runs at the T, one letter into the back of the other, and all that comes of it is an apostrophe."""
    cast = s.actors("cant-wall", "kw", cut=WALL, beyond=500)
    ground = s.press("cant-wall", (TEAL, TEAL, TEAL, LEMON, TEAL), at=(pick(n, 0, 0, 0, 44, -16, 30, -6, 22, 0, 10, 0), 0))
    # how far each still is from its place, how wide it is and how it leans, frame by frame: N is there first, then A, then C
    runs = [[(-260, 1.12, .20), (-90, 1.10, .24), (30, .78, -.16), (34, .72, -.12), (-30, 1.02, .05), (24, .80, -.10), (0, .92, 0), (20, .84, -.06), (0, .96, 0), (8, .92, 0), (0, 1, 0)],
            [(-620, 1.14, .20), (-330, 1.14, .24), (-120, 1.10, .24), (110, .74, -.16), (20, .96, .04), (90, .74, -.14), (30, .92, 0), (50, .84, -.06), (10, .96, 0), (16, .92, 0), (0, 1, 0)],
            [(-1100, 1.16, .20), (-760, 1.16, .24), (-430, 1.14, .24), (-110, 1.10, .24), (190, .72, -.18), (60, .92, .05), (150, .74, -.14), (60, .92, 0), (40, .90, -.03), (24, .94, 0), (0, 1, 0)]]
    pose = [(k, (PLUM, CREAM, None, None, None), dict(pivot=(k.box[2], 760), at=(run[min(n, 10)][0], 0), zoom=(run[min(n, 10)][1], 1.0), lean=run[min(n, 10)][2] * .5)) for k, run in zip(cast[::-1], runs)]
    push = runs[0][min(n, 10)][0]
    return s.ball(s.play(ground, pose[::-1]), 702 + min(push, 40) * .8, -398, 120, 1.0 if n < 2 else pick(n - 2, 1.45, 1.5, 1.15, 1.4, 1.2, 1.35, 1.12, 1.28), pi / 2)


def knot(s, n):
    """The same word, tied up in itself. On the note somebody pulls both ends."""
    a = ago(s, 59.48)
    if a < 0:
        return s.press("cant-knot", (LEMON, VIOLET, LEMON, RED, LEMON), zoom=pick(n, 1.14, .97, 1.0))
    return s.press("cant-knot", (LEMON, VIOLET, LEMON, RED, LEMON), zoom=(pick(a, 1.12, 1.06, 1.08), pick(a, .84, .92, .90)), bulge=(40, 120, 420, pick(a, -.42, -.30, -.34)), rot=pick(a, .03, -.02, .012, 0))


def dam(s, n):
    """A dam, and the full stop is the plug in it. On the note it gives way."""
    a = ago(s, 60.74)
    if a < 0:
        p = s.press("stop-dam", (LEMON, CREAM, LEMON, BLUE, BLUE), at=(0, pick(n, -160, 24, -8, 0)), wave=(18, 300, -1.2 * n, 0), grows=(60, 420))
        return s.ball(p, 256 + pick(n, 0, 0, 0, 0, 7, -7, 8, -8), pick(n, -240, -66, -98, -90), 136, 1.0 + .05 * (n % 2), pi / 2)
    p = s.press("stop-dam", (LEMON, CREAM, LEMON, CYAN, BLUE), at=(0, pick(a, 34, 22, 30)), zoom=1.06, wave=(pick(a, 70, 100, 130), 300, -1.2 * n, 0), grows=(60, 420))
    return s.ball(p, pick(a, 300, 440, 700), pick(a, 60, 300, 640), pick(a, 200, 330, 520), 1.18, 1.0)


def thumb(s, n):
    """Somebody presses the O. Once."""
    a = ago(s, 61.49)
    lift = pick(n, 560, 490, 470, 470, 300, 110) if a < 0 else pick(a, -40, -10, 0)
    hop = 0 if a < 0 else pick(a, 0, 110, 60, 0)
    p = s.press("stop-letters", (RED, CREAM, ORANGE, ORANGE, ORANGE), at=(0, -hop), rest=ORANGE)
    p = s.shader("thumb", src=p, face=CREAM, inner=PLUM, rim=ORANGE, lift=float(lift))
    return s.over(p, s.press("stop-thumb", (None, None, PINK, LEMON, None), at=(0, -lift)))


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
    """Out of the dark, straight at us, with the full stop in it. On the note it stops, and so does everything."""
    a = ago(s, 63.49)
    if a < 0:
        side, z = PLUM if n == 0 else VIOLET, pick(n, .30, .80, 1.12, .98, 1.02, 1.08)
        p = s.press("stop-hand", (PLUM, LEMON, PLUM if n == 0 else PINK, side, PLUM), pivot=(-40, 60), zoom=z)
    else:
        z = .95
        p = s.press("stop-hand", (PINK, CREAM, PLUM, PLUM, PLUM), pivot=(-40, 60), zoom=z)
    return s.ball(p, -40 + 448 * z, 60 - 250 * z, 104 * z)


# ---- SOMEONE
DARK = "#4B2380"


def house(s, n):
    """A block of flats at night, every window lit. On the note they all go dark but one."""
    a = ago(s, 64.74)
    at = (0, pick(n, 90, -18, 0))
    if a < 0:
        return s.ball(s.press("someone-house", (PLUM, LEMON, PLUM, CREAM, VIOLET), at=at), 384, pick(n, 130, 22, 40), 34)
    p = s.press("someone-house", (PLUM, DARK, PLUM, CREAM, "#38106B"), zone=(384, 100, 178, 610), inks2=(PLUM, LEMON, PLUM, CREAM, "#38106B"), at=at)
    return s.ball(p, 384, pick(a, 70, 20, 40), pick(a, 60, 48, 52))


def cord(s, n):
    """Somebody calls. The line ends in the air; on the note the plug swings and knocks the full stop away."""
    a = ago(s, 65.49)
    inks = (PLUM, CREAM, LEMON, LEMON, TEAL)
    at = (0, pick(n, 90, -20, 6, 0)) if a < 0 else ((-1) ** n * pick(a, 26, 20, 14, 10, 8), 0)
    swing = pick(n, .12, -.05, -.09, -.05, 0, .04) if a < 0 else pick(a, .56, .34, .02, -.12, -.05, .06)
    p = s.press("someone-cord", inks, zone=(1160, 250, 125, 480), inks2=(PLUM,) * 5, at=at)
    p = s.over(p, s.press("someone-cord", (None,) + inks[1:], crop=(1040, -236, 1280, 720), pivot=(1236, -230), at=at, rot=swing))
    x = 640 if a < 0 else pick(a, 520, 160, -220, -600, -980)
    return s.ball(p, x, 626 if a < 0 else pick(a, 600, 560, 606, 626), 88, 1.0 if a < 0 else pick(a, 1.35, 1.25, 1.12, 1.0), 0)


def shore(s, n):
    """SOMEONE goes under with the full stop in its O; what the water shows does not, and swims away. The full stop comes up again."""
    a = ago(s, 66.23)
    under = pick(a, 60, 260, 520, 760, 900) if a >= 0 else 0
    b = ago(s, 66.49)
    off = pick(b, 24, 90, 170, 260, 370) if b >= 0 else 0
    p = s.shader("shore", word="someone", n=float(n), under=float(under), off=float(off), sun=-4000, rough=30. + 3 * n, base=90., sky=ORANGE, sea=VIOLET, sea2="#4A00A8", sun_=RED, glow=PINK, face=CREAM, twin=LEMON, dark=PLUM)
    if b >= 0:
        return s.ball(p, 254, pick(b, -60, -190, -130, -86, -104), 88, pick(b, 1.2, 1.1, 1.0), pi / 2)
    return s.ball(p, 254, -334 + .88 * under, 56, 1.2, pi / 2) if a < 1 else p


def alone(s, n):
    """SOME have turned their backs. ONE comes out of the row, straight at us and past, and there is a place empty."""
    a = ago(s, 67.48)
    p = s.press("some-backs", (PLUM, CREAM, LEMON, TEAL, LEMON), at=(0, pick(n, 60, -14, 0)))
    if a > 3:
        return p
    x, z = (860, (.34, .98)) if a < 0 else pick(a, (790, (.46, 1.10)), (640, (.72, 1.42)), (400, (1.15, 2.0)), (60, (2.1, 3.4)))
    step = 0 if a < 0 else pick(a, 0, 40, 120, 300)
    p = s.over(p, s.press("one-coat", (PLUM, LEMON, LEMON, None, PLUM), pivot=(0, 720), at=(x, step + (pick(n, 60, -14, 0) if a < 0 else 0)), zoom=z))
    return s.ball(p, x, 720 + step - 1290 * z[1], 74 if a < 0 else pick(a, 90, 120, 170, 260))


# ---- TAKE THE WORDS
def take(s, n):
    a = ago(s, 68.74)
    shut = pick(a, .5, .36, .40) if a >= 0 else 0
    p = s.press("take-hand", (PLUM, CREAM, PINK, LEMON, TEAL), at=(pick(n, -1100, -170, 46, 0) if a < 0 else pick(a, -70, -130, -200), 0), bulge=(1060, 0, 330, -shut))
    return s.ball(p, *pick(a, (640, -330, 104), (250, -640, 112)), 1.25, .7) if a >= 0 else p


def tongue(s, n):
    """The full stop between the teeth, like a pill. It is bitten on the note, and gone."""
    a = ago(s, 69.51)
    p = s.press("words-tongue", (PLUM, CREAM, PINK, VIOLET, ORANGE), pivot=(0, -720), rest=ORANGE, zoom=(pick(n, 1.16, 1.0, 1.0) if a < 1 else 1.05, pick(n, .82, 1.05, 1.0) if a < 0 else pick(a, .92, 1.0, 1.06, 1.02, 1.04)), wave=(0 if a < 1 else 26, 700, 1.1 * n, 0), grows=(-200, 300))
    if a >= 1:
        return p
    x, y = pick(n, (0, -660), (0, -420), (0, -345), (0, -345)) if a < 0 else (0, -372)
    return s.ball(p, x, y, 118, pick(n, 1.3, 1.25, .84, .96, 1.0) if a < 0 else 1.75, pi / 2 if a < 0 else 0)


def scarf(s, n):
    """Pulled out of a mouth like a conjurer's scarves: it hangs, and on the notes it is snapped straight."""
    a, b = ago(s, 70.24), ago(s, 70.49)
    f = pick(b, 1.02, .985, 1.0) if b >= 0 else pick(a, .93, .90) if a >= 0 else pick(n, .60, .84, .80)
    sway = pick(b, 34, -24, 16, -10, 6, 0) if b >= 0 else pick(a, 70, 84) if a >= 0 else pick(n, 60, 110, 100)
    p = s.press("words-scarf", (PLUM, PINK, LEMON, TEAL, VIOLET), pull=(-1170, f, -110, (f - 1) * .3), wave=(sway, 2900, -.55, 1))
    x = -1170 + 857 * f
    return s.ball(p, x, 176 - sway * sin(-313 / 2900 * 2 * pi - .55), 50, 1.3, pi / 2)


STRIP = "poster:chango:WORDSWORDSWORDS"
LETTERS = [(-1224, -1011), (-994, -840), (-823, -693), (-676, -547), (-534, -416), (-404, -191), (-174, -20), (-3, 127), (144, 273), (286, 404), (416, 629), (646, 800), (817, 947), (964, 1093), (1106, 1224)]  # left and right edge of every letter in it


def strip(s, n):
    """The word runs past so often that another one comes to light in it."""
    a = ago(s, 71.51)
    wide, home = 2.86, -20 - 2.86 * (LETTERS[4][0] + LETTERS[8][1]) / 2  # five letters fill the frame
    x = home + (pick(n, 2500, 1750, 1050, 500, 120) if a < 0 else 0)
    size = dict(stretch=(wide, pick(n, .80, .74) if a < 0 else pick(a, .94, .82, .86)))
    spot = (x + wide * (LETTERS[6][0] + LETTERS[6][1]) / 2 + 36, -20, 56, 1.6, pi / 2)
    if a < 0:
        return s.ball(s.layers([solid(STRIP, ORANGE, pos=(x, 0), **size)], ground=PLUM), *spot)
    return s.ball(s.layers([solid(STRIP, DARK, cellBits=0b111111000001111, pos=(x, 0), **size), solid(STRIP, LEMON, cellBits=0b111110000, pos=(x, 0), **size)], ground=PLUM), *spot)


def sword(s, n):
    """That one. It is drawn, and on the note it thrusts."""
    a = ago(s, 72.75)
    if a < 0:
        return s.press("sword", (PLUM, CREAM, TEAL, RED, PINK), pivot=(-1280, 0), at=(pick(n, -1300, -220, 0), 0), zoom=(pick(n, 1.0, 1.0, 1.06, .985, 1.0), 1.0))
    return s.press("sword", (TEAL, CREAM, PLUM, RED, PINK), pivot=(-1280, 60), zoom=(pick(a, 1.30, 1.20, 1.24), pick(a, 1.0, 1.05, 1.04)))


# ---- OUT OF ME
def hole(s, n):
    """The sword goes in at the mouth and pushes the full stop down the throat. It is pulled out, the full stop runs back along the cut, and on the note the cut opens: OUT, right through the head."""
    a = ago(s, 73.51)
    k = pick(n, 1.05, .99, 1.0) if a < 0 else pick(a, 1.12, .99, 1.02, 1.0)
    look = dict(pivot=(-1280, 60), zoom=k)
    p = s.press("out-head", (PLUM, LEMON, PLUM, LEMON, PLUM), **look)
    if a < 0:
        p = s.shader("blade", src=s.press("out-head", (PLUM, LEMON, PLUM, PLUM, PLUM), **look), cut=p, line=118., open_=float(pick(n, 0, 0, 0, 0, 70, 260)), left=-1190., right=1020., slit=float(pick(n, 0, 0, 0, 22, 16, 10)),
                     tip=float(pick(n, -330, 640, 940, -560, -3000)), wide=74., light_=LEMON, steel=CREAM, lip=PINK)
        return s.ball(p, pick(n, -262, 716, 1026, 900, 210, -480), 118, 84, pick(n, 1.2, 1.2, .86, 1.0, 1.3, 1.25), 0)
    return s.ball(p, -1280 + 583 * k, 110, pick(a, 128, 92, 100))


def small(s, n):
    """A small word in the middle of nothing. What holds it together is pulled out of it, and snaps."""
    a, b, big = ago(s, 74.24), ago(s, 74.49), pick(n, 1.6, .9, 1.0)
    left, right = (pick(b, -300, -370, -400, -418, -430), pick(b, 620, 830, 930, 985, 1010)) if b >= 0 else (pick(a, -170, -180), pick(a, 290, 350)) if a >= 0 else (-146 * big, 128 * big)
    size, wide = .175, 0 if a < 0 else pick(b, 22, 15, 11, 8, 6) if b >= 0 else pick(a, 44, 34)
    torn = s.f == frame_at(75) - 1
    left, right = (-330, 1230) if torn else (left, right)
    pull = 0 if a < 0 else pick(a, .10, .06) if b < 0 else pick(b, .16, .10, .12)
    thread = [] if not wide else [bar(left + 60, 0, left + 190, -46, 9, CREAM), bar(right - 70, 0, right - 170, 40, 9, CREAM)] if torn else [bar(left + 110, 0, right - 90, 0, wide, CREAM)]
    p = s.layers([*thread, solid("poster:chango:O", PLUM, scale=size * big, stretch=(.76 + pull, 1 - pull), pos=(left, 0), rot=0),
                  solid("poster:chango:F", PLUM, scale=size * big, stretch=(.76 + pull, 1 - pull), pos=(right, 0), rot=.5 if torn else 0)], ground=PINK)
    return s.ball(p, left + 25 * big, -4 * big, 47 * big, 1.12 + 1.5 * pull, 0)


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
    """ME is full of words. Then they fall out, the last one with its full stop."""
    rows, high, g = [], 236, max(0, n - 3)
    for i in range(7):
        t = max(0.0, g - (6 - i) * .22)
        rows.append(solid("poster:chango:WORDS", PLUM, scale=.17, tile=(476, 1e6, 0, 0), scroll=((-1) ** i * 34 * n + 190 * i, (i - 3) * high + 104 * t * t)))
    words = s.layers(rows if n < 7 else [], ground=CREAM if n < 8 else LEMON)
    if n < 7:  # in the O of one of them
        words = s.ball(words, 522 - 34 * n, 104 * max(0.0, g - .66) ** 2, 30, 1.35, pi / 2)
    z = pick(n, 1.14, .96, 1.0) if n < 8 else pick(n - 8, .92, 1.03, 1.0)
    p = s.shader("fill", word="me", src=words, ground=PINK if n < 8 else VIOLET, rim=PLUM, wide=30., zoom=(1.02 * z, 1.02 * z))
    if n < 7:
        return p
    x, y, turn = pick(n - 7, (1040, 560, .85), (1085, 690, 1.25), (1110, 900, 1.45), (1110, 1300, 1.5))
    p = s.over(p, s.layers([solid("poster:chango:WORDS", PLUM if n < 8 else CREAM, scale=.20, pos=(x, y), rot=turn)], ground=None))
    return s.ball(p, *pick(n - 7, (930, 400, 46), (960, 440, 52), (985, 540, 56), (1000, 690, 60)))


def skin(s, n):
    """What is left of ME is blown up, held shut by the full stop. On the note it flies off, and there is only the skin."""
    a = ago(s, 77.49)
    if a < 0:
        k = pick(n, .84, .96, 1.0, 1.03, 1.06)
        p = s.press("me-balloon", (PLUM, CREAM, TEAL, TEAL, ORANGE), pivot=(0, 640), zoom=(k, k), bulge=(0, 60, 1500, pick(n, -.10, 0, .03, .07, .12)))
        return s.ball(p, 575 * k, 640 - 10 * k, 76)
    p = s.press("me-flat", (VIOLET, CREAM, LEMON, LEMON, ORANGE), pivot=(0, -340), zoom=(pick(a, 1.10, .97, 1.0), pick(a, 1.20, .86, 1.05, .98, 1.0)), wave=(pick(a, 40, 26, 16, 10, 8), 1100, 1.5 * n, 1), grows=(-340, 700))
    return s.ball(p, *pick(a, (690, 470), (900, 610), (1060, 652), (1150, 640), (1190, 652)), 66, pick(a, 1.35, 1.15, 1.0), .6)


def between(s, n):
    """ME, any number of times. The full stop is in the eye of it and grows, and swallows all but one."""
    a = ago(s, 78.24)
    g = n * .055 + (0 if a < 0 else pick(a, .10, .16, .20, .23, .25))
    p = s.shader("between", tile="me-tile-b", at=(.9, 0.), arms=4., spin=2., go=g + 1.3, ink=[CREAM, PLUM, LEMON, PINK], under=[PINK, ORANGE, PLUM, CREAM])
    p = s.ball(p, -648, 0, pick(n, 30, 34, 38, 44, 52, 62, 76, 110, 210, 520, 1250))
    return s.over(p, s.layers([solid("me", CREAM, scale=.17, pos=(-760, 90), rot=.3)], ground=None)) if n > 7 else p


def field(s, n):
    """The full stop is as big as the world, and there is a small me in it."""
    a = ago(s, 79.49)
    x, y = pick(n, -760, -640, -600, -590, -585) if a < 0 else pick(a, -380, -240, -140, -60, -20, 0), pick(n, 90, -30, 25, -12, 0) if a < 0 else pick(a, -40, 12, -8, 0)
    size = pick(n, .17, .10, .09, .088, .086) if a < 0 else pick(a, .080, .074, .070, .066, .060, .055)
    return s.layers([solid("me", CREAM, scale=size, pos=(x, y), rot=pick(n, .3, -.16, .08, -.04, .03) if a < 0 else pick(a, -.10, .06, -.04, .02, 0))], ground=RED)


WATER = dict(word="me", foot=640., size=(.90, .50), sky=LEMON, sea=TEAL, sea2="#00A093", me=PLUM, we=CREAM)


def mirror(s, n):
    """ME, and what the water makes of it, with the full stop for a buoy. On the note the reflection moves, and ME does not."""
    a = ago(s, 80.76)
    p = s.shader("mewe", **WATER, look=(0, 0, 1, 1), drift=float(pick(a, 170, 120, 150) if a >= 0 else 0), tall=pick(n, .5, 1.08, .98, 1.0), ripple=26. - 2 * n, run=n * .9)
    return s.ball(p, 0, pick(n, 60, -34, 10, -16, 4, -10, -2) if a < 0 else pick(a, 18, -180, -400), 54, pick(a, .8, 1.25) if a >= 0 else 1.0, pi / 2)


def turned(s, n):
    """The eye dives after it: there is only WE. On the note WE is turned round, and it was ME."""
    a = ago(s, 81.49)
    if a < 0:
        close = pick(n, .35, .92, 1.05, .98, 1.0)
        p = s.shader("mewe", **WATER, look=(pick(n, 60, 0), 362 * min(close, 1), 1 + .08 * close, 1 + .93 * close), drift=0., tall=1.0, ripple=pick(n, 30, 24, 20, 17, 14, 12), run=9 + n * .9)
        return s.ball(p, 0, pick(n, -560, -610, -640), 60)
    p = s.shader("flip", word="me", high=float(pick(a, -.45, .22, .84, 1.05, 1.0)), ground=PINK, ink=PLUM)
    return s.ball(p, pick(a, 0, -300, -520, -560), pick(a, -640, -520, -400, -330), 84)


ROW = 62.0


def knit(s, n):
    """It was knitted, and the full stop has the thread. Row by row; the last loop holds on for a moment."""
    gone = pick(n, 0, 0, .55, 1.35, 2.7, 4.9, 8.2, 12.4, 17.3, 22.0, 22.0)
    row, part = int(gone), gone - int(gone)
    level, upto = (720 - 62 * row, 1280 - 2560 * part) if gone else (720, 640)
    y = pick(n, 560, 566, 540, 470, 400, 330, 260, 190, 130, 80, 70)
    p = s.shader("knit", src=s.image(HERE / "output-plates/me-knit.png"), k_=PLUM, w_=CREAM, r_=TEAL, thread=CREAM, level=float(level), upto=float(upto), run=1.4 * n, slack=30. if gone < 2 else 14., away=float(y))
    return s.ball(p, 1190, y, 58 + 7 * n)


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
    """What is left is a thread. It still tries to write me; then it is pulled straight, and the full stop runs along it to where the typing goes on."""
    a = ago(s, 83.5)
    if a < 0:
        p = level(-1290, 1290, 70) + (SCRIPT - level(-1290, 1290, 70)) * pick(n, .55, 1.12, .96, 1.0)
        spot = (560, pick(n, 150, 206, 186, 190), 46)
    else:
        p = level(-1290, 1290, CURSOR[1]) + (SCRIPT - level(-1290, 1290, 70)) * pick(a, .34, -.10, .04, 0) if a < 4 else level(CURSOR[0] - 260, CURSOR[0] + 260, CURSOR[1])
        spot = pick(a, (380, -40, 42), (-60, -100, 38), (-460, -95, 34), (-700, -95, 28), (CURSOR[0], -95, 22))
    picture = s.shader("thread", seg=np.hstack([p[:-1], p[1:]]), count=len(p) - 1, wide=pick(a, 13, 9, 6, 4, 3) if a >= 0 else 13., ground=PLUM, ink=CREAM)
    return s.ball(picture, *spot)


SCENES = [throat, shadow, wall, knot, dam, thumb, drain, hand, house, cord, shore, alone, take, tongue, scarf, strip, sword, hole, small, tap, full, skin, between, field, mirror, turned, knit, line]


def draw(s, f):
    k = max(i for i in range(28) if f >= frame_at(56 + i))
    return SCENES[k](s, f - frame_at(56 + k))
