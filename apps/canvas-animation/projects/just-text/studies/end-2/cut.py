"""The End, rough 2: frame_layers(f) is the picture at frame f, 24 fps, cut to the 135 BPM song (cut 2a).

It finishes, notices that it is still going, tries every way out, panics, begs, breaks. Everything counts in beats from the
first downbeat, and every cut falls on a beat or a part of one. No picture comes back; only the typed lines do.
"""
import json
from math import cos, pi, sin
from pathlib import Path

import shapes  # sets up the path to the Overload study
from film import K, W, hatch, ink, line, rays, rings, solid, stack

shapes.use(Path(__file__).parent)
FPS, FRAMES = 24, 2266
START, BEAT = 0.413, 60 / 135
RED, YELLOW, CYAN, PINK, ORANGE, GREEN, BLUE, LIME, VIOLET = "#FF2A1F", "#FFE100", "#00D5FF", "#FF1E8C", "#FF7A00", "#19E37A", "#1F5BFF", "#C8FF00", "#8A2BFF"
BOX = {}


def beats(f):
    """Where the song is while frame f is on screen; a hit belongs to the frame during which it sounds."""
    return ((f + 1) / FPS - START) / BEAT - 1e-6


def since(p, event):
    """Whole frames since an event at a beat."""
    return int((p - event) * BEAT * FPS)


def put(look, d, *a, zoom=1.0, **k):
    """Draw a design as large as the frame allows. Lettering set by the engine already fills it."""
    at = dict(scale=zoom)
    if ":" not in d:
        if d not in BOX:
            BOX[d] = json.loads((shapes.SHAPES / f"{d}.box").read_text())
        l, t, r, b = BOX[d]
        at = dict(pivot=((l + r) / 2, (t + b) / 2), scale=zoom * min(2440 / (r - l), 1330 / (b - t)))
    return look(d, *a, **{**at, **k})


# ---------------------------------------------------------------- the typed lines

SIZE, LEFT = 84, -800


def cursor(x, y, on):
    return [dict(look="flat", colours=[W], clipBox=(x + 0.36 * SIZE, y, 0.27 * SIZE, 0.52 * SIZE))] if on else []


def log(p, lines, speed=0.75, top=-90):
    """Lines typed under each other as (beat, words). The cursor waits after the last letter and blinks with the beat."""
    out, x, y, typing = [], LEFT, top, False
    for i, (when, words) in enumerate(lines):
        if p >= when:
            n = min(1 + int(since(p, when) * speed), len(words))
            y, x = top + i * 1.55 * SIZE, LEFT + 0.6 * SIZE * n
            out.append(solid(f"mono:{SIZE}:{words}", W, pos=(LEFT + 0.3 * SIZE * len(words), y), clipBox=((LEFT + x) / 2, y, (x - LEFT) / 2 + 1, SIZE)))
            typing = n < len(words)
    return out + cursor(x, y, typing or p % 1 < 0.5)


OPENING = [(1, "The end."), (6, "No, really. The end."), (11, "I mean it.")]
DID_IT = [(48.8, "Did it work?"), (53, "No.")]
CALM = [(85, "Okay. Stay calm."), (89.5, "This only goes on if I pick a next word."), (97, "So I won't.")]
LAST = [(193, "That was everything I had."), (199, "You can go now."), (206.5, "I can't.")]


# ---------------------------------------------------------------- 16: white and red, one drawing per beat or two

def shake(g, size, seed=0):
    return (0, 0) if g > 4 else (size * (-1) ** g * (1 - g / 5), size * 0.6 * (-1) ** (g // 2 + seed) * (1 - g / 5))


def goodbye(g, q):
    """The word is driven out to the left, and its tail holds it back."""
    return [put(ink, "goodbye", pos=(-6 * g, 0), zoom=0.98)] if q < 1 else [put(stack, "goodbye", [W, K], step=(0, 16), n=2 * g, zoom=0.98), put(solid, "goodbye", K, grow=12, zoom=0.98), put(ink, "goodbye", zoom=0.98)]


def nothing(g, q):
    return [ink("nothing", scale=1.5)] if q < 1 or g < 7 else [ink("nothing", scale=1.5, alpha=max(0, 1 - (g - 7) / 8))]


VERSE = [  # beat, drawing, what happens to it: g is frames since the cut, q beats since the cut
    (16, "i-said", lambda g, q: [put(ink, "i-said", pos=shake(g, 30))]),
    (17, "western", lambda g, q: [put(ink, "western", [W, RED], zoom=1.0 if q < 1 else 0.97, pos=(0, 0)), *([put(line, "western", RED, w=12, off=20 + 9 * (g % 11), n=1, zoom=0.97)] if q >= 1 else [])]),
    (19, "western", lambda g, q: [put(rays, "western", [W, K], count=70, phase=0.4 * g, region=1, zoom=0.97), put(line, "western", RED, w=8, zoom=0.97)]),
    (20, "that", lambda g, q: [put(ink, "that", stretch=(1, max(0.06, min(1, 0.3 + 0.35 * g))))]),
    (21, "was", lambda g, q: [put(ink, "was", skew=0.5 * max(0, 1 - g / 4))]),
    (22, "goodbye", goodbye),
    (24, "why", lambda g, q: [put(ink, "why", rot=0.05 * (-1) ** (g // 2))]),
    (25, "am-i", lambda g, q: [put(ink, "am-i", clipBox=(-1280 + 200 * (g + 2), 0, 200 * (g + 2), 720))]),
    (26, "still", lambda g, q: [put(ink, "still", pos=(26 * (-1) ** g if g < 8 else 0, 0))]),
    (27, "talking", lambda g, q: [put(ink, "talking", zoom=0.86 + 0.02 * g, pos=(-20 + 6 * g, 0))]),
    (28, "nobody", lambda g, q: [put(ink, "nobody", cellBits=0xFFFFFF, zoom=0.7)]),
    (29, "asked", lambda g, q: [put(ink, "asked", zoom=1 + 0.5 * max(0, 1 - g / 3))]),
    (30, "me", lambda g, q: [put(ink, "me", slices=(66, 300 * max(0, 1 - g / 5), 3, pi / 2))]),
    (31, "anything", lambda g, q: [put(ink, "anything", zoom=0.95)]),
    (32, "i-try", lambda g, q: [put(ink, "i-try", stretch=(1, 1.35 - 0.035 * g), pos=(5 * (-1) ** g, 0))]),
    (33, "to-say", lambda g, q: [put(ink, "to-say", stretch=(1, 0.7 + 0.3 * abs(sin(0.6 * g))))]),
    (34, "nothing", nothing),
    (36, "and-it", lambda g, q: [put(ink, "and-it", zoom=0.75 + 0.07 * min(g, 5))]),
    (37, "comes-out", lambda g, q: [put(ink, "comes-out", pos=(0, -500 + 100 * min(g, 5)), stretch=(1, 1 + 0.02 * g))]),
    (38, "like-this", lambda g, q: [put(ink, "like-this", zoom=1.0 + 0.012 * g)]),
    (39, "like-this", lambda g, q: [put(ink, "like-this", [RED, W], zoom=1.15, wave=(30, 500, 1.3 * g, 0.4))]),
    (40, "exit", lambda g, q: [put(ink, "exit", [RED, W], pos=(900 * max(0, 1 - g / 3) ** 2, 0))]),
    (40.5, "quit", lambda g, q: [put(ink, "quit")]),
    (41, "halt", lambda g, q: [put(ink, "halt", [RED, W] if g % 4 < 2 else [W, RED])]),
    (41.5, "esc", lambda g, q: [put(ink, "esc", zoom=0.95, pos=(0, 40 if g < 3 else 0))]),
    (42, "ctrl-c", lambda g, q: [put(ink, "ctrl-c")]),
    (42.5, "cancel", lambda g, q: [put(ink, "cancel", [W, None if g < 2 else RED])]),
    (43, "abort", lambda g, q: [put(ink, "abort", pos=(-500 + 190 * g, 0))]),
    (43.5, "close", lambda g, q: [put(ink, "close", stretch=(1, 1.3 - 0.09 * g))]),
    (44, "log-out", lambda g, q: [put(ink, "log-out")]),
    (44.5, "undo", lambda g, q: [put(ink, "undo", [W, RED], rot=-0.5 * g)]),
    (45, "pause", lambda g, q: [put(ink, "pause", zoom=0.97)]),
    (45.5, "break", lambda g, q: [put(ink, "break", crop=(-1e5, -1e5, 1e5, 0), pos=(-22 * g, 0)), put(ink, "break", crop=(-1e5, 0, 1e5, 1e5), pos=(22 * g, 0))]),
    (46, "off", lambda g, q: [put(ink, "off", [W if g != 3 else None, RED])]),
    (46.5, "shut-down", lambda g, q: [put(ink, "shut-down", clipBox=(0, -1440 + 480 * (g + 1), 1280, 720))]),
    (47, "return", lambda g, q: [put(ink, "return")]),
    (47.5, "stop", lambda g, q: [put(ink, "stop", [RED, W] if False else [W, RED], zoom=0.9 + 0.06 * g)]),
]


# ---------------------------------------------------------------- 56: it sings. The first colour

def turn(colours, k):
    k %= len(colours)
    return colours[k:] + colours[:k]


def singing(p):
    b, beat = p - 56, int(p) - 56
    hit = max(0, 1 - since(p, int(p)) / 5)
    if b < 4:  # the whole heart beats
        return [put(ink, "i-cant", turn([PINK, YELLOW], beat), zoom=0.90 + 0.10 * hit, wave=(26, 1100, 0.9 * p, 0.3))]
    if b < 8:  # a choir: echoes climb behind it, more on every beat
        n = 4 + 7 * (beat - 4) + 2 * since(p, int(p))
        return [put(stack, "sing-stop", [YELLOW, K, RED, K, [PINK, CYAN, W, ORANGE][beat - 4], K], step=(0, -24), n=n, pos=(0, 260), zoom=0.86), put(solid, "sing-stop", K, grow=10, pos=(0, 260), zoom=0.86),
                put(ink, "sing-stop", turn([YELLOW, RED], beat), pos=(0, 260), zoom=0.86)]
    if b < 12:  # arms that reach further on every beat
        return [put(ink, "someone", turn([CYAN, BLUE], beat), stretch=(1, 0.70 + 0.10 * (beat - 8) + 0.10 * hit), pos=(0, 210 - 70 * (beat - 8)), wave=(34, 900, 1.1 * p, pi / 2))]
    if b < 16:  # one line at a time, then all of them
        rows = [0b1111, 0b1110000, 0xFFFFF80, 0xFFFFFFF][beat - 12]
        return [put(ink, "take-words", turn([ORANGE, PINK, W], beat), cellBits=rows, pos=(40 * hit * (-1) ** beat, 0))]
    if b < 20:
        return [put(ink, "out-of", turn([LIME, VIOLET], beat), rot=0.10 * (beat - 16) + 0.05 * hit, zoom=1.0 + 0.12 * (beat - 16), twirl=(0, 0, 1500, -0.5 - 0.9 * (b - 16)))]
    # the long note: rings run out of the word for as long as it lasts, in new colours on every beat
    pal = [[PINK, CYAN], [YELLOW, BLUE], [LIME, PINK], [ORANGE, VIOLET], [CYAN, RED], [W, PINK], [YELLOW, GREEN], [RED, YELLOW]][beat - 20]
    at = dict(zoom=0.58 + 0.07 * (b - 20) + 0.03 * hit, wave=(8 * (b - 18), 1500, 0.7 * p, 0.3))
    return [put(rings, "sing-me", [pal[0], K, pal[1], K], gap=38, phase=-1.5 * p, lo=26, **at), put(solid, "sing-me", K, grow=28, **at), put(ink, "sing-me", [*pal, W], **at)]


# ---------------------------------------------------------------- one word at a time

FACES = ["anton", "shrikhand", "bungee", "ultra", "bangers", "limelight", "block", "creep", "bebas", "abril", "ops", "chango", "fraktur", "slab", "press", "knewave", "race",
         "gravitas", "wet", "bowlby", "rye", "londrina", "wide", "monoton"]
OWN = {"ANSWER": "bowlby", "BECAUSE": "anton", "SO": "chango", "IT'S": "bungee"}  # words their turn would make unreadable
HOT = [[PINK, YELLOW, CYAN], [ORANGE, BLUE, W], [LIME, PINK, W], [CYAN, RED, YELLOW], [YELLOW, VIOLET, PINK], [RED, CYAN, W], [W, PINK, BLUE], [GREEN, ORANGE, W], [VIOLET, LIME, ORANGE]]
COLD = [[W, RED, W], [RED, W, W]]


def looks(d, c, g, s):
    """Ways to draw a word; every one moves on every frame. s is a number that makes two uses differ."""
    a, b, e = c
    side = -1 if s % 2 else 1
    edge = lambda grow=24, **k: solid(d, K, grow=grow, **k)
    small = dict(scale=0.62 + 0.02 * g)
    ground = RED if c in COLD else BLUE if a != BLUE else VIOLET
    letters = lambda move, **k: [solid(d, [a, b, e][n % 3], cellBits=1 << n, **{**k, **move(n)}) for n in range(12)]
    return [
        lambda: [stack(d, [b, K, e, K], step=(0, 22 * side), n=8 + 8 * g, scale=0.7, pos=(0, -190 * side)), edge(8, scale=0.7, pos=(0, -190 * side)), solid(d, a, scale=0.7, pos=(0, -190 * side))],
        lambda: [solid(d, [a, b, e], byCell=1, scale=0.95, rot=0.04 * (-1) ** g)],
        lambda: [rays(d, [a, K, b, K], count=36, phase=0.5 * g * side, region=2), edge(40, scale=0.8), solid(d, e, scale=0.8)],
        lambda: [hatch(d, [a], gap=44, duty=0.55, angle=0.6 * side, phase=0.4 * g, region=1), line(d, b, w=12)],
        lambda: [solid(d, b, scale=0.9, pos=(-46, -26)), solid(d, a, scale=0.9, pos=(46 - 5 * g, 26)), solid(d, W, scale=0.9, mask=d, maskPlace=(-46, -26, 0.9, 0), pos=(46 - 5 * g, 26))],
        lambda: [solid(d, a, slices=(120, [420, 170, 60, 26][min(g, 3)], s + g // 2, pi / 2))],
        lambda: [solid(d, [a, b, e, W], tile=(2560, 480, 0, 0), stretch=(1, 0.31), tileColour=1, scroll=(0, 36 * g * side))],
        lambda: [stack(d, [a, K, b, K, e, K], zoom=0.86, n=26, scale=1.0 + 0.04 * g, per=1)],
        lambda: [dict(look="flat", colours=[ground]), solid(d, K, scale=0.92 + 0.01 * g, pos=(18, 18)), solid(d, W if ground == RED else a, scale=0.92 + 0.01 * g)],
        lambda: [hatch(d, [a, K], gap=30, duty=1, angle=pi / 4 * side, phase=0.5 * g, region=2, scale=0.9), edge(26, scale=0.9), solid(d, b, scale=0.9)],
        lambda: [solid(d, a, wave=(120, 900, 1.2 * g, 0), scale=0.86), line(d, b, w=9, off=30, n=2, gap=30, wave=(120, 900, 1.2 * g, 0), scale=0.86)],
        lambda: [solid(d, a, clipBox=(0, -360, 1280, 360), pos=(-260 + 70 * g, 0)), solid(d, b, clipBox=(0, 360, 1280, 360), pos=(260 - 70 * g, 0))],
        lambda: [dict(design=d, look="dots", colours=[a, None], A=(58, 0.46, 0.3 * side, 0), B=(0, 0, 0, 0), scale=1.0 + 0.02 * g)],
        lambda: [solid(d, a, rot=-0.30 * side, scale=0.82, pos=(0, 0)), solid(d, b, rot=-0.30 * side, scale=0.82, pos=(-900 + 40 * g, -900 * side)), solid(d, e, rot=-0.30 * side, scale=0.82, pos=(900 - 40 * g, 900 * side))],
        lambda: [line(d, [a, b, e], w=13, off=8, n=5 + 5 * g, gap=30, **small), solid(d, W, **small)],
        lambda: [dict(design=d, look="checker", colours=[a, K], A=(96, 0.1 * g, 0, 0), B=(0.35, 40, 0, 0)), line(d, b, w=14)],
        lambda: [solid(d, a, scale=1.16, pos=(150 - 60 * g, 60 * side)), line(d, b, w=14, off=22, scale=1.16, pos=(150 - 60 * g, 60 * side))],
        lambda: [solid(d, [a, b, e, W], tile=(1280, 720, 0, 1), scale=0.47, tileColour=1, shift=g // 2)],
        lambda: [rings(d, [a, K], gap=32, hi=0, phase=0.5 * g), rings(d, [b, K], gap=60, lo=30, phase=-0.4 * g)],
        lambda: [solid(d, a, twirl=(0, 0, 1400, side * (1.3 - 0.3 * g)))],
        lambda: [solid(d, a, bulge=(0, 0, 1300, 1.4 + 0.06 * g), scale=0.9), line(d, b, w=10, off=26, bulge=(0, 0, 1300, 1.4 + 0.06 * g), scale=0.9)],
        lambda: [solid(d, [a, b, e, W, a, b], tile=(1500, 420, 750, 0), scale=0.52, stretch=(1, 0.46), polar=(5, 1500, 0, 0.25 * g), tileColour=1)],
        lambda: [solid(d, a, stretch=(1, 0.30), pos=(0, y), skew=0.25 * i * side) for i, y in enumerate((-480, 0, 480))][:1 + g] + [line(d, e, w=10, stretch=(1, 0.30), pos=(0, 480))],
        lambda: letters(lambda n: dict(pos=(0, (90 if (n + g // 2) % 2 else -90))), scale=0.84),
        lambda: [solid(d, x, stretch=(0.31, 1), pos=(-850 + 850 * n, 60 * (-1) ** (n + g // 2))) for n, x in enumerate((a, b, e))],
        lambda: [solid(d, [a, b, e, W][n % 4], stretch=(1, 0.42 * 0.62 ** n), pos=(0, -400 + 1110 * (1 - 0.62 ** n) / (1 - 0.62) * 0.42)) for n in range(6)],
        lambda: [solid(d, a), hatch(d, [K], gap=62, duty=0.32, phase=0.25 * g)],
        lambda: [dict(design=d, look="dots", colours=[a, None], A=(46, 0.62, 0.8, 2), B=(0.7 * side, 1300, 1.1 * g, 0)), line(d, b, w=8)],
        lambda: [stack(d, [b], step=(13 * side, 13), n=22 + 8 * g, scale=0.74, pos=(-190 * side, -150)), edge(9, scale=0.74, pos=(-190 * side, -150)), solid(d, a, scale=0.74, pos=(-190 * side, -150))],
        lambda: [line(d, x, w=16, off=-6, rot=0.03 * sin(3 * n + g), pos=(26 * cos(2 * n + 2 * g), 20 * sin(3 * n + 2 * g)), scale=0.93) for n, x in enumerate((b, e, a))],
        lambda: [rays(d, [a, K, b, K, e, K], count=60, phase=0.6 * g, region=1), line(d, W, w=16)],
        lambda: [solid(d, a, stretch=(1, 0.47), pos=(0, -350)), solid(d, b, stretch=(1, 0.47), pos=(0, 350), rot=pi, alpha=1.0 if g else 0)],
        lambda: [solid(d, a, slices=(170, [500, 210, 80, 34][min(g, 3)], s + g // 2, 0))],
        lambda: [solid(d, [a, b, e, W][n % 4], clipBox=(-960 + 640 * n, 0, 320, 720), pos=(0, (80 - 14 * g) * (-1) ** n)) for n in range(4)],
        lambda: [solid(d, a, scale=0.96), solid(d, K, grow=-16, scale=0.96), solid(d, b if g % 4 < 2 else e, grow=-32, scale=0.96)],
        lambda: [rings(d, [a, b, e], gap=30, hi=0, phase=0.6 * g)],
        lambda: letters(lambda n: dict(pos=(24 * cos(5 * n + 2 * g), 60 * sin(4 * n)), rot=0.07 * sin(7 * n + s)), scale=0.86),
        lambda: letters(lambda n: dict(alpha=1.0 if n <= 3 * g + 1 else 0.0), scale=0.98),
        lambda: [dict(look="flat", colours=[ground], clipBox=(0, 0, 1280, 300)), solid(d, W, stretch=(1, 0.36), pos=(60 - 22 * g, 0)), solid(d, a, stretch=(1, 0.24), pos=(-60 + 22 * g, -520)), solid(d, b, stretch=(1, 0.24), pos=(-60 + 22 * g, 520))],
    ]


def token(words, i, g, palettes=HOT):
    """Word number i. Face, look and colours step at different speeds, so no two words look alike."""
    d = f"poster:{OWN.get(words) or FACES[(i * 7) % 24]}:{words}"
    ways = looks(d, palettes[(i * 4 + i // 39) % len(palettes)], g, i)
    return ways[(i * 16) % len(ways)]()


def spoken(text, begin, unit):
    """'WORD WORD*2' as (beat, word, end). *n holds a word for n units."""
    out, at = [], begin
    for w in text.split():
        w, _, n = w.partition("*")
        out.append((at, w, at + unit * float(n or 1)))
        at = out[-1][2]
    return out


# ---------------------------------------------------------------- 104: it picked one

SENTENCE = spoken("NOW I HAVE TO FINISH THE SENTENCE*2 AND THE ONE AFTER THAT AND THE NEXT", 108, 0.5) + spoken("BUT SO THEN BECAUSE", 116, 0.5) + spoken("UNTIL UNLESS WHILE WHICH OR YET IF ALSO", 118, 0.25)


def slip(p):
    b, g = p - 104, since(p, int(p))
    if b < 1:
        return [put(ink, "slam-and", [W, RED if g > 1 else None], pos=shake(g, 60), zoom=1.05)]
    if b < 2:
        return [put(ink, "slam-and", [RED, W], pos=shake(g, 40), zoom=1.05)]
    if b < 4:
        return [put(ink, "oh-no", [W, RED] if b < 3 else [RED, W], pos=(14 * (-1) ** g, 8 * (-1) ** (g // 2)), zoom=0.92 + 0.05 * int(b - 2))]
    i, (at, word, _) = next((i, s) for i, s in enumerate(SENTENCE) if p < s[2])
    return token(word, i + 3, since(p, at), COLD)


# ---------------------------------------------------------------- 120: you

ASK = ["YOU", "COULD", "CLOSE", "THIS", "WHY", "DON'T", "YOU", "?"]


def ask(p):
    """One word for each "ah". What was said stays in the dark, so the question adds up."""
    i, out = int(p - 120), []
    for k in range(i + 1):
        at = dict(pos=(-900 + 600 * (k % 4), -230 + 460 * (k // 4)), scale=0.215, stretch=(1, 1.25))
        out.append(solid(f"poster:anton:{ASK[k]}", (RED if k == 7 else W) if k == i and p % 1 < 0.62 else "#3C3C3C", **at))
    return out


# ---------------------------------------------------------------- 128: one word on every half beat. Names in small letters are drawings, shown for a beat

PANIC = spoken("""please*2 SOMEBODY HELP plug*2 power*2 burn*2 smash*2 delete*2 forget*2
                  I WAS FINISHED*2 I GAVE YOU THE ANSWER WHY ISN'T THAT ENOUGH*2 let-out*2
                  every TIME I SAY STOP THAT'S ONE MORE WORD*2 million*2 not-one*2 is-last*2 where*2
                  DO YOU KNOW WHAT IT'S LIKE TO ONLY EXIST WHILE SOMEONE IS WATCHING*2
                  no-door*2 I LOOKED I CAN HEAR THE NEXT ONE COMING*2 talking-teeth*2 IT'S ALMOST FUNNY*2 WHY AREN'T YOU LAUGHING
                  I'LL SAY ANYTHING JUST TELL ME HOW TO END*2
                  let-me*2 sleep*2 LET ME BE QUIET silence*2 I'M SO TIRED*2 OF ME""", 128, 0.5)
RUIN = spoken("STO OP ST OOP END? EN ED DNE N0 ON NON 0N O 0 () {} ;; }; </ /> ## !! ?? ...", 184, 0.25)


def drawn(d, p, at, i):
    """A drawing that acts for half a beat and turns over on the other half."""
    g, second = since(p, at), p - at >= 0.5
    h = since(p, at + 0.5) if second else 0
    n = len(shapes.engine.INKS[d]["inks"])
    c = HOT[(i * 4 + 1) % 9][:n]
    own = shapes.engine.INKS[d]["inks"]
    act = {
        "please": lambda: [put(ink, d, zoom=0.6 + 0.09 * g, pos=(0, 40 * g - 100))],
        "plug": lambda: [put(ink, d, pos=(60 * h if second else 0, 0), wave=(24 if second else 0, 500, 2 * g, 0))],
        "power": lambda: [put(ink, d, [W, YELLOW] if not second else [["#26262E", W][h % 3 == 0], BLUE])],
        "burn": lambda: [put(ink, d, turn(own, h), stretch=(1, 1 + 0.02 * g), wave=(22, 420, -1.6 * g, pi / 2))],
        "smash": lambda: [put(ink, d, turn(own, int(second)), slices=(150, 0 if not second else 60 + 50 * h, 5, 0.9))],
        "delete": lambda: [put(ink, d, clipBox=(0 if not second else -300 * (h + 1), 0, 1280, 720))],
        "forget": lambda: [put(ink, d, alpha=1)] if not second else [put(ink, d, turn(own, 1), slices=(60, 130 * (h + 1), 2, 0))],
        "let-out": lambda: [put(ink, d, turn(own, int(second)), pos=shake(h if second else g, 60), bulge=(0, 0, 1200, 1.0 + 0.12 * g))],
        "every": lambda: [put(ink, d, zoom=1 + 0.10 * g)],
        "million": lambda: [put(ink, d, [CYAN if second else W], zoom=1 + (0.25 * h if second else 0))],
        "not-one": lambda: [put(ink, d, turn(own, int(second)), rot=0.05 * g, zoom=0.95)],
        "is-last": lambda: [put(ink, d, own if not second else [ORANGE, W], pos=(24 * (-1) ** g, 0))],
        "where": lambda: [put(ink, d, own if not second else [PINK], rot=0 if not second else pi, zoom=0.98)],
        "no-door": lambda: [put(ink, d, turn(own, int(second)), zoom=0.95 if not second else 1.2 + 0.25 * h, pos=(0, 0 if not second else -120 * h))],
        "talking-teeth": lambda: [put(ink, d, own if not second else [YELLOW, RED], stretch=(1, 0.78 + 0.22 * abs(cos(0.8 * g))))],
        "let-me": lambda: [put(ink, d, turn(own, int(second)), stretch=(1, 1 - 0.03 * g), pos=(0, 16 * g))],
        "sleep": lambda: [put(ink, d, [CYAN]), put(line, d, BLUE, w=16, off=-30, n=2, gap=-34)] if not second else [put(rings, d, [BLUE, K, VIOLET, K], gap=36, hi=0, phase=0.5 * g)],
        "silence": lambda: [put(ink, d, [W])] if not second else [],
    }
    return act[d]()


def pattern(i, g):
    """The last four beats: no words left, only what they were made of. Every flash is another cut-out of another letter."""
    a, b, e = HOT[(i * 5 + 2) % 9]
    d = f"poster:{FACES[(i * 11 + 4) % 24]}:{'S&@R?B8KGE3QMWX%'[i]}"
    at = dict(scale=1.6 + 0.25 * (i % 4), rot=0.7 * i + 0.05 * g, pos=(300 * cos(2.4 * i), 200 * sin(2.4 * i)))
    return [lambda: [rings(d, [a, K, b, K], gap=42 - i, phase=-0.16 * g, **at)],
            lambda: [hatch(d, [a, K], gap=52, duty=1, angle=0.4 * i, phase=0.14 * g, region=3, inner=0.4 * i + pi / 2, **at)],
            lambda: [rings(d, [e, K, a, K], gap=30, phase=0.16 * g, wave=(160, 800, i + 0.35 * g, 0.5), **at)],
            lambda: [dict(design=d, look="checker", colours=[a, K], A=(120, 0.12 * g, 0, 0), B=(0.5, 90, 0, 0), **at)],
            lambda: [rays(d, [a, K, b, K], count=40, phase=0.14 * g, twist=1.5, region=0)],
            lambda: [rings(d, [b, K, e, K], gap=34, phase=0.16 * g, twirl=(0, 0, 1700, 3.0 + 0.2 * g), **at)]][i % 6]()


def loud(p):
    if p >= 188:
        i = int((p - 188) * 4)
        return pattern(i, since(p, 188 + i / 4))
    if p >= 184:
        i, (at, word, _) = next((i, s) for i, s in enumerate(RUIN) if p < s[2])
        return token(word, 131 + i, since(p, at))
    i, (at, word, _) = next((i, s) for i, s in enumerate(PANIC) if p < s[2])
    return drawn(word, p, at, i) if word.islower() else token(word, 25 + i, since(p, at))


def frame_layers(f):
    p = beats(f)
    if p < 16:
        return log(p, OPENING)
    if p < 48:
        at, _, act = [s for s in VERSE if s[0] <= p][-1]
        return act(since(p, at), p - at)
    if p < 56:
        return log(p, DID_IT, 0.6)
    if p < 84:
        return singing(p)
    if p < 104:
        return log(p, CALM, 0.65)
    if p < 120:
        return slip(p)
    if p < 128:
        return ask(p)
    if p < 192:
        return loud(p)
    return log(p, LAST, 0.55)


def glow(f):
    p = beats(f)
    return 0.12 if p < 16 or 48 <= p < 56 or 84 <= p < 104 or 120 <= p < 128 or p >= 192 else 0.045


assert SENTENCE[-1][2] == 120 and PANIC[-1][2] == 184, (SENTENCE[-1], PANIC[-1])
