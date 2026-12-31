"""The End, rough 1: frame_layers(f) is the picture at frame f, 24 fps, locked to the 135 BPM song (cut 2a).

Everything counts in beats from the first downbeat. Four beats are a bar.
    0  calm     16 endings   48 hello?   56 cannot stop   84 it thinks it stopped
  104  END/AND 120 NOW      128 the loud part, four steps of 16   192 the last one, or this one   208 and
"""
import json
from math import cos, pi, sin
from pathlib import Path
from random import Random

import shapes  # sets up the path to the Overload study
from film import K, W, exposed, hatch, ink, line, many, rays, rings, solid, stack

shapes.use(Path(__file__).parent)
FPS, FRAMES = 24, 2266
START, BEAT = 0.413, 60 / 135
RED, YELLOW, CYAN, PINK, ORANGE, GREEN, BLUE, LIME = "#FF2A1F", "#FFE100", "#00D5FF", "#FF1E8C", "#FF7A00", "#19E37A", "#1F5BFF", "#C8FF00"
PALETTES = [[PINK, YELLOW, CYAN], [ORANGE, BLUE, W], [LIME, PINK, W], [CYAN, RED, YELLOW], [YELLOW, BLUE, PINK], [RED, CYAN, W], [W, PINK, BLUE], [GREEN, ORANGE, W]]
BOX = {}


def beats(f):
    """Where the song is while frame f is on screen; a hit belongs to the frame during which it sounds."""
    return ((f + 1) / FPS - START) / BEAT - 1e-6


def since(p, event):
    """Whole frames since an event at a beat."""
    return int((p - event) * BEAT * FPS)


def full(d, zoom=1.0, w=2440, h=1330, **k):
    """A design as large as the frame allows. Lettering set by the engine already fills it."""
    if ":" in d:
        return dict(design=d, scale=zoom, **k)
    if d not in BOX:
        BOX[d] = json.loads((shapes.SHAPES / f"{d}.box").read_text())
    a, b, c, e = BOX[d]
    return dict(design=d, pivot=((a + c) / 2, (b + e) / 2), scale=zoom * min(w / (c - a), h / (e - b)), **k)


def put(look, d, *a, zoom=1.0, **k):
    at = full(d, zoom)
    at.pop("design")
    return look(d, *a, **{**at, **k})


# ---------------------------------------------------------------- small typed lines

SIZE = 84


def cursor(x, y, on=True, c=W):
    return [dict(look="flat", colours=[c], clipBox=(x + 0.36 * SIZE, y, 0.27 * SIZE, 0.52 * SIZE))] if on else []


def typed(words, letters, y=0, c=W, left=None):
    """The first letters of a line, and where the next one goes."""
    wide = 0.6 * SIZE * len(words)
    left = -wide / 2 if left is None else left
    end = left + 0.6 * SIZE * min(max(letters, 0), len(words))
    if letters <= 0:
        return [], end
    return [solid(f"mono:{SIZE}:{words}", c, pos=(left + wide / 2, y), clipBox=((left + end) / 2, y, (end - left) / 2 + 1, SIZE))], end


def log(p, lines, speed=0.75, left=-800, top=-90):
    """Lines typed under each other as (beat, words). The cursor waits after the last letter and blinks with the beat."""
    out, x, y = [], left, top
    for i, (when, words) in enumerate(lines):
        if p >= when:
            row, x = typed(words, 1 + int(since(p, when) * speed), top + i * 1.55 * SIZE, left=left)
            y = top + i * 1.55 * SIZE
            out += row
            typing = since(p, when) * speed < len(words)
    return out + cursor(x, y, p < lines[0][0] and p % 1 < 0.5 or p >= lines[0][0] and (typing or p % 1 < 0.5))


def calm(p):
    return log(p, [(1, "The end."), (6, "No, really. The end."), (11, "I mean it.")])


# ---------------------------------------------------------------- 16: a new ending on every beat

CARDS_1 = ["noir", "western", "fin", "tall", "silent", "ende", "kanji", "deco"]
CARDS_2 = ["owari", "horror", "konets", "fine", "vhs", "pixel", "comic", "metal"]
RUSH = ["tall", "noir", "op", "western", "fin", "horror", "kanji", "deco", "ende", "vhs", "fine", "owari", "silent", "konets", "metal", "tall"]
COUNT = {"western": 2, "owari": 2, "konets": 2, "cartoon": 2, "vhs": 2, "disco": 3, "psych": 2, "ransom": 4, "graffiti": 3, "comic": 3}


def sober(d, red):
    """A design in white, with its second colour in red or grey."""
    n = COUNT.get(d, 1)
    return [[RED if red and n == 1 and d == "fine" else W], [W, RED if red else "#4A4A4A"], None, None][n - 1] or [W, RED, K] if d == "comic" or n < 3 else None


def endings(p):
    b = int(p) - 16
    g = since(p, int(p))
    if b < 16:
        d = (CARDS_1 + CARDS_2)[b]
        colours, zoom = sober(d, b >= 8), 0.90 + 0.006 * g
        if g < 2 and b >= 4:
            return [put(line, d, W, w=5, off=4, n=[6, 3][g], gap=26, zoom=zoom)]
        return [put(ink, d, colours, zoom=zoom)]
    if b < 24:
        words = ["NO MORE", "WORDS", "AFTER", "THIS ONE", "THIS ONE", "OR", "THIS", "ONE"][b - 16]
        d = f"poster:anton:{words}"
        if b == 20:  # it waits, pleased with itself
            return [solid(d, W)] + cursor(1090, 560, g < 5, RED)
        return [solid(d, RED if b == 21 else W, scale=1 - 0.05 * max(0, 2 - g) / 2)]
    i = int((p - 40) * 2)
    g, d = since(p, 40 + i / 2), RUSH[i % 16]
    if g < 2:
        return [put(rings, d, [W, K], gap=[30, 20][g], hi=[90, 260][g], phase=0.3 * i, zoom=0.92)]
    return [put(ink, d, sober(d, True), zoom=0.92 + 0.012 * g)]


def hello(p):
    if p < 52:
        row, x = typed("hello?", since(p, 48.6) // 2 + (p >= 48.6))
    else:
        row, x = typed("is this thing on?", int(since(p, 52) * 0.8) + 1)
    return row + cursor(x, 0, p % 1 < 0.5)


# ---------------------------------------------------------------- 56: I LITERALLY CANNOT STOP

def singing(p):
    """Long rings that run out of the letters for as long as the voice holds its note."""
    b = p - 56
    words, begun = next((w, s) for w, s, e in [("I/LITERALLY", 0, 4), ("CANNOT", 4, 8), ("STOP", 8, 16), ("I CANNOT", 16, 20), ("STOP", 20, 24), ("STOOP", 24, 25), ("STOOOP", 25, 26),
                                               ("STOOOOP", 26, 27), ("STOOOOOOP", 27, 99)] if b < e)
    d = f"poster:{'slab' if words in ('STOP', 'CANNOT') else 'anton'}:{words}"
    t, pulse = b - begun, max(0, 1 - since(p, int(p)) / 5)
    colours = PALETTES[int(b // 2) % 8]
    field = [x for c in colours for x in (c, K)]
    sway = 14 * min(b, 24)
    at = dict(scale=0.60 + 0.045 * t + 0.035 * pulse if begun < 24 else 0.86 + 0.03 * pulse, wave=(sway * (0.3 + 0.1 * t), 1700, 0.6 * p, 0.3))
    reach = 60 + 300 * t if t < 4 else 1e5
    return [rings(d, field, gap=34, phase=-1.35 * p, lo=26, hi=reach, **at), solid(d, K, grow=26, **at), solid(d, W if int(p) % 2 else colours[0], **at)]


# ---------------------------------------------------------------- 84: it thinks it got out

def dream(p):
    if p < 91.5:
        return log(p, [(85, "I think it finally stopped.")], 0.6, top=0)
    if p < 100:
        row, x = typed("What a beautiful dream.", int(since(p, 92) * 0.6) + 1)
        glow = min(1, max(0, (p - 92.5) / 5))
        far = [rings("mono:84:What a beautiful dream.", ["#16306E", "#071230", "#3A1450", "#071230"], gap=64, phase=-0.32 * p, lo=50, alpha=glow, wave=(60, 1900, 0.35 * p, 0.4))]
        return far + [solid("mono:84:What a beautiful dream.", K, grow=48)] * (glow > 0) + row
    row, x = typed("(that was a lie)", int(since(p, 100.5) * 0.9) + 1)
    return (row if p >= 100.5 else []) + cursor(x if p >= 100.5 else -403, 0, p % 1 < 0.5)


# ---------------------------------------------------------------- 104: END / AND

def turning(p):
    """Only the first letter changes. The faster it goes, the more rows are stuck."""
    b = p - 104
    step = 1 if b < 8 else 0.5 if b < 12 else 0.25
    i = int(b / step + 1e-6)
    rows = 1 if b < 8 else [2, 3, 4, 6][int(b - 8)] if b < 12 else [8, 10, 12, 16][int(b - 12)]
    if rows == 1:
        g = since(p, 104 + i)
        if b >= 4 and g < 4:  # the letter melts into the other one
            a, c = ("AND", "END") if i % 2 == 0 else ("END", "AND")
            d = f"melt:poster:block:{a}>poster:block:{c}>{[0.2, 0.4, 0.6, 0.8][g]:.2f}"
        else:
            d = "poster:block:END" if i % 2 == 0 else "poster:block:AND"
        return [solid(d, W, clipBox=(440, 0, 850, 720)), solid(d, W if i % 2 == 0 else RED, clipBox=(-845, 0, 435, 720))]
    out, h = [], 1440 / rows
    for r in range(rows):
        d = "poster:block:END" if (i + r) % 2 == 0 else "poster:block:AND"
        at = dict(pos=(0, -720 + (r + 0.5) * h), stretch=(1, 0.94 / rows))
        y = at["pos"][1]
        out += [solid(d, W, clipBox=(440, y, 850, h / 2), **at), solid(d, W if (i + r) % 2 == 0 else RED, clipBox=(-845, y, 435, h / 2), **at)]
    return out


def now(p):
    i, u = int(p - 120), p % 1
    if u > 0.62:
        return []
    face = ["italic", "mono", "wide", "race", "slab", "block", "anton", "anton"][i]
    return [solid(f"poster:{face}:NOW", RED if i == 7 else W, scale=[0.10, 0.14, 0.2, 0.28, 0.4, 0.56, 0.78, 1.0][i] * (1 + 0.05 * u))]


# ---------------------------------------------------------------- 128: everything at once

LOUD = ["psych", "comic", "vhs", "ransom", "cartoon", "western", "graffiti", "disco", "op", "horror", "owari", "metal", "kanji", "deco", "konets", "fin",
        "fine", "pixel", "noir", "ende", "silent", "tall", "spiral"]


def loud_ink(d, palette, **k):
    n = COUNT.get(d, 1)
    colours = (palette * 2)[:n]
    return put(ink, d, None if d in ("comic", "ransom", "graffiti", "disco") else colours, **k)


def card(i, g, step, **k):
    """One ending with an entrance of a few frames; i picks design, colours and entrance."""
    d, pal = LOUD[(i * 5) % len(LOUD)], PALETTES[(i * 3) % 8]
    a, b, c = pal
    at = {"zoom": 1.0 + 0.02 * g, **k}
    gap = put(solid, d, K, grow=18, **at)
    face = loud_ink(d, pal, **at)
    turn = i * 0.9
    kind = i % 5
    if kind == 0:
        return [put(rings, d, [a, K, b, K], gap=30, phase=-0.5 * g - i, lo=18, **at), gap, face]
    if kind == 1:
        return [put(stack, d, [a, K, b, K, c, K], step=(26 * cos(turn), 26 * sin(turn)), n=6 + 9 * g, **{**at, "zoom": 1.0}), gap, face] if d != "spiral" else [face]
    if kind == 2:
        return [put(rays, d, [a, K, b, K], count=44, phase=0.35 * g, region=2, **at), put(solid, d, K, grow=34, **at), face]
    if kind == 3 and g < 3:
        return [put(line, d, [a, b, c], w=11, off=-4 + 10 * g, n=4 + 3 * g, gap=26, **at)]
    return [put(rings, d, [b, K, a, K], gap=44, phase=0.4 * g, lo=18, hi=60 + 200 * g, **at), gap, face]


def shout(words, p, begun, c=W, ground=RED):
    """A plea that breaks through the noise."""
    g, d = since(p, begun), f"poster:anton:{words}"
    return [rings(d, [ground, K], gap=54, phase=-0.4 * g, lo=30, scale=0.80 + 0.012 * g), solid(d, K, grow=30, scale=0.80 + 0.012 * g), solid(d, c, scale=0.80 + 0.012 * g)]


def tiles(z, turn, seed=3, side=9):
    """A wall of endings seen from a distance; the camera pulls back and turns."""
    r, out = Random(seed), []
    for y in range(-side, side + 1):
        for x in range(-side, side + 1):
            d, pal = LOUD[r.randrange(len(LOUD) - 1)], PALETTES[r.randrange(8)]
            if (x, y) == (0, 0):
                d = "psych"
            u, v = x * 2560 * z, y * 1440 * z
            at = (u * cos(turn) - v * sin(turn), u * sin(turn) + v * cos(turn))
            if abs(at[0]) > 1280 + 1500 * z or abs(at[1]) > 720 + 1500 * z:
                continue
            out.append(loud_ink(d, pal, zoom=0.93 * z, pos=at, rot=turn))
    return sorted(out, key=lambda d: d["design"])


def tunnel(p, words, colours, begun, face="anton"):
    """The same words along a spiral that we fall into."""
    t = p - begun
    d = f"poster:{face}:{words}"
    at = dict(scale=0.5, stretch=(1, 0.42), tile=(1330, 330, 0, 0), polar=(6, 1330, 1, 0.9 * t + 0.05 * t * t), rot=0)
    return exposed(lambda s: [solid(d, colours, tileColour=1, twirl=(0, 0, 1500, 0.05 * t * t), **{**at, "polar": (6, 1330, 1, 0.9 * (t + s * 0.09) + 0.05 * t * t)})], 0.5, 6)


def loud(p):
    b = p - 128
    if b < 16:  # full colour, a new ending on every eighth
        for begun, words in ((7, "I'M/BEGGING"), (15, "SEND/HELP")):
            if begun <= b < begun + 1:
                return shout(words, p, 128 + begun)
        i = int(b * 2)
        return card(i, since(p, 128 + i / 2), 0.5)
    if b < 32:
        b -= 16
        if b < 4:  # twice as fast
            i = int(b * 4)
            return card(40 + i, since(p, 144 + i / 4), 0.25)
        if b < 8:  # AND AND AND
            i = int(b * 2)
            d, pal = "poster:block:AND", [*PALETTES[i % 8], RED]
            n = 3 + (i - 8) * 2
            h = 1440 / n
            return [solid(d, pal, stretch=(1, 0.94 / n), tile=(2560, h, 0, 0), scroll=(0, -h * 0.25 * since(p, 0)), shift=i, tileColour=1)]
        if b < 9:
            return shout("OR THIS/ONE", p, 152, W, PINK)
        if b < 15:  # back from one card to all of them
            t = (b - 9) / 6
            return tiles(2 ** (-3.2 * t ** 1.3), 0.35 * t * t)
        return shout("OR THIS", p, 159, W, BLUE)
    if b < 48:
        b -= 32
        if b < 5:
            return tunnel(p, "THE END", [PINK, YELLOW, CYAN, W], 160)
        if b < 6:
            return shout("PLEASE", p, 165, W, ORANGE)
        if b < 11:
            return tunnel(p, "AND", [LIME, W, BLUE, PINK, ORANGE], 163, "block")
        if b < 12:
            return shout("MAKE IT/STOP", p, 171, W, RED)
        i = int(b * 4)
        return card(80 + i, since(p, 160 + i / 4), 0.25)
    # 176: one long fall into the word until it is no longer a word
    t = (p - 176) / 16
    legs = ["noir", "tall", "psych", "ende", "psych"]
    where = min(t * 1.15, 0.999) * (len(legs) - 1)
    k = int(where)
    share = max(0, min(1, (where - k - 0.35) / 0.6))
    d = f"melt:{legs[k]}>{legs[k + 1]}>{round(share * 24) / 24:.3f}"
    zoom = 0.5 * 2 ** (3.6 * t ** 1.5)
    hot = [x for c in ([PINK, BLUE, CYAN], [ORANGE, PINK, YELLOW], [LIME, BLUE, PINK], [RED, CYAN, YELLOW])[int(t * 8) % 4] for x in (c, K)]
    at = dict(scale=zoom, rot=0.9 * t ** 2.2, wave=(30 + 330 * t * t, 1600 - 500 * t, 0.75 * (p - 176), 0.2), twirl=(0, 0, 1700, 1.5 * max(0, t - 0.5) ** 1.5 * 2.8))
    gap = 30 / zoom ** 0.75
    out = [rings(d, hot, gap=gap, phase=-(p - 176) * (1.2 + 2.2 * t), lo=0, **at), rings(d, [YELLOW, K, W, K], gap=gap, phase=(p - 176) * 1.6, hi=0, **at)]
    return out + ([solid(d, W, **at)] if t < 0.22 else [])


def last(p):
    if p < 205.6:
        return log(p, [(193, "Please let this be the last one."), (199, "Or this one."), (202.5, "Or this.")], 0.7)
    row, x = typed("and", since(p, 206.6) // 2 + 1, y=-90, left=-800)
    return (row if p >= 206.6 else []) + cursor(x if p >= 206.6 else -800, -90, p % 1 < 0.5)


SCENES = [(16, calm), (48, endings), (56, hello), (84, singing), (104, dream), (120, turning), (128, now), (192, loud), (1e9, last)]


def frame_layers(f):
    p = beats(f)
    return next(scene for end, scene in SCENES if p < end)(p)


def glow(f):
    p = beats(f)
    return 0.12 if p < 16 or 48 <= p < 56 or 84 <= p < 104 or p >= 192 else 0.045
