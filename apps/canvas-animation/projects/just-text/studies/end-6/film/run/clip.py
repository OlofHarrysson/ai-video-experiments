"""Beats 170 to 184: thirty-nine posters, half a beat each and then a quarter.

The full stop is in every one of them, always as something else, and the eye can follow it: it goes once round the frame against the clock, comes in to the
middle at beat 179 and stays there, dead still, while the posters go on. When the last of them has fallen away it is still there, and becomes the full stop of
FULL STOP; and then the three dots of somebody who is still typing."""
from math import cos, pi, sin
from pathlib import Path

import shapes
from film import solid
from stage import frame_at as F

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
FIRST, LAST = F(170), F(184)

W, K, RED = "#FFFFFF", "#050009", "#FF2A1F"
BLUE, LEMON, LIME, PINK, CYAN, VIOLET, ORANGE, ICE = "#2010FF", "#FFE800", "#ACFF00", "#FF1EA8", "#00DCFF", "#6500CC", "#FF8A00", "#D3E6F4"
DOT = 62  # its radius when it has come to rest
STEP = 270  # from one dot to the next when it is three


def light(f):
    return dict(bloom=0.0, grain=0.012)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def card(s, n, name, inks, dot=None, to=None, z=None, rot=0.0, most=1.16, hop=(0, 0), **move):
    """A poster in five inks, turned and blown up round its dot. dot: x, y, radius, how long, lean. to: where the dot is to be on the screen; hop: how far it is
    from its place on the poster."""
    x, y, r, *form = dot or (0, 0, 0)
    tx, ty = to or (x, y)
    need = max((1280 + tx) / (1280 + x), (1280 - tx) / (1280 - x), (720 + ty) / (720 + y), (720 - ty) / (720 - y), 1.0) if to else 1.0
    z = z or pick(n, 1.07, 1.0)
    z = tuple(min(need, most) * v for v in (z if isinstance(z, tuple) else (z, z)))
    p = s.press(name, inks, pivot=(x, y), at=(tx - x, ty - y), zoom=z, rot=rot, **move)
    return s.ball(p, tx + hop[0], ty + hop[1], r * (1 if to else min(z)), *form) if r else p


# ------------------------------------------------------------------ half a beat each
def dead_end(s, n):
    return card(s, n, "dead-end", (VIOLET, W, RED, K, LEMON), (2, 104, 0), z=pick(n, 1.9, 1.16, 1.0, 1.0, 1.03, 1.08))


def game_over(s, n):
    """The first game of all. GAME is the upper bat, OVER the lower one, and it comes too late by the width of one square."""
    inks, late = (None, CYAN, None, None, None), pick(n, -210, -140, -70, 0, 0)
    p = s.over(s.layers([], ground=K), s.press("game-pong", inks, crop=(-1280, -720, 1280, 0), at=(0, pick(n, -24, 0))), s.press("game-pong", inks, crop=(-1280, 0, 1280, 720), at=(late, 0)))
    return s.ball(p, *pick(n, (921, -132, 90, .8, pi / 2), (983, 22, 90), (1045, 172, 90), (1118, 350, 90), (1196, 540, 90)))


def end_it(s, n):
    """Two fingers on a flame."""
    return card(s, n, "end-it", (K, W, LIME, LIME, PINK), (568, -318, pick(n, 96, 84, 90, 62, 34, 18), 1.12, pi / 2))


def whos_there(s, n):
    return card(s, n, "whos-there", (K, LEMON, PINK, BLUE, K), (274, -392, 122), bulge=(274, -200, 760, pick(n, .22, .02, 0, 0, .06, .16)))


def too_loud(s, n):
    a = pick(n, .30, .02, .24, .02, .20, .02)
    return card(s, n, "too-loud", (K, W, PINK, LEMON, CYAN), (-30, -311, 138 * (1 + a)), z=pick(n, 1.05, 1.0), bulge=(817, -311, 300, a), bulge2=(-547, 353, 300, a))


def not_me(s, n):
    """And then the two heads change places."""
    return card(s, n, "not-me", (K, W, CYAN, LEMON, VIOLET) if n < 3 else (W, K, CYAN, VIOLET, LEMON), (-501, -98, 106))


def lights_out(s, n):
    dark = "#1B0B40"
    return card(s, n, "lights-out", (VIOLET, LEMON, K, W, K) if n < 3 else (K, dark, K, dark, K), (-662, 524, 74, 1.25, 0) if n < 3 else (-662, 524, 74), z=pick(n, 1.07, 1.0, 1.0))


def upside_down(s, n):
    """A playing card is turned round, and says the same."""
    return s.card("upside-down", (K, W, K, ORANGE, BLUE), (134, 424, 100), pivot=(0, 0), rot=pi * pick(n, 0, 0, .46, 1.0, 1.0), zoom=pick(n, 1.05, 1.0, .60, 1.05, 1.0), rest=PINK)


# ------------------------------------------------------------------ a quarter each
def split(s, n):
    """Cut through letter, frame and full stop. What is on the other side is the opposite."""
    whole = [s.ball(s.press("split-half", (g, W, W, c, W)), -510, -190, 132) for g, c in ((BLUE, W), (W, BLUE))]
    return whole[0] if n < 1 else s.shader("halves", a=whole[0], b=whole[1], cut=-510., up=pick(n - 1, 96., 150.), gap=0., one=K)


def crack(s, n):
    """The head springs open. There is nothing in it."""
    name, dot = pick(n, ("crack", (-122, -394, 74)), ("crack-2", (-266, -408, 78)), ("crack-3", (-759, -340, 70)))
    return card(s, n, name, (K, W, K, LEMON, BLUE), dot, z=pick(n, 1.04, 1.0, 1.0), rot=pick(n, -.03, 0, 0))


def scream(s, n):
    """It comes out of the horn."""
    wide = pick(n, (.34, .30), (1.16, 1.22), (1.0, 1.0))
    horn = s.press("scream", (K, W, LIME, RED, VIOLET), pivot=(-925, 6), zoom=pick(n, (.8, .86), (1.3, 1.12), (1.0, 1.0)), rest=LIME, crop=(-1290, -740, -840, 740))
    return s.over(s.layers([], ground=LIME), s.press("scream", (K, W, None, None, None), pivot=(-860, 6), zoom=wide, crop=(-850, -720, 1280, 720)), horn)


def nobody(s, n):
    """The clothes fall in. The head stays where it is."""
    return card(s, n, pick(n, "nobody", "nobody-2", "nobody-3"), (K, W, W, LEMON, CYAN), (-9, -322, 146), z=1.0)


def let_go(s, n):
    return card(s, n, pick(n, "let-go", "let-go-2", "let-go-3"), (K, W, PINK, LIME, VIOLET), (-150, 70, 96), z=1.0, hop=pick(n, (0, -60), (0, -40), (30, -10)))


def snap(s, n):
    """It is bent until it goes."""
    broken = [(-1280, -900), (-150, -900), (-60, -230), (-190, 120), (-170, 420), (-300, 900), (-1280, 900)], (-400, -900, 1290, 900)
    left, right = s.actors("snap", "kwgb", cut=broken, beyond=300)
    a, b = pick(n, (dict(rot=-.16, at=(30, -90)), dict(rot=.16, at=(-30, -90))), (dict(rot=.05, at=(-60, 20)), dict(rot=-.10, at=(60, 30))), (dict(rot=.30, at=(-250, 150)), dict(rot=-.36, at=(260, 120))))
    inks = (K, W, CYAN, W, K)
    return s.ball(s.play(s.layers([], ground=CYAN), [(left, inks, a | dict(pivot=(-122, 6))), (right, inks, b | dict(pivot=(-122, 6)))]), 0, 0, DOT + 20)


def last_one(s, n):
    """The machine is empty but for this."""
    return card(s, n, "last-one", (K, W, LEMON, PINK, VIOLET), (432, 660, 66), z=pick(n, 1.05, 1.0, 1.0), hop=pick(n, (0, -120), (0, 6), (0, 0)))


def no_dice(s, n):
    """The only spot rolls off."""
    return s.ball(s.press("no-dice", (K, W, W, LEMON, PINK), pivot=(0, 720), zoom=pick(n, 1.05, 1.0, 1.0), rest=LEMON), *pick(n, (645, 212, 340), (645, 212, 352), (1040, 520, 352, 1.12, .7)))


def give_up(s, n):
    """The white flag comes down the pole, and the knob stays where it is."""
    p = s.shader("cord", src=s.layers([], ground=LIME), a=(842., -560.), b=(842., 800.), thick=26., one=K)
    p = s.over(p, s.press("give-up", (K, W, None, None, CYAN), crop=(-1290, -740, 836, 740), at=(0, pick(n, 0, 96, 250)), pivot=(842, 720), zoom=.80, rot=pick(n, 0, -.015, .02)))
    return s.ball(p, 842, -560, 104)


def out_of_order(s, n):
    """Two of its tiles have changed places, and one is missing."""
    inks, rows = (K, W, CYAN, CYAN, PINK), [(-1290, -740, 1290, -2), (-1290, -4, -650, 740), (218, -4, 1290, 740)]
    r, d = pick(n, (0, 0), (200, -120), (434, 0)), pick(n, (0, 0), (-200, 90), (-434, 0))
    p = s.over(s.layers([], ground=CYAN), *(s.press("out-of-order", inks, crop=box) for box in rows), s.press("out-of-order", inks, crop=(-216, 0, 218, 476), at=d), s.press("out-of-order", inks, crop=(-650, 0, -216, 476), at=r))
    return s.ball(p, 212, -236, pick(n, 176, 160, 166))


def hush(s, n):
    """Two pads of felt are laid on it."""
    d = pick(n, 190, 12)
    p = s.over(s.layers([], ground=K), s.press("hush-felt", (None, W, None, None, None), crop=(-1290, -740, 1290, 0), at=(0, -d)), s.press("hush-felt", (None, W, None, None, None), crop=(-1290, 0, 1290, 740), at=(0, d)))
    return s.ball(p, 0, 0, 190) if n < 1 else s.ball(p, 0, 0, 190, 14.0, 0)


# the others: name, inks of the black, white, red, green and blue plate, the dot, and what moves: a tuple is one value for each of its two or three frames
ORBIT = [
    crack,
    split,
    ("loop", (PINK, W, K, VIOLET, K), (-575, 3, 150), dict(z=(1.0, 1.05, 1.1))),
    ("lost-it", (CYAN, K, K, PINK, CYAN), (-1065, -84, 84), dict(rot=(.05, 0, -.03))),
    scream,
    ("fin", (K, W, ORANGE, ORANGE, BLUE), (-33, 470, 84), dict(hop=((60, 0), (0, 16), (0, 0)))),
    last_one,
    no_dice,
    ("gone", (BLUE, CYAN, K, K, K), (640, 640, 74), dict(z=(1.12, 1.0, 1.0))),
    ("fall", (PINK, BLUE, W, LEMON, K), (815, 176, 104), dict(hop=((-210, -330), (-90, -190), (0, 0)))),
    ("sink", (K, W, PINK, CYAN, BLUE), (1090, -60, 112), dict(rot=(-.05, 0, .04), z=(1.08, 1.0, 1.05))),
    ("burnt-out", (K, LIME, RED, VIOLET, K), (1002, -406, 74), {}),
    ("skip", (K, W, ORANGE, RED, CYAN), (1011, -461, 0), dict(rot=(.12, -.05, 0), z=(1.12, 1.05, 1.0))),
    give_up,
    ("who-am-i", (BLUE, W, K, PINK, K), (609, -426, 66), dict(z=(1.0, 1.06, 1.12))),
    out_of_order,
    ("echo", (VIOLET, W, CYAN, PINK, ORANGE), (-17, -330, 96), dict(z=(1.30, 1.12, 1.0))),
    nobody,
    ("hold-stud", (K, W, W, ORANGE, BLUE), (0, 0, 106), dict(z=((1.0, 1.0), (1.05, .96), (1.11, .92)))),
    let_go,
]
# from here on the dot does not move any more
STORM = [
    ("stuck", (K, LEMON, K, K, BLUE), (-9, -20, 152), dict(rot=(-.05, .04, 0), z=(1.08, 1.04, 1.0))),
    ("wrong", (W, W, PINK, K, K), (-9, -21, 212), dict(z=(1.12, 1.0, 1.0))),
    ("end-of-line", (K, W, PINK, LEMON, CYAN), (-32, 25, 150), dict(z=(1.0, 1.0, 1.0))),
    ("too-late", (K, W, VIOLET, PINK, LEMON), (-9, 17, DOT), dict(rot=(-.10, .05, 0))),
    ("trapped-web", (K, W, K, ORANGE, K), (0, 0, 94), dict(rot=(-.05, .04, -.02), z=(1.06, 1.0, 1.03))),
    ("round-and-round", (K, W, RED, CYAN, BLUE), (-5, -3, DOT + 20), dict(rot=(-.25, 0, .25), z=(1.24, 1.0, 1.24))),
    hush,
    ("make-it-end", (K, W, VIOLET, VIOLET, LIME), (-9, 10, DOT), dict(z=(1.0, 1.08, 1.16))),
    snap,
    ("blank", ((BLUE, W, W, W, W), (W, W, W, W, W), (W, W, W, W, W)), (-60, -122, DOT), dict(most=1.10)),
]


def poster(name, inks, dot, moves, still):
    def fn(s, n):
        now = {k: v[min(n, 2)] if isinstance(v, tuple) and len(v) == 3 else v for k, v in moves.items()}
        hop = now.pop("hop", (0, 0))
        return card(s, n, name, inks[min(n, 2)] if isinstance(inks[0], tuple) else inks, dot, to=(0, 0) if still else None, hop=hop, **now)
    return fn


def void(s, n):
    """We fall into its O, and nothing is left but the dot."""
    z = pick(n, .80, .92, 1.25, 2.1, 3.6, 8.0)
    return s.ball(s.press("void", (K, W, W, BLUE, BLUE), rest=BLUE, pivot=(-284, 2), at=(284, -2), zoom=z), 0, 0, DOT)


# ------------------------------------------------------------------ FULL STOP.
# how it becomes three, frame by frame: where the dots are and how large, and how long the neck between them is. The first division is on the drum, the second on the next note
DIVIDE = {-1: ([(0, 62)], 1), 0: ([(0, 80)], 1), 1: ([(-8, 72), (66, 72)], 60), 2: ([(-6, 64), (184, 64)], 150), 3: ([(0, 62), (286, 62)], 150),
          4: ([(0, 62), (258, 72), (334, 72)], 60), 5: ([(0, 62), (262, 64), (452, 64)], 150), 6: ([(0, 62), (268, 62), (558, 62)], 150), 7: ([(0, 62), (270, 62), (540, 62)], 1)}


def full_stop(s, n):
    """Silence round it. It has not moved, and now it turns out to be the full stop of the words. Then it is three, and somebody is still typing."""
    word, pulse, typing = (F(b) - F(182) for b in (182.25, 182.75, 183.5))
    left, top, right, foot = -1190, -640, -112, DOT
    drop = pick(n - word, 1.10, 1.03, 1.0)
    text = solid("poster:anton:FULL STOP", W, scale=1.0, stretch=((right - left) / 2460, (foot - top) * drop / 1360), pos=((left + right) / 2, foot - (foot - top) * drop / 2), rot=0)
    p = s.layers([text] if word <= n < typing else [], ground=K)
    if n >= typing:
        return s.ball(p, [(STEP * i, -pick(n - typing - i + 1, 0, 105, 60, 0), DOT, 1.0, 0) for i in range(3)])
    dots, neck = DIVIDE[min(max(n - pulse, -1), 7)]
    return s.shader("cells", src=p, at=[(x, 0, r) for x, r in dots] + [(0, 0, 0)] * (3 - len(dots)), n=len(dots), neck=float(neck), one=RED)


SCENES = [(F(170 + i / 2), fn) for i, fn in enumerate((dead_end, game_over, end_it, whos_there, too_loud, not_me, lights_out, upside_down))]
SCENES += [(F(174 + i / 4), c if callable(c) else poster(*c, i >= len(ORBIT))) for i, c in enumerate(ORBIT + STORM)]
SCENES += [(F(181.5), void), (F(182), full_stop)]
CUTS = [f for f, _ in SCENES[1:]]


def draw(s, f):
    first, fn = [c for c in SCENES if c[0] <= f][-1]
    return fn(s, f - first)
