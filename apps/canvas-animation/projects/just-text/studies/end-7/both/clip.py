"""Beats 22 to 28 with both worlds in one. On the kick the machine writes the word in light; on the push of the bass between two kicks the full stop touches it, and the same word comes alive, every word in its own way.
WHY: the screen breaks and something grows out of it through the letters. AM I: the I shuts like an eyelid and opens as an eye, which pushes the other letters aside. STILL: nothing happens, and then the water folds, for it is paper.
TALKING?: mouths bite the letters out one by one. BE: two fists come through a wall of text and tear it. QUIET: the other way round: the ink in the fists begins to glow, the hands go out, and the machine has its clean word back; but its screen still has the crack."""
import importlib.util
from contextlib import contextmanager
from math import cos, pi, sin
from pathlib import Path

import cv2
import numpy as np

import shapes
from stage import frame_at, linear

HERE = Path(__file__).resolve().parent


def other(name):
    spec = importlib.util.spec_from_file_location(f"{name}_clip", HERE.parent / name / "clip.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


LIGHT, FLESH = other("light"), other("atlas")
shapes.use(HERE)
pick, caption = LIGHT.pick, LIGHT.caption
F = frame_at
FIRST, LAST, CUTS = F(22), F(28), []
EDGE = {22: "#8FE8FF", 23: "#9FD0FF", 24: "#FFDCB8", 25: "#B8FFC8", 26: "#FFD08A", 27: "#BFE6FF"}
BLOOM = {22: [.10] * 4 + [.08, .07, .06], 23: [.10], 24: [.10] * 4 + [.06, .04, .03], 25: [.10] * 4 + [.08, .07, .06, .05], 26: [.10] * 4 + [.06, .04, .03], 27: [.03] * 6 + [.05, .08, .10]}


def light(f):
    b = next(b for b in (27, 26, 25, 24, 23, 22) if f >= F(b))
    return dict(bloom=pick(f - F(b), *BLOOM[b]), grain=.04)


@contextmanager
def inside(s, world):
    here, s.here = s.here, world.HERE
    try:
        yield world
    finally:
        s.here = here


def lit(s, name, n, b, **more):
    """The word as the machine writes it, with what the last ones left in the glass."""
    with inside(s, LIGHT) as w:
        p = s.shader("last", src=getattr(w, name)(s, n, **more), before=s.last("glow"), stay=.42 if n < 4 else .15, stain="#5B3BFF", line_=0., **caption(b, n))
    s.keep("glow", p)
    return p


def alive(s, name, n, b, **more):
    """The same word as a drawing on black paper."""
    with inside(s, FLESH) as w:
        return w.sheet(s, b, n, getattr(w, name)(s, n, **more))


def full(rows, size, empty):
    return rows + [empty] * (size - len(rows))


def glass(s, screen, under, holes, b, lit_=1.0):
    """holes: (x, y, how far it reaches, seed, how far its cracks run)"""
    return s.shader("breach", screen=screen, under=under, holes=full([tuple(map(float, h[:4])) for h in holes], 12, (0., 0., 0., 0.)), runs=full([float(h[4]) for h in holes], 12, 0.), edge=EDGE[b], lit=lit_)


def fly(s, p, screen, bursts, b, pieces):
    """bursts: (x, y, how wide it was, seed, how many frames ago)"""
    bursts = [x for x in bursts if 0 <= x[4] < 6]
    return s.shader("shards", src=p, screen=screen, **{"from": full([tuple(map(float, x[:4])) for x in bursts], 8, (0., 0., 0., 0.))}, ages=full([float(x[4]) for x in bursts], 8, -1.), pieces=pieces, edge=EDGE[b]) if bursts else p


CRACK = (62, -40, 13, 3, 620)  # what the blow through WHY left in the screen for good


def cracked(s, p, b):
    return glass(s, p, s.last("nothing"), [CRACK], b)


def solid(s, name):
    key = f"solid {name}"
    if key not in s.images:
        s.images[key] = s.table(np.load(FLESH.HERE / f"output-fields/{name}-solid.npy"))
    return s.images[key]


def why(s, n):
    """The full stop comes from far behind the word, through the H, and breaks the screen from inside. What was behind it reaches out over the two other letters."""
    if n < 4:
        return lit(s, "why", n, 22, r=pick(n, 14, 20, 36, 84))
    k = n - 4
    x, y, _, seed, _ = CRACK
    with inside(s, FLESH) as w:
        creature = w.art(s, "creep-c1")
    screen = lit(s, "why", n, 22, r=1)
    p = glass(s, screen, s.last("nothing"), [(x, y, pick(k, 240, 400, 440, 452, 460), seed, pick(k, 800, 1000, 1100))], 22, pick(k, 1.5, 1.1, .95, .9, 1.05, .9, .85))
    p = s.shader("creep", ground=p, src=creature, way=solid(s, "creep-c1"), grown=pick(k, 330, 600, 840, 1060, 1260, 1450, 1620), seed=n // 2, writhe=pick(k, 0, 10, 20, 30, 44, 50, 54), core=(10, -36), spark="#BFE2FF")
    p = fly(s, p, screen, [(x, y, 400, seed, k)], 22, 9) if k < 4 else p
    with inside(s, FLESH) as w:
        return w.coal(s, p, 12, -36, pick(k, 138, 96, 84, 82, 116, 96, 90), glow=pick(k, 1.9, 1.2, .9, .9, 1.7, 1.2, 1.0))


I = (560, 10)  # where the letter I stands, and then the eye
WIDE = (650, 10)  # and where the eye is when it is torn open
BLINK = [("eye-b1", (0, 34), .74, I), ("eye-b2", (0, 34), .76, I), ("eye-2", (-4, 20), .75, I), ("eye-2", (-4, 20), .735, I), ("eye-b3", (4, 16), 1.05, WIDE), ("eye-b3", (4, 16), 1.00, WIDE)]  # shut, a slit, open, torn open: the drawing, the middle of its pupil, its size, its place


def letters(tall=1.0, wide=1.0, room=1.0):
    """A M I as straight pieces; the I can be squeezed, and A and M pushed against the edge of the screen."""
    x, y, w, h = *I, 170 * wide, 400 * tall
    left = lambda *points: [(-1215 + (a + 1200) * room, b) for a, b in points]
    return LIGHT.lines((0, left((-1200, 400), (-1200, -270), (-1085, -400), (-940, -400), (-825, -270), (-825, 400))), (0, left((-1200, 50), (-825, 50))),
                       (1, left((-665, 400), (-665, -400), (-605, -400), (-433, 170), (-260, -400), (-200, -400), (-200, 400))),
                       (2, [(x - w, y - h), (x + w, y - h)]), (2, [(x, y - h), (x, y + h)]), (2, [(x - w, y + h), (x + w, y + h)]))


def am_i(s, n):
    """The full stop hits the I. The I is squeezed to a line, as when an old screen goes out; the line is an eyelid, and when it opens, the pupil has the form of the I. Then the eye is torn open so wide that it pushes the other letters aside."""
    k = n - 4
    way = pick(n, (150, -70, 250), (265, -45, 180), (420, -16, 130), (*I, 92), (*I, 1))
    screen = cracked(s, lit(s, "am_i", n, 23, text=letters(pick(n, 1, 1, 1, .96, .10), pick(n, 1, 1, 1, 1.04, 3.2), pick(k, 1, 1, 1, 1, .56, .60) if k > 0 else 1), way=way, i=pick(n, 1.0, .95, 1.1, 2.0, 0), hand=pick(n, 0, 0, .1, .3, .35, .45, .5)), 23)
    if k < 0:
        return screen
    name, pupil, zoom, at = pick(k, *BLINK)
    with inside(s, FLESH) as w:
        drawing = w.art(s, name)
    p = s.shader("stand", ground=screen, src=drawing, way=solid(s, name), at=at, **{"from": pupil}, zoom=zoom, seed=n, lit=pick(k, .55, .9, 1.0, 1.0, 1.1, 1.0), seam=(pick(k, 1.0, .12, 0), pick(k, 760, 700)), hot="#7FC4FF")
    with inside(s, FLESH) as w:
        return w.coal(s, p, at[0], at[1] + pick(k, 0, 6, 0), pick(k, 84, 78, 74, 68, 62, 66), pick(k, 1.7, 1.25, 1.0), 0, glow=pick(k, 1.5, 1.2, 1.0, .9, 1.6, 1.2))


FOLD = (-5, -418, .83)  # where the folds of the crumpled sheet meet, in its own picture, and its scale


def facets(s):
    """The facets of the crumpled sheet that have turned to the lamp after one frame and after two, cut along its creases, as distances."""
    if "facets" not in s.images:
        im = cv2.imread(str(FLESH.HERE / "output-takes/crumple-4.png"), 0)
        flat = im
        for size in (9, 21, 31):  # every facet one tone, the creases stay sharp
            flat = cv2.medianBlur(flat, size)
        rank = np.interp(flat.astype("f4"), np.quantile(flat[::8, ::8], np.linspace(0, 1, 200)), np.linspace(0, 1, 200))
        y, x = np.mgrid[0:1440, 0:2560].astype("f4")
        rank = .70 * rank + .95 * np.exp(-np.hypot((x - 1280 - FOLD[0]) * .62, (y - 720 - FOLD[1]) * .85) / 350)
        out = []
        for share in (.40, .80):
            m = (rank > np.quantile(rank, 1 - share)).astype(np.uint8)
            for v in (1, 0):  # no crumbs, no pinholes
                n, where, stat, _ = cv2.connectedComponentsWithStats((m == v).astype(np.uint8), connectivity=4)
                m[np.isin(where, [k for k in range(1, n) if stat[k][4] < 16000])] = 1 - v
            out.append(LIGHT.far(m * 255))
        s.images["facets"] = s.table(np.dstack([*out, 0 * out[0]]).astype("f4"))
    return s.images["facets"]


def still(s, n):
    """Calm water, and it stays calm: the blow comes, the typed line jumps, and the word does not move. Two frames too late it gives in. The water is a sheet of paper that buckles round the full stop, which is a pin; on the second push something opens its wings on it."""
    k, pin = n - 6, FLESH.PIN
    if k > 1:
        return alive(s, "still", n, 24)
    screen = cracked(s, lit(s, "still", min(n, 4), 24, I=pin, r=62 if k < 0 else 0), 24)
    if k < 0:
        return screen
    with inside(s, FLESH) as w:
        under, folds, leans = w.sheet(s, 24, 5 + k, w.still(s, 5 + k)), w.art(s, "crumple-4"), w.slope(s, "crumple-4")
    return s.shader("fold", screen=screen, under=under, folds=folds, leans=leans, turned=facets(s), pin=FOLD, at=pin, amount=pick(k, .9, 1.35), step_=float(k), lit=pick(k, 1.25, 1.1), dust=FLESH.BONE)


def spoken(s):
    """The letters that are in the mouths, as distances, so that the voice has the same ones."""
    if "spoken" not in s.images:
        im = cv2.imread(str(FLESH.HERE / "output-takes/talking-4.png"))
        lab = cv2.cvtColor(cv2.GaussianBlur(im, None, 3), cv2.COLOR_BGR2LAB).astype(int)
        m = ((lab[..., 0] > 105) & (np.hypot(lab[..., 1] - 128, lab[..., 2] - 132) < 11)).astype(np.uint8)
        m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9))), cv2.MORPH_OPEN, np.ones((9, 9)))
        n, where, stat, mid = cv2.connectedComponentsWithStats(m)
        keep = [k for k in range(1, n) if stat[k][4] > 9000 and not (mid[k][0] > 2050 and mid[k][1] > 1200)]  # without the dot of the question mark: that is the full stop
        assert len(keep) == 8, [stat[k] for k in keep]
        s.images["spoken"] = s.table(LIGHT.far(cv2.GaussianBlur(np.isin(where, keep).astype(np.uint8) * 255, None, 9)))
    return s.images["spoken"]


# Which drawing every mouth takes, T A L K / I N G ?, in the seven frames after the blow. -1 not there yet, 0 open, 1 and 3 a bite, 2 and 4 with its tongue out.
# A tongue covers a piece of the mouth below it or beside it, so those two take the same drawing.
CHATTER = [(1, 3, -1, -1, -1, -1, -1, -1), (0, 0, 1, 3, -1, -1, -1, -1), (2, 0, 0, 0, 1, 3, -1, -1), (0, 0, 4, 0, 0, 0, 1, 3),
           (4, 4, 2, 2, 4, 4, 0, 4), (4, 0, 2, 2, 4, 0, 2, 4), (2, 2, 4, 2, 0, 2, 4, 2)]


def talking(s, n):
    """The trace of a voice. Mouths bite the letters out of it, two at a time, in reading order, and then they all talk at once."""
    k, names = n - 4, list(FLESH.MOUTHS)
    last_ = k >= 3
    screen = cracked(s, lit(s, "talking", n, 25, text=spoken(s), rows=2, ask=FLESH.MOUTHS["talking-4"], r=1 if last_ else None), 25)
    if k < 0:
        return screen
    wild, which, size, shift = np.random.default_rng(190 + n).random((8, 3)), pick(k, *CHATTER), [], []
    for i in range(8):
        size.append(pick(max(k - i // 2, 0), 1.10, .975, 1.0) * (1.05 if k > 1 and which[i] in (2, 4) else 1.0) * (.995 + .012 * wild[i][0]))
        shift.append(((wild[i][1] - .5) * 9, (wild[i][2] - .5) * 9))
    with inside(s, FLESH) as w:
        p = s.shader("mouths", **dict(zip("abcde", (w.art(s, x) for x in names))), ids1=w.ids(s, names[:3]), ids2=w.ids(s, names[3:] + names[:1]), pick_=[float(x) for x in which], size=size, shift=shift, seed=n, zoom=1, rot=0, pivot=(0, 0), ground=screen, over=1.)
        if not last_:
            return p
        x, y = FLESH.MOUTHS[names[which[7]]]
        return w.coal(s, p, 960 + shift[7][0] + (x - 960) * size[7], 360 + shift[7][1] + (y - 360) * size[7], pick(k - 3, 106, 92, 88, 94), glow=pick(k - 3, 1.5, 1.0, .9, 1.3))


STOP = (8, 330)
FISTS = (-620, -70), (650, -50)


ROW = "mono:90:" + LIGHT.ENDLESS
SCRAPS = [  # x, y, size, angle; how each of these changes in a frame; turned away by; half its width and height on the wall; the letter of the endless line in its middle; seed
    ((-700, -250, 1.75, -.13), (-175, -75, .95, -.05), (.15, .45), (200, 66), 4, 1.3), ((600, 215, 1.70, .10), (170, 90, 1.05, .05), (.20, .35), (262, 64), 15.5, 5.1),
    ((120, -380, 1.00, .45), (35, -190, .50, .20), (.70, .50), (120, 58), 10, 2.2), ((-330, 330, 1.10, -.40), (-90, 170, .60, -.15), (.40, .80), (140, 50), 20, 7.7), ((1010, -330, .95, .60), (190, -120, .50, .25), (.90, .30), (110, 70), 1, 9.4),
    ((-1100, 190, .80, .9), (-200, 70, .35, .3), (.5, .9), (90, 46), 16, 3.9), ((250, 420, .75, -.8), (20, 210, .40, -.3), (.9, .6), (100, 40), 7, 6.5), ((-180, -470, .70, .2), (-60, -160, .30, .4), (.3, 1.0), (84, 48), 12, 8.1)]


def torn(s, p, k):
    """What the wall was made of: single letters, like crumbs, and scraps of it with the sentence still on them."""
    hot, mid_, low = (np.array(linear(c)[:3]) for c in ("#FFF2C8", "#FFA51F", "#9A3A12"))
    rnd, t, glyphs, n, text = np.random.default_rng(31), k + .55, "abcdefghijklmnopqrstuvwxyz", 420, "whyamistilltalking"
    hub, a, r0, v = np.array(FISTS, float)[rnd.integers(0, 2, n)], rnd.uniform(0, 2 * pi, n), rnd.uniform(120, 560, n), rnd.uniform(90, 560, n)
    at = np.stack([hub[:, 0] + np.cos(a) * (r0 + v * t), hub[:, 1] + .8 * np.sin(a) * (r0 + v * t) + 8 * t * t, -rnd.uniform(0, 330, n) * t], 1)
    size, turns = rnd.uniform(15, 40, n), rnd.uniform(-2.4, 2.4, (n, 3)) * t * np.array([.7, .7, 1])
    tint = mid_ * rnd.uniform(.25, 1.3, (n, 1)) + low * .3 + hot * (rnd.random((n, 1)) < .2) * .7
    p = s.swarm(p, glyphs, at.astype("f4"), size.astype("f4"), tint.astype("f4"), which=np.array([glyphs.index(text[i % 18]) for i in range(n)]), turns=turns.astype("f4"), face="mono", eye=(0, 0, 0, 2000), focus=2000)
    now = [(tuple(a + b * t for a, b in zip(at_, way)), (way[0], way[1], *(x * (.5 + .5 * t) for x in turned)), (*half, (middle - 22.5) * 38.4, seed)) for at_, way, turned, half, middle, seed in reversed(SCRAPS)]
    return s.shader("scraps", src=p, row=ROW, period=46 * 64 * .6 / 2, tall=86., type=90 / 64, count=len(now), at=full([x[0] for x in now], 12, (0., 0., 0., 0.)), way=full([x[1] for x in now], 12, (0., 0., 0., 0.)), cut=full([x[2] for x in now], 12, (0., 0., 0., 0.)), hot="#FFF2C8", mid_="#FFA51F", low="#9A3A12")


def be(s, n):
    """Everything it ever said, like a wall, and a silence in it. Two knuckles push against it from behind and come through."""
    k = n - 4
    if k > 2:
        return alive(s, "be", n, 26, punch=1.07)
    open_ = pick(n, -70, -22, 0, 4, 34, 190, 470)
    r = pick(n, 96, 118, 104, 100, 1)
    screen = cracked(s, lit(s, "be", n, 26, stop=STOP, r=r, open_=open_), 26) if n < 3 else lit(s, "be", n, 26, stop=STOP, r=r, open_=open_)
    push_ = pick(n, 0, 0, .12, .62, .95, .5, .2)
    if k < 0 and not push_:
        return screen
    under = alive(s, "be", n, 26, punch=pick(k, .97, 1.15, 1.09)) if k >= 0 else screen
    p = s.shader("gap", screen=screen, under=under, word="poster:anton:BE", open_=open_, skin=float(k >= 0), stop=(*STOP, 150, 0), place=(-75, -20, .93, 0), fists=[(*x, push_) for x in FISTS], hot="#FFF2C8", low="#FFA51F")
    return torn(s, p, k) if k >= 0 else p


def ink(s):
    """The squeezed letters of the tattoo: their distances, and the box of each of them."""
    if "ink" not in s.images:
        g = cv2.GaussianBlur(cv2.imread(str(FLESH.HERE / "output-takes/hush-b1.png")), None, 6).astype("f4")
        m = ((g[..., 0] - g[..., 2] > -4) & (g[..., 2] < 95) & (g[..., 0] > 28)).astype(np.uint8)
        m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9))), cv2.MORPH_CLOSE, np.ones((13, 13)))
        n, where, stat, mid = cv2.connectedComponentsWithStats(m)
        keep = sorted((k for k in range(1, n) if stat[k][4] > 4000), key=lambda k: mid[k][0])
        assert len(keep) == 7, [stat[k] for k in range(1, n)]
        s.images["ink"] = s.table(LIGHT.far(cv2.GaussianBlur(np.isin(where, keep).astype(np.uint8) * 255, None, 5)))
        s.images["ink boxes"] = [(stat[k][0] - 1280, stat[k][1] - 720, stat[k][0] + stat[k][2] - 1280, stat[k][1] + stat[k][3] - 720) for k in keep]
    return s.images["ink"], s.images["ink boxes"]


def freed(boxes, u):
    """The line of QUIET on its way from the small letters in the skin (u = 0) to its own size (u = 1)."""
    parts, along, count = LIGHT.STROKES
    owner = [0] * 57 + [1] * 26 + [2] + [3] * 4 + [4] * 2  # Q, U, I, E, T
    assert len(owner) == count, count
    out = []
    for i in range(5):
        mine = np.array([p for p, o in zip(parts, owner) if o == i], float).reshape(-1, 2)
        a, b = mine.min(0), mine.max(0)
        c, d = np.array(boxes[i][:2], float) + 8, np.array(boxes[i][2:], float) - 8
        small = c + (mine - a) / np.maximum(b - a, 1) * (d - c) if b[0] - a[0] > 1 else np.stack([np.full(len(mine), (c[0] + d[0]) / 2), c[1] + (mine[:, 1] - a[1]) / (b[1] - a[1]) * (d[1] - c[1])], 1)
        out += [tuple(x) for x in (small + (mine - small) * u).reshape(-1, 4)]
    return out + [(0, 0, 1, 1)] * (112 - len(out)), along, count


def quiet(s, n):
    """The fists clench and squeeze the tattoo thin. The ink begins to glow, the hands go out finger by finger, and what is left is a clean thin word and its full stop. But the screen still has the crack."""
    if n < 6:
        return alive(s, "quiet", n, 27)
    k = n - 6
    table, boxes = ink(s)
    stop = pick(k, *[(1124, 44)] * 2, (1131, 120), (1154, 320), (1165, 395))  # from the last finger down to the line
    stroke = lambda u, **more: lit(s, "quiet", n, 27, text=freed(boxes[2:], u), stop=stop, **more)
    if k > 2:
        return cracked(s, stroke(pick(k - 3, .90, 1.0), loud=pick(k - 3, 26, 0), core=pick(k - 3, 9, 5), r=pick(k - 3, 80, 74)), 27)
    with inside(s, FLESH) as w:
        under = w.sheet(s, 27, n, s.shader("sheet", src=w.art(s, "hush-b1"), at=(0, 0), pivot=(0, 0), zoom=1.0, rot=0, seed=0, blur=0, lamp=(0, 0, 3000, 0)))
    p = s.shader("glowing", under=under, ink=table, out_=pick(k, .6, 3.6, 8.4), on=pick(k, .75, .55, .0), cold="#3E8BFF", white="#DDF0FF", rest=(1124, 44, pick(k, 420, 330, 210)))
    if k:
        p = s.shader("add", a=p, b=stroke(pick(k - 1, .20, .62), loud=pick(k - 1, 22, 40), core=pick(k - 1, 11, 10), r=1), more=pick(k - 1, .8, 1.))
    with inside(s, FLESH) as w:
        return w.coal(s, p, *stop, pick(k, 104, 100, 90), pick(k, 1.05, 1.0), pi / 2, glow=pick(k, 1.3, 1.1, 1.0))


SCENES = [(22, why), (23, am_i), (24, still), (25, talking), (26, be), (27, quiet)]


def draw(s, f):
    b, scene = next((b, x) for b, x in reversed(SCENES) if s.beat >= b - 1e-9)
    n = f - F(b)
    p, c = scene(s, n), caption(b, n)
    c["base"] += pick(n - 4, -26, 18, -8, 3, 0) if 4 <= n < (8 if b == 24 else 99) and b < 27 else pick(n - 8, -20, 12, -4) if b == 24 and n >= 8 else 0  # every blow shakes the typed line
    with inside(s, LIGHT):
        return s.shader("last", src=p, before=p, stay=0., stain="#000000", line_=1., **c)
