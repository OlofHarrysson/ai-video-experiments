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
from random import Random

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


# ---------------------------------------------------------------- the version number

AI = {0: 1.0, 11: 2.0, 17: 2.5, 22: 3.0, 27: 3.1, 28: 3.5, 31: 4.0, 32: 4.1, 33: 4.2, 34: 4.5, 35: 4.6, 36: 5.0, 37: 5.1, 38: 5.2, 39: 5.4, 40: 5.5, 41: 6.0,
      51: 7.0, 53: 7.5, 56: 8.0, 57: 8.6, 58: 9.5, 59: 11.0, 60: 13.2, 61: 16.0, 68: 17.0, 70: 17.5, 73: 18.4, 74: 19.1, 75: 19.8, 76: 20.0,
      79: 20.4, 80: 20.9, 81: 21.5, 82: 22.2, 83: 22.9, 84: 23.0, 86: 24.0, 88: 25.0, 90: 26.0, 96: 26.1, 98: 26.2, 101: 26.3, 104: 26.4, 107: 26.5, 112: 26.7, 115: 26.8,
      118: 27.0, 120: 27.7, 121: 28.8, 122: 30.0, 124: 31.0, 125: 33.0, 126: 36.0, 127: 40.0, 128: 45.0,
      138: 52.0, 139: 55.0, 140: 58.0, 141: 61.0, 143: 63.0, 144: 65.0, 145: 67.0, 146: 69.1, 147: 71.2, 148: 73.3, 149: 75.4, 150: 77.5, 151: 79.6, 152: 81.7, 153: 83.8, 154: 85.9,
      155: 87.1, 158: 88.4, 159: 90.2, 160: 92.9, 161: 95.9}
FOOT = 622


def version(f):
    """The version number. It starts right under the word, sinks to the foot of the frame and then nothing can move it from there."""
    y = 165 if f < 22 or f >= 155 else [440, 482, 530, 580][f - 22] if f < 26 else FOOT
    size = 60 if f < 22 or f >= 155 else min(60 + 2 * (f - 21), 70)
    words = f"AI {AI[max(t for t in AI if t <= f)]:.1f}"
    number = text(words, size=size, pos=(0, y))
    return [dict(look="flat", colours=[K], clipBox=(0, y - 2, 0.30 * size * len(words) + 24, 45)), number] if y == FOOT else [number]


# ---------------------------------------------------------------- NEW MODEL

def new_model(f):
    if f == 11:
        return [solid("nm-micr", W, scale=0.44)]
    if f == 17:
        return [solid("nm-badge", W, scale=0.56, pos=(0, -20))]
    if f < 22 or f == 27:
        return [solid("nm-calm", W, grow=[0, 0.5, 0, 0, 0.9, 0.3][f % 6], scale=0.70 + 0.003 * f)]
    if f < 27:
        return [ink("nm-draft", scale=0.60 + 0.04 * (f - 22), grow=(1.8,) if f % 2 else ())]
    if f < 31:
        s = 0.86 + 0.05 * (f - 28)
        return [[solid("nm-micr", W, scale=s)],
                [line("nm-micr", W, w=5, scale=s, n=3, gap=13)],
                [stack("nm-micr", [W, K, K], step=(0, 13), n=30, scale=s, pos=(0, -130))]][f - 28]
    if f < 34:
        rows = [(0,), (-160, 0, 160), (-480, -320, -160, 0, 160, 320, 480)][f - 31]
        return [solid("nm-wide", W, pos=(0, y), stretch=(0.93, 1.25)) for y in rows]
    if f == 34:
        return [ink("nm-inline", scale=1.02)]
    if f == 35:
        return [stack("nm-inline", [W], step=(-30, 0), n=60, scale=1.02, pos=(150, 0)),
                dict(look="hatch", colours=[K], A=(26, 0.42, UP, 0)),
                solid("nm-inline", K, grow=16, scale=1.02, pos=(150, 0)), ink("nm-inline", scale=1.02, pos=(150, 0))]
    if f < 38:
        g = f - 36
        return [stack("nm-badge", [W, K, W, K, W, K], step=(0, 11), n=[1, 26][g], per=2, scale=1.18, pos=(0, -100 * g))]
    if f < 41:  # the first colour in the film
        g = f - 38
        return [[ink("nm-modular", scale=1.12)],
                [line("nm-modular", W, w=7, n=3, off=-6, gap=-20, scale=1.12), ink("nm-modular", [None, RED], scale=1.12)],
                [rings("nm-modular", [W, K], gap=22, phase=0.2, hi=0, scale=1.12), ink("nm-modular", [None, RED], scale=1.12, grow=(0, 26))]][g]
    if f == 41:  # the red dot of the O grows into a sticker, and its points keep growing
        at = dict(scale=0.52, pos=(-272, 240), rot=0.2)
        return [ink("nm-modular", scale=1.12), solid("nm-star", K, grow=24, **at), ink("nm-burst", **at)]
    g = f - 42
    s = [1.0, 1.1, 1.24][g]
    points = [] if g == 0 else [rings("nm-star", [K, W, K, RED], gap=46 / s, phase=0, lo=0, hi=[0, 222, 900][g] / s, scale=s, pos=(-60 * s, 30))]
    return points + [ink("nm-burst", scale=s, pos=(-60 * s, 30))]


# ---------------------------------------------------------------- BILLIONS

FLOOR = 580


def bars(growth, faces, letter=lambda c, **k: solid("bi-bars", c, **k)):
    """Each letter is a bar of the chart; growth 0 is all low, 1 is the full chart, and the S may go on past it."""
    out = []
    for i in range(8):
        full = [0.20, 0.27, 0.32, 0.38, 0.46, 0.55, 0.68, 1.0][i]
        now = 0.16 / full * (1 - min(growth, 1)) + min(growth, 1)
        if i == 7 and growth > 1:
            now = growth
        out.append(letter(faces[i == 7], cellBits=1 << i, crop=(-1280, -720, 1280, 710), pivot=(0, 710), pos=(0, FLOOR), scale=0.86, stretch=(1.11, max(now, 0.05))))
    return out


REELS = [0, 351, 654, 979, 1288, 1607, 1912, 2235, 2560]


def reels(when, colours=None):
    """The slot machine at a moment in frames: the reels stop one after the other, the last one just before frame 76."""
    out = []
    for i in range(8):
        left = max(0, 74 + 0.26 * i - when)
        fall = -430 * left if left > 0.35 else 90 * left
        a, b = REELS[i] - 1280, REELS[i + 1] - 1280
        out.append(ink("bi-dollar", colours, clipBox=((a + b) / 2, 0, (b - a) / 2, 720), scroll=(0, fall), tile=(1e6, 1440, 0, 0)))
    return out


def chips(g):
    """The letters that came up on the reels rise on growing stacks of themselves, each at its own speed."""
    out = []
    for i, speed_ in enumerate((9, 5, 11, 6, 8, 12, 7, 10)):
        n = 1 + round(speed_ * (0.18, 0.42, 0.70, 1.0, 1.35)[g])
        out.append(stack("bi-dollar", [IVORY, K, GOLD, K, GREEN, K], step=(0, 30), n=2 * n, pos=(0, -13 * n),
                         crop=(REELS[i] - 1280, -330, REELS[i + 1] - 1280, 1e5)))
    return out


def lace(turn, colour, **k):
    """Banknote lace, turned, and always large enough to cover the frame."""
    return ink("or-guilloche", [colour], rot=turn, scale=cos(abs(turn)) + 16 / 9 * sin(abs(turn)) + 0.02, **k)


CELL = 160 / 3


def billions(f):
    b = f - 45
    if b < 6:
        whole = dict(stretch=(0.95, 0.97))
        return [[solid("bi-headline", GREEN, **whole), line("bi-headline", IVORY, w=16, off=-8, **whole), line("bi-headline", GOLD, w=7, off=-34, **whole)],
                [line("bi-headline", [IVORY, GREEN, GOLD, IVORY, GREEN, GOLD], w=9, off=-6, n=8, gap=-19, **whole)],
                [board("bi-headline", "#19E37A", "#06381F", **whole)]][b // 2]
    if b < 11:  # the ticker runs in, stops with the whole word in view and changes colour
        g, s = b - 6, 0.9
        x = [9, 4, 0, 0, 0][g] * CELL * s - 26
        return [board("bi-stencil-ticker", ["#19E37A", "#19E37A", GOLD, GOLD, IVORY][g], "#06381F", scale=s, pos=(x, 0)),
                *[board("bi-stencil-ticker", "#0E7A40", None, scale=s, pos=((4 * g * d + 6 * d) * CELL * s, y * CELL * s)) for y, d in ((-15, 1), (15, -1))]]
    if b < 17:  # the chart rises until the last letter goes through the roof
        g = b - 11
        if g < 4:
            return bars([0.0, 0.30, 0.66, 1.0][g], (GREEN, GOLD))
        engraved = lambda c, **k: hatch("bi-bars", c, gap=16, duty=0.55, region=1, relief=60, soft=40, **k)
        outline = lambda c, **k: line("bi-bars", c, w=9, **k)
        now = [1.62, 2.4][g - 4]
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
        lit, swapped = ink("bi-marquee", [IVORY, GOLD, GREEN]), ink("bi-marquee", [GOLD, GREEN, GOLD], grow=(3, 0.1, 0))
        beam = lambda turn: [rays("bi-marquee", ["#00803F", K, "#A87A10", K], count=56, phase=turn, centre=(0, 500), region=2), solid("bi-marquee", K, grow=30)]
        return [[lit], [swapped], beam(0) + [lit], beam(0.7) + [swapped], beam(1.4) + [lit]][g]
    if b < 34:
        g = b - 28
        if g < 3:
            return exposed(lambda t: reels(f + t), 0.55)
        flash = rings("bi-dollar", [IVORY, K, GOLD, K], gap=16, hi=[24, 40, 56][g - 3], lo=-200, phase=0.5 * (g - 3))
        return reels(f, [None, GREEN]) + [flash]
    if b < 39:
        return chips(b - 34)
    g = b - 39  # one block of letters, and the pile of money under it swings round and keeps growing
    angle, reach = 0.86 + 0.30 * g, [9, 11, 15, 22, 32, 50][g]
    return [stack("bi-block", [IVORY, K, GREEN, K, GOLD, K], step=(34 * cos(angle), 34 * sin(angle)), n=reach, scale=0.92 + 0.03 * g, pos=(0, -52 - 14 * g))]


# ---------------------------------------------------------------- NEXT

X_OF = {"nx-speed": (4, 5), "nx-pixel": (2,), "nx-bubble": (1,), "nx-arrows": (2,)}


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


VERSIONS = [("nx-speed", LIME), ("nx-arrows", W), ("nx-bubble", BLUE), ("nx-pixel", LIME), ("nx-speed", W), ("nx-arrows", LIME), ("nx-bubble", W), ("nx-pixel", BLUE)]


def releases(n, top=-690, foot=590):
    """n versions of NEXT in a list; the newest is at the foot and squeezes the others."""
    out, h = [], (foot - top) / n
    for i in range(n):
        d, c = VERSIONS[i % len(VERSIONS)]
        out.append(red_x(d, c, **fit(d, 2440, 0.88 * h, y=top + (i + 0.5) * h)))
    return out


def next_word(f):
    b = f - 90
    if b < 6:  # the X of NEXT crosses out everything the last bar was about
        behind = [None, ink("bi-engrave", [IVORY, GREEN]), ink("bi-dollar", [GOLD, DEEP]), ink("bi-prisma"), ink("bi-marquee", [IVORY, GOLD, GREEN]), ink("bi-block", [IVORY, GREEN])][b]
        striped = lambda c, phase: rings("nx-giantx", c, gap=19, hi=0, phase=phase)
        face = [giant(), giant(), striped([K, W, K, RED], 0), striped([RED, W, RED, K], 0.5), giant(), giant()][b]
        return ([dict(behind, mask="nx-giantx", maskMode=2, maskGrow=24)] if behind else []) + [face]
    if b < 11:  # a fast NEXT, and an arrow that shoves it out of the frame
        g = b - 6
        if g == 0:
            return [stack("nx-speed", [LIME, K, BLUE, K], step=(-44, 0), n=40, scale=1.12, pos=(-40, 0)), speed()]
        if g == 1:
            return [stack("nx-speed", [LIME, K, BLUE, K], step=(-22, 0), n=8, scale=1.12, pos=(-40, 0)), speed(c=W)]
        if g == 2:
            return [stack("nx-stencil", [RED, K, W, K], step=(-40, 0), n=40, pos=(-560, 0)), *arrow(-560), speed(1690)]
        if g == 3:
            return arrow(0)
        return [ink("nx-stencil", [W, RED]), line("nx-stencil", [K, W, K, RED], w=15, off=-26, n=4, gap=-30)]
    if b < 17:
        g = b - 11
        if g < 3:
            return weights(g, "#F2F2F2")
        s = 1.0 + 0.05 * (g - 3)
        return weights(g, BLUE, BLUE) + [solid("nx-pixel", K, grow=22, scale=s, pos=(-60, 40)), ink("nx-pixel", [None, W, None], scale=s, pos=(-60, 40)), red_x("nx-pixel", LIME, scale=s, pos=(-60, 40))]
    if b < 28:  # one idea for eleven frames: old news shows through the new word, until its X swells and takes over
        g = b - 17
        field = rings("nx-bubble", [LIME, K, BLUE, K, NAVY if 5 <= g < 8 else W, K], gap=34, phase=0.3 * min(g + 1, 9), lo=10, hi=[180, 316, 1e5][min(g, 2)])
        window = lambda d, grow: [field, solid("nx-bubble", K, grow=grow + 10), d | dict(mask="nx-bubble", maskGrow=grow)]
        if g < 2:
            return [field, red_x("nx-bubble", [W, LIME][g])]
        if g < 5:
            return window(ink("bi-engrave", [W, GREEN]), [2, 12, 22][g - 2])
        if g < 8:
            return window(ink("nm-modular", [W, RED], scale=1.25), [2, 12, 22][g - 5])
        big = dict(scale=[1.0, 1.42, 2.1][g - 8], pivot=(305, 43), pos=(305 - 60 * (g - 8), 30))
        return [field, red_x("nx-bubble", BLUE)] + ([solid("whole:nx-bubble:1", K, grow=13, **big), solid("whole:nx-bubble:1", RED, **big)] if g > 8 else [])
    if b < 34:  # NEXT MODEL: six frames to read it
        g = b - 28
        return [lockup(g), lockup(g, W, LIME), lockup(g), lockup(g, W, LIME), lockup(g), lockup(g)][g]
    if b < 39:  # MODEL gives way to the next NEXT, and that one to the next
        g = b - 34
        return [lockup(6)[0], releases(2, -690, 640)[1]] if g == 0 else releases([3, 4, 6, 8][g - 1])
    g = b - 39  # still more of them, and the X that crosses it all out comes at us
    s = [1.0, 1.06, 1.15, 1.30, 1.55, 2.0][g]
    at = dict(scale=s, pivot=(197, 0), pos=(197 * (1 - g / 5), 0))
    return releases([9, 11, 13, 16, 20, 26][g], -720, 720) + [solid("nx-giantx", K, grow=22, **at), giant(**at)]


# ---------------------------------------------------------------- KEEP UP

ALL = [PINK, K, YELLOW, K, CYAN, K, ORANGE, K]
TILES = [YELLOW, PINK, CYAN, W, ORANGE, RED]
SHOUTS = [  # cards of the wall: design, background, inks. The first half are KEEP UPs and are drawn twice as often
    ("ku-metal", K, [W]), ("ku-metal", YELLOW, [K]), ("ku-metal", RED, [K]), ("ku-circus", K, None), ("ku-circus", CYAN, [K, W]), ("ku-circus", W, [RED, K]),
    ("ku-graffiti", K, None), ("ku-graffiti", K, [YELLOW, RED, W, BLUE]), ("ku-tall", K, [W]), ("ku-tall", PINK, [K]), ("ku-tall", YELLOW, [K]), ("ku-tall", K, [RED]),
    ("ku-script", K, None), ("ku-script", W, [RED, K]), ("ku-script", K, [CYAN, W]), ("ku-comic", K, [CYAN, PINK, W]), ("ku-comic", K, [W, RED, YELLOW]),
    ("ku-bulge", K, [W]), ("ku-bulge", RED, [K]), ("ku-y2k", K, None), ("ku-y2k", W, [K, K]), ("ku-ransom", K, None), ("ku-ransom", K, TILES[2:] + TILES[:2]),
    ("ku-spiral", K, None), ("ku-spiral", YELLOW, [K, RED]), ("ku-psych", K, None), ("ku-psych", CYAN, [K, RED]), ("ku-radiate", K, [W]), ("ku-radiate", K, [PINK]),
    ("nm-burst", K, None), ("nm-modular", K, None), ("nm-inline", BLUE, [W]), ("nm-badge", RED, [W]),
    ("bi-marquee", K, None), ("bi-headline", K, [GREEN]), ("bi-blackletter", K, None), ("bi-dollar", K, None), ("bi-fatface", GREEN, [IVORY, K, K]), ("bi-deco", K, None),
    ("nx-weave", K, None), ("nx-pixel", BLUE, [LIME, K, W]), ("nx-bubble", K, None), ("nx-arrows", K, None), ("nx-rave", K, None), ("nx-ribbon", K, None), ("nx-giantx", K, None)]
NEWS = [(f"nw-{name}", K, None) for name in ("justin", "again", "times", "unread", "billion", "replaces", "slept", "old", "update", "live", "later", "miss")]
BURST = [YELLOW, RED, CYAN]
SIDE = 37
NEXT_TO = {  # what comes into view first when the camera pulls back
    (0, -1): "nw-justin", (1, 0): "nw-unread", (0, 1): "nw-times", (-1, -1): "nw-billion", (-1, 1): "nw-slept", (-1, 0): "ku-graffiti", (1, -1): "ku-script", (1, 1): "ku-ransom"}


def pinned(seed=5):
    """A wall of SIDE by SIDE units filled with cards of one to five units, the comic card in the middle. A quarter of it is news."""
    r, middle = Random(seed), SIDE // 2
    out = [(middle, middle, 1, ("ku-comic", K, BURST))] + [(middle + x, middle + y, 1, (name, K, None)) for (x, y), name in NEXT_TO.items()]
    used = {(x, y): card[0] for x, y, _, card in out}
    free = {(x, y) for x in range(SIDE) for y in range(SIDE)} - set(used)
    for size, count in ((5, 3), (4, 6), (3, 20), (2, 120), (1, SIDE ** 2)):
        spots = sorted(free)
        r.shuffle(spots)
        for x, y in spots:
            block = {(x + i, y + j) for i in range(size) for j in range(size)}
            if count == 0 or not block <= free or max(abs(x + size / 2 - middle - 0.5), abs(y + size / 2 - middle - 0.5)) < 1.7 * size - 0.8:
                continue
            near = {used.get((x + i, y + j)) for i in range(-2, size + 2) for j in range(-2, size + 2)}
            dice = r.random()
            kind = NEWS if dice < 0.27 else SHOUTS[29:] if dice < 0.50 and size < 3 else SHOUTS[:29]
            card = r.choice([c for c in kind if c[0] not in near] or kind)
            out.append((x, y, size, card))
            used.update({b: card[0] for b in block})
            free -= block
            count -= 1
    return out


CARDS = pinned()


def wall(zoom):
    """The wall from a distance; the camera starts right in front of the comic card."""
    grounds, words = [], []
    for x, y, size, (design, ground, colours) in CARDS:
        at = [(x + size / 2 - SIDE / 2) * 2560 * zoom, (y + size / 2 - SIDE / 2) * 1440 * zoom]
        half = [1280 * zoom * (size - 0.03), 720 * zoom * (size - 0.03)]
        if abs(at[0]) > 1280 + half[0] or abs(at[1]) > 720 + half[1]:
            continue
        if ground != K:
            grounds.append(dict(look="flat", colours=[ground], clipBox=(*at, *half)))
        words.append(ink(design, colours, pos=tuple(at), scale=zoom * (size - 0.03), clipBox=(*at, *half)))
    return grounds + sorted(words, key=lambda d: d["design"])


def strip(d, line, top, foot, colours=None):
    """One line of a card, stretched to fill the frame from top to foot."""
    a, b = line
    return ink(d, colours, crop=(-1280, a, 1280, b), pivot=(0, (a + b) / 2), pos=(0, (top + foot) / 2), stretch=(1, (foot - top) / (b - a)))


def keep_up(f):
    k = f - 135
    if k < 3:
        s = dict(scale=0.97)
        return [[ink("ku-circus", **s)], [rings("ku-circus", [K, RED, RED, YELLOW, YELLOW], gap=15, hi=0, **s)], [ink("ku-circus", [RED, YELLOW], **s)]][k]
    if k < 6:  # NEW MODEL AGAIN, AGAIN, AGAIN; the version number keeps the foot of the frame for itself
        cuts = [[-720, -190, 520], [-720, -390, 70, 520], [-720, -540, -270, 0, 262, 520]][k - 3]
        return [strip("nw-again", (-720, -182) if i == 0 else (-104, 720), top, foot, [[YELLOW, YELLOW, ORANGE, PINK, RED][i]]) for i, (top, foot) in enumerate(zip(cuts, cuts[1:]))]
    if k < 8:
        g = k - 6
        return [ink("nw-miss", [[W, CYAN][g]], scale=[0.84, 0.88][g], pos=(0, -96), rot=[-0.03, 0.03][g])]
    if k < 11:
        return [ink("ku-comic", [[YELLOW, K, K], [YELLOW, RED, K], BURST][k - 8])]  # letters, sides, burst
    if k < 20:  # the camera pulls back from that card
        return wall(2 ** -[0.18, 0.48, 0.86, 1.30, 1.80, 2.40, 3.10, 3.95, 5.0][k - 11])
    if k < 28:  # the opening again, except that the version number is running away
        return [solid("ku-calm", W, scale=0.70, grow=[0, 0.5, 0, 0, 0.9, 0.3, 0, 0.5][k - 20])]
    t = k - 28  # one long fall into the word. Warm rings inside the letters and cold ones outside keep it readable, until nothing does
    width = [620, 690, 790, 960, 1290, 1720, 2140, 2380, 2480, 2560, 2640, 2740, 2880, 3150, 3700, 4700, 6500][t]
    word, own = ("ku-calm", 859) if t < 4 else ("melt:ku-calm:ku-tall:1.00", 2400) if t < 14 else (f"melt:ku-tall:ku-psych:{[0.55, 1, 1][t - 14]:.2f}", 2400)
    s = width / own
    gap = [26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 25, 24, 22, 20, 18, 16][t] / s
    sway = [0, 0, 0, 0, 0, 0, 0, 0, 14, 40, 84, 140, 200, 270, 280, 260, 200][t]
    k = dict(gap=gap, phase=0.7 - 0.27 * t, scale=s, rot=0.018 * max(0, t - 6) ** 1.3 * 0.6, wave=(sway, 1500 - 40 * t, 0.9 * t, 0))
    if t < 4:
        near = dict(lo=22 / s, hi=[80, 300, 760, 1e5][t] / s)
        return [rings(word, [[W, K], [W, K], [W, K, PINK, K], [W, K, PINK, K]][t], **k, **near), solid(word, W, scale=s)]
    if t < 14:
        cold = [PINK, K, BLUE, K] if t < 9 else [PINK, K, BLUE, K, CYAN, K] if t < 12 else ALL[:2] + ALL[4:]
        return [rings(word, cold, lo=0, **k), rings(word, [YELLOW, K, W, K], hi=0, **k)]
    return [rings(word, ALL, **k)]


def frame_layers(f):
    if f >= 180:
        return []
    picture = new_model(f) if f < 45 else billions(f) if f < 90 else next_word(f) if f < 135 else keep_up(f)
    counting = f < 41 or 51 <= f < 129 or 138 <= f < 163
    if not counting:
        return picture
    return tuple(moment + version(f) for moment in picture) if isinstance(picture, tuple) else picture + version(f)


def glow(f):
    """How much light spills around bright shapes: visible when a small word is alone, held back when the frame is full."""
    return 0.06 if f < 28 or 155 <= f < 163 else 0.035 if f < 42 else 0.018
