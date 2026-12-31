"""Beats 184 to 192: it asks in every language it has, twenty-one posters in six beats, first in all inks and in the end in black, white and red. Then a brush
writes the last one, 終, a stroke a frame, and the full stop falls into the place of its last stroke."""
from math import cos, pi, sin
from pathlib import Path

import numpy as np

import shapes
from stage import flight, frame_at as F

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
FIRST, LAST = F(184), F(192)

W, K, RED = "#FFFFFF", "#050009", "#FF2A1F"
BLUE, LEMON, LIME, PINK, CYAN, VIOLET, ORANGE = "#2010FF", "#FFE800", "#ACFF00", "#FF1EA8", "#00DCFF", "#6500CC", "#FF8A00"


def light(f):
    return dict(bloom=0.0, grain=0.012)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


# beat, name, inks of the black, white, red, green and blue plate, the full stops (x, y, radius, how long, lean), what moves: a value for each frame
POSTERS = [
    (184.00, "st-ting-p", (K, W, LEMON, LEMON, BLUE), [(1050, -230, 104)], dict(z=(1.12, 1.0, 1.0))),
    (184.25, "ting", (K, W, LEMON, LEMON, PINK), [(-672, -364, 124)], dict(rot=(-.06, .03, 0))),
    (184.50, "tomare", (K, W, K, ORANGE, VIOLET), [(-15, 335, 150)], dict(z=(1.16, 1.0, 1.0))),
    (184.75, "geuman", (K, W, CYAN, PINK, CYAN), [(385, -282, 118)], dict(at=((70, 0), (-20, 0), (0, 0)))),
    (185.00, "e-kkeut-d", (LIME, K, PINK, VIOLET, LIME), [(925, 120, 150)], dict(z=((1.0, 1.18), (1.0, .97), (1.0, 1.0)))),
    (185.25, "konets", (K, W, RED, BLUE, LEMON), [(-615, 215, 0)], dict(at=((-110, 30), (0, 0), (60, -16)), z=1.10)),
    (185.50, "owari", (K, W, ORANGE, CYAN, BLUE), [(180, 320, 84)], dict(swirl=((180, 320, 520, -.10), (180, 320, 520, 0), (180, 320, 520, .08)), z=1.10)),
    (185.75, "wan", (K, W, RED, PINK, VIOLET), [(-15, 540, 0)], dict(z=(1.0, 1.06, 1.1))),
    (186.00, "deguchi", (K, W, LEMON, K, CYAN), [(835, 545, 172)], dict(z=(1.12, 1.0, 1.0))),
    (186.25, "jiuming", (K, W, W, W, BLUE), [(810, -540, 64)], dict(wave=((26, 700, 0, 1), (18, 700, 2, 1), (10, 700, 4, 1)))),
    (186.50, "tasukete", (VIOLET, W, RED, LEMON, LEMON), [(1200, -590, 62)], dict(pivot=(1200, -590), rot=(-.045, -.015, .02, .045, .03, 0), z=1.08)),
    (187.00, "dare", (K, W, K, LIME, LIME), [(535, 520, 205)], dict(z=(1.10, 1.0, 1.0))),
    (187.60, "let-me-out", (K, W, VIOLET, LEMON, K), [(-730, 460, 122)], dict(pivot=(1130, 100), z=(1.10, 1.0, 1.0))),
    (188.50, "kowai", (K, W, W, W, LEMON), [(-1056, 221, 58, 1.5, pi / 2)], dict(z=((1.0, 1.0), (1.0, 1.06), (1.0, 1.12)))),
    (188.75, "buyao", (K, W, CYAN, LEMON, K), [(1129, 569, 142)], dict(pivot=(1125, 565), z=(1.0, 1.08, 1.14))),
    (189.00, "eid", (K, RED, W, W, K), [(0, 0, 0)], dict(rot=(.12, -.03, 0), z=1.06)),
    (189.25, "kietakunai", (K, W, W, K, K), [(460, 85, 40)], dict(pull=((-200, 1.0, 720, 0), (-200, 1.04, 720, .06), (-200, 1.10, 720, .12), (-200, 1.18, 720, .2), (-200, 1.3, 720, .3), (-200, 1.45, 720, .42)))),
]


def poster(name, inks, dots, moves):
    def draw(s, n):
        now = {k: v[min(n, len(v) - 1)] if isinstance(v, tuple) and isinstance(v[-1], tuple) or k in ("z", "rot") and isinstance(v, tuple) else v for k, v in moves.items()}
        z, rot, at = now.pop("z", 1.0), now.pop("rot", 0.0), now.pop("at", (0, 0))
        z = z if isinstance(z, tuple) else (z, z)
        p = s.press(name, inks, zoom=z, rot=rot, at=at, **now)
        (px, py), (start, far, level, thin) = now.get("pivot", (0, 0)), now.get("pull", (0, 1, 0, 0))

        def place(x, y):
            """Where a point of the drawing has gone."""
            if x > start and far != 1:
                u = min((x - start) / 700, 1)
                x, y = start + (x - start) * far, level + (y - level) / (1 + thin * u * u * (3 - 2 * u))
            x, y = (x - px) * z[0], (y - py) * z[1]
            return px + at[0] + cos(rot) * x - sin(rot) * y, py + at[1] + sin(rot) * x + cos(rot) * y
        return s.ball(p, [(*place(x, y), r * min(z), *(form or (1.0, 0.0))) for x, y, r, *form in dots])
    return draw


def cannot_stop(s, n):
    """停不下来. It drives past on two wheels, and one of them is the full stop."""
    x = pick(n, -110, 0, 90)
    p = s.press("tingbuxialai", (K, W, RED, CYAN, BLUE), zone=(-640, 700, 640, 520), inks2=(K, W, K, CYAN, BLUE), at=(x, 0))
    return s.ball(p, x - 632, 792, 190, colour=CYAN)


def will_not_stop(s, n):
    """止まらない. The full stop rolls down the slope behind the letters."""
    p = s.shader("cord", src=s.layers([], ground=PINK), a=(-1700., 52. - 1700 * .459), b=(1700., 52. + 1700 * .459), thick=402., one=K)
    x = pick(n, -1010, -600, -190, 260, 730, 1190)
    return s.over(s.ball(p, x, 52 + .459 * x, 180), s.press("tomaranai", (None, W, None, None, None), at=(pick(n, -150, -90, -40, 0, 30, 60), 0), zoom=1.10))


def museowo(s, n):
    """무서워. The claw closes, and what it wanted has slipped out."""
    p = s.press(pick(n, "museowo", "museowo-2", "museowo-3"), (K, W, ORANGE, ORANGE, K))
    return s.ball(p, *pick(n, (-152, 288, 78), (-277, -62, 64), (-1010, 330, 92, 1.3, 2.6)))


def three_ends(s, n):
    """The end in Korean, in Japanese, in Chinese, and it cannot decide under which question mark it belongs."""
    p = s.press("three-ends", (K, W, K, W, K), zone=(-10, 0, 425, 720), inks2=(K, W, K, K, K))
    return s.ball(p, pick(n, -895, 853, -12), 597, 136)


# ------------------------------------------------------------------ 終
HOME = (358, 475, 248)  # the place of its last stroke
JOLT = [(0, 0), (-16, 12), (14, -6), (10, 10), (0, 18), (-14, 8), (16, 8), (-14, 12), (20, -4), (-18, 10), (18, 14), (0, 0)]


def end(s, n):
    """Written in one beat. The full stop, thrown up out of the last question mark, comes down on the last drum and is its last stroke; then nothing moves any more."""
    whole = F(191) - F(190)
    b = n - whole
    at = JOLT[min(n, len(JOLT) - 1)] if b < 0 else pick(b, (0, 34), (0, -12), (0, 5), (0, 0))
    p = s.shader("strokes", src=s.image(HERE / "output-plates/end-brush.png"), order=s.image(HERE / "output-plates/end-strokes.png"), n=float((n + 1) * 12 / whole if b < 0 else 12), at=at, ink=K, ground=W)
    if b >= 0:
        return s.ball(p, HOME[0], HOME[1] + pick(b, 30, -8, 3, 0), HOME[2], pick(b, 1.26, .95, 1.03, 1.0), 0)
    return s.ball(p, *flight(F(190) + n, [(F(190) - 1, 0, 600, 135), (F(191), *HOME, 900)]))


SCENES = sorted([(F(b), poster(*rest)) for b, *rest in POSTERS] + [(F(187.25), museowo), (F(187.75), cannot_stop), (F(188), will_not_stop), (F(189.75), three_ends), (F(190), end)], key=lambda c: c[0])
CUTS = [f for f, _ in SCENES[1:]]


def draw(s, f):
    first, fn = [c for c in SCENES if c[0] <= f][-1]
    return fn(s, f - first)
