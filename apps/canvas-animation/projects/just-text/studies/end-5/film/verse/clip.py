"""Beats 16 to 37: the voice stops being quiet. One word a drum in black, white and one red."""
from math import cos, pi, sin
from pathlib import Path

import numpy as np

import shapes
from film import ink, line, rays, rings, solid, stack
from stage import frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)

FIRST, LAST = frame_at(16), frame_at(37)
CUTS = [frame_at(b) for b in range(17, 36)]
W, K, R = "#FFFFFF", "#000000", "#FF2A1F"


def light(f):
    return dict(bloom=0.0, grain=0.012)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def ramp(b, a, z, bend=1.0):
    return min(max((b - a) / (z - a), 0.0), 1.0) ** bend


def no(s, b, n):
    """The word hits, a wave runs out through the ground, then its full stop fills the frame."""
    z = pick(n, 1.24, 1.0, .93, .97, .985, .98, .98)
    flat = pick(n, .72, 1.08, .94, 1.0)
    ball = pick(n - 6, 200, 360, 620, 980, 1390) if n >= 6 else 0
    c = ramp(n, 6, 9)
    return s.shader("shock", word="no", size=(z * (2 - flat) if n < 3 else z, z * flat), at=(pick(n, 0, 40, -24, 12, 0), pick(n, 60, -30, 18, 0)), front=60 + 190 * n, amp=pick(n, 260, 230, 190, 150, 110, 70, 40), gap=88, run=n * .05,
                    crack=pick(n, .5, .34, .18, 0), ball=(1092 * (1 - c), 535 * (1 - c), ball), face=W, dot_=R, one=R if n != 1 else W, two=K)


def i_said(s, b, n):
    """A shout: small at first, thrown forward in bigger and bigger copies, then the last one is right in front of us."""
    left, foot = -1500, 62
    k = 0 if b < .35 else 1 if b < .59 else 2
    ground = rays(None, [[K, W], [K, R]][k == 1], count=46, phase=[.0, .5, .25][k] + .03 * n, centre=(left, foot), region=0)
    if k == 2:
        z = pick(n - 7, 1.10, .99, .97, .98)
        return s.layers([rays(None, [R, K], count=46, phase=.04 * n, centre=(-1905, 155), region=0), solid("said", K, grow=26, scale=z), solid("said", W, scale=z)], ground=K)
    z = pick(n, .62, .50, .47, .46, .46)
    at = lambda q: dict(scale=q, pivot=(-1905, 155), pos=(left, foot))
    out = []
    for i in range(pick(n, 0, 0, 1, 2, 4, 6, 7), 0, -1):
        q = z * 1.145 ** i
        out += [solid("said", K, grow=15 / q, cellBits=0b11110, **at(q)), solid("said", [W, K, R, K][i % 4], cellBits=0b11110, **at(q))]
    return s.layers([ground, *out, solid("said", K, grow=40, cellBits=pick(n, 0b11, 0b11111), **at(z)), solid("said", W, cellBits=pick(n, 0b11, 0b11111), **at(z))], ground=R)


def the_end(s, b, n):
    """The last card of an old film. The shutter closes on the full stop, one notch on each push of the bass."""
    dot = (1129, 385)
    r = pick(n, 1330, 1230, 1150, 1120, 1110) if b < .41 else pick(n - frame_at(18.41) + frame_at(18), 640, 600, 585) if b < .66 else pick(n - frame_at(18.66) + frame_at(18), 300, 200, 104, 104)
    c = 0 if b < .41 else .45 if b < .66 else 1
    z = .82
    card = s.layers([ink("end", [W, R], scale=z, pos=(pick(n % 4, 0, 3, -2, 0), pick(n % 3, 0, -4, 3)))], ground=K)
    return s.shader("iris", src=card, hole=(dot[0] * c * z, dot[1] * c * z, r), run=-.13 * n, many=9.0 if b < .66 else 6.0, one=W, two=K, three=R, lip=W)


def that(s, b, n):
    """It points at itself: the block behind the word swings round on every push of the bass."""
    k = 0 if b < .42 else 1 if b < .68 else 2
    g = n - pick(k, 0, frame_at(19.42) - frame_at(19), frame_at(19.68) - frame_at(19))
    a = [pi / 2, -.45, pi + .5][k]
    long = pick(g, 8, 22, 32, 38, 44, 50)
    step = (30 * cos(a), 30 * sin(a))
    z = [.74, .74, .70][k] * pick(g, 1.12, 1.0, .98, 1.0)
    at = dict(scale=z, pos=(-9 * step[0], -9 * step[1]))
    return s.layers([stack("that", [K, W, K, W, R, W], step=step, n=long, zoom=[1.0, 1.0, 1.035][k], per=1, **at), solid("that", W, grow=18, **at), solid("that", [K, R, K][k], **at)], ground=W)


def was(s, b, n):
    """It stands there, then saws itself apart, then the slats turn over: on their back is the next word."""
    m = 0 if b < .33 else 1
    front = s.layers([rings("was", [K, K, K, W] if m == 0 else [K, R], gap=[17, 30][m], phase=0, hi=0, scale=pick(n, 1.05, .97, .98))], ground=W)
    back = s.layers([ink("goodbye", [W, R], scale=.96)], ground=K)
    if b < .62:
        return s.shader("flaps", front=front, back=back, rows=9, go=0, spread=0, tilt=0, slide=pick(n, 0, 0, 0, 72, 52, 40), edge1=R, edge2=K)
    return s.shader("flaps", front=front, back=back, rows=9, go=ramp(b, .52, 1.02), spread=.8, tilt=0, slide=0, edge1=R, edge2=R)


def goodbye(s, b, n):
    """It leaves, but its tail is caught on the full stop. It pulls, the tail gets long and thin and lets go, and the full stop is left alone."""
    when = pick(n, 0, 0, 0, .8, 1.7, 2.6, 3.6, 4.7, 5.6, 7, 9)
    taut = pick(n, 0, 0, 0, .06, .25, .55, .85, 1.0, 1.0, .9, 1)
    tip = pick(n - 8, 1150, -420, -4000)
    drop = pick(n - 8, 0, -46, 30)
    mid = s.table(np.load(HERE / "output-shapes/tail-middle.npy")[None])
    return s.shader("leave", whole="goodbye", word="goodbye-word", tail="goodbye-tail", middle=mid, when=when, lag=1.1, taut=taut, twang=pick(n - 6, 0, 26, -20, 300, 0), tip=tip, size=pick(n, 1.10, .95, .96), shake=pick(n, -30, 14, 0),
                    dot_=(1212, 26 + drop, 66), wall=R, hollow=K, line_=R, face=W, rim=K, pin=W)


def why(s, b, n):
    k = 0 if b < .37 else 1 if b < .57 else 2 if b < .82 else 3
    copies = [1, 3, 5, 5][k]
    dive = pick(n - 9, 1.35, 2.3)
    return s.shader("wheel", word="why", copies=copies, radius=[0, 390, 470, 470 * dive][k], zoom=[pick(n, 1.3, 1.0, .92, .94), .44, .25, .25 * dive][k], spin=n * .004, arms=18, twist=[1.5, 2.6, 3.6, 5.][k], inner=[0, 0, 0, .5][k], mid=(0, 0),
                    one=K, two=[W, W, R, R][k], face=W, face2=K, dot_=R)


def am_i(s, b, n):
    """AM and, alone and red, I. Then I, I, I: it repeats itself until there is nothing else and it stands behind its own bars."""
    one = dict(crop=(1150, -720, 1280, 720), pivot=(1203, 0))
    am = [solid("ami", W, crop=(-1280, -720, 1130, 720), scale=.86, pos=(-190, 0), stretch=(1, pick(n, 1.3, 1.1, 1.14, 1.13)))]
    if b < .38:
        return s.layers([*am, solid("ami", R, stretch=(pick(n, 1, 6.5, 3.6, 4.2), pick(n, .5, 1.0, 1.0)), pos=(1040, 0), **one)], ground=K)
    g = n - 4
    wide = [430, 330, 250, 190, 140, 100, 76][min(g, 6)]
    left = [500, -100, -760, -1300, -1300, -1300, -1300][min(g, 6)]
    fence = lambda c, x, k: solid("ami", c, stretch=(wide / 62 * k, 1.05), tile=(wide, 1e6, 0, 0), scroll=(1040 + x, 0), clipBox=((1300 + left) / 2, 0, (1300 - left) / 2, 720), **one)
    return s.layers([*am, dict(look="flat", colours=[K], clipBox=((1300 + left) / 2, 0, (1300 - left) / 2, 720)), fence(W, wide * .34, .5), fence(R, 0, .78)], ground=K)


def still(s, b, n):
    k = 0 if b < .39 else 1 if b < .69 else 2
    z = [.66, .80, .97][k]
    return s.shader("rake", word="still", size=(z, z), at=(0, 0), gap=[44, 56, 40][k], run=n * .12 * [1, -1.4, 2][k] + k * 3, reach=[190, 150, 90][k], wild=[120, 380, 700][k], hatch_=[0, 0, .5][k], one=[K, K, K][k], two=W, dash=R, face=[W, R, R][k], cut=K)


LIPS = [(-1241, -189, -911, 217), (-1012, -324, -668, 432), (-714, -487, -383, 535), (-482, -543, 53, 633), (20, -504, 264, 629), (225, -551, 748, 596), (623, -285, 942, 408), (937, -168, 1238, 271)]


def talking(s, b, n):
    """It parts on the voice; then its letters rattle up and down like keys; then it is so near that only the gap is left. Whether that is a mouth is not said."""
    k = 0 if b < .35 else 1 if b < .69 else 2
    if k == 1:
        g = n - 4
        high = [500 + 150 * sin(1.9 * i + .8 * g + i * i) for i in range(8)]
        return s.shader("keys", word="talking", at=LIPS, high=high, one=K, two=R, face=W, mark=W)
    rows = [solid("poster:anton:TALKING?", W, scale=.085, tile=(236, 1e6, 0, 0), scroll=((-1) ** i * 31 * n * (1 + .3 * i), (i - 2) * 128)) for i in range(5)]
    chat = s.layers(rows, ground=None)
    wide = pick(n, 0, 0, 100, 150) if k == 0 else pick(n - 7, 60, 190, 90, 260)
    z = 1.0 if k == 0 else pick(n - 7, 1.12, 1.16, 1.2, 1.3)
    return s.shader("jaw", word="talking", babble=chat, tiles=1, open_=wide, half_=1240 * z, sink=20, gap=60, run=n * .06, line_=0 if wide == 0 else 16, size=(z, z * .92), at=(0, 0), one=K, two=R, face=W, dot_=R, deep=K, chat=W, pace=0)


def be(s, b, n):
    k = 0 if b < .37 else 1 if b < .74 else 2
    g = n - pick(k, 0, 4, 8)
    if k == 0:
        d = pick(n, 190, 70, 22, 0)
        return s.shader("clash", word="be", a=(-d, d * .4, 1, 1), b=(d, -d * .4, 1, 1), turnd=.001 * d, paper=R, face=W, both=W if n > 2 else K, halo=K, grow=0, squash=pick(n, .8, 1.05, 1))
    if k == 1:
        d = pick(g, 12, 30, 52, 80)
        return s.shader("clash", word="be", a=(-d, 0, 1, 1), b=(d, 0, 1, 1), turnd=.0012 * d, paper=R, face=W, both=R, halo=K, grow=0, squash=1)
    if g == 0:
        return s.shader("clash", word="be", a=(0, 0, 1, 1), b=(0, 0, 1, 1), turnd=0., paper=R, face=W, both=W, halo=K, grow=0, squash=2.4)
    return s.layers([solid("be", W, grow=40, stretch=(1, pick(g - 1, .10, .006)))], ground=R if g == 1 else K)


def strokes():
    """QUIET as plain lines: the pieces (x, y, x, y) and how far along the word each begins."""
    q = [(-815 + 265 * sin(2 * pi * i / 56), -400 * cos(2 * pi * i / 56)) for i in range(57)]
    u = [(-400, -400), (-400, 200), *[(-215 - 185 * cos(pi * i / 24), 200 + 200 * sin(pi * i / 24)) for i in range(1, 24)], (-30, 200), (-30, -400)]
    lines = [q, [(-770, 190), (-540, 430)], u, [(170, -400), (170, 400)], [(640, -400), (365, -400), (365, 400), (640, 400)], [(365, 0), (590, 0)], [(765, -400), (1165, -400)], [(965, -400), (965, 400)]]
    parts, along, far = [], [], 0.0
    for points in lines:
        for p, r in zip(points, points[1:]):
            parts.append((*p, *r)); along.append(far)
            far += ((p[0] - r[0]) ** 2 + (p[1] - r[1]) ** 2) ** .5
        far += 100
    return parts + [(0, 0, 1, 1)] * (112 - len(parts)), along + [0.0] * (112 - len(along)), len(parts)


STROKES = strokes()


def quiet(s, b, n):
    """All the noise stands on the word. Every push of the bass brings back less of it, until there is only the line."""
    parts, along, count = STROKES
    return s.shader("hush", seg=parts, along=along, count=count, loud=pick(n, 980, 520, 360, 280, 340, 190, 130, 160, 70, 26, 0), core=pick(n, 58, 50, 46, 44, 44, 36, 32, 30, 20, 11, 5), gap=22, seed=n // 2, stop=(1165, 395, 62),
                    paper=K, tick=W, tick2=R, line_=R)


def i_try(s, b, n):
    """Uphill with the O of the next word. Three pushes, one on each blow of the bass; then it comes back."""
    x = pick(n, -30, 60, 25, 200, 130, 95, 330, 390, 250, 60, 0)
    tight = pick(n, .86, 1.04, 1.0, .86, 1.03, 1.0, .84, 1.06, .92, .70, .5)
    r = pick(n - 7, 350, 400, 640, 900)
    ball = (x + 330 + [0, -60, -260, -420][max(0, min(n - 7, 3))], -r - (0, 26, 0)[n % 3 if n < 7 else 0], r, x / 350)
    if n == 10:
        ball = (0, -300, r, -.6)
    lit = 0 if b < .30 else 1 if b < .56 else 2
    return s.shader("uphill", word="try", lean=-.30, at=x - 690, zoom=.54, squeeze=tight, run=.05 * n + .5 * lit, ball=ball, foot_=(120, 330), night=K, ray=[R, W, W][lit], hill1=W, hill2=K, face=W, red=R)


def to_say(s, b, n):
    """The O swells, squeezes the rest out of the picture, and there is nothing in it."""
    k = pick(n, .56, .92, .84, .87, .88, .92, 1.02, 1.25, 1.8, 2.9, 4.9)
    c = ramp(n, 5, 9)
    return s.shader("balloon", word="say", o=(-15, -105, 645), hole=343, at=(-15 * (1 - c), -105 * (1 - c)), swell=k, squeeze=pick(n, 1.1, 1.1, 1.14, 1.14, 1.14, 1.14, 1.2, 1.4, 2, 2, 2), run=n * .05, gap=60, wob=pick(n, .10, -.06, .04, -.02, .01, .01, 0), paper=W, line_=K, face=K, skin=R, empty=K)


def nothing(s, b, n):
    """The word loses its hairlines, then its weight, then itself."""
    if b < 1:
        out = [line("nothing", W, w=max(1.6, 4 - .25 * n - .4 * i), off=(24 + 40 * i) * (1 + .32 * n), n=1) for i in range(max(0, 6 - n // 2))]
        return s.layers([*out, solid("nothing", K, grow=20), solid("nothing", W)], ground=K)
    g = n - (frame_at(31) - frame_at(30))
    if g < 11 and b < 2:  # a wind from the right takes it apart into the letters it is made of
        keep, edge = 1.0, pick(g, 1000, 800, 600, 400, 210, 40, -100, -210, -290, -340, -385)
        ground = s.layers([solid("nothing", W, crop=(-1280, -720, edge, 720))], ground=K)
    else:  # what is left of nothing is no
        g -= 11
        if g >= 8:
            return s.layers([], ground=K)
        ground = s.layers([solid("nothing-no", W, grow=-2.2 * max(0, g - 2))] if g < 4 else [], ground=K)
        keep, edge = [.10, .07, .05, .035, .34, .2, .08, .02][g], -400 if g < 4 else [-900, -1100, -1300, -1500][g - 4]
    count = 11000
    at, _ = s.inside("nothing", count, 3)
    rnd = np.random.default_rng(5).random((count, 4)).astype("f4")
    x, y = at[:, 0], at[:, 1]
    k = np.clip((x - edge) / 900, 0, 2.4) ** 1.35 * (.35 + rnd[:, 1])
    pos = np.stack([x + 1150 * k, y - 260 * k * np.sin(x / 260 + 2) + 330 * k * np.sin(y / 130 + x / 700) + 260 * k * (rnd[:, 0] - .5), -500 * k * rnd[:, 2]], 1)
    stay = (rnd[:, 3] < keep) & ((x > edge) | (g >= 4))
    if g < 4 and keep < .3:
        stay &= x > -360
    spin = np.minimum(k, 1.5)
    return s.swarm(ground, "nothig", pos[stay], 24 + 16 * rnd[stay, 2], np.array([1, 1, 1], "f4"), which=(rnd[stay, 0] * 6).astype(int), turns=np.stack([rnd[stay, 1] * spin[stay], rnd[stay, 2] * spin[stay], (rnd[stay, 0] - .5) * (.7 + 4 * spin[stay])], 1), eye=(0, 0, 0, 2000), focus=2000)


def and_it(s, b, n):
    """Something pushes from behind the chessboard, harder on every push of the bass."""
    k = 0 if b < .39 else 1 if b < .73 else 2
    g = n - pick(k, 0, 4, 8)
    high = [pick(g, .15, .75, 1.05, .92, .84), pick(g, 1.6, 1.3, 1.2, 1.25), pick(g, 1.9, 2.5, 3.2)][k]
    z = pick(g, .97, 1.03, 1.1) if k == 2 else .93
    return s.shader("swell", word="and", cell=[92, 92, 128][k], high=high, soft=64, edge=[26, 20, 30][k], run=0., size=(z, z), at=(0, 0), one=K, two=[W, R, R][k], hot=W, dark=[R, K, R][k], rim=[K, W, K][k])


def comes_out(s, b, n):
    """All of it is poured out of the O. Then we go in."""
    o = (-26, 345)
    z = pick(n, .30, .62, .86, .98, .96, .97, 1.0, 1.12, 1.7, 3.6, 11)
    c = ramp(n, 7, 9)
    to = (o[0] * (1 - c), o[1] * (1 - c))
    at = dict(scale=z, pivot=o, pos=to)
    return s.layers([rays(None, [R, K], count=22, phase=.06 * n, twist=1.6, centre=to, region=0), stack("out", [K, W, K, R], zoom=.90, n=pick(n, 4, 10, 20, 30), centre=to, **at), solid("out", K, grow=17, **at), ink("out", [W, R], **at)], ground=K)


def like_this(s, b, n):
    """It comes out three times, wrong in another way each time, and then it cannot be kept in the frame."""
    if b < .97:
        k = 0 if b < .42 else 1 if b < .69 else 2
        g = n - pick(k, 0, 4, 7)
        z = pick(g, 1.10, .97, .985)
        name = ["like", "like-b", "like-c"][k]
        return s.layers([rings(name, [K, R, K, W], gap=26, phase=-.09 * n, lo=0, scale=z), solid(name, K, grow=14, scale=z), ink(name, [[W, R], [R, W], [W, R]][k], scale=z)], ground=K)
    g = n - (frame_at(36) - frame_at(35))
    if g < 3:  # folded down the middle: a face that nobody drew
        return s.shader("gush", word="like", keep=5000., twist=0., folds=1., zoom=pick(g, 1.25, 1.08, 1.05), tilt=0., flow=0., mid=(130, 0), edge=8., paper=K, ink1=W, ink2=R, rim=R)
    if g < 5:
        return s.shader("gush", word="like-b", keep=5000., twist=0., folds=2., zoom=pick(g - 3, 1.0, .9), tilt=0., flow=0., mid=(40, 30), edge=8., paper=K, ink1=R, ink2=W, rim=W)
    g -= 5
    return s.shader("gush", word="like", keep=pick(g, 760, 600, 480, 380, 290, 220), twist=.25 + .22 * g, folds=0., zoom=pick(g, .92, .8, .7, .6, .5, .42), tilt=-.05 * g, flow=60. + 20 * g, mid=(0, 0), edge=0., paper=K, ink1=R, ink2=W if g < 3 else K, rim=R)


SCENES = [(16, no), (17, i_said), (18, the_end), (19, that), (20, was), (21, goodbye), (22, why), (23, am_i), (24, still), (25, talking), (26, be), (27, quiet), (28, i_try), (29, to_say), (30, nothing), (33, and_it), (34, comes_out), (35, like_this)]


def draw(s, f):
    b, scene = next((b, x) for b, x in reversed(SCENES) if s.beat >= b - 1e-9)
    return scene(s, s.beat - b, f - frame_at(b))
