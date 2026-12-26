"""The film as data: frame_layers(f) returns the stack of layers for frame f of 192 at 24 fps.

128 BPM: one bar is 45 frames, one eighth is 5.625. Each word has one bar and one idea.
  0-44    NEW MODEL  a calm word interrupted by newer versions of itself
  45-89   BILLIONS   money machinery, a new design on every eighth
  90-134  NEXT       every version cuts off the one before it, and nothing goes away
  135-179 KEEP UP    multiplies, gets one clear moment, then becomes pattern
  180-191 black
"""
import json
from math import pi
from pathlib import Path

SHAPES = Path(__file__).parent / "output-shapes"

FPS, FRAMES, BPM = 24, 192, 128
W, K = "#FFFFFF", "#000000"
IVORY, GOLD, GREEN, DEEP = "#FFF3D6", "#FFC02E", "#00C46A", "#00522C"
LIME, BLUE, NAVY, RED = "#C8FF00", "#1F5BFF", "#0C2A9E", "#FF2A1F"
YELLOW, PINK, CYAN, ORANGE = "#FFE100", "#FF1E8C", "#00D5FF", "#FF7A00"
UP = pi / 2


def many(c):
    return [c] if c is None or isinstance(c, str) else list(c)


def ink(d, colours=None, **k):
    return dict(design=d, look="ink", **({"colours": colours} if colours else {}), **k)


def solid(d, c, grow=0, **k):
    return dict(design=d, look="solid", colours=many(c), A=(grow, 0, 0, 0), **k)


def line(d, c, w=6, off=0, n=1, gap=20, **k):
    return dict(design=d, look="line", colours=many(c), A=(off, w, n, gap), **k)


def rings(d, c, gap=26, duty=1, phase=0, lo=-1e5, hi=1e5, bend=1, wob=0, wobsize=100, **k):
    return dict(design=d, look="rings", colours=many(c), A=(gap, duty, phase, bend), B=(lo, hi, wob, wobsize), **k)


def stack(d, c, step=(0, 0), zoom=1.0, n=24, centre=(0, 0), per=1, width=0, **k):
    return dict(design=d, look="stack", colours=many(c), A=(*step, zoom, n), B=(*centre, per, width), **k)


def hatch(d, c, gap=20, duty=0.5, angle=UP, phase=0, relief=0, soft=30, region=0, inner=0, **k):
    return dict(design=d, look="hatch", colours=many(c), A=(gap, duty, angle, phase), B=(relief, soft, region, inner), **k)


def board(d, on, off=None, cell=160 / 3, radius=0.44, **k):
    return dict(design=d, look="dots", colours=many(on) + [off], A=(cell, radius, 0, 0), **k)


def mosaic(d, cell=36, gap=4, colours=None, **k):
    return dict(design=d, look="mosaic", A=(cell, gap, 0, 0), **({"colours": colours} if colours else {}), **k)


def rays(d, c, count=48, duty=0.5, phase=0, twist=0, centre=(0, 0), region=1, **k):
    return dict(design=d, look="rays", colours=many(c), A=(count, duty, phase, twist), B=(*centre, region, 0), **k)


def flat(c, x=0, y=0, w=2560, h=1440, rot=0, **k):
    return dict(look="flat", colours=[c], clipBox=(x, y, w / 2, h / 2), clipRot=rot, **k)


def text(words, c=W, size=44, **k):
    return solid(f"text:IBMPlexMono-Regular.ttf:{size}:{words}", c, **k)


def fit(d, w=2500, h=1360, x=0, y=0):
    """Placement that stretches a word's own box to w by h around x, y."""
    a, b, c, e = json.loads((SHAPES / f"{d}.box").read_text())
    return dict(pivot=((a + c) / 2, (b + e) / 2), pos=(x, y), stretch=(w / (c - a), h / (e - b)))


def cells(grid, designs, look, zoom=1.0):
    """Split the frame into grid x grid cells, each holding one whole card. look(design, i, **placement) draws it."""
    out, n = [], len(designs)
    w, h, period = 2560 / grid, 1440 / grid, min(grid, 4)
    for j in range(period):
        for i in range(period):
            d = designs[(i + j * period + j) % n]
            tiled = dict(tile=(w * period, h * period, 0, 0)) if grid > 4 else {}
            x, y = (i + 0.5) * w - 1280, (j + 0.5) * h - 720
            if grid > 4:
                x, y = (i + 0.5 - period / 2) * w, (j + 0.5 - period / 2) * h
            out.append(look(d, i + j * period, scale=zoom / grid, pos=(x, y), crop=(-1280, -720, 1280, 720), **tiled))
    return out


# ---------------------------------------------------------------- NEW MODEL

VERSIONS = {0: "1.0", 11: "2.0", 17: "2.5", 21: "3.0", 27: "3.1", 28: "3.5", 31: "4.0", 32: "4.1", 33: "4.2", 34: "4.5",
            35: "4.6", 36: "5.0", 37: "5.1", 38: "5.2", 39: "5.4", 40: "5.5", 41: "6.0"}


def label(f, y):
    """The version number under the word; it is pushed down as the word grows."""
    return text(VERSIONS[max(t for t in VERSIONS if t <= f)], W, pos=(0, y))


def new_model(f):
    calm = solid("nm-calm", W, grow=[0, 0.5, 0, 0, 0.9, 0.3][f % 6], scale=0.70 + 0.003 * f)
    if f == 11:
        return [solid("nm-micr", W, scale=0.44), label(f, 148)]
    if f == 17:
        return [solid("nm-badge", W, scale=0.56, pos=(0, -20)), label(f, 148)]
    if f < 21 or f == 27:
        return [calm, label(f, 148)]
    if f < 27:
        s = 0.60 + 0.035 * (f - 21)
        layers = [ink("nm-draft", scale=s), label(f, 600 * s + 70)]
        if f in (23, 25):
            layers[0] = dict(layers[0], grow=(1.6,))
        if f in (24, 26):
            layers.append(line("nm-calm", W, w=2.5, scale=1.5))
        return layers
    if f < 31:
        s = 0.86 + 0.05 * (f - 28)
        return [[solid("nm-micr", W, scale=s), label(f, 250)],
                [line("nm-micr", W, w=5, scale=s, n=3, gap=13), label(f, 270)],
                [stack("nm-micr", [W, K, K], step=(0, 13), n=30, scale=s, pos=(0, -130)), label(f, 440)]][f - 28]
    if f < 34:
        g = f - 31
        rows = [(0,), (-160, 0, 160), (-480, -320, -160, 0, 160, 320, 480)][g]
        return [solid("nm-wide", W, pos=(0, y), stretch=(1, 1.25)) for y in rows] + [label(f, [190, 350, 645][g])]
    if f == 34:
        return [ink("nm-inline", scale=1.02), label(f, 580)]
    if f == 35:
        return [stack("nm-inline", [W], step=(-30, 0), n=60, scale=1.02, pos=(150, 0)),
                dict(look="hatch", colours=[K], A=(26, 0.42, UP, 0)),
                solid("nm-inline", K, grow=16, scale=1.02, pos=(150, 0)), ink("nm-inline", scale=1.02, pos=(150, 0)), label(f, 580)]
    if f < 38:
        g = f - 36
        return [stack("nm-badge", [W, K, W, K, W, K], step=(0, 11), n=[1, 26][g], per=2, scale=1.18, pos=(0, -100 * g)), label(f, [420, 520][g])]
    if f < 41:
        g = f - 38
        layers = [ink("nm-modular", scale=1.12)]
        if g == 1:
            layers = [line("nm-modular", W, w=7, n=3, off=-6, gap=-20, scale=1.12), ink("nm-modular", [None, RED], scale=1.12)]
        if g == 2:
            layers = [rings("nm-modular", [W, K], gap=22, phase=0.2, hi=0, scale=1.12),
                      ink("nm-modular", [None, RED], scale=1.12, grow=(0, 26))]
        return layers + [label(f, 590)]
    g = f - 41  # the red dot of the O grows into the sticker, the sticker into the next word
    if g == 0:
        return [ink("nm-modular", scale=1.12), ink("nm-burst", [None, RED], scale=0.52, pos=(-272, 240), rot=0.2), label(f, 590)]
    if g == 1:
        return [ink("nm-burst", scale=1.0, pos=(-60, 30))]
    if g == 2:
        return [stack("nm-burst", [W, K, RED, K], zoom=1.045, n=40, per=2, centre=(0, 40), scale=0.9)]
    return [ink("nm-burst", [None, RED], scale=2.1, rot=-0.15), solid("bi-headline", IVORY, mask="nm-burst", maskPlace=(0, 0, 1.25, 0))]


# ---------------------------------------------------------------- BILLIONS

def bars(growth, face, last, **k):
    """Each letter is a bar of the chart; growth goes from 0 (all low) to 1 (as drawn) and beyond."""
    out = []
    for i in range(8):
        full = [0.20, 0.27, 0.32, 0.38, 0.46, 0.55, 0.68, 1.0][i]
        now = 0.16 / full * (1 - growth) + growth
        out.append(solid("bi-bars", last if i == 7 else face, cellBits=1 << i, pivot=(0, 712), pos=(0, 712), stretch=(1, max(now, 0.05)), **k))
    return out


def reels(offsets, colours=None):
    edges = [0, 351, 654, 979, 1288, 1607, 1912, 2235, 2560]
    out = []
    for i, dy in enumerate(offsets):
        a, b = edges[i] - 1280, edges[i + 1] - 1280
        out.append(ink("bi-slot", colours, clipBox=((a + b) / 2, 0, (b - a) / 2, 720), scroll=(0, dy), tile=(1e6, 1440, 0, 0)))
    return out


def billions(f):
    b = f - 45
    if b < 6:
        return [[solid("bi-headline", GREEN), line("bi-headline", IVORY, w=16, off=-8), line("bi-headline", GOLD, w=7, off=-34)],
                [line("bi-headline", [IVORY, GREEN, GOLD, IVORY, GREEN, GOLD], w=9, off=-6, n=8, gap=-19)],
                [board("bi-headline", "#19E37A", "#06381F")]][b // 2]
    if b < 11:
        g = b - 6
        colour = ["#19E37A", "#19E37A", GOLD, GOLD, IVORY][g]
        shift = [12, 8, 4, 1, -1][g] * 160 / 3
        return [board("bi-stencil-ticker", colour, "#06381F", pos=(shift, 0)),
                *[board("bi-stencil-ticker", "#0E7A40", None, pos=((g * 4 * d + 6 * d) * 160 / 3, y * 160 / 3)) for y, d in ((-14, 1), (14, -1))]]
    if b < 17:
        g = b - 11
        if g < 4:
            return bars([0.0, 0.30, 0.66, 1.0][g], GREEN, GOLD)
        return [hatch("bi-bars", [IVORY], gap=15, duty=0.5, region=1, relief=60, soft=40, phase=0.5 * (g - 4)), line("bi-bars", [GREEN, GOLD], w=8, n=2, gap=20)]
    if b < 23:
        g = b - 17
        lace = lambda r, c=GREEN, s=1.0: ink("or-guilloche", [c], rot=r, scale=s)
        face = ink("bi-engrave", [IVORY, None])
        gap = solid("bi-engrave", K, grow=9)
        return [[ink("bi-engrave")],
                [lace(0.05), gap, face],
                [lace(0.10, GREEN, 1.12), gap, ink("bi-engrave", [GOLD, None])],
                [lace(0.15, GREEN, 1.24), gap, ink("bi-engrave", [GOLD, None])],
                [lace(0.20, GREEN, 1.4), lace(-0.20, DEEP, 1.4), gap, line("bi-engrave", IVORY, w=9, off=-4), line("bi-engrave", GOLD, w=5, off=-22)],
                [lace(0.25, GREEN, 1.6), lace(-0.25, DEEP, 1.6), gap, line("bi-engrave", IVORY, w=9, off=-4), line("bi-engrave", GOLD, w=5, off=-22)]][g]
    if b < 28:
        g = b - 23
        s = 1.05
        lit = ink("bi-marquee", [IVORY, GOLD, GREEN], scale=s)
        halo = lambda reach: rings("bi-marquee", [GREEN, K, GOLD, K], gap=28, lo=34, hi=reach, scale=s)
        return [[lit], [ink("bi-marquee", [GOLD, GREEN, GOLD], scale=s, grow=(3, 0.1, 0))], [halo(120), lit], [halo(290), lit],
                [ink("bi-marquee", [IVORY, GOLD, GREEN], scale=s, slices=(320, 420, 5, 0))]][g]
    if b < 34:
        g = b - 28
        spin = [[-500, 610, -380, 520, -640, 330, -450, 700], [-260, 320, -170, 280, -330, 150, -210, 380],
                [-90, 130, -60, 100, -120, 50, -80, 150], [0] * 8][min(g, 3)]
        if g < 4:
            return reels(spin)
        return reels(spin, [None, DEEP if g == 4 else GREEN]) + [rings("bi-slot", [IVORY, K, GOLD, K], gap=16, hi=40, lo=-200, phase=0.5 * (g - 4))]
    if b < 39:
        g = b - 34
        field = rings("bi-fatface", [GREEN, K, GOLD, K], gap=25, phase=0.36 - g * 0.5, lo=9, hi=[30, 90, 170, 280, 900][g])
        return [field, solid("bi-fatface", IVORY)]
    return [[ink("bi-block")],
            [stack("bi-block", [IVORY, K, GREEN, K, GOLD, K], step=(26, 30), n=40, per=1, pos=(-60, -60))],
            [ink("bi-zeros", [GOLD, IVORY, GREEN])],
            [ink("bi-zeros", [GREEN, IVORY, GOLD], scale=1.35, rot=0.25)],
            [ink("bi-deco")],
            [stack("bi-blackletter", [IVORY, K, GREEN, K], step=(-9, 12), n=36, per=2, scale=1.02, pos=(30, -40))]][b - 39]


# ---------------------------------------------------------------- NEXT

OLD = ["bi-headline", "nm-modular", "bi-slot", "nm-inline", "bi-fatface", "nm-burst", "bi-zeros", "bi-deco"]


def leftover(i, c=NAVY, w=8, **k):
    """An earlier word, still there behind the new one."""
    return line(OLD[i % len(OLD)], c, w=w, **k)


def cut(f, n, angle, picks, travel=0):
    """The frame as n strips, each strip a different version of the word."""
    out = []
    across = 1440 if angle == 0 else 2560
    size = across / n
    for i in range(n):
        d, colours = picks[(i * 5 + f) % len(picks)]
        c = (i + 0.5) * size - across / 2
        box = dict(clipBox=(0, c, 1280, size / 2)) if angle == 0 else dict(clipBox=(c, 0, size / 2, 720))
        slide = travel * (1 if i % 2 else -1)
        place = fit(d, x=slide if angle == 0 else 0, y=0 if angle == 0 else slide)
        out.append(ink(d, colours, **place, **box))
    return out


CUTS = [("nx-weave", None), ("bi-headline", [GREEN]), ("nx-pixel", None), ("nx-giantx", [LIME, RED]), ("nx-speed", [RED, W]),
        ("nm-inline", None), ("nx-arrows", None), ("nx-ribbon", [BLUE, W]), ("nx-rave", None), ("bi-fatface", [RED, LIME, BLUE]),
        ("nx-construct", None), ("nx-bubble", [BLUE, W, LIME, RED]), ("nm-modular", None)]


def next_word(f):
    b = f - 90
    if b < 4:
        x = ink("nx-giantx")
        behind = [None, ink("bi-engrave", [IVORY, GREEN]), ink("bi-slot", [GOLD, DEEP]), ink("bi-prisma")][b]
        face = [x, x, rings("nx-giantx", [RED, K, W, K], gap=19, hi=0, phase=0), rings("nx-giantx", [RED, W, RED, K], gap=19, hi=0, phase=0.5)][b]
        return ([dict(behind, mask="nx-giantx", maskMode=2, maskGrow=16)] if behind else []) + [face]
    if b < 7:
        g = b - 4
        x = line("nx-giantx", RED, w=9, off=-8, n=1)
        return [[leftover(0, DEEP), x, ink("nx-speed", pos=(-900, 0), stretch=(1.3, 1.0), scale=1.1)],
                [leftover(2, DEEP), x, solid("nx-speed", K, grow=14, pos=(-160, 0), scale=1.12), ink("nx-speed", pos=(-160, 0), scale=1.12)],
                [x, stack("nx-speed", [LIME, K, BLUE, K], step=(-44, 0), n=40, scale=1.12, pos=(-40, 0))]][g]
    if b < 10:
        g = b - 7
        echo = line("nx-speed", [LIME, BLUE], w=9, off=-3, n=2, gap=-24, scale=1.12, pos=(-40, 0))
        return [[echo, solid("nx-stencil", K, grow=16, pos=(-1150, 0)), ink("nx-stencil", pos=(-1150, 0))],
                [echo, solid("nx-stencil", K, grow=16, pos=(-380, 0)), ink("nx-stencil", pos=(-380, 0))],
                [ink("nx-stencil", [W, RED]), line("nx-stencil", [K, BLUE, K, LIME], w=15, off=-26, n=4, gap=-30)]][g]
    if b < 14:
        g = b - 10
        arrow = line("nx-stencil", RED, w=7, off=-4)
        return [[arrow, solid("nx-weave", K, grow=10, cellBits=-1, alpha=0), ink("nx-weave", [LIME, None, None], scale=1.05)],
                [ink("nx-weave", [LIME, BLUE, None], scale=1.05)],
                [ink("nx-weave", scale=1.05)],
                [line("nx-weave", [LIME, BLUE, RED, W], w=12, off=-40, n=7, gap=17, byCell=1, scale=1.05)]][g]
    if b < 17:
        g = b - 14
        return [[ink("nx-weights", [RED, W])],
                [ink("nx-weights", [RED, W], slices=(160, 620, 4, UP), tile=(2600, 1e6, 0, 0))],
                [ink("nx-weights", [BLUE, RED]), solid("nx-pixel", K, grow=16), ink("nx-pixel", [W, RED, None])]][g]
    if b < 19:
        g = b - 17
        return [[leftover(4, NAVY, 7), solid("nx-pixel", K, grow=20, scale=1.08), ink("nx-pixel", scale=1.08)],
                [mosaic("nx-weave", 80, 8, scale=1.05)]][g]
    if b < 22:
        g = b - 19
        old = ink("bi-engrave", [LIME, BLUE], mask="nx-bubble", maskGrow=-8)
        return [[rings("nx-bubble", [LIME, K, W, K, RED, K], gap=34, phase=0.3, lo=10, hi=180), solid("nx-bubble", BLUE)],
                [rings("nx-bubble", [LIME, K, W, K, RED, K], gap=34, phase=0.8, lo=10), solid("nx-bubble", BLUE)],
                [rings("nx-bubble", [RED, K, LIME, K, W, K], gap=34, phase=0.3, lo=10), old]][g]
    if b < 24:
        g = b - 22
        return [[leftover(5, RED, 6, scale=1.3), solid("nx-arrows", K, grow=16, scale=1.1), ink("nx-arrows", scale=1.1)],
                [stack("nx-arrows", [LIME, K, RED, K], step=(30, 0), n=50, scale=1.1, pos=(-120, 0))]][g]
    if b < 26:
        g = b - 24
        return [[leftover(6, NAVY, 7), solid("nx-ribbon", K, grow=14), ink("nx-ribbon")],
                [ink("nx-ribbon", [RED, W], **fit("nx-ribbon", 2560, 1440))]][g]
    if b < 29:
        g = b - 26
        return [[leftover(1, BLUE, 7, scale=1.2), ink("nx-construct", scale=1.0)],
                [leftover(1, BLUE, 7, scale=1.2), ink("nx-construct", [LIME, W, RED], scale=1.22, pos=(-120, 60))],
                [stack("nx-construct", [RED, K, W, K, LIME, K], zoom=0.955, n=36, centre=(-900, 620), scale=1.1)]][g]
    if b < 31:
        g = b - 29
        return [[leftover(0, NAVY, 8), solid("nx-rave", K, grow=14), ink("nx-rave", [BLUE, LIME]), line("nx-rave", W, w=7, off=18)],
                [rings("nx-rave", [BLUE, K, W, K], gap=17, lo=-200, phase=0)]][g]
    g = b - 31
    n = [2, 2, 3, 3, 4, 4, 6, 6, 8, 8, 11, 14, 18, 24][g]
    return cut(g // 2 * 3 if g < 10 else g * 2, n, g // 2 % 2, CUTS, travel=[20, 90, 40, 140, 60, 180, 80, 220, 120, 260, 200, 260, 300, 300][g])


# ---------------------------------------------------------------- KEEP UP

WALL = ["ku-circus", "ku-script", "ku-graffiti", "ku-psych", "ku-ransom", "ku-comic", "ku-y2k", "ku-tall"]
ALL = [PINK, K, YELLOW, K, CYAN, K, ORANGE, K]


def keep_up(f):
    k = f - 135
    if k < 3:
        return [[ink("ku-circus")],
                [rings("ku-circus", [YELLOW, RED, RED, K], gap=17, hi=0)],
                [stack("ku-circus", [RED, K, YELLOW, K], zoom=0.94, n=40), line("ku-circus", YELLOW, w=10, off=-22)]][k]
    if k < 5:
        g = k - 3
        return [[ink("ku-script")],
                [stack("ku-script", [RED, K, YELLOW, K], step=(-14, 16), n=40, per=1, pos=(60, -60))]][g]
    if k < 7:
        g = k - 5
        return [[ink("ku-graffiti", [CYAN, PINK, W, ORANGE])], [mosaic("ku-graffiti", 48, 5, [CYAN, PINK, W, ORANGE])]][g]
    if k < 9:
        g = k - 7
        return [[ink("ku-psych", scale=1.02)],
                [rings("ku-psych", [PINK, K, ORANGE, K], gap=24, phase=0.4, wob=14, wobsize=90), ink("ku-psych", [ORANGE, PINK])]][g]
    if k < 11:
        g = k - 9
        return [[ink("ku-ransom")], [ink("ku-ransom", [CYAN, YELLOW, RED, PINK, W, ORANGE], rot=pi)]][g]
    if k < 13:
        g = k - 11
        return [[ink("ku-comic", [YELLOW, K, RED])], [rays("ku-comic", [RED, K], count=64, duty=1, region=2, centre=(20, 230)), rays("ku-comic", [YELLOW, ORANGE], count=64, duty=1, centre=(20, 230))]][g]
    if k == 13:
        return [solid("ku-metal", RED, pos=(-16, 12)), solid("ku-metal", W)]
    if k == 14:
        return [rings("ku-y2k", [CYAN, K, W, K], gap=22, phase=0.4, lo=20, hi=400), ink("ku-y2k")]
    if k < 22:
        grid = [2, 2, 4, 4, 8, 16, 32][k - 15]
        step = k - 15
        return cells(grid, WALL[step % 3:] + WALL[:step % 3], lambda d, i, **p: ink(d, **p))
    if k < 27:  # the opening again, except that the version number is now racing
        g = k - 22
        return [solid("ku-calm", W, scale=0.70, grow=[0, 0.5, 0, 0.9, 0.3][g]), text(["87.1", "87.4", "87.9", "88.7", "89.9"][g], W, pos=(0, 148))]
    t = k - 27  # one long fall through the letters
    word = ["ku-calm"] * 4 + ["ku-tall"] * 2 + ["ku-circus"] * 2 + ["ku-psych"] * 2 + ["ku-graffiti"] * 2 + ["ku-metal"] * 2 + ["ku-circus"] * 4
    zoom = 0.72 * 1.12 ** t
    size = 1 if t < 4 else 0.62 if t < 12 else 0.8
    gap = [26] * 13 + [22, 18, 14, 11, 8]
    colours = [[W, K], [W, K], [W, K, PINK, K], [W, K, PINK, K], [W, K, PINK, K, YELLOW, K]][t] if t < 5 else ALL
    reach = [80, 300, 760, 1e5][min(t, 3)]
    s = zoom * size
    layers = [rings(word[t], colours, gap=gap[t] / s, phase=0.7 - t * 0.55, lo=22 / s if t < 4 else -1e5, hi=reach / s, scale=s, rot=0.02 * max(0, t - 4))]
    if t < 4:
        layers.append(solid(word[t], W, scale=s))
    return layers


def frame_layers(f):
    if f < 45:
        return new_model(f)
    if f < 90:
        return billions(f)
    if f < 135:
        return next_word(f)
    if f < 180:
        return keep_up(f)
    return []
