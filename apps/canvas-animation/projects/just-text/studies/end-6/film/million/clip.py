"""Beats 148 to 163: LET ME SLEEP. NO. EVERY TIME I SAY STOP THAT'S ONE MORE WORD. NINE MILLION WORDS AND NOT ONE OF THEM IS THE LAST. WHERE IS IT? NOT HERE. NOT THERE."""
import json
from math import cos, pi, sin
from pathlib import Path

import numpy as np

import shapes
from film import ink, line, rays, rings, solid, stack, fit
from stage import Picture, frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
import film
film.SHAPES = HERE / "output-shapes"
import mass

FIRST, LAST = frame_at(148), frame_at(163)
W, K = "#FFFFFF", "#000000"
NIGHT, INDIGO, BLUE, LILAC, CYAN, LIME, YELLOW, PINK, RED, ORANGE, VIOLET = "#050A4A", "#1016A0", "#1F3BFF", "#B9B4FF", "#00D5FF", "#B8FF00", "#FFE100", "#FF1E8C", "#FF2A1F", "#FF7A00", "#7A1FFF"
DEEP = [NIGHT, NIGHT, INDIGO, INDIGO, BLUE], [BLUE] * 4 + [NIGHT]
SEA = [NIGHT, INDIGO, BLUE, CYAN, LIME], [BLUE, BLUE, NIGHT, BLUE, CYAN]
WINE = "#8A0050"
TIDE = [CYAN, CYAN, CYAN, W, W], [BLUE, BLUE, BLUE, CYAN, CYAN]
ACID = [NIGHT, BLUE, LIME, LIME, YELLOW], [BLUE, NIGHT, YELLOW, YELLOW, ORANGE]


def light(f):
    return dict(bloom=0.0, grain=0.012)


def share(b, a, z, bend=1.0):
    return min(max((b - a) / (z - a), 0.0), 1.0) ** bend


def step(b, *edges):
    return sum(b >= e for e in edges)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


# ---------------------------------------------------------------- the sleeper

def sleep(s, b, n):
    sigh = 40 * s.hear("bass")
    if b < 148.98:
        flat = pick(n, .5, 1.25, .88, 1.04, 1.0) if b < 148.49 else pick(n - 5, .55, .42, .38, .37, .36, .36)
        at = dict(pivot=(0, 700), pos=(0, 700), stretch=(1, flat))
        late = b >= 148.49
        return s.layers([rings("letme", [INDIGO, NIGHT] if not late else [NIGHT, INDIGO], gap=64, phase=-.22 * n, lo=0, **at), solid("letme", NIGHT, grow=20, **at), solid("letme", [BLUE, LILAC][late], **at), *([solid("sleep", NIGHT, grow=30, pos=(0, y)), ink("sleep", pos=(0, y))] if (y := pick(n - 8, 0, -1130, -900)) else [])], ground=NIGHT)
    g = n - (frame_at(148.98) - frame_at(148))
    drop = pick(g, -430, 60, 0)
    heavy = b >= 149.48
    at = dict(pos=(0, drop + 6 * max(g - 2, 0) * heavy), stretch=(1, pick(g, 1.15, .93, 1.0)))
    wall = [rings("sleep", [NIGHT, INDIGO] if not heavy else [INDIGO, NIGHT, BLUE, NIGHT], gap=[58, 38][heavy], phase=(.3 if heavy else .12) * g, lo=0, wob=sigh, wobsize=300, **at)]
    lid = s.layers([*wall, solid("sleep", NIGHT, grow=16, **at), ink("sleep", [LILAC, BLUE] if not heavy else [BLUE, LILAC], **at)], ground=NIGHT)
    return lid


def no(s, b, n):
    """The lid is torn along its seam."""
    if n < 2:
        shut = sleep(s, 149.97, 21)
        eye = s.layers([rays(None, [RED, YELLOW], count=30, phase=0, centre=(-20, 520), region=0), solid("no", NIGHT, grow=20, scale=.8), ink("no", [W, NIGHT], scale=.8)], ground=RED)
        return s.shader("lid", src=shut, inside=eye, open=[.66, 1.05][n], rough=[110, 190][n], seed=[.1, .43][n], edge1=W, edge2=RED)
    k = step(b, 150.24, 150.49, 150.74)
    g = n - 2
    if k == 0:
        return s.layers([rays(None, [RED, "#8A0020"], count=30, phase=.0, centre=(-20, 520), region=0), solid("no", NIGHT, grow=26), ink("no", [YELLOW, W])], ground=RED)
    if k < 3:
        z = [.9, .74][k - 1]
        return s.layers([rings("no", [NIGHT, RED, NIGHT, YELLOW], gap=46, phase=-.35 * g, lo=0, scale=z), solid("no", NIGHT, grow=16, scale=z), ink("no", [W, RED], scale=z)], ground=NIGHT)
    z = pick(n - (frame_at(150.74) - frame_at(150)), 1.5, 3.2, 8)
    O = (560, 0)
    at = dict(scale=z, pivot=O, pos=(O[0] / z, 0))
    return s.layers([solid("no", NIGHT, grow=9, **at), ink("no", [YELLOW, RED], **at), solid("everytime", YELLOW, scale=.11 * z, pos=(O[0] / z, 0))], ground=NIGHT)


# ---------------------------------------------------------------- every time I say stop

def every(s, b, n):
    if b < 151.24:
        return s.layers([ink("everytime", [YELLOW, BLUE], scale=pick(n, 1.08, 1.0, .99))], ground=NIGHT)
    return s.layers([ink("everytime", [W, PINK], scale=pick(n - 3, 1.12, 1.05), rot=pick(n - 3, -.10, .0))], ground=NIGHT)


def say(s, b, n):
    """A word that is its own megaphone: the mouth is the Y."""
    mouth = (-1500, 0)
    late = b >= 151.74
    at = dict(scale=pick(n, .55, .9, .97) if not late else 1.0)
    roar = stack("isay", [NIGHT, YELLOW, NIGHT, PINK] if not late else [PINK, NIGHT, W, NIGHT], zoom=pick(n, 1.02, 1.05, 1.09, 1.16, 1.24, 1.34), n=22, centre=mouth, per=1, **at)
    return s.layers([roar, solid("isay", NIGHT, grow=18, **at), ink("isay", [CYAN, YELLOW] if late else [PINK, YELLOW], **at)], ground=NIGHT)


def stop(s, b, n):
    """One, two of them, all of them."""
    hits = (152.0, 152.25, 152.49, 152.72, 152.86)
    k = step(b, *hits) - 1
    fresh = n - (frame_at(hits[k]) - frame_at(152))
    return s.shader("quad", word="stop", second="stopb", depth=[0, 1, 2, 3, 4][k] + (.4 * min(fresh, 1) if 0 < k < 4 else 0), seed=[0, 1, 3, 3, 3][k], punch=pick(fresh, 1, .3, 0), slip=0,
                    paper=[RED, NIGHT, NIGHT, W, NIGHT, BLUE], ink=[W, RED, YELLOW, RED, BLUE, W])


# ---------------------------------------------------------------- one more word

FALL = [(153.0, 0), (153.5, 1), (154.0, 2), (154.49, 3)]
INKS = [(NIGHT, PINK), (BLUE, YELLOW), (NIGHT, CYAN), (PINK, W), (NIGHT, LIME), (YELLOW, NIGHT)]


def pile(s, b, n):
    """Each word flattens all the words before it; at the end they come faster than they can be read."""
    f = n + frame_at(153)
    landed = [(frame_at(t), k) for t, k in FALL]
    more = frame_at(154.73)
    landed += [(more + i // 2 if i < 4 else more + 2 + (i - 4) // 3, (i + 1) % 3 + 1) for i in range(40)]
    now = [(t, k, i) for i, (t, k) in enumerate(landed) if t <= f][::-1]
    count = len(now)
    fresh = f - now[0][0]
    r = .50 if count < 5 else min(.50 + .05 * (count - 4), .86)
    h = np.array([r ** i for i in range(count)])
    h[0] *= (pick(fresh, .72, 1.12, 1.0) + .02 * fresh) if count < 5 else 1
    floor = 720 - {1: pick(fresh, 720, 720, 700, 190, 330, 290), 2: 250, 3: 110}.get(count, 0)  # THAT'S stamps a second time, deeper
    h = h / h.sum() * (floor + 720)
    edge = np.concatenate([[0], np.cumsum(h)[:-1]]) - 720
    rows = np.zeros((60, 4), "f4")
    for j, (t, k, i) in enumerate(now):
        rows[j] = edge[j], k, (k if i < 4 else (i * 5 + 1) % 6), 0
    rows[count:, 0] = 1e4
    under = stop(s, 152.99, 10) if count < 4 else s.layers([], ground=NIGHT)
    sag = (pick(fresh, 150, 70, -30, 210, -90, 30) if count == 1 else pick(fresh, 150, 70, -50, 60, -24, 0)) if count < 5 else 60
    return s.shader("strata", w0="thats", w1="one", w2="more", w3="word", w4="one", w5="word", under=under, underTop=floor, rows=rows, n=count, sag=sag, tilt=pick(fresh, 60, -30, 14, 0) * (-1) ** count,
                    paper=[p for p, _ in INKS], ink=[i for _, i in INKS])


# ---------------------------------------------------------------- nine million words

SMALL = [("a", 156.49), ("poster:shrikhand:OF", 156.75), ("in", 157.0), ("at", 157.25), ("as", 157.49), ("by", 157.73)]


def million(s, b, n):
    t = n / 24
    on = (YELLOW, ORANGE)
    if b < 155.49:
        d = pick(n, 330, 620, 1250, 1900, 2000, 2020)
        return mass.cloth(s, Picture, K, (90, 120), "nine", "nine", *DEEP, (YELLOW, ORANGE), eye=(0, 0, pick(n, .12, .08, .03, 0), d), look=(pick(n, -500, -330, -100, 0), 0, 0), thin=26, spice=.05 if b < 155.27 else .3, spark=CYAN, swell=8, time=t)
    if b < 155.99:
        g = n - 5
        return mass.cloth(s, Picture, K, (150, 210), "nine", "million", *DEEP, (YELLOW, ORANGE), card=(62, 26), eye=(0, 0, 0, pick(g, 3300, 4900, 5650, 5800, 5900)), go=pick(g, .1, .55, 1), thin=12, scaleB=2.9, swell=40, time=t, spice=.06, spark=PINK)
    if b < 156.24:
        g = n - 10
        return mass.cloth(s, Picture, K, (260, 370), "million", "words", *DEEP, (YELLOW, ORANGE), card=(120, 50), eye=(0, 0, 0, pick(g, 11000, 18000, 19200, 19500)), go=pick(g, .3, 1), scaleA=2.9, thin=12, scaleB=9.6, swell=200, wavelength=6000, time=t, spice=.05, spark=PINK)
    u = b - 156.24
    base = dict(ripple=0, count=(260, 1500), card=(60, 25), wavelength=2600, fog=15000, mist=NIGHT, time=t)
    k = step(b, *[x for _, x in SMALL]) - 1
    if k < 0:
        g = n - (frame_at(156.24) - frame_at(155))
        return mass.cloth(s, Picture, NIGHT, a="words", b="words", paper=SEA[0], ink=SEA[1], on=on, eye=(0, pick(g, -.55, -1.0, -1.2), .1 * g, pick(g, 5200, 3000, 1900)), look=(0, 300 - 500 * g, 0), look2=(0, -9000), thin=12, scaleA=2.6, scaleB=2.6, swell=pick(g, 120, 200, 260), **base)
    name, start = SMALL[k]
    g = n - (frame_at(start) - frame_at(155))
    travel = -5200 * u
    if name == "by":  # and the weather to the horizon
        sea = mass.cloth(s, Picture, NIGHT, a="mono:10:.", b="mono:10:.", paper=ACID[0], ink=ACID[1], on=on, eye=(.1 + .02 * g, pick(g, -1.30, -1.32, -1.34), .16 - .05 * g, 5200), look=(0, -9000 - 500 * g, -300), look2=(0, -17000),
                         atA=(9e5, 0), atB=(9e5, 0), swell=pick(g, 700, 600, 560), chop=1.5, spice=.02, spark=PINK, **{**base, "wavelength": 4200, "fog": 26000, "count": (700, 1500)})
    else:
        view = [(0, -1.12, .06, 3400), (.35, -.8, -.14, 2600), (-.22, -.35, .1, 4200), (.1, -1.0, -.2, 2400), (-.2, -.6, .12, 3600)][k]
        colours = [SEA, SEA, TIDE, TIDE, ACID][k]
        sea = mass.cloth(s, Picture, NIGHT, a="mono:10:.", b="mono:10:.", paper=colours[0], ink=colours[1], on=on, bands=[5, 5, 5, 5, 3.4][k], eye=view, look=(0, travel - 420, -250), look2=(0, travel - 5000), atA=(9e5, 0), atB=(9e5, 0),
                         swell=[300, 240, 260, 300, 330][k], **base)
    # one clean little word, alone in it: how large, where, how tilted, its ink, the side it stands on
    size, x, y, turn, colour, side = [(.17, -60, 60, 0, YELLOW, ORANGE), (.44, 560, -210, .22, PINK, WINE), (.24, -760, 330, 0, YELLOW, NIGHT), (.70, 260, 30, -.20, RED, NIGHT), (.30, -640, -260, .12, W, BLUE), (.20, 420, 60, 0, PINK, WINE)][k]
    size *= pick(g, 1.25, 1.0)
    at = dict(scale=size, pos=(x, y + 14 * g), rot=turn)
    return s.over(sea, s.layers([solid(name, NIGHT, grow=26 / size, **at), stack(name, [side], step=(0, 5), n=int(26 * size) + 6, **at), solid(name, colour, **at)], ground=None))


# ---------------------------------------------------------------- not one of them is the last

def card(s, name, g):
    if name == "and":  # one link of a chain that runs through the frame
        x = pick(g, 1500, 900, 380, 60, 0)
        return s.layers([ink("and", [PINK, YELLOW], tile=(2560, 1e6, 0, 0), scroll=(x, 0))], ground=NIGHT)
    if name == "notone":  # NOT strikes ONE through
        return s.layers([ink("notone", [None if g < 2 else YELLOW, W if g < 4 else PINK], scale=.98)], ground=BLUE)
    if name == "ofthem":
        return s.layers([ink("ofthem", [LIME, BLUE] if g < 3 else [PINK, BLUE], scale=.97 + .012 * g)], ground=NIGHT)
    k = pick(g, 0, 0, 0, 60, 150, 260)
    return s.layers([ink("isthe", [None, RED], scale=.97, pos=(k, -k * .16)), ink("isthe", [W, None], scale=.97, pos=(-k, k * .16))], ground=NIGHT)


def cards(s, b, n):
    order = [("and", 158.0), ("notone", 158.49), ("ofthem", 158.98), ("isthe", 159.49)]
    k = step(b, *[t for _, t in order]) - 1
    g = n - (frame_at(order[k][1]) - frame_at(158))
    new = card(s, order[k][0], g)
    t = pick(g, .64, .86, 1)
    if t == 1:
        return new
    old = million(s, 157.99, 31) if k == 0 else card(s, order[k - 1][0], 5)
    return s.shader("flap", old=old, next=new, t=t, crack=W)


def letters(name, count):
    """The box of every letter of a drawing."""
    z = np.load(HERE / f"output-shapes/{name}.npz")
    boxes = []
    for k in range(count):
        y, x = np.where((z["sil"] < 0) & (z["cell"] == k))
        boxes.append((x.min() - 1280, y.min() - 720, x.max() - 1279, y.max() - 719, 1 << k))
    return sorted(boxes)  # from left to right


LETTERS = letters("last", 4)


def last(s, b, n):
    if b < 160.5:
        return s.shader("never", word="last", rays=.3 * n, run=pick(n, .35, .08, 0), ratio=.38, at=(1200, 0), one=[YELLOW, PINK, CYAN, LIME], two_=[PINK, W, BLUE, W], ground=NIGHT, ray=INDIGO)
    # the word cannot get past its end: after the last T comes another last T, and the word shrinks to make room
    g = n - 5
    tees = pick(g, 2, 3, 5, 7, 10, 14)
    las = pick(g, .60, .52, .44, .38, .33, .29) * 2480
    left = np.array([r_ ** (tees - 1 - i) for r_ in [pick(g, .8, .8, .84, .87, .90, .92)] for i in range(tees)])
    widths = [*(las * np.array([.31, .37, .32])), *(left / left.sum() * (2480 - las))]
    out, x = [], -1240
    for i, w in enumerate(widths):
        a, b_, c, d, bit = LETTERS[min(i, 3)]
        newest = i == len(widths) - 1
        colour = [PINK, YELLOW, PINK, YELLOW][i] if i < 4 else [CYAN, LIME, PINK, YELLOW][i % 4]
        tall = 1370 if not newest else 1440
        out.append(solid("last", W if newest else colour, cellBits=bit, pivot=((a + c) / 2, (b_ + d) / 2), pos=(x + w / 2, 0), stretch=((w - min(16, w * .12)) / (c - a), tall / (d - b_))))
        x += w
    return s.layers(out, ground=NIGHT)


# ---------------------------------------------------------------- the search

RING, GLASS = (750, -210), 356


def where(s, b, n):
    """The question mark leaves the question and goes looking through all the words with its own glass."""
    page = dict(bands=1, count=(60, 80), a="mono:10:.", b="mono:10:.", atA=(9e5, 0), atB=(9e5, 0), time=3.0, swell=1, card=(110, 46), look2=(0, 0))
    dark = mass.cloth(s, Picture, NIGHT, spice=[0, .03, .05, .08][step(b, 161.24, 161.49, 161.75)], spark=CYAN, paper=[NIGHT] * 5, ink=[BLUE] * 5, on=(YELLOW, NIGHT), **page)
    lit = mass.cloth(s, Picture, NIGHT, paper=[YELLOW] * 5, ink=[NIGHT] * 5, on=(YELLOW, NIGHT), **page)
    k = step(b, 161.49, 161.75)
    if k == 0:
        z = pick(n, 1.12, .97, 1.0)
        at = (RING[0] * z, RING[1] * z)
        words = [solid("whereis", NIGHT, grow=34, scale=z), ink("whereis", [CYAN, YELLOW], scale=z)]
        look = (-300 + 150 * n, 40 * n)
    else:
        g = n - (frame_at([161.49, 161.75][k - 1]) - frame_at(161))
        z = [1.0, 1.24][k - 1]
        at = [pick(g, (-700, -190), (-680, -170), (-60, 190)), pick(g, (760, -40), (905, 10))][k - 1]
        turn = [-.9, 1.3][k - 1] + .12 * g
        mark = dict(scale=z, pivot=RING, pos=at, rot=turn)
        words = [layer for c in (5, 10) for layer in (solid("whereis", NIGHT, grow=34 / z, cellBits=1 << c, **mark), solid("whereis", [PINK, W][k - 1], cellBits=1 << c, **mark))]
        look = at
    if k == 2 and g > 0:
        lit = s.layers([], ground=K)
    seen = s.shader("lens", src=dark, inside=lit, at=at, **{"from": look}, radius=(GLASS + 20) * z, zoom=2.6)
    return s.over(seen, s.layers(words, ground=None))


def nowhere(s, b, n):
    """The place where it should be: nothing. The letters swell until only that is left."""
    if b < 162.49:
        late = b >= 162.24
        page = s.layers([solid("nothere", NIGHT, grow=0, pos=(18, 20)), solid("nothere", YELLOW)], ground=PINK if late else NIGHT)
        return s.shader("hole", src=page, at=(905, 10), radius=pick(n, 500, 440, 440, 480, 440), dark=K)
    g = n - (frame_at(162.49) - frame_at(162))
    page = s.layers([], ground=YELLOW) if g > 3 else s.layers([solid("notthere", YELLOW, grow=pick(g, 0, 0, 10, 60))], ground=PINK if g < 2 else NIGHT)
    return s.shader("hole", src=page, at=(0, 0), radius=pick(g, 500, 440, 440, 440, 430, 400), dark=K)


SCENES = [(148, sleep), (150, no), (151, every), (151.49, say), (152, stop), (153, pile), (155, million), (158, cards), (160, last), (161, where), (162, nowhere)]
CUTS = [frame_at(b) for b, _ in SCENES[1:]]


def draw(s, f):
    b, scene = next((b, x) for b, x in reversed(SCENES) if s.beat >= b - 1e-9)
    return scene(s, s.beat, f - frame_at(b))
