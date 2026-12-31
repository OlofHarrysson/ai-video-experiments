"""Beats 128 to 146 as screen prints: flat ink, drawn words that act. See ../README.md for the words."""
import json
from math import cos, pi, sin
from pathlib import Path
from types import SimpleNamespace

import moderngl
import numpy as np

import shapes
from film import ink, line, rays, rings, solid, stack, fit
from stage import Picture, beats, frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
import film
film.SHAPES = HERE / "output-shapes"

FIRST, LAST = frame_at(128), frame_at(146)
CUTS = [frame_at(b) for b in (130, 132, 134, 136, 138, 140, 142.24, 143.7)]

W, K = "#FFFFFF", "#000000"
PINK, YELLOW, RED, BLUE, CYAN, ORANGE, VIOLET, LIME = "#FF1E8C", "#FFE100", "#FF2A1F", "#1F3BFF", "#00D5FF", "#FF7A00", "#7A1FFF", "#B8FF00"
NIGHT, PLUM, WINE, NAVY = "#14003A", "#3A0068", "#5A0018", "#050A4A"


def light(f):
    return dict(bloom=0.0, grain=0.012)


def share(b, a, z, bend=1.0):
    """How far beat b is between a and z, 0 to 1."""
    return min(max((b - a) / (z - a), 0.0), 1.0) ** bend


def step(b, *edges):
    """Number of edges already passed."""
    return sum(b >= e for e in edges)


def texture(s, name, make):
    if name not in s.images:
        a = make().astype("f4")
        t = s.gl.texture((a.shape[1], a.shape[0]), a.shape[2], a.tobytes(), dtype="f4")
        t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR, moderngl.LINEAR), False, False
        s.images[name] = Picture(SimpleNamespace(color_attachments=[t]))
    return s.images[name]


GATE = (0, -473, 483, 407)


def please(s, b, n):
    if b < 128.5:
        g = n
        pair = [[PINK, NIGHT, YELLOW, NIGHT], [YELLOW, PLUM, PINK, PLUM]][b >= 128.23]
        face = [YELLOW, PINK] if b < 128.23 else [PINK, YELLOW]
        z = [0.80, 0.86, 0.88, 0.89, 0.90, 0.91, 0.92][min(g, 6)]
        return s.layers([rings("beg", pair, gap=34, phase=-0.8 * g, lo=0, scale=z), solid("beg", NIGHT, grow=16, scale=z), ink("beg", face, scale=z)])
    if b < 129.0:
        g = n - 5
        k = [64, 44, 24, 40, 60, 90][min(g, 5)]
        return s.shader("slip", word="beg", one=(-k, -k * .4), two=(k, k * .5), size=(.92, .92), turnd=.0007 * k, dots=64, run=g * .8, paper=CYAN, screen_=BLUE, ink1=[PINK, CYAN][g % 4 > 1], ink2=YELLOW, white=W, key=NIGHT)
    u = b - 129.0
    zoom = 1.0 * (1 / .30) ** (1.9 * u ** 1.7)
    base = int(np.floor(np.log(zoom) / np.log(1 / .30)))
    zoom *= .30 ** base
    pal = [W, YELLOW, PINK, CYAN]
    pal = pal[base % 4:] + pal[:base % 4]
    ring = [NIGHT, PINK, NIGHT, VIOLET] if b < 129.5 else [PINK, NIGHT, YELLOW, NIGHT]
    return s.shader("gate", word="please", gate=GATE, zoom=zoom, inner=.30, gap=30, run=n * .6, tilt=.10 * sin(u * 5), face=pal, faces=0.0, ring=ring)


MOUTH = (474, 0)


def somebody(s, b, n):
    m = b - 130.0
    if b < 130.48:
        at = dict(scale=[1.10, 1.0, .97, .98, .97][min(n, 4)])
        back = [rays(None, [RED, WINE, ORANGE, WINE], count=36, phase=n * .7, twist=.5, centre=(MOUTH[0], 0), region=0)]
        return s.layers([*back, stack("somebody", [K, WINE], step=(-7, 9), n=16, per=8, **at), solid("somebody", K, grow=14, **at), ink("somebody", [YELLOW, RED] if n % 4 < 3 else [W, RED], **at)], ground=RED)
    g = b - 130.48
    z = 1.05 * 5.5 ** (g / .52)
    c = share(b, 130.48, 130.85)
    at = dict(scale=z, pivot=MOUTH, pos=(MOUTH[0] * (1 - c), 0))
    word = max(.10, .10 * 7.5 ** (g / .52))
    help_ = dict(scale=min(word, .84), pos=(MOUTH[0] * (1 - c), 0))
    throat = rays(None, [WINE, K], count=24, phase=n * .5, twist=2.0, centre=(MOUTH[0] * (1 - c), 0), region=0)
    return s.layers([throat, stack("help", [CYAN, K, BLUE, K], zoom=.965, n=44, centre=(MOUTH[0] * (1 - c), 40), per=2, **help_), solid("help", W, **help_),
                     *([ink("somebody", [YELLOW, RED], **at)] if g < .5 else [])], ground=K)


def drown(s, b, n):
    sky = [(ORANGE, RED), (RED, WINE), (PINK, VIOLET)][step(b, 131.23, 131.48)]
    reach = [1.12, 1.0, .95, 1.06, .97, .95, 1.05, .98, 1.04, .97, 1, 1][min(n, 11)]
    level = [560, 520, 470, 430, 390, 180, 140, 110, -160, -260, -620, -900][min(n, 11)]
    return s.shader("drown", word="help", level=level, swell=34 + 40 * s.hear("bass"), gap=46, relief=46, run=n * .37, sink=n * 5 + 360 * (1 - reach), size=(.95, .95 * reach),
                    sky1=sky[0], sky2=sky[1], sea1=NAVY, sea2=CYAN, dry=W, wet=W, foam=W)


def plug(s, b, n):
    way = texture(s, "way", lambda: np.load(HERE / "output-shapes/way.npy"))
    head = share(b, 131.95, 132.65)
    pull = share(b, 133.2, 133.52)
    jump = s.hit("kick", .3)
    late = b >= 133.0
    return s.shader("cord", word="plug", way=way, plug="plugpins", head=head if head < 1 else 2, tail=-1 if pull == 0 else pull ** 1.5 * 1.02, run=46, strands=3 if not late else 5, thick=35, ringgap=52, ringrun=n * .3,
                    ringhi=1e5 if head >= 1 else 60, jerk=26 * pull, drag=(260 * pull ** 2, 0), plugat=(1500 * (1 - head) ** 2 + 1100 * pull ** 2, 0),
                    ground=[LIME, BLUE][late], ring=["#00C46A", NAVY][late], one=[NIGHT, YELLOW][late], two=[W, NIGHT][late], three=[VIOLET, RED][late], lead=["#00803F", ORANGE][late], metal=[RED, W][late])


def pull(s, b, n):
    e = [0, .02, .05, .16, .34, .6][min(n, 5)]
    at = dict(stretch=(1 + e, 1 - e * .35), pivot=(-1280, 0), pos=(-1240 , 30 * (-1) ** n * (n > 1)), scale=.97)
    return s.layers([dict(look="hatch", colours=[ORANGE, RED], A=(90, 1, .5 * pi + .1, 0.35 * n)), stack("pull", [NIGHT, W, NIGHT, PINK], step=(34, -13), n=6 + 8 * n, per=1, **at), solid("pull", NIGHT, grow=16, **at), ink("pull", [LIME, VIOLET], **at)], ground=RED)


def out(s, b, n):
    size = [.60, .84, .92, .94, .95, .97, .99, 1.02, 1.06][min(n, 8)]
    late = b >= 134.49
    return s.shader("pushed", word="out", at=(-20, -60 + 30 * size), eye=(0, 520), size=size, depth=.035, twist=[0, 0, .001, .003, .006, .010, .016, .024, .032][min(n, 8)] * (1 if not late else -1), run=-n * 1.6, per=3, count=90, inline_=34, rot=0,
                    face=[VIOLET, LIME][late], line=[LIME, VIOLET][late], side=[LIME, NIGHT, W, NIGHT] if not late else [PINK, NIGHT, YELLOW, NIGHT], ground1=PINK if not late else NIGHT, ground2=RED if not late else VIOLET, rays=22, rayrun=n * .3)


def cut(s, b, n):
    """Two halves of one pair of scissors that turn round their screw."""
    a = [0, .16, .30, .22, .06, 0, 0, 0][min(n, 7)]
    screw = (536, -351)
    at = lambda turn: dict(pivot=screw, pos=(screw[0] * .96, screw[1] * .96), scale=.96, rot=turn)
    return s.layers([rings("cut", [CYAN, NAVY, CYAN, BLUE], gap=40, phase=-n * .5, lo=0), *(ink("cut", [x, y], grow=(20, 20), **at(t)) for t, x, y in ((-a, NAVY, None), (a, None, NAVY))), ink("cut", [None, W], **at(a)), ink("cut", [RED, None], **at(-a))], ground=CYAN)


def power(s, b, n):
    if n < 2:
        look = [rays(None, [YELLOW, NAVY], count=60, phase=n * .5, centre=(0, 0), region=0), solid("power", K, grow=22), solid("power", [W, YELLOW][n])]
    else:
        look = [rings("power", [BLUE, NAVY, YELLOW, NAVY], gap=30, phase=-n * .8, lo=0), solid("power", NAVY, grow=14), ink("power", [YELLOW, RED] if n % 3 else [W, RED])]
    return s.layers(look, ground=NAVY)


def cut_power(s, b, n):
    """OUT is cut and CUT lies under it; CUT is cut and THE POWER lies under it; THE POWER is cut to strips until nothing glows."""
    if b < 135.25:
        g = n
        a = cut(s, b, n)
        if g > 2:
            return a
        k = [30, 230, 700][g]
        return s.shader("slabs", src=out(s, 134.7, 8), under=a, cuts=np.array([(-.26, 40, k * .8, k), (0, 9e4, 0, 0)] + [(0, 9e4, 0, 0)] * 4, "f4"), n=1, edge=16, blade=W)
    g = n - 6
    if g < 2:
        k = [60, 330][min(g, 1)]
        return s.shader("slabs", src=cut(s, b, 1), under=power(s, b, g), cuts=np.array([(-.26, -20, -k, k), (1.1, 200, k, k * .6)] + [(0, 9e4, 0, 0)] * 4, "f4"), n=2, edge=16, blade=YELLOW)
    if b < 135.72:
        return power(s, b, g)
    h = share(b, 135.72, 136.0)
    d = [40, 150, 330, 520][min(int(h * 4), 3)]
    cuts = [(.5, -330, d, d * .10), (-.35, 250, -d, d * .12), (.12, 0, d * 1.3, d * .16), (-.9, 420, d, d * .1), (.8, -640, -d, d * .12), (0, 90000, 0, 0)]
    dead = s.layers([rings("power", [NAVY, K], gap=26, phase=n * .5, hi=0), line("power", BLUE, w=8)], ground=K)
    return s.shader("slabs", src=power(s, b, g), under=dead, cuts=np.array(cuts, "f4"), n=5, edge=10, blade=[W, RED][n % 2])


FLAMES = [YELLOW, ORANGE, RED, WINE, NIGHT]


def server(s, b, n):
    blink = [W, CYAN] if n % 3 else [W, PINK]
    return s.layers([dict(look="hatch", colours=[BLUE, NAVY], A=(48, 1, pi / 2, n * .5)), stack("server", [K, NAVY], step=(9, 9), n=14, per=7, scale=.96), ink("server", blink, scale=.96)], ground=BLUE)


def burn(s, b, n):
    if b < 137.0:
        up = n % 4 < 2
        page = s.shader("lick", word="burn", size=(.94, .74), at=(0, 170), tall=560, wild=170, thin=46, bend=.25, line=20, flames=FLAMES if up else [W, YELLOW, ORANGE, RED, WINE], ground=NIGHT, ink1=RED if up else YELLOW, ink2=YELLOW if up else RED, gap=K)
        if b < 136.45:
            return page
        return s.shader("burnt", src=page, inside=server(s, b, n), next="server", heat=share(b, 136.45, 137.0) * .92 + .04, size=560, rim=1.0, char_=K, ember=ORANGE, flame=W)
    if b < 137.45:
        hot = s.layers([rings("server", [ORANGE, K, YELLOW, K, RED, K], gap=22, lo=0, phase=-n * .6)], ground=K)
        return s.shader("burnt", src=hot, inside=server(s, b, n), next="server", heat=1.0, size=560, rim=.8 - .3 * share(b, 137, 137.4), char_=K, ember=ORANGE, flame=YELLOW)
    g = share(b, 137.45, 138)
    return s.shader("lick", word="server", size=(.96, .92 - .34 * g), at=(0, 40 + 300 * g), tall=500 + 600 * g, wild=200 + 120 * g, thin=30, bend=.25 + .8 * g, line=16, flames=[W, CYAN, BLUE, VIOLET, PLUM], ground=NIGHT, ink1=[BLUE, PINK][b >= 137.72], ink2=YELLOW, gap=K)


def screen(s, b, n):
    z = [1.0, 1.05, .99, 1.0][min(n, 3)]
    return s.layers([dict(look="hatch", colours=[NAVY, BLUE], A=(24, .5, pi / 2, n * .3)), solid("screen", K, grow=18, scale=.97 * z), ink("screen", [W, CYAN] if n != 1 else [PINK, YELLOW], scale=.97 * z, slices=(120, [0, 70, 0, 0, 150][n] if n < 5 else 0, n, pi / 2))], ground=NAVY)


def smash(s, b, n):
    pane = np.load(HERE / "output-shapes/cells.npz")
    cells = texture(s, "cells", lambda: pane["cells"])
    whole = screen(s, b, n)
    if b < 138.23:
        return whole
    mid = [tuple(map(float, m)) for m in pane["mid"]]
    count = len(mid)
    mixed = [0, .35, .7, .85][step(b, 138.47, 138.74, 138.97)]
    held = [s.layers([ink(d, c)], ground=g) for d, c, g in (("beg", [PINK, YELLOW], NIGHT), ("help", [W], RED), ("pull", [NIGHT, VIOLET], LIME), ("cut", [RED, W], NAVY), ("out", [NIGHT, None], YELLOW), ("power", [YELLOW, W], VIOLET))]
    burst = 0 if b < 138.97 else [.03, .10, .20, .33, .48, .66, .88, 1.15, 1.45, 1.8, 2.2][min(n - 11, 10)]
    opening = [2, 5, 7, 8][step(b, 138.47, 138.74, 138.97)]
    behind = finished(s, 140.0, n - 21) if b >= 138.97 else s.layers([], ground=K)
    return s.shader("shards", cells=cells, zero=whole, **{f"w{i}": p for i, p in enumerate(held)}, behind=behind, mid=np.array(mid + [(0., 0., 0., 0.)] * (64 - count), "f4"), n=count, burst=burst, open_=opening, mixed=mixed, spin=3.4, crack=W, side=NIGHT)


def finished(s, b, n):
    """The flag, the race track under and over us, the flag again so fine that it flickers."""
    if 140.45 <= b < 140.94:
        g = n - 5
        return s.shader("road", word="finished", run=g * .16 + g * g * .05, first=1.02, rise=-470 - 14 * g, roll=[-.10, -.05, .0, .05, .10, .14][min(g, 5)], cell=300, high=3.6, wide=2500, a=YELLOW, b=ORANGE, face=BLUE, face2=NIGHT, rim=W, sky=PINK, sky2=NIGHT)
    late = b >= 140.94
    a, c, ia, ib = [(K, W, RED, "#C8001E"), (W, K, PINK, "#C4006A")][late]
    return s.shader("flag", word="finished", cell=[92, 44][late], wind=[70, 130][late] * (.8 + .4 * s.hear("bass")), swap=0, lift=[40, 150][late], edge=22, size=(.93, .92), slide=(n * 14, 0), a=a, b=c, ia=ia, ib=ib, rim=[K, YELLOW][late])


def gave(s, b, n):
    at = dict(scale=.95)
    late = b >= 141.74
    return s.layers([rings("gave", [LIME, "#00803F"] if not late else [PINK, NIGHT], gap=44, phase=-n * .6, lo=0, wob=20, wobsize=140, **at), solid("gave", NIGHT, grow=18, **at), ink("gave", [ORANGE, VIOLET] if not late else [YELLOW, RED], **at)], ground=NIGHT)


def gave_out(s, b, n):
    if b < 141.5:
        return s.shader("flip", src=finished(s, 140.95, n), next=gave(s, b, n), go=share(b, 141.05, 141.5), cell=160, **{"from": (-1280, -720)}, rim=YELLOW)
    if b < 142.0:
        return gave(s, b, n)
    z = 9 ** share(b, 142.0, 142.3)
    c = share(b, 142.0, 142.2)
    O = (-23, 330)
    at = dict(scale=.95 * z, pivot=O, pos=(O[0] * (1 - c), O[1] * (1 - c)))
    return s.layers([solid("gave", NIGHT, grow=18 / z, **at), ink("gave", [YELLOW, RED], **at)], ground=NIGHT)


EYE = (-813, -5)


def answer(s, b, n):
    g = b - 142.24
    if b < 142.76:
        z = [.74, .92, .98, .96, .95, .95][min(n, 5)]
        return s.layers([rays(None, [PINK, YELLOW, NIGHT, YELLOW], count=40, phase=n * .6, twist=1.2, centre=(EYE[0] * z, EYE[1] * z), region=0), solid("answer", NIGHT, grow=20, scale=z), ink("answer", [ORANGE, PINK] if n % 4 else [W, PINK], scale=z)], ground=NIGHT)
    k = step(b, 143.27)
    return s.shader("halo", word="answer2", centre="answer2", times=[6, 10][k], turnby=n * .045, zoom=n * [.10, -.16][k], rows=[.52, .36][k], csize=[.52, .62][k] + .07 * s.hit('synth', .4), cringe=[150, 90][k], run=n * .4, eye=(0, 0),
                    a=[NIGHT, PINK][k], b=[ORANGE, NIGHT][k], c1=[PINK, YELLOW][k], c2=[YELLOW, VIOLET][k], face=W)


def wall(s, b, n):
    """Everything that was said, one row each."""
    rows = [("please", [PINK, W], NIGHT), ("somebody", [YELLOW, RED], WINE), ("help", [W], BLUE), ("plug", [NIGHT, RED], LIME), ("burn", [RED, YELLOW], NIGHT), ("screen", [W, CYAN], NAVY), ("finished", [K, RED], W), ("answer", [ORANGE, PINK], NIGHT)]
    out_, h = [], 1440 / 8
    for i, (d, c, g) in enumerate(rows):
        y = -720 + (i + .5) * h
        box = dict(clipBox=(0, y, 1280, h / 2))
        out_ += [dict(look="flat", colours=[g], **box), ink(d, c, **fit(d, 830, h * .92, y=y), scroll=((-1) ** i * n * 22, 0), tile=(860 , 1e6, 0, 0), **box)]
    return s.layers(out_)


def everything(s, b, n):
    """Ten letters in ten voices; every other frame another one shouts."""
    loud = [3, 7, 0, 9, 4, 6, 1, 8, 2, 5, 10]
    one = [loud[(n // 2 + k) % 11] for k in (0, 4)]
    return s.layers([rings("everything", [VIOLET, NIGHT] if n % 6 < 3 else [BLUE, NIGHT], gap=26, phase=n * .4, lo=0), solid("everything", NIGHT, grow=12), ink("everything", [YELLOW, PINK]),
                     *[x for k, col in zip(one, (W, CYAN)) for x in (solid("everything", NIGHT, grow=12, cellBits=1 << k), ink("everything", [col, [RED, LIME][col == CYAN]], cellBits=1 << k))]], ground=NIGHT)


def delete(s, b, n):
    g = share(b, 143.98, 144.5)
    if b < 144.5:
        d = s.shader("bars", word="delete", under=everything(s, b, n), eaten=share(b, 144.12, 144.5) * .97, wide=190, run=n * .25, ground=K, scan=NAVY, one=RED, two=[PINK, YELLOW][n % 2], cursor=W)
        if b < 143.95:
            return s.shader("console", src=answer(s, 143.5, n + 9), under=d, rows=1, done=share(b, 143.6, 143.98), wide=260, flash=0.0, cursor=W, cursor2=K)
        return d
    all_ = everything(s, b, n)
    if b < 144.85:
        return all_
    k = step(b, 145.5, 145.72)
    under = s.shader("op", word="everything", size=(.97, .95), gap=[64, 64, 48][k], phase=n * .23, wob=[0, 14, 60][k], tighten=[0, 0, 1][k], open_=[1, 1, 1][k], one=[RED, YELLOW, CYAN][k], two=NIGHT)
    deeper = s.shader("console", src=wall(s, b, n), under=under, rows=8, done=8 * share(b, 145.05, 145.5), wide=150, flash=0.0, cursor=YELLOW, cursor2=K)
    return s.shader("console", src=all_, under=deeper, rows=4, done=4 * share(b, 144.85, 145.25), wide=210, flash=1.0, cursor=W, cursor2=CYAN)


SCENES = [(128, please), (130, somebody), (131, drown), (131.95, plug), (133.5, pull), (134, out), (134.72, cut_power), (136, burn), (138, smash), (140, finished), (141.12, gave_out), (142.24, answer), (143.6, delete)]
CUTS = [frame_at(b) for b, _ in SCENES[1:]]


def draw(s, f):
    b, scene = next((b, x) for b, x in reversed(SCENES) if s.beat >= b - 1e-9)
    return scene(s, s.beat, f - frame_at(b))
