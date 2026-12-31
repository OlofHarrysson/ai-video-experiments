"""PLACEHOLDER. Beats 148 to 163: the new drawings in their inks at the right time, not yet animated."""
from pathlib import Path

import shapes
from film import solid
from stage import frame_at as F

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
FIRST, LAST = F(148), F(157)
W, K, RED, NIGHT = "#FFFFFF", "#050009", "#FF2A1F", "#0E0547"
BLUE, LEMON, LIME, PINK, CYAN, VIOLET, ORANGE, TEAL, ICE = "#2010FF", "#FFE800", "#ACFF00", "#FF1EA8", "#00DCFF", "#6500CC", "#FF8A00", "#00C2A8", "#CFE3FF"


def light(f):
    return dict(bloom=0.0, grain=0.012)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def words(text, ink, ground, face="chango", dot=(0, 0, 0), stretch=(1.0, 1.0)):
    return lambda s, n: s.ball(s.layers([solid(f"poster:{face}:{text}", ink, pos=(0, 0), scale=pick(n, 1.1, .97, 1.0), stretch=stretch)], ground=ground), *dot)


def card(name, inks, dot=None):
    return lambda s, n: s.card(name, inks, dot, zoom=pick(n, 1.10, .98, 1.0))


def stops(s, n):
    k = pick(n - 5, 2, 2, 4, 4, 8, 8) if n >= 5 else 1
    return s.layers([solid("poster:chango:STOP", LEMON, scale=.92 / k, pos=((i + .5) * 2560 / k - 1280, (j + .5) * 1440 / k - 720)) for i in range(k) for j in range(k)], ground=NIGHT)


PARTS = [(148, stops), (149, words("THAT'S", PINK, NIGHT)), (149.24, words("ONE", LEMON, BLUE)), (149.5, words("MORE", CYAN, NIGHT)), (149.75, words("WORD", W, PINK)),
         (150, words("NINE", LEMON, NIGHT)), (150.75, words("MILLION", CYAN, BLUE)), (151.25, words("WORDS", ORANGE, NIGHT)), (152, words("AND", W, BLUE, dot=(0, 520, 90))),
         (152.5, card("notone-cross", (K, W, K, CYAN, PINK), (0, -445, 178))), (153, card("ofthem-crowd", (PINK, LEMON, NIGHT, CYAN, NIGHT), (0, -609, 40))),
         (153.5, card("isthe-stairs", (NIGHT, W, CYAN, CYAN, PINK), (1008, 396, 154))), (154, card("last-domino", (NIGHT, LEMON, PINK, PINK, VIOLET), (-226, -55, 231))),
         (155, card("cups-words", (K, W, LIME, LIME, BLUE), (0, 0, 0)))]
SCENES = [(F(b), fn) for b, fn in PARTS]
CUTS = [f for f, _ in SCENES[1:]]


def draw(s, f):
    if f >= F(156):
        return s.press("cups-words", (K, W, VIOLET, VIOLET, PINK), pivot=(0, 380), zoom=1.0)
    first, fn = [c for c in SCENES if c[0] <= f][-1]
    return fn(s, f - first)
