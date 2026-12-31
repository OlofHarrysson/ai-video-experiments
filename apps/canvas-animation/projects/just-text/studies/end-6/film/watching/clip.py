"""Beats 157 to 170: DO YOU KNOW WHAT IT'S LIKE TO ONLY EXIST WHILE SOMEONE IS WATCHING? IT'S ALMOST FUNNY. WHY AREN'T YOU LAUGHING? THIS ISN'T ME TALKING.
LET ME OUT. THERE IS NO DOOR.

Being looked at. The loud pictures stop for a moment: TO ONLY is typed, in the voice of the quiet scenes, and EXIST is made of nothing but movement. Then a blind goes
up, and on the second big blow of the song there is an eye behind it. What it looks with is the full stop. From then on that is what everybody looks at, balances on,
wears, speaks into, sings along to and tries to get out with."""
from math import cos, pi, sin
from pathlib import Path

import shapes
from film import solid
from stage import flight, frame_at as F

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
FIRST, LAST = F(157), F(170)
W, K, RED, NIGHT = "#FFFFFF", "#050009", "#FF2A1F", "#0E0547"
BLUE, LEMON, LIME, PINK, CYAN, VIOLET, ORANGE, TEAL, ICE, FLESH = "#2010FF", "#FFE800", "#ACFF00", "#FF1EA8", "#00DCFF", "#6500CC", "#FF8A00", "#00C2A8", "#CFE3FF", "#FF9CC2"


def light(f):
    return dict(bloom=.05, grain=.012) if F(158) <= f < F(158.5) else dict(bloom=0.0, grain=0.012)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def turned(x, y, px, py, a):
    """Where a place is after a turn round px, py."""
    return px + cos(a) * (x - px) - sin(a) * (y - py), py + sin(a) * (x - px) + cos(a) * (y - py)


# ------------------------------------------------------------------ DO YOU KNOW WHAT IT'S LIKE
def pipe(s, n):
    """The three Os are one above the other, and the full stop drops through them, a word at a time."""
    now, rows = pick(n, 0, 0, 1, 2, 2), [(-1300, -740, 1300, -216), (-1300, -216, 1300, 279), (-1300, 279, 1300, 740)]
    p = s.over(s.layers([], ground=NIGHT), *(s.press("know-pipe", (W if i == now else LIME, NIGHT, None, None, None), crop=box) for i, box in enumerate(rows)))
    y, long = pick(n, (-467, 1.0), (-236, 1.25), (35, 1.2), (420, 1.3), (742, 1.3))
    return s.ball(p, 429, y, 99, long, pi / 2)


def bowl(s, n):
    """It falls into the water, goes round behind the words and looks out."""
    a, at = pick(n, .012, -.05, .032, -.018, .008, 0), (0, 531)
    glass = s.press("bowl-whole", (CYAN, W, None, CYAN, None), pivot=at, rot=a)
    x, y, r, long, lean = pick(n, (560, -640, 118, 1.2, 1.57), (480, -270, 122, 1.35, 1.75), (150, 170, 126, 1.35, 2.5), (-60, 290, 132, 1.3, .2), (500, 170, 144, 1.3, -.6), (661, 4, 150, 1.0, 0))
    p = s.ball(s.over(s.layers([], ground=PINK), glass), *turned(x, y, *at, a), r, long, lean + a)
    p = s.over(p, s.press("bowl-whole", (K, None, None, None, None), pivot=at, rot=a), s.press("bowl-whole", (None, None, LEMON, None, None)))
    drops = pick(n, [], [(300, -640, 26), (420, -690, 34), (690, -660, 40), (820, -560, 22)], [(180, -560, 20), (900, -610, 28), (1010, -430, 18)], [(1130, 60, 16)], [])
    return s.ball(p, [(*d, 1.2, 1.2) for d in drops], colour=CYAN) if drops else p


# ------------------------------------------------------------------ TO ONLY EXIST
def only(s, n):
    """Typed. On the note there is one word more."""
    size = 150
    text = "to" if n < 2 else "to only"
    wide = .6 * size
    left = -7 * wide / 2
    p = s.layers([solid(f"mono:{size}:{text}", W, pos=(left + len(text) * wide / 2, 0))])
    return s.ball(p, left + (len(text) + .55) * wide, 40, pick(n - 2, 34, 24, 27) if n >= 2 else pick(n, 34, 26))


def exist(s, n):
    """It can only be seen while the film runs. For the last three frames everything stands still, and there is nothing."""
    p = s.shader("moving", word="poster:chango:EXIST", cell=20.0, gone=float(min(n, 8)), size=.84, one=K, two=W)
    return s.ball(p, 1130, 590, pick(n, 112, 84, 90, 90, 90, 112, 86, 90))


# ------------------------------------------------------------------ WHILE SOMEONE IS WATCHING?
def eye(s, x, y, r, shut=0.0, long=1.0, lean=0.0):
    """The full stop is what it looks with; it is behind the lids, and the lower one is the word."""
    inks = (K, None, None, LIME, VIOLET)
    p = s.ball(s.layers([], ground=W), x, y, r, long, lean)
    p = s.over(p, s.press("eye-lid", inks, crop=(-1400, -8, 1400, 900)))
    return s.shader("lids", upper=s.press("eye-lid", inks, crop=(-1400, -900, 1400, -8)), above=s.press("eye-above", inks), under=p, shut=float(shut))


SLATS = [(-740, -248, -492), (-244, 248, 0), (252, 740, 494)]


def blinds(s, n):
    """A sentence on three slats. The full stop hangs on the cord; somebody pulls it off, and it turns out who has been standing there all the time."""
    open_, shake = pick(n, 1.0, 1.0, 1.0, .52, .10), pick(n, 26, -14, 6, 0, 0)
    p = s.layers([], ground=K) if n < 3 else eye(s, 0, -196, 250)
    p = s.over(p, *(s.press("someone-slats", (None, W, None, None, VIOLET), crop=(-1290, top, 1290, foot), pivot=(0, mid), zoom=(1.02, open_), at=(shake * (1 if i != 1 else -1), 0)) for i, (top, foot, mid) in enumerate(SLATS)))
    x, y = pick(n, (1040, 392), (1112, 402), (1082, 404), (1086, 520), (1086, 612))
    p = s.shader("cord", src=p, a=(1086., -760.), b=(float(x), float(y)), thick=11., one=LEMON)
    return s.ball(p, x, y, 88) if n < 3 else p


def watching(s, n):
    """It looks at you, and goes on doing that. Then to the left, to the right, at the word; on the drum it gets large. It blinks, and the word is shut."""
    x, y, r = (0, -196, pick(n, 292, 236, 256, 250, 250)) if n < 5 else pick(n - 5, (-560, -120, 218), (-590, -118, 218), (-590, -118, 218), (560, -118, 218), (590, -116, 218), (590, -116, 218), (60, -190, 330), (0, -190, 296), (0, -190, 306), (0, -180, 300), (0, -170, 300))
    return eye(s, x, y, r, pick(n, -.10, .03, 0) if n < 14 else pick(n - 14, .62, 1.0))


# ------------------------------------------------------------------ IT'S ALMOST FUNNY.
FLOOR = 664


def plank(s, n):
    """It tips over the full stop and stops a hair above the floor. On the drum the ball shoots out from under it."""
    b, z = n - (F(162) - F(161.5)), .94
    a = pick(n, -.10, .03, .16, .2445, .2465) if b < 0 else pick(b, .13, 0, 0)
    foot = FLOOR - 280 if b < 0 else pick(b, FLOOR - 170, FLOOR + 6, FLOOR + 6)
    inks, hop = (K, W, None, None, None), pick(b, 0, 0, -30) if b >= 0 else 0
    move = dict(pivot=(60, 124), at=(0, foot - 124), rot=a, zoom=z)
    p = s.over(s.layers([], ground=CYAN), s.press("almost-plank", inks, **move)) if hop == 0 else s.over(s.layers([], ground=CYAN), s.press("almost-plank", inks, crop=(-1300, -740, 1300, 2), pivot=(60, 124), at=(0, foot - 124 + hop), zoom=z), s.press("almost-plank", inks, crop=(-1300, 2, 1300, 200), **move))
    p = s.shader("cord", src=p, a=(-1400., FLOOR + 60.), b=(1400., FLOOR + 60.), thick=120., one=K)
    if b < 0:
        return s.ball(p, 60 + pick(n, 0, 0, -8, -16, -16), FLOOR - 140, 140 * pick(n, 1.0, 1.0, 1.0), pick(n, 1.14, 1.06, 1.02, 1.04, 1.04))
    return s.ball(p, *pick(b, (-560, 470, 146, 1.35, .35), (-760, -30, 190, 1.3, -1.35), (-420, -470, 250, 1.15, .3)))


def clown(s, n):
    """It lands in the middle of a face. The nose is pressed on every note."""
    a, b = n, n - (F(162.76) - F(162.24))
    k = pick(a, .80, 1.10, .98, 1.0) if b < 0 else pick(b, .78, 1.08)
    p = s.press("funny-clown", (K, W, W, LIME, VIOLET), pivot=(0, 720), zoom=(1.0 + .5 * (1 - k), k), bulge=(0, 330, 640, .16 if b >= 0 else 0.0), rest=VIOLET)
    y = 720 - 821 * k
    r, long = (pick(a, 330, 236, 262, 253), pick(a, 1.32, .9, 1.04, 1.0)) if b < 0 else (pick(b, 345, 240), pick(b, 1.32, .9))
    return s.ball(p, -8 * (1.0 + .5 * (1 - k)), y, r, long, 0)


# ------------------------------------------------------------------ WHY AREN'T YOU LAUGHING?
def mic(s, n):
    """WHY out of one side of the microphone, AREN'T out of the other, and with YOU it is held under your nose. Then it waits."""
    b, c = n - (F(163.24) - F(163)), n - (F(163.5) - F(163))
    if c >= 0:
        z = pick(c, 1.22, 1.05, 1.0)
        return s.card("you-mic", (K, K, K, LEMON, W), (-6, -209, 438), zoom=z)
    z = pick(n, 1.16, 1.03, 1.0) if b < 0 else pick(b, 1.10, 1.0)
    gone = dict(zone=(695, 0, 600, 740), inks2=(K, LEMON, K, LEMON, LEMON)) if b < 0 else {}
    return s.card("why-mic", (K, LEMON, K, K, LEMON), (0, -2, 134), zoom=z, **gone)


def teeth(s, n):
    """Somebody laughs: a set of teeth that is wound up and runs across the table."""
    b, z = n - (F(164.5) - F(164)), .83
    open_ = pick(n, 0, 200, 60, 210, 120) if b < 0 else pick(b, 0, 200, 50, 210, 0)
    hop = (pick(n, -70, -44, -24, -2, 16, 30, 10, -16, -40, -54), pick(n, 0, -30, -4, -44, -20, 0, -34, -6, -48, 0))
    a = pick(n, -.05, .012, .03, .02, -.01, .05, -.012, -.03, -.02, .01)
    inks, move = (K, W, PINK, None, None), dict(pivot=(0, 700), rot=a, zoom=z)
    middle, up = turned(0, 700 - 735 * z - open_ / 2, 0, 700, a), turned(0, 700 - open_, 0, 700, a)
    dark = s.press("laugh-bare", (K,) * 5, crop=(-1190, -56, 1190, 0), pivot=(0, -28), at=(middle[0] + hop[0], middle[1] + 28 + hop[1]), rot=a, zoom=(z, (open_ + 60) / 56))
    upper = s.press("laugh-bare", inks, crop=(-1400, -2400, 1400, -28), at=(hop[0] + up[0], hop[1] + up[1] - 700), **move)
    lower = s.press("laugh-bare", inks, crop=(-1400, -28, 1400, 716), at=hop, **move)
    p = s.over(s.shader("cord", src=s.layers([], ground=BLUE), a=(-1400., 740.), b=(1400., 740.), thick=124., one=LIME), dark, upper, lower)
    x, y = turned(1180 * z, 700 - 728 * z - open_ / 2, 0, 700, a)
    x, y = x + hop[0], y + hop[1]
    crank = (x + 128, y + 96 * sin(1.35 * n + .6))
    p = s.shader("cord", src=s.shader("cord", src=p, a=(x - 60, y), b=(x + 60, y), thick=34., one=K), a=(x + 60, y), b=crank, thick=34., one=K)
    return s.ball(p, *crank, 84)


# ------------------------------------------------------------------ THIS ISN'T ME TALKING. LET ME OUT.
KEYS = [(165, LIME, -1400, -715, -1010), (165.5, CYAN, -715, -75, -400), (166, PINK, -75, 312, 110), (166.24, LEMON, 312, 1400, 560)]  # from which beat on, in which ink, from where to where, and where it is hit


def keys(s, n):
    """You know how this goes: sing along. The full stop jumps from word to word, and each lights up, goes down under it and stays down. So who is talking?"""
    f, z, foot, r = FIRST + F(165) - F(157) + n, (.965, .84), 545, 92
    top = foot - 1088 * z[1]
    parts, places = [], []
    for beat, ink, l, rgt, hit in KEYS:
        a = f - F(beat)
        inks = (None, W, None, None, None) if a < 0 else (ink, K, None, None, None) if a < 2 else (None, ink, None, None, None)
        parts.append(s.press("this-keys", inks, crop=(l, -2400, rgt, 2400), pivot=(0, foot), zoom=z, at=(0, pick(a, 60, 92, 78, 84) if a >= 0 else 0)))
        places.append((F(beat), hit * z[0], top + 60 - r * .82, r, 215 if beat in (165.5, 166) else 120))
    p = s.over(s.layers([], ground=K), *parts)
    ways = places + [(F(166.5), 800 * z[0], top + 80 - r * .82, r, 200), (F(166.76), 1040 * z[0], top + 80 - r * .82, r, 200), (F(167), 1330, top - 40, r, 160)]
    x, y, r, long, lean = flight(f, ways)
    return s.ball(p, x, y, r * 1.04, .80, pi / 2) if any(f == w[0] for w in ways[:-1]) else s.ball(p, x, y, r, long, lean)


def bars(s, n):
    """Shaken; then bent apart by what wants to get through."""
    a = n - (F(167.5) - F(167))
    shake = (pick(n, 60, -46, 30, -34, 26) if a < 0 else 12 * (-1) ** n, 0)
    bend = pick(a, .16, .34, .52, .72, .95) if a >= 0 else 0.0
    back = s.ball(s.layers([], ground=FLESH), shake[0] / 3, 36, 208 if a < 0 else pick(a, 300, 270, 310, 370, 450))
    return s.over(back, s.press("letme-bars", (VIOLET, W, None, None, K), at=shake, pivot=(0, 36), bulge=(0, 36, 470, bend), zoom=pick(n, 1.07, 1.0)))


def walls(s, n):
    """The way out, for as long as it takes to read it. What was stuck in between is now on the outside, and looks like a knob."""
    gap = pick(n, .94, .74, .52, .31, .12, 0)
    p = s.shader("walls", word="poster:anton:OUT", gap=gap, edge=46., one=LEMON, two=K, three=VIOLET, four=PINK)
    return s.ball(p, *pick(n, (0, 330, 150), (0, 300, 150, .92), (0, 190, 150, .70), (0, 10, 146, .46), (0, -210, 128, .26), (0, 40, 176, 1.12)))


# ------------------------------------------------------------------ THERE IS NO DOOR.
BRICKS = [(-1040, -240), (-550, -500), (0, -560), (545, -500), (1040, -240), (-860, 0), (-340, -130), (215, -130), (780, 0), (-955, 440), (-315, 430), (292, 430), (930, 440)]


def door(s, n):
    """The wall is put up brick by brick, and the full stop is the last O. It tries its luck, and behind it there is nothing but wall."""
    when = [-1, 0, -1, 0, -2, 2, 1, 2, 3, 4, 5, 5, 6]
    way = []
    for b in when:
        a = n - b
        way.append((0, pick(a, -420, 26, -8, 0), 0.0, 1.0) if a >= 0 else (0, 0, 0, 0))
    way += [(0, 0, 0, 0)] * 2
    full = s.shader("masonry", src=s.press("no-door", (K, W, K, TEAL, BLUE)), box=(4., 124., 581., 721.), size=(193., 100.), joint=15., one=ORANGE, two=W)
    p = s.shader("pieces", src=full, ids=s.image(HERE / "output-plates/door-ids.png"), under=s.layers([], ground=NIGHT), count=13, home=BRICKS + [(0, 0)] * 2, way=way)
    a, home = n - (F(169.5) - F(168.5)), (292, 422)
    if n < when[11]:
        return s.ball(p, *pick(n, (130, -230, 186), (230, 60, 200), (292, 330, 210), (292, 500, 219), (292, 420, 219)), pick(n, 1.15, 1.2, 1.2, .8, 1.05), pi / 2)
    if a < 0:
        return s.ball(p, *home, pick(n - when[11], 250, 210, 219))
    return s.ball(p, *pick(a, (210, 220, 300, 1.2, 1.2), (30, -170, 430, 1.1, 1.2), (150, 60, 360, 1.25, 1.1), (*home, 292), (*home, 212), (*home, 219)))


PARTS = [(157, pipe), (157.5, bowl), (158, only), (158.5, exist), (159.5, blinds), (160, watching), (161.5, plank), (162.24, clown), (163, mic), (164, teeth), (165, keys), (167, bars), (168, walls), (168.5, door)]
SCENES = [(F(b), fn) for b, fn in PARTS]
CUTS = [f for f, _ in SCENES[1:]]


def draw(s, f):
    first, fn = [c for c in SCENES if c[0] <= f][-1]
    return fn(s, f - first)
