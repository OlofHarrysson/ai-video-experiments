"""Beats 157 to 170: DO YOU KNOW WHAT IT'S LIKE TO ONLY EXIST WHILE SOMEONE IS WATCHING? IT'S ALMOST FUNNY. WHY AREN'T YOU LAUGHING? THIS ISN'T ME TALKING.
LET ME OUT. THERE IS NO DOOR.

Being looked at. The loud pictures stop for a moment: TO ONLY is typed, in the voice of the quiet scenes, and EXIST is made of nothing but movement. On the second big
blow of the song the eye opens, and what it looks with is the full stop. From then on that is what everybody looks at, steps on, wears, points with and turns."""
from math import cos, pi, sin
from pathlib import Path

import numpy as np

import shapes
from film import solid
from stage import frame_at as F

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
def owl(s, n):
    """It puts its head on one side, like all who do not understand, and its eyes get large."""
    a, c = pick(n, -.22, .13, -.05, .02, 0), (-5, -90)
    p = s.over(s.press("owl-body", (K, W, LIME, LIME, VIOLET)), s.press("owl-head", (K, W, W, None, VIOLET), pivot=c, rot=a))
    r = pick(n, 178, 196, 150, 158, 152)
    p = s.ball(p, *turned(348, -341, *c, a), r, colour=K)
    return s.ball(p, *turned(-370, -339, *c, a), r)


def bowl(s, n):
    """The full stop swims round behind the words, and looks out."""
    a, at = pick(n, -.075, .035, -.018, .008, 0), (0, 720)
    x, y, r, long, lean = pick(n, (-690, 250, 128, 1.25, .5), (-230, 440, 138, 1.3, .2), (300, 380, 152, 1.3, -.35), (690, 210, 172, 1.2, -.8), (790, 128, 180, 1.0, 0), (782, 134, 177, 1.0, 0))
    glass = s.press("like-bowl", (CYAN, W, CYAN, CYAN, PINK), pivot=at, rot=a)
    fish = s.ball(glass, *turned(x, y, *at, a), r, long, lean + a)
    return s.over(fish, s.press("like-bowl", (K, None, None, None, None), pivot=at, rot=a))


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
    """It can only be seen while the film runs. On 159 everything turns round; at the end it stands still, and there is nothing."""
    up = pick(n, 0, .5, 1, 1.5, 2, 1.5, 1, .5, 0, 0, 0) + 5
    p = s.shader("moving", word="poster:chango:EXIST", cell=40.0, up=float(up), size=1.02, one=K, two=W)
    return s.ball(p, 1130, 590, pick(n, 112, 84, 90))


# ------------------------------------------------------------------ WHILE SOMEONE IS WATCHING?
def lid(s, n):
    """Shut. Then not quite."""
    up = pick(n, -40, 6, 0, 70, 215)
    if up <= 6:
        p = s.press("watching-lid", (K, W, VIOLET, VIOLET, LIME), at=(0, up), rest=LIME)
        return s.ball(p, 0, 452 + up, 46)
    p = s.ball(s.press("watching-lid", (K, W, W, W, LIME)), -4, 105, 335)
    return s.over(p, s.press("watching-lid", (None, W, VIOLET, VIOLET, None), at=(0, -up)))


def watching(s, n):
    """The blow, and it is open. It looks to the left, to the right and at you, and blinks."""
    wide = pick(n, 1.52, 1.18, .95, 1.03, 1.0) if n < 14 else pick(n - 14, .34, .05)
    r = pick(n, 700, 520, 372, 392, 384) if n < 5 else pick(n - 5, 330, 330, 330, 330, 330, 384, 470, 430, 440)
    x = 0 if n < 5 else pick(n - 5, -420, -520, -500, 330, 520, 60, 0)
    p = s.press("watching-eye", (K, W, W, VIOLET, LIME), pivot=(0, -11), zoom=(1.0 if n > 1 else 1.06, wide))
    return s.ball(p, x - 4, -11, r if wide > .5 else r * max(wide, .1) ** .5, 1.0 if wide > .5 else 1 / max(wide, .12) ** .5, 0)


# ------------------------------------------------------------------ IT'S ALMOST FUNNY.
def shoe(s, n):
    """It comes down, and stops a hair above it."""
    y = pick(n, -720, -260, -46, -112, -70, -104, -72, -108)
    flat = pick(n, 1.0, 1.0, 1.36, 1.1, 1.22, 1.08, 1.2, 1.08)
    p = s.press("almost-shoe", (VIOLET, W, FLESH, FLESH, K), at=(0, y), rest=FLESH)
    r = 116
    return s.ball(p, 693, 722 - r / flat, r, flat, 0)


def clown(s, n):
    """The nose is pressed on every note."""
    a, b = n, n - (F(162.76) - F(162.24))
    k = pick(a, .80, 1.10, .98, 1.0) if b < 0 else pick(b, .78, 1.08)
    p = s.press("funny-clown", (K, W, W, LIME, VIOLET), pivot=(0, 720), zoom=(1.0 + .5 * (1 - k), k), bulge=(0, 330, 640, .16 if b >= 0 else 0.0), rest=VIOLET)
    y = 720 - 821 * k
    r, long = (pick(a, 330, 236, 262, 253), pick(a, 1.32, .9, 1.04, 1.0)) if b < 0 else (pick(b, 345, 240), pick(b, 1.32, .9))
    return s.ball(p, -8 * (1.0 + .5 * (1 - k)), y, r, long, 0)


# ------------------------------------------------------------------ WHY AREN'T YOU LAUGHING?
def finger(s, n):
    """WHY, AREN'T and YOU, one after the other, and with YOU it pokes you in the face."""
    b, c = n - (F(163.24) - F(163)), n - (F(163.5) - F(163))
    z = pick(n, 1.24, .96, 1.0) if b < 0 else pick(b, 1.08, 1.0) if c < 0 else pick(c, 1.55, 1.22, .97, 1.03, 1.0)
    move = dict(pivot=(-8, 14), zoom=z)
    with_, without = s.press("you-finger", (VIOLET, W, W, PINK, K), **move), s.press("you-finger", (VIOLET, PINK, W, PINK, K), **move)
    p = s.shader("sectors", a=without, b=with_, at=(-8., 14.), on=(1., float(b >= 0), float(c >= 0)), far=262. * z) if c < 0 else with_
    return s.ball(p, -8, 14, 236 * z)


def teeth(s, n):
    """Somebody laughs: a set of teeth that is wound up and runs across the table."""
    shut = pick(n, 0, 165, 20, 0, 165, 0, 165, 30, 165, 0)
    hop = (pick(n, -60, -30, -10, 20, 40, 10, -20, -40, -10, 30), pick(n, -90, 0, -46, -60, 0, -70, 0, -40, 0, -60))
    a = pick(n, -.05, .02, .03, .04, -.02, -.04, .02, .03, -.02, -.03)
    inks, at = (K, W, None, PINK, None), dict(pivot=(0, 700), rot=a)
    c, z = cos(a), sin(a)
    drop = (hop[0] - z * shut, hop[1] + c * shut)
    p = s.over(s.layers([], ground=LEMON), s.press("laughing-teeth", inks, crop=(-2000, -1200, 2000, 84), at=drop, **at), s.press("laughing-teeth", inks, crop=(-2000, 76, 2000, 900), at=hop, **at))
    x, y = turned(1126, -13, 0, 700, a)
    return s.ball(p, x + drop[0], y + drop[1], 146, 1.12 if n % 2 else 1.0, n * 1.1)


# ------------------------------------------------------------------ THIS ISN'T ME TALKING. LET ME OUT.
OPEN = [.1, .8, 1.15, 1.0, .25, .95, 1.05, .2, .9, 1.0, .05] + [1.75, 1.25, .3, 1.7, 1.2, .35, 1.3, .2, 1.8, 1.35, 1.9]  # how far the mouth is open, frame by frame


def puppet(s, n):
    """It says so itself. On the second drum it comes closer, and shouts."""
    near = n - (F(166) - F(165))
    inks = (K, W, W, None, LIME) if near < 0 else (LEMON, K, K, None, PINK)
    ground, dark = (VIOLET, K) if near < 0 else (BLUE, PINK)
    o, hinge = pick(n, *OPEN), (-990, 114)
    up, low = .145 * (1 - o), -.115 * (1 - o)
    nod = pick(n, -.05, .03, 0) if near < 0 else pick(near, .02, -.05, -.02)
    z = pick(n, 1.10, .98, 1.0) if near < 0 else pick(near, 1.20, 1.02, 1.06)
    base = (0, 0) if near < 0 else (10, -190)

    def move(a):
        return dict(pivot=hinge, rot=a + nod, zoom=z, at=base)

    def put(x, y, a):
        q = turned(hinge[0] + (x - hinge[0]) * z, hinge[1] + (y - hinge[1]) * z, *hinge, a + nod)
        return q[0] + base[0], q[1] + base[1]
    p = s.layers([], ground=ground)
    p = s.shader("mouth", src=p, corner=put(-1000, 113, 0), high=put(960, -226, up), mid=put(-270 + 500 * max(o - 1, 0), 117, 0), low=put(490, 276, low), one=dark)
    p = s.over(p, s.press("puppet-bare", inks, crop=(-1280, 40, -960, 300), **move(0)), s.press("puppet-bare", inks, crop=(-1600, 300, -985, 1600), **move(low)), s.press("puppet-bare", inks, crop=(-1280, -718, 1280, 114), **move(up)), s.press("puppet-bare", inks, crop=(-1280, 114, 1280, 718), **move(low)))
    return s.ball(p, *put(-934, -82, up), 143 * z * pick(n, 1.15, .95, 1.0))


def bars(s, n):
    """Shaken; then bent apart by what wants to get through."""
    a = n - (F(167.5) - F(167))
    shake = (pick(n, 60, -46, 30, -34, 26) if a < 0 else 12 * (-1) ** n, 0)
    bend = pick(a, .16, .34, .52, .72, .95) if a >= 0 else 0.0
    inks = (LIME, W, NIGHT, NIGHT, PINK)
    back = s.ball(s.layers([], ground=NIGHT), shake[0] / 3, 36, 208 if a < 0 else pick(a, 300, 270, 310, 370, 450))
    return s.over(back, s.press("letme-bars", (LIME, W, None, None, PINK), at=shake, pivot=(0, 36), bulge=(0, 36, 470, bend), zoom=pick(n, 1.07, 1.0)))


def out(s, n):
    """From behind the skin of the picture. Something looks through the slit."""
    name = "../../please/output-plates/out-skin"
    move = dict(pivot=(-20, 0), zoom=pick(n, 1.22, .97, 1.02, 1.09, 1.03, 1.10), bulge=(-20, 0, 900, pick(n, .30, 0, .04, .16, .06, .24)))
    back = s.ball(s.layers([], ground=K), -553 * move["zoom"], pick(n, 0, 0, -60, 40, 90, 0), 150)
    return s.over(back, s.press(name, (None, W, PINK, None, VIOLET), **move))


# ------------------------------------------------------------------ THERE IS NO DOOR.
BRICKS = [(-1040, -240), (-550, -500), (0, -560), (545, -500), (1040, -240), (-860, 0), (-340, -130), (215, -130), (780, 0), (-955, 440), (-315, 430), (292, 430), (930, 440)]


def door(s, n):
    """The wall is put up brick by brick. The last thing in it that looks like a door loses its knob and is a brick like all the others."""
    when = [-1, 0, -1, 0, -2, 2, 1, 2, 3, 4, 5, 5, 6]
    way = []
    for b in when:
        a = n - b
        way.append((0, pick(a, -420, 26, -8, 0), 0.0, 1.0) if a >= 0 else (0, 0, 0, 0))
    way += [(0, 0, 0, 0)] * 2
    full = s.press("no-door", (K, W, K, TEAL, BLUE))
    p = s.shader("pieces", src=full, ids=s.image(HERE / "output-plates/door-ids.png"), under=s.layers([], ground=NIGHT), count=13, home=BRICKS + [(0, 0)] * 2, way=way)
    a = n - (F(169.5) - F(168.5))  # the knob comes off
    if a >= 1:
        k = pick(a - 1, .55, .12, .5, 1.0)
        if a < 3:
            brick = s.over(s.layers([], ground=W), s.press("no-door", (K, W, K, None, None), crop=(3, 125, 582, 730), pivot=(292, 430), zoom=(k, 1.0)))
        else:
            brick = s.over(s.layers([], ground=W), s.press("no-door", (K, W, K, None, ORANGE), crop=(-631, 125, 1, 730), pivot=(-315, 430), at=(607, 0), zoom=(.915 * k, 1.0)))
        p = s.shader("window", src=p, inside=brick, box=(4., 124., 581., 721.))
    if n < when[11]:
        return s.ball(p, *pick(n, (292, -190, 190), (292, 60, 200), (292, 330, 210), (292, 500, 219), (292, 420, 219)), pick(n, 1.15, 1.2, 1.2, .8, 1.05), pi / 2)
    x, y, r, long = pick(a, (292, 384, 219, 1.0), (280, 520, 219, 1.15), (240, 760, 219, 1.25), (180, 980, 219, 1.2), (110, 800, 200, 1.0), (60, 742, 190, 1.0)) if a >= 0 else (292, 367, pick(n - when[11], 250, 210, 219), 1.0)
    return s.ball(p, x, y, r, long, pi / 2)


PARTS = [(157, owl), (157.5, bowl), (158, only), (158.5, exist), (159.5, lid), (160, watching), (161.5, shoe), (162.24, clown), (163, finger), (164, teeth), (165, puppet), (167, bars), (168, out), (168.5, door)]
SCENES = [(F(b), fn) for b, fn in PARTS]
CUTS = [f for f, _ in SCENES[1:]]


def draw(s, f):
    first, fn = [c for c in SCENES if c[0] <= f][-1]
    return fn(s, f - first)
