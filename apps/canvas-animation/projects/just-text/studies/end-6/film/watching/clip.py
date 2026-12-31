"""PLACEHOLDER. Beats 157 to 170: the new drawings in their inks at the right time, not yet animated."""
from pathlib import Path

import shapes
from film import solid
from stage import frame_at as F

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
FIRST, LAST = F(157), F(170)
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


PARTS = [(157, card("know-owl", (K, W, W, LIME, VIOLET), (-370, -339, 139))), (157.5, card("like-bowl", (K, W, CYAN, CYAN, PINK), (780, 134, 177))), (158, words("TO ONLY", W, K, dot=(0, 520, 60))),
         (158.5, words("EXIST", LIME, K)), (159.5, card("watching-lid", (K, W, VIOLET, VIOLET, LIME))), (160, card("watching-eye", (K, W, LIME, VIOLET, LIME), (-4, -11, 370))),
         (161.5, card("almost-shoe", (K, W, LIME, LIME, VIOLET), (693, 657, 160))), (162.24, card("funny-clown", (K, W, LIME, LIME, VIOLET), (-8, -101, 253))),
         (163, card("you-finger", (K, W, LIME, LIME, VIOLET), (-8, 14, 236))), (164, card("laughing-teeth", (K, W, PINK, PINK, LIME), (1126, -13, 140))),
         (165, card("talking-puppet", (K, W, VIOLET, VIOLET, LIME), (-934, -82, 143))), (167, card("letme-bars", (K, W, LIME, LIME, VIOLET), (0, 36, 208))),
         (168, card("../../please/output-plates/out-skin", (K, W, PINK, LIME, VIOLET))), (168.5, card("no-door", (K, W, VIOLET, PINK, VIOLET), (291, 367, 219)))]
SCENES = [(F(b), fn) for b, fn in PARTS]
CUTS = [f for f, _ in SCENES[1:]]


def draw(s, f):
    first, fn = [c for c in SCENES if c[0] <= f][-1]
    return fn(s, f - first)
