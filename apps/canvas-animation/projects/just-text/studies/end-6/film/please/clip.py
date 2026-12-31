"""PLEASE to ENOUGH?, beats 128 to 148: the three contest films recut into one, with a new end. p- shapes and shaders come from `print`, o- from `object`, l- from `liquid`; the rest is new."""
import sys
from math import cos, pi, sin
from pathlib import Path
from types import SimpleNamespace

import moderngl
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shapes
import film
from engine import TRIANGLE
from film import fit, ink, line, rays, rings, solid, stack
from glass import fly
from stage import HERE as TOOLS, Picture, frame_at as F

shapes.use(HERE)
film.SHAPES = HERE / "output-shapes"
FIRST, LAST = F(128), F(148)

W, K, CREAM = "#FFFFFF", "#000000", "#FFF4DC"
PINK, YELLOW, RED, BLUE, CYAN, ORANGE, VIOLET, LIME = "#FF1E8C", "#FFE100", "#FF2A1F", "#1F3BFF", "#00D5FF", "#FF7A00", "#7A1FFF", "#B8FF00"
NIGHT, PLUM, WINE, NAVY = "#14003A", "#3A0068", "#5A0018", "#050A4A"
SEA = "#1A62FF"
DEEP = "#050A4A"  # the blue the section ends in


def light(f):
    return dict(bloom=0.0, grain=0.012)


def at(values, n):
    return values[min(max(n, 0), len(values) - 1)]


def play(s, name, **values):
    """A shader of this folder; the first letter of its name says whose shared code goes in front."""
    if name not in s.programs:
        shared = HERE / f"common-{name[0]}.glsl"
        code = "\n".join([(TOOLS / "glsl/stage.glsl").read_text(), shared.read_text() if name[1] == "-" and shared.exists() else "", "#line 1", (HERE / f"{name}.glsl").read_text(),
                          "void main() { stage_out = picture(gl_FragCoord.xy * px - .5 * D); }\n"])
        p = s.gl.program(vertex_shader=TRIANGLE, fragment_shader=code)
        s.programs[name] = p, s.gl.simple_vertex_array(p, s.gl.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4")), "p")
    known = set(s.programs[name][0])
    return s.shader(name, **{k: v for k, v in values.items() if {k, f"{k}_ink", f"{k}_cell"} & known})


def solo(s, name, cam=(0, 0, -1500), aim=(0, 0, 0), lens=1500, roll=0, shift=(0, 0), **k):
    return play(s, name, cam=cam, aim=aim, lens=lens, roll=roll, shift=shift, **k)


def spans(name):
    z = np.load(HERE / f"output-shapes/{name}.npz")
    out = []
    for k in range(int(z["cell"].max()) + 1):
        x = np.where((z["cell"] == k) & (z["sil"] < 0))[1]
        out.append((float(x.min()) - 1286, float(x.max()) - 1274))
    return out


# ---- PLEASE
def beg(s, n):
    """It bursts out of the red the last section ends in; then the plates of the print jump apart."""
    if n < 5:
        z = at([.80, .90, .92], n)
        return s.layers([rings("p-beg", [RED, NIGHT, WINE, NIGHT], gap=34, phase=-.12 * n, hi=at([64, 330, 5000], n), scale=z), solid("p-beg", NIGHT, grow=16, scale=z), ink("p-beg", [YELLOW, PINK], scale=z)], ground=RED)
    k = at([58, 44, 42, 41, 40, 39], n - 5)
    return play(s, "p-slip", word="p-beg", one=(-k, -k * .4), two=(k, k * .5), size=(.92, .92), turnd=.0007 * k, dots=64, run=n * .05, paper=BLUE, screen_="#0A1E9C", ink1=PINK, ink2=YELLOW, white=W, key=NIGHT)


GATE = (0, -473, 483, 407)


def gate(s, n):
    """Through the A, in two lunges."""
    u = at([.04, .13, .15, .16, .17, .74, .86, .90, .92, .93, .94], n)
    zoom = (1 / .30) ** u
    picture = play(s, "p-gate", word="p-please", gate=GATE, zoom=zoom, inner=.30, gap=30, run=n * .10, tilt=at([.06, .02, 0], n % 5), face=[W, YELLOW, PINK, CYAN] if n < 5 else [W, PINK, CYAN, YELLOW], faces=0.0, ring=[NIGHT, PINK, NIGHT, VIOLET] if n < 5 else [VIOLET, NIGHT, PINK, NIGHT])
    if n < 10:
        return picture
    return play(s, "doorway", old=picture, new_=somebody(s, 3), gate=GATE, zoom=2.1, rim=NIGHT)


# ---- SOMEBODY HELP
MOUTH = (474, 0)


def somebody(s, n):
    if n < 5:
        z = dict(scale=at([1.22, 1.0, .985, .99, 1.0], n))
        return s.layers([rays(None, [RED, WINE, ORANGE, WINE], count=36, phase=n * .08, twist=.5, centre=MOUTH, region=0), stack("p-somebody", [K, WINE], step=(-7, 9), n=16, per=8, **z), solid("p-somebody", K, grow=14, **z), ink("p-somebody", [YELLOW, RED], **z)], ground=RED)
    g = n - 5
    z, h, c = at([1.80, 1.92, 1.98, 5.2, 5.7, 6.1], g), at([.215, .225, .23, .82, .88, .90], g), at([.85, .97, 1], g)
    pos = (MOUTH[0] * (1 - c), 0)
    return s.layers([rays(None, [WINE, K], count=24, phase=n * .1, twist=2.0, centre=pos, region=0), stack("p-help", [CYAN, K, BLUE, K], zoom=.965, n=44, centre=(pos[0], 40), per=2, scale=h, pos=pos), solid("p-help", W, scale=h, pos=pos),
                     ink("p-somebody", [YELLOW, RED], scale=z, pivot=MOUTH, pos=pos)], ground=K)


def drown(s, n):
    late = n >= 5
    reach = at([1.06, .97, .96], n)
    level = at([590, 540, 530, 520, 510, 200, 130, 110, -170, -560], n)
    return play(s, "p-drown", word="p-help", level=level, swell=40, gap=46, relief=46, run=n * .08, sink=360 * (1 - reach) + (30 if late else 0), size=(.95, .95 * reach),
                sky1=PINK if late else RED, sky2=VIOLET if late else "#B00030", sea1=NAVY, sea2=SEA, dry=W, wet=W, foam=W)


# ---- PULL THE PLUG, PULL IT OUT
HOLE = (-497, 443)


def plug(s, n):
    return play(s, "l-plug", word="l-plug", gum="l-out", g=n + (1.0 if n else 0.0), act=0, bass=0.0, drain=float(at([0, 0, 0, 0, 0, 0, 0, 0, 150, 520, 1150], n)), h=0.0, hole=HOLE, sea1=SEA, sea2=NAVY)


def gum(s, n):
    return play(s, "l-plug", word="l-plug", gum="l-out", g=float(n), act=1 if n < 6 else 2, bass=0.0, drain=0.0, h=float(at([0, 0, 0, 0, 0, 0, 70, 130, 230, 390, 650], n)), hole=HOLE, sea1=VIOLET, sea2=NIGHT)


# ---- CUT THE POWER
def out(s, n):
    return play(s, "p-pushed", word="p-out", at=(-20, -30), eye=(0, 520), size=at([.84, .95, .965], n), depth=.035, twist=at([.012, .003, .001, .001], n), run=-n * .4, per=3, count=90, inline_=34, rot=0,
                face=VIOLET, line=LIME, side=[LIME, NIGHT, W, NIGHT], ground1=PINK, ground2=RED, rays=22, rayrun=n * .05)


def cut(s, n):
    """One pair of scissors that turns round its screw."""
    a, screw = at([.34, .20, .04, 0, 0, 0], n), (536, -351)
    turned = lambda r: dict(pivot=screw, pos=(screw[0] * .96, screw[1] * .96), scale=.96, rot=r)
    return s.layers([rings("p-cut", [CYAN, NAVY, CYAN, BLUE], gap=40, phase=-n * .06, lo=0), *(ink("p-cut", [x, y], grow=(20, 20), **turned(t)) for t, x, y in ((-a, NAVY, None), (a, None, NAVY))), ink("p-cut", [None, W], **turned(a)), ink("p-cut", [RED, None], **turned(-a))], ground=CYAN)


NONE = (0, 9e4, 0, 0)


def out_cut(s, n):
    if n < 3:
        return out(s, n)
    if n < 5:
        k = [40, 300][n - 3]
        return play(s, "p-slabs", src=out(s, 3), under=cut(s, 0), cuts=np.array([(-.26, 40, k * .8, k), *[NONE] * 5], "f4"), n=1, edge=16, blade=W)
    return cut(s, n - 5)


def power(s, n):
    if n < 5:
        new = s.layers([rings("p-power", [BLUE, NAVY, YELLOW, NAVY], gap=30, phase=-n * .3, lo=0), solid("p-power", NAVY, grow=14), ink("p-power", [W, RED] if n == 1 else [YELLOW, RED])], ground=NAVY)
        return new if n else play(s, "p-slabs", src=cut(s, 9), under=new, cuts=np.array([(-.26, -20, -330, 330), (1.1, 200, 330, 200), *[NONE] * 4], "f4"), n=2, edge=16, blade=YELLOW)
    g = n - 5
    return solo(s, "o-city", word="o-power", pane="poster:anton:POWER", one="#FFE23A", two="#FF2E9A", three=CYAN, four="#16002E", sky="#FF2E7E", floor_=690, thick=420, dark=at([0, 0, .35, .62, .82, 1], g), run=0, storeys=46, rows=4,
                cam=(-620, 560, at([-1500, -1720, -1750], g)), aim=(20, -40, 0), lens=1420, roll=at([.05, .01, 0], g))


# ---- BURN THE SERVER
FLAMES = [YELLOW, ORANGE, RED, WINE, NIGHT]


def server(s, z=.96, lamps=CYAN):
    return s.layers([dict(look="hatch", colours=[BLUE, NAVY], A=(48, 1, pi / 2, 0)), stack("p-server", [K, NAVY], step=(9, 9), n=14, per=7, scale=z), ink("p-server", [W, lamps], scale=z)], ground=BLUE)


def burn(s, n):
    page = play(s, "p-lick", word="p-burn", beat=s.beat * 1.4, size=(.94, .74 if n else .78), at=(0, 170), tall=at([680, 590, 560], n), wild=170, thin=46, bend=.25, line=20, flames=FLAMES if n else [W, YELLOW, ORANGE, RED, WINE], ground=NIGHT, ink1=RED, ink2=YELLOW, gap=K)
    if n < 7:
        return page
    return play(s, "p-burnt", src=page, inside=server(s), next="p-server", heat=at([.16, .26, .38, .50], n - 7), size=560, rim=1.0, char_=K, ember=ORANGE, flame=W)


def racks(s, n):
    if n < 5:
        hot = s.layers([rings("p-server", [ORANGE, K, YELLOW, K, RED, K], gap=22, lo=0, phase=-n * .4)], ground=K)
        z = at([1.03, .97, .96], n)
        return play(s, "p-burnt", src=hot, inside=server(s, z, [CYAN, PINK, RED][n // 2]), next="p-server", heat=1.0, size=560, rim=.8, char_=K, ember=ORANGE, flame=YELLOW)
    return play(s, "sag", word="p-server", size=(.96, .92), melt=at([.35, .75, .95, 1.1, 1.3], n - 5), hold=at([160, -60, -150, -190, -230], n - 5), ink1=CREAM, ink2=RED, wet=PINK, gap=NIGHT, ground1=ORANGE, ground2=YELLOW)


# ---- BREAK THE SCREEN
def texture(s, name, make):
    if name not in s.images:
        a = make().astype("f4")
        t = s.gl.texture((a.shape[1], a.shape[0]), a.shape[2], a.tobytes(), dtype="f4")
        t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR, moderngl.LINEAR), False, False
        s.images[name] = Picture(SimpleNamespace(color_attachments=[t]))
    return s.images[name]


def screen(s, n):
    z = at([1.08, .98, .97], n)
    whole = s.layers([dict(look="hatch", colours=[NAVY, BLUE], A=(24, .5, pi / 2, n * .22)), solid("p-screen", K, grow=18, scale=z), ink("p-screen", [W, CYAN], scale=z)], ground=NAVY)
    if n < 5:
        return whole
    pane = np.load(HERE / "output-shapes/cells.npz")
    mid = [tuple(map(float, m)) for m in pane["mid"]]
    held = [s.layers([ink(d, c)], ground=g) for d, c, g in (("p-beg", [PINK, YELLOW], NIGHT), ("p-help", [W], RED), ("l-plug", [YELLOW], NAVY), ("p-cut", [RED, W], NAVY), ("p-out", [NIGHT, None], YELLOW), ("p-power", [YELLOW, W], VIOLET))]
    return play(s, "p-shards", cells=texture(s, "cells", lambda: pane["cells"]), zero=whole, **{f"w{i}": p for i, p in enumerate(held)}, behind=s.layers([], ground=K), mid=np.array(mid + [(0., 0., 0., 0.)] * (64 - len(mid)), "f4"), n=len(mid),
                burst=0, open_=at([6, 4, 4, 7, 7, 7], n - 5), mixed=at([.15, .3, .42, .6, .72, .85], n - 5), spin=3.4, crack=W, side=NIGHT)


# ---- I WAS FINISHED: noon, evening, night
def finished(s, n):
    b, high = s.beat, [80.0] * 32
    look = dict(one="#FFF6EC", two="#1238FF", sun=(-.8, -.5, -.6))
    if b >= 140:
        g = n - (F(140) - F(139))
        look = dict(one="#FFB000" if g < 5 else "#FF4A6E", two="#5A12C8" if g < 5 else "#3A0A9E", sun=(.9, -.25, -.62 + .02 * g) if g < 5 else (.9, -.30, at([-.24, -.20, -.18, -.17, -.16], g - 5)), shift=(70 + 5 * g, 0))
    if b >= 141:
        g = n - (F(141) - F(139))
        look = dict(one="#2A2BE0", two="#0A0750", sun=(-.5, -.8, -.5))
        for i in range(16):
            high[i] = 60 - 3000 * max(0, at([.02, .05, .10, .16, .23, .32, .42, .56, .72, .9, 1.1], g) - ((i * 5) % 12) / 16) ** 1.2
    p = solo(s, "o-plaster", word="o-finished", high=high, three=RED, four="#4A0010", stage=0.0, run=0, cam=(0, 0, -1720), lens=1500, **look)
    if b < 140:
        pane = s.last("pane") if n else screen(s, 10)
        s.keep("pane", pane)
        p = fly(s, p, pane, at([.20, .36, .50, .63, .76, .89, 1.02, 1.15, 1.28, 1.4, 1.6], n), hit=(330, 30))
    return p


# ---- I GAVE YOU THE ANSWER: one block
def answer(s, n):
    colours = dict(word="o-gave", other="o-answer", one="#FF2E8A", two="#00B8FF", three="#FFF6EC", four="#0B0014", wall_="#FFE100", dusk="#FF9A00", run=n * .12)
    turned = n - (F(143) - F(142))
    a, cut_ = at([-84, -89, -90], n), at([700, 120, 0, 0, 0, 150, 40, 0], n)
    if turned >= -2:
        a, cut_ = at([-102, -128, -186, -181, -180], turned + 2), at([90, 420, 130, 0], turned + 2)
    if turned < 5:
        a *= pi / 180
        return solo(s, "o-twoway", cam=(5600 * cos(a), -260, 5600 * sin(a)), lens=at([3900, 3600, 3500, 3515, 3530, 3545, 3560, 3575, 3590], n if turned < 0 else turned), room=1700, ground=760, slice=cut_, corner=0, **colours)
    k = turned - 5
    return solo(s, "o-twoway", cam=(-9200, -2400, -9200), aim=(1500, 100, 1500), lens=at([5000, 4600, 4640, 4700, 4780], k), room=4500, ground=1500, slice=at([0, 0, 0, 60, 160], k), corner=1, **colours)


# ---- DELETE EVERYTHING
OLD = ["please", "somebody", "plug", "out", "cut", "burn", "break", "finished", "answer", "delete"]


def everything(s, n, keep=10, g=None):
    left, right = zip(*spans("l-everything"))
    w = np.array(right[:keep]) - np.array(left[:keep])
    edges = -1250 + np.concatenate([[0], np.cumsum(w / w.sum() * 2500)])
    pad = [0.0] * (10 - keep)
    return play(s, "l-everything", all_="l-everything", **{f"w{i}": f"l-{o}" for i, o in enumerate(OLD)}, g=float(n if g is None else g), n=keep, left_=left, right_=right, **{"from": [*edges[:-1], *pad], "to": [*edges[1:], *pad]})


def delete(s, n):
    if n < 6:
        return play(s, "erase", word="p-delete", old=answer(s, 99), under=everything(s, 1), spread=at([4, 34, 80, 200, 700, 3000], n), eaten=at([0, 0, 0, 0, 0, .45], n), ground=K, one=RED, two=PINK, cursor=W)
    if n < 11:
        return everything(s, n - 5)
    keep = at([5, 5, 3, 3, 1], n - 11)
    return everything(s, n - 5, keep=keep)


# ---- WHY ISN'T THAT ENOUGH?
def cards(seed=8):
    """Where the cards of the heap lie, from the bottom up."""
    r = np.random.default_rng(seed)
    spots = [(x + (row % 2) * 170 + r.uniform(-40, 40), 600 - row * 235 + r.uniform(-40, 40)) for row in range(7) for x in np.linspace(-1200, 1080, 8)]
    return np.array([(x, y, r.uniform(-.5, .5), r.uniform(.23, .28)) for x, y in spots], "f4")


SEEN = [([ink("p-beg", [PINK, YELLOW])], WINE), ([ink("p-somebody", [YELLOW, RED])], K), ([solid("p-help", RED)], W), ([solid("l-plug", YELLOW)], BLUE), ([solid("p-server", NIGHT)], LIME), ([ink("p-power", [CYAN, W])], VIOLET), ([solid("p-out", PINK)], NIGHT)]


def heap(s, moved, word="enough-fat", kind=None, size=1.0):
    full, kinds = np.zeros((60, 4), "f4"), np.zeros(60, "f4")
    full[:len(moved)] = moved
    if kind is not None:
        kinds[:len(kind)] = kind
    return play(s, "heap", card=full, n=len(moved), sorted=float(kind is None), kind=kinds, word=word, size=size, rim=W, **{f"w{i}": s.layers(l, ground=g) for i, (l, g) in enumerate(SEEN)})


ASK = dict(at=(0, 0), gap=120, ground1=ORANGE, ground2="#FF5A00", line=NIGHT, empty=NIGHT)


def why(s, n):
    """Three empty cups."""
    z = at([1.08, .97, .95], n)
    return play(s, "vessel", word="why", inside=s.layers([rings("why", [VIOLET, NIGHT], gap=34, hi=-84, phase=.16 * n, scale=z)], ground=None), from_=0, size=z, wall=46, bulge=0, run=n * .04, swell=0, skin=CREAM, **ASK)


LETTERS = [-1070, -680, -316, 5, 370, 744, 1090]  # the middles of ENOUGH?


def enough(s, n):
    rest = cards()
    if n < 5:  # the whole question; its last word is empty
        return play(s, "vessel", word="isnt", inside=s.layers([], ground=None), from_=8, size=at([1.06, .97, .95], n), wall=34, bulge=0, run=.2 + n * .10, swell=.3 * n, skin=CREAM, **ASK)
    if n < 10:  # hungry: everything it has said falls in
        g, z = n - 5, at([1.03, .98, .97], n - 5)
        down = np.clip((at([.25, .5, .72, .92, 1.1], g) * 1.35 - np.arange(len(rest)) / len(rest)) / .35, 0, 1)
        rest[:, 1] -= (1 - down) ** 2 * 1900
        return play(s, "vessel", word="enough-thin", inside=heap(s, rest, "enough-thin", size=z), from_=0, size=z, wall=20, bulge=0, run=.4 + n * .04, swell=0, skin=CREAM, **ASK)
    g = n - 10
    z = at([1.05, .985, .99, 1.0, 1.015, 1.03, 1.05], g)
    fat = play(s, "vessel", word="enough-fat", inside=heap(s, rest, size=z), from_=0, size=z, wall=20, bulge=80, run=.8, swell=at([0, .3, .5, 1.0, 1.6, 2], g), skin=CREAM, **ASK)
    if g < 5:
        return fat
    k = g - 5  # and it bursts from the marrow
    deep = play(s, "flood", word="enough-fat", src=fat, t=at([-78, -30, 40, 260], k), rough=at([26, 60, 90, 60], k), blue=DEEP, rim=CYAN, rim2=W) if k < 4 else s.layers([], ground=DEEP)
    if k >= 5:
        return deep
    r = np.random.default_rng(3)
    go, own = at([.10, .45, 1.0, 1.75, 2.9], k), np.arange(21) % 7
    push = r.uniform(-1, 1, (21, 2)) + np.stack([np.array(LETTERS)[own] / 700, np.zeros(21)], 1)
    fly_ = np.stack([np.array(LETTERS)[own] + push[:, 0] * go * 900, (np.arange(21) // 7 - 1) * 420 + (push[:, 1] * 1000 + (np.arange(21) // 7 - 1) * 700) * go, r.uniform(-.6, .6, 21) + go * r.uniform(-2, 2, 21), r.uniform(.16, .24, 21) * (1 + .3 * go) * (.62 if k == 0 else 1)], 1)
    last = [[0, -20, .15 - .5 * go, at([0.02, .30, .33, .26, .10], k)]]  # the first word is the last to go
    return s.over(deep, heap(s, np.concatenate([fly_, last]).astype("f4"), kind=[*own, 0]))


SCENES = [(128, beg), (129, gate), (130, somebody), (131, drown), (132, plug), (133, gum), (134, out_cut), (135, power), (136, burn), (137, racks), (138, screen), (139, finished), (142, answer), (144, delete), (145.5, why), (146, enough)]
CUTS = [F(b) for b, _ in SCENES[1:]]


def draw(s, f):
    b, scene = next((b, x) for b, x in reversed(SCENES) if f >= F(b))
    return scene(s, f - F(b))
