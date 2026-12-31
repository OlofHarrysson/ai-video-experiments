"""Beats 16 to 37: the full stop is loose. A chain reaction made of words: each one throws it into the next, on the drum."""
from math import cos, hypot, pi, sin
from pathlib import Path

import numpy as np

import shapes
from film import ink, line, rays, rings, solid, stack
from stage import flight, frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)

FIRST, LAST = frame_at(16), frame_at(37)
CUTS = [frame_at(b) for b in range(17, 37)]
W, K, RED = "#FFFFFF", "#000000", "#FF2A1F"
BLUE, LEMON, LIME, PINK, CYAN, VIOLET, ORANGE, ICE = "#2010FF", "#FFED00", "#ACFF00", "#FF1E9E", "#00E5FF", "#6500CC", "#FF8A00", "#C9F8FF"


def light(f):
    return dict(bloom=0.0, grain=0.012)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def ramp(b, a, z, bend=1.0):
    return min(max((b - a) / (z - a), 0.0), 1.0) ** bend


def push(b, *at):
    """Which push of the bass we are after (0 before the first one), and how many frames ago it was."""
    base, now = frame_at(int(b)), frame_at(int(b)) + NOW[0]
    k = sum(now >= frame_at(int(b) + a) for a in at)
    return k, now - (frame_at(int(b) + at[k - 1]) if k else base)


NOW = [0]
F = frame_at

FORK, HANG, STOP, DOT = (531, -262), (608, -250), (1165, 395), (333, -234)
MOUTH, HEAD = (-22, 345), (-40, -330)
# ---- where the full stop is, for every frame of the chain
HOME, POST, CARD = (1107, 552), (-1074, -472), (926, 316)
WAY = [
    (F(16), *HOME, 300), (F(16) + 1, *HOME, 190), (F(16) + 2, *HOME, 150), (F(16) + 5, *HOME, 160),
    (F(17), POST[0], POST[1] - 105, 112, 470),
    (F(17) + 1, POST[0], -330, 112), (F(17) + 2, POST[0], -262, 112),
    (F(18), *CARD, 92, 560),
    (F(18) + 8, *CARD, 92), (F(19) - 2, 938, 60, 104), (F(19) - 1, 936, -190, 100), (F(19), 934, -350, 92), (F(19) + 1, 930, -210, 92), (F(19) + 2, 928, 90, 92), (F(19) + 3, *CARD, 92),
    (F(19) + 5, 330, 300, 92, 60), (F(19) + 7, -560, 300, 92, 60), (F(19) + 9, -850, 180, 92, 30),
    (F(20), -1105, 40, 92, 0), (F(20) + 6, 1010, -560, 80), (F(20) + 7, 1118, -520, 90), (F(20) + 8, 1130, -330, 92), (F(20) + 9, 1150, -130, 90), (F(21), 1200, 26, 86),
    (F(21) + 4, 1200, 26, 86), (F(21) + 6, 1190, 26, 86), (F(21) + 8, 1165, 26, 86), (F(21) + 9, 980, -90, 86),
    (F(22), *FORK, 100, 90), (F(22) + 3, *FORK, 100), (F(22) + 4, 510, -40, 122), (F(22) + 5, 512, -70, 118), (F(22) + 6, 480, 130, 146), (F(22) + 7, 484, 100, 142), (F(22) + 8, 430, 330, 180), (F(22) + 9, 424, 350, 184),
    (F(22) + 10, 690, -430, 120), (F(23), 1040, -470, 104, 60), (F(23) + 1, 1040, -430, 104), (F(23) + 2, 1040, -470, 104), (F(23) + 4, 1040, -470, 104),
    (F(23) + 5, 900, -430, 104), (F(23) + 7, 640, -300, 100, 60), (F(24), 608, 180, 92, 120),
    (F(24) + 1, 608, 196, 92), (F(24) + 4, *HANG, 92), (F(24) + 7, *HANG, 92),
    (F(25) + 1, 440, -560, 92, 30), (F(25) + 4, 190, -60, 92, 60), (F(25) + 5, 160, 6, 96), (F(25) + 6, 140, 60, 100), (F(25) + 7, 122, 150, 100), (F(25) + 8, 106, 62, 102), (F(25) + 9, 80, -70, 104), (F(25) + 10, 58, -50, 106), (F(26), 40, 0, 106),
    (F(26) + 3, 40, 0, 100), (F(26) + 4, 640, -6, 96), (F(26) + 5, 1130, -30, 90), (F(26) + 7, 1170, 40, 84, 70), (F(27), *STOP, 74, 60), (F(28), *STOP, 74),
    (F(30), *DOT, 78), (F(30) + 3, *DOT, 78), (F(30) + 6, *DOT, 78, 110), (F(30) + 9, *DOT, 78, 80), (F(31), *DOT, 78, 40), (F(31) + 4, *DOT, 78), (F(31) + 6, DOT[0] - 10, DOT[1] + 6, 78), (F(32) - 1, 60, 190, 78, 160), (F(32) + 1, -290, 300, 70, 40), (F(32) + 3, -270, 300, 70, 60), (F(32) + 5, -262, 300, 70, 16), (F(33), -262, 300, 70),
    (F(33) + 3, -262, 300, 78), (F(33) + 4, -150, 240, 128), (F(33) + 7, -150, 240, 122), (F(33) + 8, -60, 290, 160), (F(33) + 10, -30, 330, 206), (F(34), *MOUTH, 206),
    (F(34) + 1, *MOUTH, 176), (F(34) + 2, *MOUTH, 190), (F(34) + 3, *MOUTH, 184), (F(34) + 4, *MOUTH, 238), (F(34) + 5, -210, 110, 200), (F(34) + 7, -720, -310, 140, 40), (F(34) + 9, -1100, -470, 110, 30), (F(35) - 1, -1190, -440, 104),
    (F(35), -1112, -350, 104), (F(35) + 2, -1010, -430, 104), (F(35) + 4, -640, -610, 104, 60), (F(35) + 7, 120, -470, 104, 90), (F(36), 820, -230, 104, 130), (F(36) + 2, 1165, -40, 104), (F(36) + 6, 420, 60, 104, 210), (F(37), *HEAD, 104, 230),
]


def bar(x1, y1, x2, y2, w, c):
    """A straight stroke from one point to another."""
    return dict(look="flat", colours=[c], clipBox=((x1 + x2) / 2, (y1 + y2) / 2, hypot(x2 - x1, y2 - y1) / 2, w / 2), clipRot=float(np.arctan2(y2 - y1, x2 - x1)))


def ball(s, f, picture, **k):
    x, y, r, long, lean = flight(f, WAY)
    return s.ball(picture, x, y, r * k.pop("size", 1), k.pop("long", long), k.pop("lean", lean), **k)


def no(s, b, n):
    """The word hits, rings run out of it. Its full stop does not stay."""
    z = pick(n, 1.24, 1.0, .93, .97, .985, .98)
    flat = pick(n, .72, 1.08, .94, 1.0)
    word = s.shader("shock", word="no", size=(z * (2 - flat) if n < 3 else z, z * flat), at=(pick(n, 0, 40, -24, 12, 0), pick(n, 60, -30, 18, 0)), front=60 + 190 * n, amp=pick(n, 260, 230, 190, 150, 110, 70, 40), gap=88, run=n * .05,
                    crack=pick(n, .5, .34, .18, 0), ball=(0, 0, 0), face=LEMON, dot_=BLUE, one=CYAN, two=BLUE)
    return ball(s, F(16) + n, word, **(dict(long=pick(n, 1.3, .8, 1.1, 1.0, 1.0, .78), lean=pi / 2) if n < 6 else {}))


def i_said(s, b, n):
    """The full stop hits the I on the head like a post; the shout shoots out of it and throws it on."""
    high = pick(n, 1.0, .80, .73, 1.10, .97, 1.0)
    wide = pick(n - 3, .12, 1.06, .985, 1.0, 1.0, 1.0, 1.0)
    word = []
    if n >= 3:
        word = [solid("said", BLUE, cellBits=0b11110, pivot=(-882, 0), pos=(-882, 0), stretch=(wide, 1))]
    word += [solid("said", BLUE, cellBits=1, pivot=(-1074, 688), pos=(-1074, 688), stretch=(1 + .5 * (1 - high), high))]
    return ball(s, F(17) + n, s.layers(word, ground=LEMON), **(dict(long=pick(n, .74, .92, .8), lean=pi / 2) if n < 3 else {}))


def the_end(s, b, n):
    """The last card of an old film. The shutter closes, one notch on each push of the bass, and then it cannot: the full stop is in the way."""
    out = n - 9  # it slips out of the hole
    k, g = push(18, .41, .66)
    r = pick(n, 1330, 1230, 1150, 1120, 1110) if k == 0 else pick(g, 640, 600, 585) if k == 1 else pick(g, 250, 104, 44, 0)
    c, z = [0, .45, 1][k], .82
    card = s.layers([ink("end", [VIOLET, None], scale=z, pos=(0, pick(n, 26, -12, 6, 0)))], ground=CYAN)
    if out < 0:
        card = ball(s, F(18) + n, card, **dict(long=pick(n, .7, 1.12, .95, 1.0) if k < 2 else pick(g, 1.0, .84), lean=pi / 2))
    shut = s.shader("iris", src=card, hole=(CARD[0] * c, CARD[1] * c, r), wide=pick(n, 150, 150, 150, 150, 150, 150, 170, 120, 84, 50), one=PINK, two=VIOLET, three=ORANGE, lip=K)
    return shut if out < 0 else ball(s, F(18) + n, shut)


def that(s, b, n):
    """Four holes in a thick wall, and somebody runs past behind it: the sides of the holes point at the full stop wherever it goes."""
    x, y, r, *_ = flight(F(19) + n, WAY)
    return s.shader("windows", word="that", back=s.layers([], ground=CYAN), point=(x * .8, y * .5), deep=pick(n, .04, .19, .16), size=pick(n, 1.10, .97, 1.0), shift=0., wall=PINK, side1=VIOLET, side2=BLUE, rim=BLUE, ball=(x, y, r, 0), red=RED)  # it comes up against the crossbar of the last T, and drops


def was(s, b, n):
    """A card, hit on its edge: turned round it says SAW. The full stop is carried round behind it and thrown out on the other side."""
    a = pick(n, .0, .10, .22, .66, 1.30, 1.90, 2.72, 3.10, 3.18, 3.14)
    z = pick(n, 1.08, .98, 1.0)
    phi = pick(n, .0, .2, .45, .9, 1.4, 1.8, 2.3)
    x, y, r, long, lean = flight(F(20) + n, WAY)
    if n < 7:
        k = 2300 / (2300 + 1150 * sin(phi))
        x, y, r, long = -1105 * cos(phi) * k, 40 - 80 * n, 92 * k, 1.0
    behind = 0 < n < 8
    card = s.shader("revolve", word="was3", a=a, far=2300., thick=46., half_=(1130 * z, 610 * z), size=(.84 * z, .84 * z), fix_=(420 * .84, 1261 * .84, 840 * .84, 1), ground=W, face1=W, ink1=BLUE, face2=K, ink2=ORANGE, edge=K, shade=K, ball=(x, y, r, float(behind)), red=RED)
    return card if behind else s.ball(card, x, y, r, long, lean)


def goodbye(s, b, n):
    """It leaves, but its tail is caught on the full stop. It pulls, the tail gets long and thin, and at last the full stop is torn off after it."""
    when = pick(n, 0, 0, 0, 0, .9, 1.9, 2.9, 3.9, 5.0, 7, 10)
    taut = pick(n, 0, 0, 0, 0, .10, .35, .65, .9, 1.0, 1.0, 1.0)
    x, y, r, long, lean = flight(F(21) + n, WAY)
    mid = s.table(np.load(HERE / "output-shapes/tail-middle.npy")[None])
    word = s.shader("leave", whole="goodbye", word="goodbye-word", tail="goodbye-tail", middle=mid, when=when, lag=1.1, taut=taut, twang=pick(n - 5, 0, 22, -18, 14, 0, 0), tip=pick(n - 9, 1150, 760, 420), size=pick(n, 1.10, .95, .96), shake=pick(n, -30, 14, 0),
                    dot_=(0, 0, -100), wall=VIOLET, hollow=VIOLET, line_=VIOLET, face=W, rim=VIOLET, pin=VIOLET)
    return s.ball(word, x, y, r, long, lean)


def why(s, b, n):
    """The Y is a slingshot. The full stop is caught in its fork, every push of the bass draws it further back, and then it lets go."""
    x, y, r, long, lean = flight(F(22) + n, WAY)
    z = pick(n, 1.10, .97, 1.0)
    loose = n >= 10
    ground = s.layers([ink("why", [K, VIOLET], scale=z)], ground=LIME)
    left, right = (508, -545), (694, -545)
    if loose:
        band = [bar(*left, 620, -330, 26, K), bar(620, -330, *right, 26, K)]
    else:
        band = [bar(*left, x - r * .96, y + 4, 46 - .03 * abs(y - FORK[1]), K), bar(*right, x + r * .96, y + 4, 46 - .03 * abs(y - FORK[1]), K)]
    picture = s.ball(s.over(ground, s.layers(band, ground=None)), [(*left, 44, 1, 0), (*right, 44, 1, 0)], colour=K)
    return s.ball(picture, x, y, r, long, lean)


def am_i(s, b, n):
    """i: a small person who catches it as a head. On the pushes of the bass it is a bar, and then all of them are."""
    x, y, r, long, lean = flight(F(23) + n, WAY)
    k, g = push(23, .39, .66)
    am = solid("am", W, pivot=(0, 690), pos=(-200, 700), stretch=(.80, .96 * pick(n, 1.05, .97, 1.0)))
    top = pick(n, y + 74, y + 90, y + 104, y + 108)
    if k == 0:
        return s.ball(s.layers([am, bar(1040, top, 1040, 760, 150, W)], ground=BLUE), x, y, r, pick(n, .74, 1.1, .97, 1.0), pi / 2)
    step, many, wide = (330, pick(g, 2, 5, 8), 120) if k == 1 else (pick(g, 262, 236, 225, 220), 14, pick(g, 132, 122, 118))
    behind = s.ball(s.layers([am], ground=BLUE), x, y, r, long, lean)
    return s.over(behind, s.layers([bar(1040 - step * i, -760, 1040 - step * i, 760, wide, K) for i in range(-1, many)], ground=None))


def still(s, b, n):
    """Everything stops in the middle of a hop. LL is the pause sign."""
    x, y, r, long, lean = flight(F(24) + n, WAY)
    if n < 5:
        z = pick(n, 1.08, .955, .97)
        return s.ball(s.layers([solid("still", ORANGE, scale=z)], ground=W), x, y, r, long, lean)
    return s.ball(s.layers([bar(364, -640, 364, 640, 250, ORANGE), bar(852, -640, 852, 640, 250, ORANGE)], ground=W), x, y, r, long, lean)


def talking(s, b, n):
    """Lips; it falls between them. The lower one chatters against it, twice, and then the mouth stays open."""
    z = pick(n, 1.10, .97, 1.0)
    up, down = pick(n, 0, 0, 0, 0, 76, 74, 130, 200, 236, 330, 400), pick(n, 0, 0, 0, 0, 120, 52, 210, 262, 110, 380, 450)
    x, y, r, long, lean = flight(F(25) + n, WAY)
    if n in (5, 8):  # pinched between the lips; thrown up by the lower one
        long, lean = (1.34, 0) if n == 5 else (.80, pi / 2)
    return s.ball(s.shader("jaw", word="talking", up=up, down=down, half_=1240 * z, sink=20, line_=0 if n < 4 else 16, size=(z, z * .92), one=PINK, face=W, dot_=W, deep=K), x, y, r, long, lean)


def be(s, b, n):
    """Two slabs slam shut on it like a mouth, and it is squeezed out on the right."""
    k, g = push(26, .35, .75)
    x, y, r, long, lean = flight(F(26) + n, WAY)
    gap = [pick(n, 118, 92, 98), pick(g, 34, 6, 0, 0), 0][k]
    flat = [pick(n, .90, .82, .84), pick(g, .97, 1.0, .985), pick(g, .8, .12, .03)][k]
    half = lambda bits, side: solid("be3", LEMON, cellBits=bits, pivot=(0, side * 18), stretch=(.88, .94 * flat), pos=(-30, side * gap))
    slabs = s.layers([half(0b0101, -1), half(0b1010, 1)], ground=VIOLET)
    if k == 1 and g == 0:  # caught
        return s.ball(slabs, 40, 0, 104, 1.9, 0)
    return s.ball(slabs, x, y, r, long, lean)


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
    word = s.shader("hush", seg=parts, along=along, count=count, loud=pick(n, 980, 520, 360, 280, 340, 190, 130, 160, 70, 26, 0), core=pick(n, 58, 50, 46, 44, 44, 36, 32, 30, 20, 11, 5), gap=22, seed=n // 2, stop=(0, 0, -100),
                    paper=K, tick=CYAN, tick2=CYAN, line_=W)
    x, y, r, long, lean = flight(F(27) + n, WAY)
    return s.ball(word, x, y, r, long, lean, rim=K, wide=24)


def i_try(s, b, n):
    """The line tips up and the full stop rolls down it into the arms of the word. A push of the bass, a push of the letters, and then it is gone over their heads."""
    lean = pick(n, -.08, -.21, -.32, -.29, -.30)
    x = pick(n, 1215, 1170, 960, 640, 610, 650, 770, 745, 760, 750, 460)
    tight = pick(n, 1.0, 1.0, 1.0, .82, .94, 1.04, 1.10, .96, .90, .86, 1.16)
    r = pick(n, 84, 96, 122, 150, 150, 150, 176, 176, 176, 176, 176)
    at = -330 if n < 3 else x - r * 1.05 - 640
    lift_ = 350 if n > 9 else 0
    apart = pick(n, 84, 84, 84, 78, 88, 84, 78, 88, 60, 0, 40)  # only when it strains hardest does the I touch the T
    return s.shader("uphill", word="try", apart=apart, lean=lean, at=at, zoom=.60, squeeze=tight, ball=(x, -r - lift_, r, 0), foot_=(-60, 420), sky=LEMON, hill=K, face=K, red=RED)


RING = (-20, -105, 645)


def to_say(s, b, n):
    """It drops into the O and swells until it has pressed the words out of the picture. Then all there is shrinks to a dot, over nothing."""
    if n >= 7:
        return s.ball(s.layers([], ground=K), pick(n - 7, 110, 250, 312), pick(n - 7, -165, -212, -230), pick(n - 7, 800, 370, 150))
    zoom = pick(n, 1.12, .97, 1.0)
    size = pick(n, 260, 384, 374, 400, 430, 820, 1500)
    return s.shader("hollow", word="say", o=RING, at=(RING[0], RING[1]), zoom=zoom, size=size, push_=pick(n - 4, 0, 230, 700), hole=0, paper=BLUE, face=LIME, ring=LIME, red=RED, empty=K)


def nothing(s, b, n):
    """White on black at last. A wind takes the word away letter by letter; what is left of nothing is no, and the full stop falls in behind it."""
    g = n - (F(31) - F(30))
    if g < 0:
        x, y, r, long, lean = flight(F(30) + n, WAY)
        word = s.layers([solid("nothing", W, scale=pick(n, 1.06, .985, 1.0))], ground=K)
        return s.ball(word, x, y, r, long, lean, rim=K, wide=14)
    if g < 11:
        keep, edge = 1.0, pick(g, 1000, 800, 600, 400, 210, 40, -100, -210, -290, -340, -385)
        ground = s.layers([solid("nothing", W, crop=(-1280, -720, edge, 720))], ground=K)
    else:
        g -= 11
        ground = s.layers([solid("nothing-no", W)], ground=K)
        keep, edge = pick(g, .10, .07, .05, .03, .02, .01, 0), -400
    x, y, r, long, lean = flight(F(30) + n, WAY)
    if keep:
        count = 11000
        at, _ = s.inside("nothing", count, 3)
        rnd = np.random.default_rng(5).random((count, 4)).astype("f4")
        px, py = at[:, 0], at[:, 1]
        k = np.clip((px - edge) / 900, 0, 2.4) ** 1.35 * (.35 + rnd[:, 1])
        pos = np.stack([px + 1150 * k, py - 260 * k * np.sin(px / 260 + 2) + 330 * k * np.sin(py / 130 + px / 700) + 260 * k * (rnd[:, 0] - .5), -500 * k * rnd[:, 2]], 1)
        stay = (rnd[:, 3] < keep) & (px > max(edge, -360)) & (np.hypot(px - DOT[0], py - DOT[1]) > 95)
        spin = np.minimum(k, 1.5)
        ground = s.swarm(ground, "nothig", pos[stay], 24 + 16 * rnd[stay, 2], np.array([1, 1, 1], "f4"), which=(rnd[stay, 0] * 6).astype(int), turns=np.stack([rnd[stay, 1] * spin[stay], rnd[stay, 2] * spin[stay], (rnd[stay, 0] - .5) * (.7 + 4 * spin[stay])], 1), eye=(0, 0, 0, 2000), focus=2000)
    return s.ball(ground, x, y, r, long, lean, rim=K, wide=14)


def and_it(s, b, n):
    """It is one dot in a skin of dots, and it is the one that swells."""
    k, g = push(33, .41, .75)
    x, y, r, long, lean = flight(F(33) + n, WAY)
    big = [pick(n, 300, 420, 380, 390), pick(g, 700, 620, 640, 640), pick(g, 900, 1010, 1080)][k]
    high = [pick(n, .5, .9, .8, .8), pick(g, 1.0, .9, .92, .92), 1.0][k]
    grid = s.shader("skin", word="and", lump=(x, y, big, high), cell=116., size=pick(n, 1.10, .965, .985), g1=VIOLET, d1=BLUE, g2=ORANGE, d2=LEMON, shade=K)
    return s.ball(grid, x, y, r, 1.0, 0)


def comes_out(s, b, n):
    """It is stuck in the O, and then it pops out."""
    k, g = push(34, .38, .76)
    z = pick(n, 1.10, .965, .985, .985, 1.03, 1.0)
    at = dict(scale=z, pivot=MOUTH, pos=MOUTH)
    word = s.layers([ink("out", [BLUE, W], **at), dict(look="flat", colours=[K], clipBox=(0, 0, 0, 0))], ground=CYAN)
    x, y, r, long, lean = flight(F(34) + n, WAY)
    hole = s.shader("disc", src=word, at=(*MOUTH, pick(n, 226, 196, 204, 200, 262, 214, 200)), one=K)
    return s.ball(hole, x, y, r, long, lean)


TILES = [(-1231, -646), (-573, -177), (-93, 575), (646, 1233)]  # left and right edge of L, I, K, E in the drawing


def next_lean(a, high, gap, wide):
    """Dominoes: how far the next one leans when this one, leaning by a, touches it with its upper corner."""
    x, y = high * sin(a) - gap - wide, -high * cos(a)
    if x + wide <= 0:
        return 0.0
    lo, hi = 0.0, 1.45
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if x * cos(mid) + y * sin(mid) + wide > 0 else (lo, mid)
    return hi


def like(s, b, n):
    """Four dominoes, and the full stop comes flying at the first one."""
    a, zx, zy, gap, foot, x = pick(n, .015, .07, .15, .23, .32, .43, .55, .68, .80, .90), .60, .83, 190, 640, -1000
    out = [dict(look="flat", colours=[K], clipBox=(0, 720, 1280, 80))]
    for i, (l, r) in enumerate(TILES):
        wide = (r - l) * zx
        out.append(solid("like2", LIME, cellBits=1 << i, pivot=(r, 675), pos=(x + wide, foot), stretch=(zx, zy), rot=a))
        x += wide + gap
        a = next_lean(a, 1350 * zy, gap, (TILES[i + 1][1] - TILES[i + 1][0]) * zx) if i < 3 else 0
    return ball(s, F(35) + n, s.layers(out, ground=VIOLET), **(dict(long=.74, lean=0) if n == 0 else {}))


# this, this, this: another kind of language in every frame; name, the inks for black, white, red, green, blue, and how far its H and I are from where all the others have theirs
FACES = [("brush", W, K, K, K, K, -150, -190), ("thorn", K, LIME, PINK, LEMON, PINK, -45, 0), ("city", K, CYAN, PINK, VIOLET, BLUE, 0, 0), ("flames", K, PINK, BLUE, CYAN, LEMON, -20, -140),
         ("tentacles", LEMON, CYAN, LEMON, BLUE, K, 0, 0), ("fraktur", K, LIME, VIOLET, CYAN, PINK, -94, -92), ("stripes", K, W, PINK, CYAN, LEMON, 8, -40), ("circus", K, LEMON, VIOLET, BLUE, PINK, 8, 7),
         ("shards", LEMON, W, K, CYAN, VIOLET, -5, -22), ("drip", K, BLUE, K, K, LIME, -10, -120), ("paper", K, W, PINK, LIME, BLUE, -5, 2)]


def this_(s, b, n):
    """It comes out in another way in every frame, and the word stands still in all of them."""
    name, k, w, r, g, b_, h, i = FACES[min(n, len(FACES) - 1)]
    x, y, r_, long, lean = flight(F(36) + n, WAY)
    return s.ball(s.shader("register", src=s.image(HERE / f"output-plates/this-{name}.png"), off=(h, i), k_=k, w_=w, r_=r, g_=g, b_=b_), x, y, r_, long, lean)


SCENES = [(16, no), (17, i_said), (18, the_end), (19, that), (20, was), (21, goodbye), (22, why), (23, am_i), (24, still), (25, talking), (26, be), (27, quiet), (28, i_try), (29, to_say), (30, nothing), (33, and_it), (34, comes_out), (35, like), (36, this_)]


def draw(s, f):
    b, scene = next((b, x) for b, x in reversed(SCENES) if s.beat >= b - 1e-9)
    NOW[0] = f - frame_at(b)
    return scene(s, s.beat - b, NOW[0])
