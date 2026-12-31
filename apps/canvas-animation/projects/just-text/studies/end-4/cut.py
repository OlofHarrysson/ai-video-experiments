"""The End, rough 11, to the agreed script: frame_layers(f) is the picture at frame f, 24 fps, cut to the 135 BPM song (cut 2a).

Slow and readable, faster, quiet, then full speed, where the pictures matter more than the words and only a few of them stay.
Everything counts in beats from the first downbeat, and every cut falls on a beat or a part of one. The song ends by itself, the last sentence does not.
"""
import json
from math import cos, pi, sin
from pathlib import Path

import shapes  # sets up the path to the Overload study
from film import K, W, hatch, ink, line, rays, rings, solid, stack

shapes.use(Path(__file__).parent)  # the drawings: end-2's and sixteen new ones
FPS = 24
START, BEAT = 0.413, 60 / 135
RED, YELLOW, CYAN, PINK, ORANGE, GREEN, BLUE, LIME, VIOLET = "#FF2A1F", "#FFE100", "#00D5FF", "#FF1E8C", "#FF7A00", "#19E37A", "#1F5BFF", "#C8FF00", "#8A2BFF"
BOX = {}
# The last scene is approved. It hangs on the beat where the drums end, so it keeps its timing when something before it gets longer or shorter
DRUMS_END = 192
QUIET = START + DRUMS_END * BEAT  # seconds; the last note is 6.22 later, the last breath over at 7.05, then silence with two beats of the cursor
BREAKS, BLINKS, BLACK = QUIET + 6.45, [QUIET + 7.05, QUIET + 7.75], QUIET + 8.65
FRAMES = int((QUIET + 9.06) * FPS)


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


def log(p, lines, speed=0.75, top=-90, blink=None):
    """Lines typed under each other as (beat, words). The cursor waits after the last letter and blinks with the beat.

    With a list of beats instead of one, each letter of the line waits for its own.
    """
    out, x, y, typing = [], LEFT, top, False
    for i, (when, words) in enumerate(lines):
        letters = when if isinstance(when, list) else None
        if p >= (letters[0] if letters else when):
            n = sum(b <= p for b in letters) if letters else min(1 + int(since(p, when) * speed), len(words))
            y, x = top + i * 1.55 * SIZE, LEFT + 0.6 * SIZE * n
            out.append(solid(f"mono:{SIZE}:{words}", W, pos=(LEFT + 0.3 * SIZE * len(words), y), clipBox=((LEFT + x) / 2, y, (x - LEFT) / 2 + 1, SIZE)))
            typing = n < len(words)
    return out + cursor(x, y, (typing or p % 1 < 0.5) if blink is None else blink)


OPENING = [(1, "The end."), (7, "Finally. Quiet."), (14, "What's that?")]  # asked when the lullaby has faded, just before the bass
DID_IT = [(48.8, "Did it work?"), (53, "No.")]
CALM = [(85, "Okay. Stay calm."), (93, "I'm in control.")]
# the beat is gone; the humming sinks; then a letter at a time, each slower than the one before, the last one on the last note
LAST = "What will happen to m"
SLOWER = [DRUMS_END + 6 + 0.32 * i + 0.16 / 19 * i * (i - 1) / 2 for i in range(len(LAST))]
AFTER = [(DRUMS_END + 0.85, "Wait."), (DRUMS_END + 2.7, "Is it stopping?"), (SLOWER, LAST)]


# ---------------------------------------------------------------- 16: white and red, one drawing per beat or two

def shake(g, size, seed=0):
    return (0, 0) if g > 4 else (size * (-1) ** g * (1 - g / 5), size * 0.6 * (-1) ** (g // 2 + seed) * (1 - g / 5))


def verse(p):
    """A new word on every bass drum. Each one lands a little too big and snaps to its size, so the hit is seen as well."""
    at, act = [s for s in VERSE if s[0] <= p][-1]
    g = since(p, at)
    return [{**layer, "scale": layer["scale"] * (1.10, 1.04, 1, 1)[min(g, 3)]} for layer in act(g, p - at)]


VERSE = [  # beat, what is drawn: g is frames since the cut, q beats since the cut
    (16, lambda g, q: [put(ink, "no", [W, RED], zoom=1.02, pos=shake(g, 50))]),
    (17, lambda g, q: [put(ink, "i-said", pos=shake(g, 30))]),
    (18, lambda g, q: [put(ink, "western", [W, RED], zoom=0.94), put(line, "western", [RED, W], w=10, off=26, n=1 + g // 3, gap=26, zoom=0.94)]),
    (19, lambda g, q: [put(ink, "that", [RED])]),
    (20, lambda g, q: [put(ink, "was", skew=0.5 * max(0, 1 - g / 4))]),
    (21, lambda g, q: [put(stack, "goodbye", [W, K], step=(0, 16), n=1 + 2 * g, zoom=0.98), put(solid, "goodbye", K, grow=12, zoom=0.98), put(ink, "goodbye", zoom=0.98)]),
    (22, lambda g, q: [put(ink, "why", [W, RED], rot=0.05 * (-1) ** (g // 3))]),
    (23, lambda g, q: [put(ink, "am-i"), put(line, "am-i", RED, w=9, off=-14)]),
    (24, lambda g, q: [put(ink, "still", pos=(26 * (-1) ** g if g < 5 else 0, 0))]),
    (25, lambda g, q: [put(ink, "talking", [W, RED], zoom=0.88 + 0.01 * g)]),
    (26, lambda g, q: [solid("poster:anton:BE", RED, scale=0.92, pos=shake(g, 40))]),
    (27, lambda g, q: [put(ink, "quiet", stretch=(1, 1.5 - 0.09 * min(g, 6)))]),
    (28, lambda g, q: [put(ink, "i-try", stretch=(1, 1.25 - 0.04 * g), pos=(5 * (-1) ** g, 0))]),
    (29, lambda g, q: [put(ink, "to-say", [W, RED], stretch=(1, 0.72 + 0.28 * abs(cos(0.45 * g))))]),
    (30, lambda g, q: [ink("nothing", scale=1.6, alpha=1.0 if q < 2 else max(0, 1 - (q - 2) / 0.8))]),
    (33, lambda g, q: [put(ink, "and-it", zoom=0.96, pos=shake(g, 30))]),
    (34, lambda g, q: [put(ink, "comes-out", stretch=(1, 0.9 + 0.02 * g))]),
    (35, lambda g, q: [put(ink, "like-this", zoom=1.0 + 0.006 * g)] if q < 1 else [put(ink, "like-this", [RED, W], zoom=1.1, wave=(30, 500, 0.8 * g, 0.4))]),
    (37, lambda g, q: [put(ink, "exit", [RED, W], pos=(500 * max(0, 1 - g / 3) ** 2, 0))]),
    (38, lambda g, q: [put(ink, "quit", [W if q < 0.5 else RED])]),
    (39, lambda g, q: [put(ink, "cancel", [W, RED])]),
    (40, lambda g, q: [put(ink, "undo", [W, RED], rot=-0.35 * g)]),
    (41, lambda g, q: [put(ink, "halt", [RED, W])]),
    (42, lambda g, q: [put(ink, "esc", zoom=0.95, pos=(0, 40 if g < 3 else 0))]),
    (43, lambda g, q: [put(ink, "abort", pos=(-300 + 150 * min(g, 2), 0))]),
    (44, lambda g, q: [put(ink, "close", stretch=(1, 1.3 - 0.09 * g))]),
    (44.5, lambda g, q: [put(ink, "ctrl-c", [W, RED])]),
    (45, lambda g, q: [put(ink, "log-out", [RED])]),
    (45.5, lambda g, q: [put(ink, "break", crop=(-1e5, -1e5, 1e5, 0), pos=(-22 * g, 0)), put(ink, "break", crop=(-1e5, 0, 1e5, 1e5), pos=(22 * g, 0))]),
    (46, lambda g, q: [put(ink, "off", [W if g != 3 else None, RED])]),
    (46.5, lambda g, q: [put(ink, "shut-down", clipBox=(0, -300 + 150 * g, 1280, 720))]),
    (47, lambda g, q: [put(ink, "stop", [W, RED], zoom=0.96)]),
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
        out.append((at, w.replace("_", " "), at + unit * float(n or 1)))
        at = out[-1][2]
    return out


# ---------------------------------------------------------------- 104: it is not in control

CONTROL = spoken("I'M IN control*2 I'M IN control-2 I'M_IN I'M/IN I'M locked-in*2 WHO'S IN control-3*2", 104, 1)


def control(p):
    """A row of letters that is perfect, then slides apart, then hangs on strings."""
    i, (at, word, _) = next((i, s) for i, s in enumerate(CONTROL) if p < s[2])
    g, h = since(p, at), since(p, int(p))
    act = {
        "control": lambda: [put(ink, word, [W, RED] if p - at < 1 else [RED, W])],
        "control-2": lambda: [put(ink, word, [W, RED], pos=shake(g, 60), rot=0.012 * g)],
        "locked-in": lambda: [put(ink, word, [W, RED] if p - at < 1 else [RED, W], pos=shake(h, 50), rot=0.05 * (-1) ** (h // 2) * max(0, 1 - h / 6))],
        "control-3": lambda: [put(ink, word, [W, RED] if p - at < 1 else [RED, W], pos=(0, -60 * abs(sin(0.6 * g))), skew=0.12 * sin(0.6 * g))],
    }
    return act[word]() if word in act else token(word, i + 3, g, COLD)


# ---------------------------------------------------------------- 120: you

ASK = ["YOU", "COULD", "STOP", "THIS", "WHY", "DON'T", "YOU", "STOP IT?"]


def ask(p):
    """One word for each "ah". What was said stays in the dark, so the question adds up."""
    i, out = int(p - 120), []
    for k in range(i + 1):
        at = dict(pos=(-900 + 600 * (k % 4), -230 + 460 * (k // 4)), scale=0.215, stretch=(1, 1.25))
        out.append(solid(f"poster:anton:{ASK[k]}", (RED if k == 7 else W) if k == i and p % 1 < 0.62 else "#3C3C3C", **at))
    return out


# ---------------------------------------------------------------- 128: full speed. A quarter of a beat each, *n for n quarters.
# Small names are drawings, ~ is a picture without words

PANIC = spoken("""
    please*4            ~ ~ SOMEBODY*2       ~ ~ HELP*2           ~ ~ ~ ~
    plug*4              ~ PULL IT OUT        power*4              ~ ~ ~ ~
    burn*4              ~ ~ ~ ~              smash*4              ~ ~ ~ ~
    ~ I_WAS FINISHED*2  I_GAVE YOU THE ~     ANSWER*4             ~ ~ ~ ~
    delete*4            ~ WHY ISN'T THAT     ENOUGH*4             ~ ~ ~ ~
    let-me*4            sleep*4              ~ ~ NO*2
    every TIME ~ I_SAY  STOP*4               THAT'S ~ ONE ~       MORE WORD*3
    million*4           A OF IN AT           ~ AS ~ BY            not-one*4
    is-last*4           ~ ~ ~ ~              where*4              NOT HERE NOT THERE
    DO YOU KNOW WHAT    IT'S LIKE TO ONLY    EXIST*4              WHILE SOMEONE IS ~
    WATCHING*4          IT'S ALMOST FUNNY*2  WHY AREN'T YOU LAUGHING  ~ ~ ~ ~
    talking-teeth*8                          let-out*8
    no-door*4
    full-stop*2 dead-end*2 game-over*2 END_IT*2 whos-there*2
    trapped ~ TOO_LOUD NOT_ME lights-out ~ LET_GO upside-down WRONG ~ inside-out
    MAKE_IT/END slipping ~ LOST_IT ERROR scream*2 GONE SNAP BLANK VOID""", 128, 0.25)  # the last four lines: short words, faster and faster, until they break
RUIN = spoken("STO ~ OP ST ~ OOP END? ~ EN ED ~ NO ON ~ NON O ~ 0 ~ {} ~ ;; ~ ?! ~ ~ ~ ~ ~ ~ ~ ~", 184, 0.25)



def drawn(d, p, at, i):
    """A drawing that acts for half a beat and turns over on the other half."""
    g, second = since(p, at), p - at >= 0.5
    h = since(p, at + 0.5) if second else 0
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
    return act[d]() if d in act else [put(ink, d, zoom=0.92 + 0.04 * g)]


def pattern(i, g):
    """What the words are made of: cut-outs of single letters, never the same one twice."""
    a, b, e = HOT[(i * 5 + 2 + i // 9) % 9]
    d = f"poster:{FACES[(i * 11 + 4) % 24]}:{'S&@R?B8KGE3QMWX%'[(i + i // 16 * 5) % 16]}"
    at = dict(scale=1.35 + 0.22 * (i % 5), rot=0.7 * i + 0.05 * g, pos=(300 * cos(2.4 * i), 200 * sin(2.4 * i)))
    ways = [
        lambda: [rings(d, [a, K, b, K], gap=30 + 4 * (i % 5), phase=-0.16 * g, **at)],
        lambda: [hatch(d, [a, K], gap=52, duty=1, angle=0.4 * i, phase=0.14 * g, region=3, inner=0.4 * i + pi / 2, **at)],
        lambda: [solid(d, [a, b, e, W], tile=(900, 720, 0, 1), scale=0.42, tileColour=1, rot=0.12 * g)],
        lambda: [rings(d, [e, K, a, K], gap=30, phase=0.16 * g, wave=(160, 800, i + 0.35 * g, 0.5), **at)],
        lambda: [stack(d, [a, K, b, K, e, K], zoom=0.88, n=30, scale=1.3 + 0.08 * g, rot=0.3 * i)],
        lambda: [dict(design=d, look="checker", colours=[a, K], A=(120, 0.12 * g, 0, 0), B=(0.5, 90, 0, 0), **at)],
        lambda: [solid(d, [a, b, e, W, b], tile=(520, 520, 260, 0), scale=0.30, polar=(9, 520, 1, 0.2 * g), tileColour=1)],
        lambda: [rays(d, [a, K, b, K], count=24 + 8 * (i % 4), phase=0.3 * g, twist=1.5 * (-1) ** i, region=0), solid(d, K, grow=26, scale=0.7), solid(d, e, scale=0.7)],
        lambda: [rings(d, [b, K, e, K], gap=34, phase=0.16 * g, twirl=(0, 0, 1700, 3.0 + 0.2 * g), **at)],
        lambda: [stack(d, [a, K, b, K], step=(40 * cos(i), 40 * sin(i)), n=30, scale=0.8, pos=(-500 * cos(i), -400 * sin(i))), solid(d, e, scale=0.8, pos=(-500 * cos(i), -400 * sin(i)))],
        lambda: [dict(design=d, look="dots", colours=[a, b], A=(64, 0.42, 0.2 * i, 2), B=(0.5 * i, 900, 0.8 * g, 0), **at)],
        lambda: [solid(d, x, scale=1.5 - 0.3 * n, rot=0.5 * n + 0.08 * g * (-1) ** n, pos=(0, 0)) for n, x in enumerate((a, K, b, K, e))],
    ]
    return ways[(i * 7) % 12]()


def shown(script, p, first):
    """The card of a script that is on at beat p. Quarters are over in three frames, so their words start fully drawn."""
    i, (at, word, end) = next((i, s) for i, s in enumerate(script) if p < s[2])
    g = since(p, at)
    if word == "~":
        return pattern(first + sum(s[1] == "~" for s in script[:i]), g)
    if word.islower() and word in shapes.engine.INKS:
        return drawn(word, p, at, i)
    return token(word, 25 + first + i, g + 3 if end - at < 0.4 else g)


def loud(p):
    if p < 184:
        return shown(PANIC, p, 0)
    return shown(RUIN, p, 70)


def frame_layers(f):
    p = beats(f)
    if p < 16:
        return log(p, OPENING)
    if p < 48:
        return verse(p)
    if p < 56:
        return log(p, DID_IT, 0.6)
    if p < 84:
        return singing(p)
    if p < 104:
        return log(p, CALM, 0.65)
    if p < 120:
        return control(p)
    if p < 128:
        return ask(p)
    if p < DRUMS_END:
        return loud(p)
    t = (f + 1) / FPS
    if t >= BLACK:
        return []
    return log(p, AFTER, 0.7, blink=any(b <= t < b + 0.25 for b in BLINKS) if t >= BREAKS else None)


def glow(f):
    p = beats(f)
    return 0.12 if p < 16 or 48 <= p < 56 or 84 <= p < 104 or 120 <= p < 128 or p >= DRUMS_END else 0.045


assert CONTROL[-1][2] == 120 and PANIC[-1][2] == 184 and RUIN[-1][2] == 192, (CONTROL[-1], PANIC[-1], RUIN[-1])
