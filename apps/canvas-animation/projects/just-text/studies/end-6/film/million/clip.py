"""Beats 148 to 157: [EVERY TIME I SAY] STOP THAT'S ONE MORE WORD. NINE MILLION WORDS AND NOT ONE OF THEM IS THE LAST. WHERE IS IT? NOT HERE. NOT THERE.

The full stop gets lost among its own words. STOP is every STOP that has been said in the film. The nine million words are the film: all its pictures so far, side by
side, seen from further and further away, and the word is written in the ones that are light. After that everybody looks for it, and it sits on top of the cup."""
import json
from math import pi
from pathlib import Path

import cv2
import numpy as np

import shapes
from stage import Picture, frame_at as F

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
FIRST, LAST = F(148), F(157)
W, K, RED, NIGHT = "#FFFFFF", "#050009", "#FF2A1F", "#0E0547"
BLUE, LEMON, LIME, PINK, CYAN, VIOLET, ORANGE, TEAL, ICE = "#2010FF", "#FFE800", "#ACFF00", "#FF1EA8", "#00DCFF", "#6500CC", "#FF8A00", "#00C2A8", "#CFE3FF"
WALL = HERE / "output-wall"


def light(f):
    return dict(bloom=0.0, grain=0.012)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


# ------------------------------------------------------------------ STOP THAT'S ONE MORE WORD.
def field(s, k, first=0):
    """k by k of all the STOPs."""
    return s.shader("tiles", k=float(k), first=float(first), **{x: s.image(WALL / f"stop-{i}.png") for i, x in enumerate("abcdefg")})


def stops(s, n):
    """Every time it was said, once more. Then, on the note, all of them at once."""
    if n < 5:
        return s.image(WALL / f"stop-{pick(n, 0, 0, 1, 2, 4)}.png")
    return field(s, pick(n - 5, 2, 2, 3, 3, 4, 4), pick(n - 5, 0, 3, 1, 5, 2, 4))


def stack(s, n):
    """Each new word falls on top of the others, and the full stop is always in the newest one."""
    k = 0 if n < 2 else 1 if n < 5 else 2 if n < 8 else 3
    edges = [[(360,), (250,)], [(230, 520), (90, 440), (110, 450)], [(150, 440, 610), (10, 360, 560), (30, 370, 570)], [(140, 410, 560, 650), (0, 300, 490, 620)]][k][n - (0, 2, 5, 8)[k]]
    sag = pick(n - (0, 2, 5, 8)[k], 70, -16, 6)
    names, grounds, inks = ["thats", "one", "more", "word"], [LEMON, PINK, CYAN, VIOLET], [K, W, BLUE, LEMON]
    order = list(range(k, -1, -1)) + [0] * (3 - k)
    p = s.shader("bands", field=field(s, 4, 4), n=k + 1, edge=np.array([*edges, *[720] * (4 - k)], "f4"), bend=np.array([sag * .8 ** i for i in range(5)], "f4"), seam=K,
                 ground=[grounds[i] for i in order], ink=[inks[i] for i in order], **dict(zip(("one", "two", "three", "four"), [names[i] for i in order])))
    x, y, r = [(778, -118, 92), (-802, -2, 104), (-99, -1, 128), (-167, 30, 100)][k]
    high = edges[0] + 720 + sag * (1 - (x / 1280) ** 2)
    return s.ball(p, x, -720 + (y / 480 + .5) * high, r, pick(n - (0, 2, 5, 8)[k], .8, 1.1, 1.0), pi / 2)


# ------------------------------------------------------------------ NINE MILLION WORDS
def wall(s):
    if "wall" not in s.images:
        x = cv2.cvtColor(cv2.imread(str(WALL / "wall.png")), cv2.COLOR_BGR2RGB).astype("f4") / 255
        x = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
        t = s.gl.texture((x.shape[1], x.shape[0]), 4, np.dstack([x, np.ones(x.shape[:2])]).astype("f2").tobytes(), dtype="f2")
        t.build_mipmaps()
        t.filter, t.repeat_x, t.repeat_y = (9987, 9729), False, False
        s.images["wall"] = Picture(type("Still", (), {"color_attachments": [t]})())
    return s.images["wall"]


ALL = json.loads((WALL / "wall.json").read_text())
AWAY = [1500, 940, 853, 92, 69, 64, 62.5, 61, 52, 42, 37.5, 36.5, 35.8, 35.2, 17.6, 15.7, 15.4, 15.4, 9.6, 2.6]  # how wide one picture is, frame by frame


def glyph(c, h):
    """The parts of a letter h squares high whose stems are three squares wide, and how wide it is. A part that starts with None is a hole."""
    bar = .19 * h
    return {"N": (11, [[(0, 0), (3, 0), (3, h), (0, h)], [(8, 0), (11, 0), (11, h), (8, h)], [(0, 0), (3.6, 0), (11, h), (7.4, h)]]),
            "I": (3, [[(0, 0), (3, 0), (3, h), (0, h)]]),
            "E": (7, [[(0, 0), (3, 0), (3, h), (0, h)], *([(0, y), (w, y), (w, y + bar), (0, y + bar)] for y, w in ((0, 7), ((h - bar) / 2, 6), (h - bar, 7)))]),
            "L": (7, [[(0, 0), (3, 0), (3, h), (0, h)], [(0, h - bar), (7, h - bar), (7, h), (0, h)]]),
            "M": (13, [[(0, 0), (3, 0), (3, h), (0, h)], [(10, 0), (13, 0), (13, h), (10, h)], [(0, 0), (3.6, 0), (6.5, .5 * h), (9.4, 0), (13, 0), (7.9, .82 * h), (5.1, .82 * h)]]),
            "O": (10, [[(2, 0), (8, 0), (10, .08 * h), (10, .92 * h), (8, h), (2, h), (0, .92 * h), (0, .08 * h)], [None, (4, bar), (6, bar), (7, bar + .04 * h), (7, h - bar - .04 * h), (6, h - bar), (4, h - bar), (3, h - bar - .04 * h), (3, bar + .04 * h)]])}[c]


def letters(s, word, high, gap=2):
    """A word in squares, one for every picture of the wall it lights."""
    if word not in s.images:
        parts, k = [], 16
        for c in word:
            wide, shapes_ = glyph(c, high)
            im = shapes.Image.new("L", (wide * k, high * k))
            for q in shapes_:
                shapes.ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in q if q] if q[0] else [(x * k, y * k) for x, y in q[1:]], fill=255 if q[0] else 0)
            parts += [np.asarray(im.resize((wide, high), shapes.Image.BOX)) > 110, np.zeros((high, gap), bool)]
        on = np.hstack(parts[:-1])
        side = 2400 / on.shape[1]
        y, x = np.mgrid[0:1440, 0:2560]
        i, j = np.floor((x - 1279.5) / side + on.shape[1] / 2).astype(int), np.floor((y - 719.5) / (side * .5625) + high / 2).astype(int)
        inside = (i >= 0) & (i < on.shape[1]) & (j >= 0) & (j < high)
        s.images[word] = s.table(np.where(inside & on[np.clip(j, 0, high - 1), np.clip(i, 0, on.shape[1] - 1)], -9., 9.).astype("f4")), on.shape[1]
    return s.images[word]


def tones(s):
    """The five letters of WORDS in five colours, for the pictures of the wall they are made of."""
    if "tones" not in s.images:
        n, lab, stat, mid = cv2.connectedComponentsWithStats((np.load(HERE / "output-shapes/words.npz")["sil"] < -3).astype("u1"))
        big = sorted((i for i in range(1, n) if stat[i, 4] > 20000), key=lambda i: mid[i][0])
        assert len(big) == 5, len(big)
        out = np.zeros((*lab.shape, 3), "f4")
        for i, c in zip(big, (PINK, LEMON, CYAN, LIME, ORANGE)):
            out[cv2.dilate((lab == i).astype("u1"), np.ones((9, 9))) > 0] = [(int(c[k:k + 2], 16) / 255) ** 2.2 for k in (1, 3, 5)]
        s.images["tones"] = s.table(out)
    return s.images["tones"]


def millions(s, n):
    """From one picture to nine million of them, in jumps on the notes: NINE at .26, MILLION at .75, WORDS at 1.25. In the end they are one dot, alone in the dark, and
    on the drum it is still alone."""
    if n > 19:
        return s.ball(s.layers([], ground="#07021F"), 0, 0, pick(n - 20, 17, 17, 28))
    cell = pick(n, *AWAY)
    if n < 8:
        (word, wide), high, deep = letters(s, "NINE", 33), "#2A16B8", "#0A0330"
    elif n < 14:
        (word, wide), high, deep = letters(s, "MILLION", 52), "#7A0A9A", "#22043C"
    else:
        word, wide, high, deep = "words", 150, "#1A0B70", "#07021F"
    p = s.shader("wall", wall=wall(s), mid=stack(s, 9), word=word, tone=tones(s), toned=float(n > 13), cell=float(cell), wide=float(wide), count=float(ALL["count"]), light_=float(ALL["light"]),
                 rows=float(ALL["rows"]), written=float(n >= 3), seed=0. if n < 8 else 7. if n < 14 else 3., deep=deep, high=high)
    return s.ball(p, -167 * cell / 2560, -315 * cell / 2560, max(100 * cell / 2560, pick(n - 3, 26, 22, 20) if n < 14 else 17))


# ------------------------------------------------------------------ AND NOT ONE OF THEM IS THE LAST.
def curve(points, n=119, round=900):
    """A soft line through the points, as n + 1 places with how far along they are."""
    p = np.array(points, "f4")
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, 40, endpoint=False):
            a, b, c, d = p[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.array(out + [p[-2]])
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(out, axis=0).T))]
    even = np.linspace(0, far[-1], 900)
    out = np.stack([np.interp(even, far, out[:, i]) for i in (0, 1)], 1)
    for _ in range(round):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(out, axis=0).T))]
    at = np.linspace(0, far[-1], n + 1)
    return np.stack([np.interp(at, far, out[:, 0]), np.interp(at, far, out[:, 1]), at / far[-1]], 1).astype("f4")


AND = curve([(940, 640), (520, 340), (60, 10), (-330, -270), (-400, -470), (-170, -600), (110, -520), (110, -270), (-300, -20), (-720, 190), (-740, 460), (-340, 590), (190, 450), (510, 130), (610, -100)])


def and_(s, n):
    """It grows out of the full stop, both ways at once."""
    to = pick(n, .50, .84, 1.0, 1.0)
    p = s.shader("stroke", way=AND, n=len(AND), w=122., gap=34., since=pick(n, .10, 0.), to=to, ink=VIOLET, ground=LEMON)
    x, y = (np.interp(to, AND[:, 2], AND[:, i]) for i in (0, 1))
    return s.ball(p, float(x), float(y), pick(n, 150, 150, 178, 166))


def not_one(s, n):
    """A cross. It is put up in one blow."""
    p = pick(n, (0, -330), (0, 36), (0, -12), (0, 0))
    q = s.press("notone-cross", (K, W, K, CYAN, PINK), at=p, rest=PINK)
    return s.ball(q, p[0], p[1] - 445, pick(n, 120, 214, 168, 178), pick(n, 1.0, 1.0, 1.0), 0)


def of_them(s, n):
    """A stadium full of them, a wave goes through it, and the only one that is not one of them is thrown over their heads."""
    p = s.press("ofthem-crowd", (PINK, LEMON, NIGHT, CYAN, NIGHT), wave=(46, 1500, -1.25 * n, 1), grows=(60, -260), rest=NIGHT, zoom=pick(n, 1.10, 1.03))
    return s.ball(p, *pick(n, (-560, -610, 44), (-300, -660, 60), (0, -640, 84), (330, -540, 124), (650, -330, 190), (960, 80, 300)))


def is_the(s, n):
    """A small line in an empty room, with a full stop behind it. That was too early: it hops off again."""
    p = s.press("is-the", (NIGHT, W, RED, CYAN, CYAN), rest=CYAN)
    return s.ball(p, *pick(n, (28, -24, 44), (28, 0, 44, .66, pi / 2), (6, -190, 74, 1.3, 1.45), (-60, -400, 118, 1.2, 1.4), (-130, -600, 176, 1.12, 1.35)))


T1 = (30, 639)  # the foot of the first T


def last(s, n):
    """LAST. The full stop drops in between and knocks the T over; it falls and falls, and every bit of the way is one more T."""
    inks, a = (NIGHT, LEMON, PINK, PINK, VIOLET), n - 3
    full, bare = s.press("last-domino", inks), s.press("last-bare", inks)
    up = max(a + 2, 0) if a >= 0 else 0
    size = [1.0 if i == 0 or (a >= 0 and i <= a) else 0.0 for i in range(6)]
    way = [(-70, 0, -.15, 1.12) if a < 0 else (0, 0, 0, 1.0)] + [(0, 0, 0, z) for z in size[1:]] + [(0, 0, 0, 0)] * 9
    p = s.shader("pieces", src=full, ids=s.image(HERE / "output-plates/last-ids.png"), under=bare, count=6, home=[T1] * 15, way=way)
    y = pick(n, -640, -470, -290) if a < 0 else pick(a, -30, -70, -48, -55)
    return s.ball(p, -226, y, 231, pick(n, 1.12, 1.16, 1.2) if a < 0 else pick(a, .88, 1.05, 1.0), pi / 2)


# ------------------------------------------------------------------ WHERE IS IT? NOT HERE. NOT THERE.
CUPS = {"where": (-1238, -712, -430, -6), "is": (-404, -712, 400, -6), "it": (431, -712, 1235, -6), "not": (-1240, 14, -428, 708), "here": (-386, 14, 426, 708), "there": (454, 14, 1275, 708)}


def cup(s, name, inks, x, y, zoom, rot=0.0):
    """One of the six cups with the middle of its foot at x, y."""
    l, t, r, b = CUPS[name]
    home = ((l + r) / 2, b - 12)
    return s.press("cups-words", (*inks[:2], None, None, inks[2]), crop=(l, t, r, b), pivot=home, at=(x - home[0], y - home[1]), zoom=zoom, rot=rot)


def table(s, wall_, top, y):
    return s.shader("table", wall_=wall_, top_=top, y=float(y))


def where(s, n):
    """The shell game: seen, covered, and changed round twice."""
    y, wall_, top = 590, LIME, TEAL
    lift = pick(n, 370, 130, -14, 0)
    a, b = n - 3, n - 6  # the first and the second change
    x, low = {"where": -850., "is": 0., "it": 850.}, {"where": 0., "is": 0., "it": 0.}
    if a >= 0:
        u = pick(a, .35, .8, 1.0)
        x["is"], x["it"] = 850 * u, 850 - 850 * u
        low["is"], low["it"] = 110 * np.sin(pi * u), -170 * np.sin(pi * u)
    if b >= 0:
        u = pick(b, .4, .85, 1.0)
        x["where"], x["it"] = -850 + 850 * u, -850 * u
        low["where"], low["it"] = 110 * np.sin(pi * u), -170 * np.sin(pi * u)
    under = table(s, wall_, top, 330)
    if n < 3:
        under = s.ball(under, 0, y - 146, 168)
    return s.over(under, *[cup(s, c, (K, W, PINK), x[c], y + low[c] - (lift if c == "is" else 0), (1.07, 1.52 + .0006 * low[c])) for c in sorted(x, key=low.get)])


def nothing(s, n, name, wall_, top, ring, inks):
    """One is lifted, and there is only the ring it left."""
    up, turned = pick(n, 0, 200, 316, 290, 300, 296), pick(n, 0, .10, .17, .14, .155, .15)
    p = s.shader("shade", src=table(s, wall_, top, 200), at=(600., 560.), size=(520., 84.), one=ring)
    foot = (610 - 40 * min(n, 2) / 2, 640 - up)
    return p, foot, lambda q, n=n: s.over(q, cup(s, "not", inks, -610, 640, 1.5), cup(s, name, inks, *foot, 1.5, turned))


def not_here(s, n):
    """The full stop looks on from above."""
    p, foot, lay = nothing(s, n, "here", VIOLET, PINK, NIGHT, (NIGHT, W, CYAN))
    return s.ball(lay(p), *pick(n, (-610, -330, 126), (-610, -505, 126), (-610, -545, 126, 1.06, pi / 2), (-610, -522, 126, .92, pi / 2), (-610, -528, 126)))


def not_there(s, n):
    """Or it is in the hand that lifts the cup."""
    p, (x, y), lay = nothing(s, n, "there", ORANGE, BLUE, NIGHT, (BLUE, W, LEMON))
    return lay(s.ball(p, x - 10, y + pick(n, -160, -20, 16, 4, 10), 176) if n else p)


PARTS = [(148, stops), (149, stack), (150, millions), (152.1, and_), (152.5, not_one), (153, of_them), (153.5, is_the), (154, last), (155, where), (156, not_here), (156.5, not_there)]
SCENES = [(F(b), fn) for b, fn in PARTS]
CUTS = [f for f, _ in SCENES[1:]]


def draw(s, f):
    first, fn = [c for c in SCENES if c[0] <= f][-1]
    return fn(s, f - first)
