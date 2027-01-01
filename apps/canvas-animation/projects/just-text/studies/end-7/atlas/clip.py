"""Beats 22 to 28 in pencil on black paper, like plates from an atlas of a mind: why am I still talking? / be quiet. The full stop is the only red thing."""
from math import cos, hypot, pi, sin
from pathlib import Path

import cv2
import numpy as np

import shapes
from stage import frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)

F = frame_at
FIRST, LAST, CUTS = F(22), F(28), []
RED, BONE = "#FF2A1F", "#B9C4DA"


def light(f):
    return dict(bloom=0.02, grain=0.03)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def art(s, name):
    return s.image(HERE / f"output-takes/{name}.png")


def slope(s, name):
    """Which way a crumpled sheet leans, from the light on it, smoothed so that a line on it bends and does not tear."""
    key = f"slope {name}"
    if key not in s.images:
        g = cv2.GaussianBlur((cv2.imread(str(HERE / f"output-takes/{name}.png"), 0) / 255.0).astype("f4") ** 2.2, None, 11)
        d = np.dstack([cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1), 0 * g])
        s.images[key] = s.table((d / np.percentile(np.abs(d[..., :2]), 99.5)).clip(-1.6, 1.6).astype("f4"))
    return s.images[key]


def way(s, name):
    key = f"way {name}"
    if key not in s.images:
        s.images[key] = s.table(np.load(HERE / f"output-fields/{name}.npy"))
    return s.images[key]


HEARTS = {1: (-5, -2, 648), 2: (-6, -4, 586), 3: (-5, -2, 572), 4: (-4, -11, 568)}  # where the ball is in each of its drawings


def coal(s, p, x, y, r, long=1.0, lean=0.0, glow=1.0, turn=0.0):
    k = s.f // 2 % 4 + 1
    return s.shader("coal", src=p, ball_=art(s, f"ball-{k}"), at=(x, y, r, long), heart=HEARTS[k], lean=lean, glow=glow, one=RED, spin=turn)


# ---- the plates
CORE = (22, -36)


def why(s, n):
    """Three nerve cells. The full stop is the core of the one in the middle. When the word has been read, roots come out of it and strangle the word."""
    grown = pick(n, 24, 130, 300, 480, 700, 2000)
    choke = pick(n - 5, 190, 430, 700, 960, 1230, 1600) if n >= 5 else 0
    fired = [max(0, (n - a + 1) * 430) if n >= a else 0 for a in (0, 5, 8)]
    p = s.shader("nerve", src=art(s, "why-3"), way=way(s, "why-3"), over=art(s, "why-a3"), wayOver=way(s, "why-a3"), grown=grown, choke=choke, fired=fired, spark="#BFE2FF", seed=n // 2, zoom=pick(n, 1.08, 1.01, 1.0, 1.0, 1.0, 1.045, 1.02, 1.015, 1.03, 1.02, 1.03),
                 rot=pick(n, .012, -.004, 0, 0, 0, -.008, .003, 0, .005, -.003), pivot=CORE)
    return coal(s, p, *CORE, pick(n, 118, 92, 80, 84, 80, 128, 104, 96, 118, 110, 140), glow=pick(n, 1.6, 1.1, .8, .8, .8, 1.8, 1.3, 1.1, 1.6, 1.3, 1.6))


IRIS = (681, 15, 560)


def am_i(s, n):
    """The eye sees it. The pupil goes after it, the lids snap at it, and then the I is wide open."""
    x, y, r = pick(n, (60, -120, 190), (420, -420, 120), (668, -520, 86), (690, -470, 80), (684, -484, 80), (690, 6, 78), (690, 30, 84), (690, 10, 70), (686, 20, 64), (686, 20, 70))
    glow = pick(n, 1.3, 1.0, .9, .9, .9, .9, 1.2, .8, 1.3, 1.6)
    if n in (5, 6, 7):
        p = s.shader("sheet", src=art(s, pick(n - 5, "am-i-a1", "am-i-a2", "am-i-a1")), at=(0, pick(n - 5, 0, 10, 0)), pivot=(0, 0), zoom=pick(n - 5, 1.0, 1.03, 1.0), rot=0, seed=n, blur=0, lamp=(0, 0, 3000, 0))
    elif n >= 8:
        p = s.shader("eye", src=art(s, "am-i-a3"), iris=IRIS, look=(0, 0), wide=(pick(n - 8, 1.16, 1.06), pick(n - 8, 1.05, 1.02)), seed=n, zoom=pick(n - 8, 1.09, 1.04), rot=0, pivot=(IRIS[0], IRIS[1]))
    else:
        p = s.shader("eye", src=art(s, "am-i-3"), iris=IRIS, look=pick(n, (-34, -8), (-14, -26), (4, -34), (6, -30), (4, -32)), wide=pick(n, (.72, .92), (.80, .95), (.86, .98), (.92, 1.0), (.90, 1.0)), seed=n // 2, zoom=pick(n, 1.10, 1.02, 1.0), rot=0, pivot=(0, 0))
    return coal(s, p, x, y, r, *pick(n, (1.25, 2.6), (1.2, 2.5), (1.05, 2.2), (1, 0), (1, 0), (1, 0), (1.5, 0), (1.1, 0), (1, 0)), glow=glow)


PIN = (6, -358)


def still(s, n):
    """Pinned down, and it really is still. Then it struggles, once, so hard that the paper buckles round the pin; and then it is still again, but lies askew."""
    k = n - 5
    fold = (0, 0) if k < 0 else pick(k, (1.08, .92), (1.44, 1.38), (.74, 1.0), (.24, .38), (.08, .18), (.10, .15))
    rot = 0 if k < 0 else pick(k, .050, -.055, .034, -.004, .016, .013)
    p = s.shader("moth", src=art(s, "still-1"), fold=fold, hinge=4., zoom=pick(n, 1.05, .975, .965, .965, .965, .985, 1.0, .975, .965), rot=rot, seed=n if 0 <= k < 4 else 0, pivot=PIN)
    if k >= 0:  # the powder of its wings
        rnd = np.random.default_rng(11).random((7000, 8)).astype("f4")
        t = np.clip((k + 1.4 - rnd[:, 0] ** 2 * 5) / 6, 0, 1)
        on = t > 0
        sx = np.where(rnd[:, 1] < .5, -1, 1)
        x = sx * (150 + 980 * rnd[:, 2] ** .7) + sx * (180 + 900 * rnd[:, 3] ** 2) * t ** .6
        y = -470 + 1000 * rnd[:, 4] - 420 * t ** .6 * (rnd[:, 5] - .25) + 520 * t * t
        tone = np.where(rnd[:, 7:8] < .35, np.array([[.50, .29, .06]]), np.where(rnd[:, 7:8] < .8, np.array([[.40, .36, .28]]), np.array([[.20, .13, .34]]))) * (1 - .7 * t[:, None]) * (.7 + 1.6 * rnd[:, 6:7])
        p = s.swarm(p, ".", np.stack([x, y, 0 * x], 1)[on], (4 + 11 * rnd[:, 3] ** 3)[on], tone.astype("f4")[on], face="mono", eye=(0, 0, 0, 2000), focus=2000)
    return coal(s, p, *PIN, pick(n, 84, 64, 60, 60, 60, 82, 92, 70, 60, 58, 58), glow=pick(n, 1.6, 1.0, .8, .8, .8, 1.5, 1.8, 1.1, .8, .8))


MOUTHS = {"talking-4": (875, 571), "talking-a1": (891, 516), "talking-a3": (851, 540), "talking-b1": (876, 535), "talking-b3": (872, 528)}  # and where the dot of its question mark is


def talking(s, n, whole=False):
    """Eight mouths. The bite goes through them from the first to the last, in reading order, and then they all scream."""
    names = list(MOUTHS)
    wild = np.random.default_rng(90 + n).random((8, 3))
    which, size = [], []
    for i in range(8):
        far = n * 2 - 1 - i  # how long ago the bite came to this mouth, in mouths
        bite = not whole and n > 0 and 0 <= far < 2
        k = pick(i % 2, 1, 3) if bite else pick((i + n) % 2, 2, 4) if (n and not whole and (2 <= far < 4 or n >= 5)) or (whole and n % 2 and i % 3 == n % 3) else 0
        which.append(k); size.append(pick(n, 1.05, 1.0) * (.97 if bite else 1.045 if k else 1.0) * (.992 + .02 * wild[i][0]))
    for under, over in ((3, 2), (4, 0), (5, 1), (7, 3)):  # a tongue that hangs over a neighbour covers a piece of its lips, so those two take the same drawing
        if which[under] in (2, 4) and which[under] != which[over]:
            which[under] = 0
    shift = [((w[1] - .5) * 9, (w[2] - .5) * 9) for w in wild]
    z = pick(n, 1.05, 1.0)
    p = s.shader("mouths", **dict(zip("abcde", (art(s, x) for x in names))), ids1=ids(s, names[:3]), ids2=ids(s, names[3:] + names[:1]), pick_=[float(k) for k in which], size=size, shift=shift, seed=n, zoom=z, rot=0, pivot=(0, 0), over=0.)
    x, y = MOUTHS[names[which[7]]]
    x, y = ((960 + shift[7][0] + (x - 960) * size[7]) * z, (360 + shift[7][1] + (y - 360) * size[7]) * z)
    return coal(s, p, x, y, pick(n, 112, 94, 88, 88, 100, 108, 96, 92, 90, 90, 90), glow=pick(n, 1.6, 1.0, .8, .8, 1.2, 1.5, .8, .8, 1.0))


def ids(s, names):
    key = " ".join(names)
    if key not in s.images:
        s.images[key] = s.table(np.dstack([np.load(HERE / f"output-fields/{x}-ids.npy") for x in names]))
    return s.images[key]


GAP = {"be-dots-1": 8, "be-dots-4": 4, "be-dots-3": 124}  # where the two fingers meet


def be(s, n, punch=None):
    """Two fingers, so near that one sees what the letters are made of: full stops. The red one sits between the fingers until they press together and it shoots out."""
    name = pick(n, *["be-dots-1"] * 5, "be-dots-4", "be-dots-4", "be-dots-3", "be-dots-4", "be-dots-3")
    zoom, at = punch or pick(n, 1.55, 1.10, 1.02, 1.03, 1.02, 1.10, 1.06, 1.08, 1.05, 1.07), pick(n, (0, -40), (0, 20), (0, -6), (0, 0), (0, 0), (0, -26), (0, 10), (0, -6), (0, 4))
    p = s.shader("sheet", src=art(s, name), at=at, pivot=(0, 0), zoom=zoom, rot=pick(n, .03, -.006, 0, 0, 0, -.014, .006, .008, -.004, 0), seed=n // 2, blur=pick(n, 80, 16, 0), lamp=(0, -60, 1700, .7))
    y, r, long = pick(n, (330, 118, 1), (330, 96, 1), (330, 88, 1), (330, 90, 1), (330, 88, 1), (300, 96, 1.5), (250, 92, 1.9), (-60, 90, 2.3), (-700, 90, 3.0), (-2200, 90, 3))
    return coal(s, p, GAP[name] * zoom, y, r, long, pi / 2, glow=pick(n, 1.5, 1.0, .8, .8, .8, 1.7, 2.0, 1.8, 1.5))


FIST = {"be-quiet-4": (1144, -43), "hush-c1": (1131, 22), "hush-b1": (1124, 44), "hush-a1": (1118, 60), "hush-c2": (1122, 20), "hush-a2": (1132, 60)}  # and where its last finger is


def quiet(s, n, drop=None):
    """Both fists. The full stop falls on the last finger; they clench, the folds of the skin close over the letters, and the lamp goes out."""
    name = pick(n, *["be-quiet-4"] * 5, "hush-c1", "hush-b1", "hush-a1", "hush-a2", "hush-c2", "hush-a2")
    zoom, rot, at, turn_ = pick(n, 1.26, 1.03, .985, .99, .985, 1.05, 1.02, 1.01, 1.0, 1.0, 1.0), pick(n, -.018, .006, 0, 0, 0, .012, -.006, .004, -.002, .001, 0), pick(n, (0, -40), (0, 20), (0, -8), (0, 0), (0, 0), (0, 26), (0, -10), (4, 0), (-3, 2), (2, 0), (0, 0)), (0, 0)
    fx, fy = FIST[name]
    c, z = cos(rot), sin(rot)
    hx, hy = turn_[0] + at[0] + zoom * (c * (fx - turn_[0]) - z * (fy - turn_[1])), turn_[1] + at[1] + zoom * (z * (fx - turn_[0]) + c * (fy - turn_[1]))
    near = pick(n - 5, 2600, 2200, 1700, 1150, 700, 430)
    p = s.shader("sheet", src=art(s, name), at=at, pivot=turn_, zoom=zoom, rot=rot, seed=n // 2, blur=pick(n, 70, 16, 0), lamp=(0, 0, 2000, .5) if n < 5 else (hx * pick(n - 5, .2, .4, .6, .8, .92, 1.0), hy, near, pick(n - 5, .7, .82, .92, .97, .99, 1.0)))
    if n < 5:
        x, y, long = pick(n, (1130, -2400, 1), (1130, -1700, 1), (1130, -1050, 1.3), (1130, -640, 1.35), (1130, -280, 1.35))
        return coal(s, p, x, y, 92, long, pi / 2)
    return coal(s, p, *(drop or (hx, hy)), pick(n - 5, 128, 108, 102, 100, 98, 96), pick(n - 5, .84, 1.05, 1.0), pi / 2, glow=pick(n - 5, 2.0, 1.4, 1.1, 1.0, 1.0, 1.0))


def question(s, n):
    """All of it at once, four plates on one sheet: why / am I / still / talking?"""
    return s.shader("plates", a=why(s, 7 + n), b=am_i(s, 3 + n % 2), c=still(s, 10), d=talking(s, n, True), push_=pick(n, (1.12, 1.12, 1.12, 1.12), (1.01, 1.01, 1.01, 1.01), (1, 1, 1, 1)), lit=(1, 1, 1, 1), gap=7.)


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
    left = -len(line) * wide / 2
    return dict(typed=f"mono:{SIZE}:{line}", said=f"mono:{SIZE}:{SAID[0]}", chars=chars, wide_=wide, left_=left, half_=(len(SAID[0]) if which else len(line)) * wide / 2, base=636, cursor=float(n % 6 < 4), old_=float(which))


def sheet(s, b, n, p, old=None, **line):
    """The picture on its black paper, which stays creased after the struggle. line: what is typed on it."""
    crumple, lean = (pick(n, 0, 0, 0, 0, 0, 1.0, 1.5, 1.1, .85, .75, .70), pick(n, *[0] * 5, .05, -.04, .02, 0)) if b == 24 else ({25: .46, 26: .26, 27: .20}.get(b, 0), 0)
    line = line or dict(line_=0.)
    return s.shader("page", src=p, before=old or p, folds=art(s, "crumple-4"), leans=slope(s, "crumple-4"), pin=(-5, -418, .83), lean=lean, ghost=pick(n, .11, .09, .07, .055, .045, .04) if old else 0., smear=260., seed=float(s.f // 2), lit=pick(n, 1.5, 1.12, 1.0) if old else 1., dust=BONE, buckle=(*PIN, crumple), **line)


def jump(n):
    """The struggle shakes the typed line as well."""
    return pick(n - 5, -30, 22, -10, 4, 0) if n >= 5 else 0


def draw(s, f):
    b, scene = next((b, x) for b, x in reversed(SCENES) if s.beat >= b - 1e-9)
    n = f - F(b)
    whole = b == 25 and n >= 6
    p = question(s, n - 6) if whole else scene(s, n)
    old = s.last("now") if n == 0 else s.last("old")  # the last thing that stood here before this picture
    s.keep("old", old)
    s.keep("now", p)
    c = caption(b, n)
    c["base"] += jump(n) if b == 24 else 0
    return sheet(s, b, n, p, old, line_=0. if whole else 1., **c)
