"""The film as data: frame_layers(f) returns the stack of layers for frame f of 192 at 24 fps.

128 BPM: one bar is 45 frames, an eighth note is 5.625 and a sixteenth 2.8. Three clocks run at once: the word
changes once a bar, the design once an eighth (a sixteenth in the last bar), its treatment every frame or two.
  0-44    NEW MODEL  a calm word interrupted by newer versions of itself
  45-89   BILLIONS   money machinery
  90-134  NEXT       each version pushes out the one before; its X is always red
  135-179 KEEP UP    multiplies, gets one clear moment, then becomes pattern
  180-191 black
"""
import json
from math import cos, pi, sin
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


def rays(d, c, count=48, duty=0.5, phase=0, twist=0, centre=(0, 0), region=1, **k):
    return dict(design=d, look="rays", colours=many(c), A=(count, duty, phase, twist), B=(*centre, region, 0), **k)


def text(words, c=W, size=60, **k):
    return solid(f"text:IBMPlexMono-Regular.ttf:{size}:{words}", c, **k)


def fit(d, w=2500, h=1360, x=0, y=0):
    """Placement that stretches a word's own box to w by h around x, y."""
    a, b, c, e = json.loads((SHAPES / f"{d}.box").read_text())
    return dict(pivot=((a + c) / 2, (b + e) / 2), pos=(x, y), stretch=(w / (c - a), h / (e - b)))


def exposed(stack_at, shutter=0.6, moments=40):
    """One frame as the average of many moments, for things that move fast."""
    return tuple(stack_at(i / moments * shutter) for i in range(moments))


def version(f, numbers, y):
    """The counter under the word: the newest number reached by frame f."""
    return text("AI " + numbers[max(t for t in numbers if t <= f)], pos=(0, y))


# ---------------------------------------------------------------- NEW MODEL

FIRST = {0: "1.0", 11: "2.0", 17: "2.5", 22: "3.0", 27: "3.1", 28: "3.5", 31: "4.0", 32: "4.1", 33: "4.2", 34: "4.5",
         35: "4.6", 36: "5.0", 37: "5.1", 38: "5.2", 39: "5.4", 40: "5.5", 41: "6.0"}


def new_model(f):
    number = lambda y: version(f, FIRST, y)
    if f == 11:
        return [solid("nm-micr", W, scale=0.44), number(165)]
    if f == 17:
        return [solid("nm-badge", W, scale=0.56, pos=(0, -20)), number(165)]
    if f < 22 or f == 27:
        return [solid("nm-calm", W, grow=[0, 0.5, 0, 0, 0.9, 0.3][f % 6], scale=0.70 + 0.003 * f), number(165)]
    if f < 27:
        s = 0.60 + 0.04 * (f - 22)
        return [ink("nm-draft", scale=s, grow=(1.8,) if f % 2 else ()), number(600 * s + 80)]
    if f < 31:
        s = 0.86 + 0.05 * (f - 28)
        return [[solid("nm-micr", W, scale=s), number(250)],
                [line("nm-micr", W, w=5, scale=s, n=3, gap=13), number(275)],
                [stack("nm-micr", [W, K, K], step=(0, 13), n=30, scale=s, pos=(0, -130)), number(450)]][f - 28]
    if f < 34:
        g = f - 31
        rows = [(0,), (-160, 0, 160), (-480, -320, -160, 0, 160, 320, 480)][g]
        return [solid("nm-wide", W, pos=(0, y), stretch=(1, 1.25)) for y in rows] + [number([200, 360, 650][g])]
    if f == 34:
        return [ink("nm-inline", scale=1.02), number(590)]
    if f == 35:
        return [stack("nm-inline", [W], step=(-30, 0), n=60, scale=1.02, pos=(150, 0)),
                dict(look="hatch", colours=[K], A=(26, 0.42, UP, 0)),
                solid("nm-inline", K, grow=16, scale=1.02, pos=(150, 0)), ink("nm-inline", scale=1.02, pos=(150, 0)), number(590)]
    if f < 38:
        g = f - 36
        return [stack("nm-badge", [W, K, W, K, W, K], step=(0, 11), n=[1, 26][g], per=2, scale=1.18, pos=(0, -100 * g)), number([430, 530][g])]
    if f < 41:  # the first colour in the film
        g = f - 38
        return [[ink("nm-modular", scale=1.12)],
                [line("nm-modular", W, w=7, n=3, off=-6, gap=-20, scale=1.12), ink("nm-modular", [None, RED], scale=1.12)],
                [rings("nm-modular", [W, K], gap=22, phase=0.2, hi=0, scale=1.12), ink("nm-modular", [None, RED], scale=1.12, grow=(0, 26))]][g] + [number(600)]
    if f == 41:  # the red dot of the O grows into a sticker, and its points keep growing
        return [ink("nm-modular", scale=1.12), ink("nm-burst", [None, RED], scale=0.52, pos=(-272, 240), rot=0.2), number(600)]
    g = f - 42
    s = [1.0, 1.1, 1.24][g]
    points = [] if g == 0 else [rings("nm-star", [K, W, K, RED], gap=46 / s, phase=0, lo=0, hi=[0, 230, 900][g] / s, scale=s, pos=(-60 * s, 30))]
    return points + [ink("nm-burst", scale=s, pos=(-60 * s, 30))]


# ---------------------------------------------------------------- BILLIONS

FLOOR = 660


def bars(growth, faces, letter=lambda c, **k: solid("bi-bars", c, **k)):
    """Each letter is a bar of the chart; growth 0 is all low, 1 is the full chart, and the S may go on past it."""
    out = []
    for i in range(8):
        full = [0.20, 0.27, 0.32, 0.38, 0.46, 0.55, 0.68, 1.0][i]
        now = 0.16 / full * (1 - min(growth, 1)) + min(growth, 1)
        if i == 7 and growth > 1:
            now = growth
        out.append(letter(faces[i == 7], cellBits=1 << i, crop=(-1280, -720, 1280, 710), pivot=(0, 710), pos=(0, FLOOR), scale=0.93, stretch=(1.03, max(now, 0.05))))
    return out


REELS = [0, 351, 654, 979, 1288, 1607, 1912, 2235, 2560]


def reels(when, colours=None):
    """The slot machine at a moment in frames: the reels stop one after the other, the last one just before frame 76."""
    out = []
    for i in range(8):
        left = max(0, 74 + 0.26 * i - when)
        fall = -430 * left if left > 0.35 else 90 * left
        a, b = REELS[i] - 1280, REELS[i + 1] - 1280
        out.append(ink("bi-slot", colours, clipBox=((a + b) / 2, 0, (b - a) / 2, 720), scroll=(0, fall), tile=(1e6, 1440, 0, 0)))
    return out


def lace(turn, colour, **k):
    """Banknote lace, turned, and always large enough to cover the frame."""
    return ink("or-guilloche", [colour], rot=turn, scale=cos(abs(turn)) + 16 / 9 * sin(abs(turn)) + 0.02, **k)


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
    if b < 17:  # the chart rises until the last letter goes through the roof
        g = b - 11
        if g < 4:
            return bars([0.0, 0.30, 0.66, 1.0][g], (GREEN, GOLD))
        engraved = lambda c, **k: hatch("bi-bars", c, gap=16, duty=0.55, region=1, relief=60, soft=40, **k)
        outline = lambda c, **k: line("bi-bars", c, w=9, **k)
        now = [1.45, 2.3][g - 4]
        return bars(now, (IVORY, GOLD), engraved) + bars(now, (GREEN, GOLD), outline)
    if b < 23:
        g = b - 17
        gap = solid("bi-engrave", K, grow=9)
        return [[ink("bi-engrave")],
                [lace(0.05, GREEN), gap, ink("bi-engrave", [IVORY, None])],
                [lace(0.09, GREEN), gap, ink("bi-engrave", [GOLD, None])],
                [lace(0.13, GREEN), gap, ink("bi-engrave", [GOLD, None])],
                [lace(0.17, GOLD), gap, ink("bi-engrave", [IVORY, None])],
                [lace(0.21, GOLD), gap, ink("bi-engrave", [IVORY, None])]][g]
    if b < 28:
        g = b - 23
        s = 1.05
        lit, swapped = ink("bi-marquee", [IVORY, GOLD, GREEN], scale=s), ink("bi-marquee", [GOLD, GREEN, GOLD], scale=s, grow=(3, 0.1, 0))
        halo = lambda reach, phase: rings("bi-marquee", [GREEN, K, GOLD, K], gap=28, lo=34, hi=reach, phase=phase, scale=s)
        return [[lit], [swapped], [halo(146, 0), lit], [halo(258, 0.5), swapped], [halo(600, 0), lit]][g]
    if b < 34:
        g = b - 28
        if g < 3:
            return exposed(lambda t: reels(f + t), 0.55)
        flash = rings("bi-slot", [IVORY, K, GOLD, K], gap=16, hi=[24, 40, 56][g - 3], lo=-200, phase=0.5 * (g - 3))
        return reels(f, [None, GREEN]) + [flash]
    if b < 39:
        g = b - 34
        return [rings("bi-fatface", [GREEN, K, GOLD, K], gap=25, phase=0.36 - g * 0.5, lo=9, hi=[34, 84, 134, 209, 309][g]), solid("bi-fatface", IVORY)]
    g = b - 39  # one block of letters, and the pile of money under it swings round and keeps growing
    angle, reach = 0.86 + 0.30 * g, [9, 11, 15, 22, 32, 50][g]
    return [stack("bi-block", [IVORY, K, GREEN, K, GOLD, K], step=(34 * cos(angle), 34 * sin(angle)), n=reach, scale=0.98 + 0.03 * g, pos=(0, -90 - 14 * g))]


# ---------------------------------------------------------------- NEXT

X_OF = {"nx-speed": (4, 5), "nx-pixel": (2,), "nx-bubble": (1,), "nx-construct": (2,), "nx-arrows": (2,)}


def red_x(d, c, look=solid, **k):
    """The word in one colour with its X in red."""
    return look(d, [RED if i in X_OF[d] else c for i in range(8)], byCell=1, **k)


def giant(face=(W, RED), **k):
    return ink("nx-giantx", list(face), **k)


def speed(x=-40, c=LIME, **k):
    return red_x("nx-speed", c, scale=1.12, pos=(x, 0), **k)


def arrow(x, c=(W, RED)):
    return [solid("nx-stencil", K, grow=16, pos=(x, 0)), ink("nx-stencil", list(c), pos=(x, 0))]


def weights(row, c, x_colour=RED):
    """Eight weights of the word as a list that scrolls upwards."""
    roll = dict(scroll=(0, -180 * row), tile=(1e6, 1440, 0, 0))
    return [solid("nx-weights", c, **roll), solid("nx-weights", x_colour, clipBox=(325, 0, 322, 720), **roll)]


def lockup(g, upper=LIME, lower=W, look=solid, **k):
    """NEXT over MODEL, one block that fills the frame and stays put."""
    s = 1 + 0.012 * g
    top = dict(scale=0.94 * s, pos=(-90 * s, -335 * s))
    bottom = dict(crop=(-1280, 36, 1280, 720), scale=1.10 * s, pos=(10 * s, -44 * s))
    return [red_x("nx-speed", upper, look, **top, **k), solid("nm-inline", K, grow=16, **bottom), look("nm-inline", lower, **bottom, **k)]


SECOND = {118: "27.0", 119: "27.5", 120: "28.0", 121: "28.4", 122: "29.1", 123: "30.0", 124: "31.0", 125: "33.0", 126: "36.0", 127: "40.0", 128: "45.0"}
OTHERS = [("nx-weave", None), ("nx-pixel", [LIME, BLUE, None]), ("nx-rave", None), ("nx-ribbon", [W, BLUE]), ("nx-arrows", [LIME, RED]),
          ("nm-modular", None), ("nx-construct", None), ("nx-bubble", [BLUE, W, LIME, None]), ("nx-giantx", None), ("nx-ribbon", None)]


def strips(n, seed, angle=0, keep=0, travel=0):
    """Bands of other versions of the words. keep leaves that share of the frame alone."""
    out = []
    across = 1440 if angle == 0 else 2560
    size = across / n
    for i in range(n):
        if (i * 7 + seed * 3) % 10 < 10 * keep:
            continue
        d, colours = OTHERS[(i * 7 + seed * 3) % len(OTHERS)]
        c = (i + 0.5) * size - across / 2
        box = dict(clipBox=(0, c, 1280, size / 2)) if angle == 0 else dict(clipBox=(c, 0, size / 2, 720))
        slide = travel * (1 if i % 2 else -1)
        out += [dict(look="flat", colours=[K], **box), ink(d, colours, **fit(d, x=slide if angle == 0 else 0, y=0 if angle == 0 else slide), **box)]
    return out


def next_word(f):
    b = f - 90
    if b < 6:  # the X of NEXT crosses out everything the last bar was about
        behind = [None, ink("bi-engrave", [IVORY, GREEN]), ink("bi-slot", [GOLD, DEEP]), ink("bi-prisma"), ink("bi-marquee", [IVORY, GOLD, GREEN]), ink("bi-block", [IVORY, GREEN])][b]
        striped = lambda c, phase: rings("nx-giantx", c, gap=19, hi=0, phase=phase)
        face = [giant(), giant(), striped([RED, K, W, K], 0), striped([RED, W, RED, K], 0.5), giant(), giant()][b]
        return ([dict(behind, mask="nx-giantx", maskMode=2, maskGrow=16)] if behind else []) + [face]
    if b < 11:  # a fast NEXT, and an arrow that shoves it out of the frame
        g = b - 6
        old = line("nx-giantx", RED, w=9, off=-8)
        if g == 0:
            return exposed(lambda t: [old, speed(-820 + 1100 * t)], 0.5)
        if g == 1:
            return [old, stack("nx-speed", [LIME, K, BLUE, K], step=(-44, 0), n=40, scale=1.12, pos=(-40, 0)), speed()]
        if g == 2:
            return exposed(lambda t: [speed(-40 + 2300 * t), *arrow(-2150 + 2300 * t)], 0.7, 96)
        if g == 3:
            return exposed(lambda t: arrow(-420 + 700 * t), 0.6)
        return [ink("nx-stencil", [W, RED]), line("nx-stencil", [K, W, K, RED], w=15, off=-26, n=4, gap=-30)]
    if b < 17:
        g = b - 11
        if g < 3:
            return weights(g, "#F2F2F2")
        s = 1.0 + 0.05 * (g - 3)
        return weights(g, BLUE, BLUE) + [solid("nx-pixel", K, grow=22, scale=s, pos=(-60, 40)), ink("nx-pixel", [None, W, None], scale=s, pos=(-60, 40)), red_x("nx-pixel", LIME, scale=s, pos=(-60, 40))]
    if b < 23:  # old news shows inside the new word
        g = b - 17
        field = lambda hi, phase: rings("nx-bubble", [LIME, K, BLUE, K, W, K], gap=34, phase=phase, lo=10, hi=hi)
        inside = lambda d, **k: [solid("nx-bubble", K), d | dict(mask="nx-bubble", maskGrow=-4, **k)]
        return [[field(180, 0.3), red_x("nx-bubble", W)],
                [field(316, 0.3), red_x("nx-bubble", LIME)],
                [field(1e5, 0.6)] + inside(ink("bi-engrave", [W, GREEN])),
                [field(1e5, 0.9)] + inside(ink("bi-engrave", [W, GREEN])),
                [field(1e5, 1.2)] + inside(ink("nm-modular", [W, RED], scale=1.25)),
                [field(1e5, 1.5), red_x("nx-bubble", BLUE)]][g]
    if b < 28:
        g = b - 23
        if g < 2:
            trail = stack("nx-arrows", [LIME, K, W, K], step=(30, 0), n=[9, 50][g], scale=1.1, pos=(-120 * g, 0))
            return [trail, solid("nx-arrows", K, grow=10, scale=1.1, pos=(-120 * g, 0)), red_x("nx-arrows", LIME, scale=1.1, pos=(-120 * g, 0))]
        s, at = [1.0, 1.10, 1.22][g - 2], [(-120, 60), (-60, 30), (0, 0)][g - 2]
        beams = ink("nx-construct", [None, None, W if g == 3 else LIME], scale=s, pos=at)
        return [beams, solid("nx-construct", K, grow=12, scale=s, pos=at), red_x("nx-construct", LIME if g == 3 else W, scale=s, pos=at)]
    if b < 39:  # NEXT MODEL: six frames to read it, then the other versions cut into it
        g = b - 28
        block = [lockup(g), lockup(g, W, LIME), lockup(g), lockup(g, W, LIME), lockup(g), lockup(g)][min(g, 5)]
        if g < 6:
            return block + [version(f, SECOND, 640)]
        n, keep, slide = [(6, 0.7, 0), (6, 0.6, 60), (9, 0.5, 90), (9, 0.4, 140), (12, 0.3, 200)][g - 6]
        return lockup(6, W if g % 2 else LIME, LIME if g % 2 else W) + strips(n, g, keep=keep, travel=slide)
    g = b - 39  # everything in shreds, and the X that crosses it out comes at us
    s = [1.0, 1.06, 1.15, 1.30, 1.55, 2.0][g]
    at = dict(scale=s, pivot=(197, 0), pos=(197 * (1 - g / 5), 0))
    return strips([8, 12, 16, 22, 28, 36][g], g, angle=g % 2, travel=[60, 120, 160, 200, 240, 280][g]) + [solid("nx-giantx", K, grow=22, **at), giant(**at)]


# ---------------------------------------------------------------- KEEP UP

ALL = [PINK, K, YELLOW, K, CYAN, K, ORANGE, K]
TILES = [YELLOW, PINK, CYAN, W, ORANGE, RED]
WALL = ["ku-metal", "ku-circus", "ku-graffiti", "ku-tall",
        "ku-script", "ku-comic", "ku-bulge", "ku-y2k",
        "ku-ransom", "ku-spiral", "ku-psych", "ku-radiate",
        "ku-tall", "ku-graffiti", "ku-metal", "ku-circus"]
THIRD = {155: "87.1", 158: "87.4", 159: "88.0", 160: "89.2", 161: "91.5", 162: "95.9"}


def wall(zoom):
    """An endless wall of cards seen from a distance; the comic card is the one in the middle."""
    w, h = 2560 * zoom, 1440 * zoom
    return [ink(d, scale=zoom * 0.97, pos=((i % 4 - 1.5) * w, (i // 4 - 1.5) * h), scroll=(0.5 * w, 0.5 * h), tile=(4 * w, 4 * h, 0, 0), crop=(-1280, -720, 1280, 720))
            for i, d in enumerate(WALL)]


def keep_up(f):
    k = f - 135
    if k < 3:
        return [[ink("ku-circus")], [rings("ku-circus", [YELLOW, YELLOW, RED, K], gap=17, hi=0)], [ink("ku-circus", [RED, YELLOW])]][k]
    if k < 6:
        g = k - 3
        n, colours, face = [(7, [YELLOW, K], None), (18, [RED, K, YELLOW, K], [YELLOW, RED]), (60, [RED, K, RED, K, YELLOW, K], None)][g]
        at = (30 + 25 * g, -30 - 25 * g)
        return [stack("ku-script", colours, step=(-14, 16), n=n, pos=at), solid("ku-script", K, grow=8, pos=at), ink("ku-script", face, pos=at)]
    if k < 8:
        g = k - 6
        return [[rings("ku-psych", [K, PINK, K, ORANGE], gap=24, lo=4, hi=124, wob=14, wobsize=90), ink("ku-psych", scale=1.02)],
                [rings("ku-psych", [PINK, K, ORANGE, K], gap=24, phase=0.4, wob=14, wobsize=90), ink("ku-psych", [ORANGE, PINK])]][g]
    if k < 11:
        g = k - 8
        return [ink("ku-ransom", TILES[2 * g:] + TILES[:2 * g])]
    if k < 13:
        g = k - 11
        return [[ink("ku-comic", [YELLOW, K, RED])],
                [rays("ku-comic", [RED, K], count=64, duty=1, region=2, centre=(20, 230)), rays("ku-comic", [YELLOW, ORANGE], count=64, duty=1, centre=(20, 230))]][g]
    if k < 20:  # the camera pulls back from that card
        return wall(2 ** -[0.42, 0.95, 1.5, 2.15, 2.95, 3.9, 5.0][k - 13])
    if k < 28:  # the opening again, except that the version number is running away
        return [solid("ku-calm", W, scale=0.70, grow=[0, 0.5, 0, 0, 0.9, 0.3, 0, 0.5][k - 20]), version(f, THIRD, 165)]
    t = k - 28  # one long fall into the word, which melts and catches fire on the way
    width = [620, 690, 790, 960, 1230, 1640, 2150, 2430, 2520, 2600, 2700, 2840, 3060, 3420, 4000, 4950, 6500][t]
    way = [0, 0, 0, 0, 0.35, 0.75, 1, 1, 1.2, 1.45, 1.7, 2, 2, 2.35, 2.7, 3, 3][t]
    steps = ["ku-calm", "ku-tall", "ku-circus", "ku-psych"]
    i = min(int(way), 2)
    word, own = ("ku-calm", 859) if t < 4 else (f"melt:{steps[i]}:{steps[i + 1]}:{way - i:.2f}", 2400)
    s = width / own
    gap = [26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 25, 24, 22, 20, 18, 16][t] / s
    colours = [[W, K], [W, K], [W, K, PINK, K], [W, K, PINK, K], [W, K, PINK, K, YELLOW, K]][t] if t < 5 else ALL
    near = dict(lo=22 / s, hi=[80, 300, 760, 1e5][t] / s) if t < 4 else {}
    out = [rings(word, colours, gap=gap, phase=0.7 - 0.27 * t, scale=s, rot=0.018 * max(0, t - 6) ** 1.3, wob=2.0 * max(0, t - 10) / s, wobsize=170 / s, **near)]
    if t < 4:
        out.append(solid(word, W, scale=s))
    return out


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


def glow(f):
    """How much light spills around bright shapes: visible when a small word is alone, held back when the frame is full."""
    return 0.06 if f < 28 or 155 <= f < 163 else 0.035 if f < 42 else 0.018
