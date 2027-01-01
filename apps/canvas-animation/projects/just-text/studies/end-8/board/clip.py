"""Style board for version 4: every word its own lettering, detail and colours, cut to the last 27 seconds of the beat (from 0:59 until the music dies).

The full stop lands on every drum and leaves for the next card just before the next one. In between, a card does what its word says. Every scene function gets
the stage, the frames since its cut `n`, its length `N` and its cards; it returns the picture and where the full stop is: a Card (its place in that drawing), a
list of (x, y, radius), with the name of the drawing where it is not clear, or None when it is not to be seen."""
import numpy as np

import shapes
from cards import HERE, Card, art, blend, comet, cycle, double, echo, flat, front, glowing, look, onto, place, ring, tube, wall, warp, window
from stage import beats, frame_at

shapes.use(HERE)
START = 132
K, W = "#000000", "#FFFFFF"
INKS = {"no-1": ["#0F03C8", "#F2F40E", "#EC0C97", "#FFFFFF"], "cant-2": [K, "#F0288F", "#F2E61E", "#21D5EE", "#2A3CF0", W], "locked-1": [K, "#E8C840", "#80F0C0", "#6A10F0"],
        "plug-1": ["#00A59B", "#F5F0DC", "#101010", "#F5E14A", "#FF5AA8", "#62B8F0"], "undo-1": ["#1D0903", "#F56911", "#F36D89", "#FAE1BB", "#079590"],
        "logout-2": ["#B6FF00", K, "#7A1BFF"], "logout-1": ["#B6FF00", K, "#7A1BFF"], "why-1": ["#F40271", "#470922", "#FAF0DD"], "abort-1": ["#F8EBD0", K, "#0A14E8", "#F0A018"],
        "too_loud-1": ["#FF1E90", K, "#22D0F0", "#FFF000", W], "tomaranai-2": ["#FFF000", K, "#FF1F8F", W], "tasukete-1": [K, W, "#FF2E9A", "#27E0FF"],
        "quit-1": ["#070103", "#F13581", "#F9A608", "#551DBD"], "someone-1": ["#04211C", "#ECAD36", "#2A8C73", "#F17F82"], "whos-1": ["#2B0530", W, "#27C8E8", "#F0489C", "#F0E08C"]}
CARDS = {}


def card(name):
    if name not in CARDS:
        CARDS[name] = Card(name)
        CARDS[name].inks = INKS.get(name) or CARDS[name].inks
    return CARDS[name]


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def at(n, *values):
    """The value for frame n; the last one stays."""
    return values[min(n, len(values) - 1)]


def crop(s, c, x, y, zoom, **k):
    """A hard cut into a detail of the drawing: the place (x, y) in the middle of the frame."""
    return look(s, c, place(c, zoom=zoom, pivot=(x, y), at=(-x, -y)), **k)


# ---- the cards ------------------------------------------------------------------------------------------------------------------------------------------------
def no(s, n, N, a, b):
    if n < 4:
        return double(s, a, turn=at(n, .06, .026, .009, 0), ring=ring(a, n)), a
    if n < 8:
        return double(s, a, turn=at(n - 4, .03, .018, .009, .004), pivot=(385, -20), inks=["#EC0C97", "#0F03C8", "#FFFFFF", "#F2F40E"]), a
    return look(s, b, ring=ring(b, n - 8)), b


def said(s, n, N, a):
    p = look(s, a, ring=ring(a, n, push=60))
    return (p if n < 3 else echo(s, a, p, ["#FF7A10", "#02F0E2", "#FF4FB0", "#02F0E2"], run=26 * (n - 3), reach=90 + 130 * (n - 3), gap=52, wide=13, veil=0.0)), a


def goodbye(s, n, N, a):
    p = look(s, a, flow=(5, 46, n * .22, 70))
    return front(s, a, p, reach=at(n, 900, 1700, 2450, 3100, 3800), soft=260, by=2, glow=2.0), a


def why(s, n, N, a, b):
    if n < 3:
        return look(s, a, ring=ring(a, n, push=70)), a
    if n == 3:   # it jumps up to the bar of the H, hangs on to it and drags it down
        return comet(s, look(s, a), (0, 585), (0, 250), 88, 88, rim=RIM["why"], wide=11.0), None
    if n < 8:
        by = at(n - 4, 0, 190, 360, 450)
        return s.shader("drag", a=look(s, a), bar=-30.0, top=-620.0, foot=590.0, half_=340.0, by=float(by)), [(0, by + 110, 88)]
    return look(s, b, inks=[K, "#F40271", "#FAF0DD"] if n % 2 else None), b


def talking(s, n, N, a):
    lines = [(-720, -388), (-388, -76), (-76, 202), (202, 720)]
    came = [0, 3, 6, 9]
    rows = [(t, b, at(n - f, 900, 260, -40, 0) * (1 if i % 2 else -1) if n >= f else 0, float(n >= f)) for i, ((t, b), f) in enumerate(zip(lines, came))]
    if n < 13:
        return s.shader("rows", a=look(s, a), rows=rows, ground="#130702"), a
    return look(s, a, ring=ring(a, n - 11, push=60)), a


def quiet(s, n, N, a, b):
    if n < 11:
        return front(s, a, look(s, a), reach=at(n, 8, 16, 26, 48, 90, 150, 215, 290, 380, 500, 700), soft=34, glow=1.6, under="#020014"), a
    return glowing(s, b, look(s, b, ring=ring(b, n - 11, push=30)), gap=300, run=(n - 11) * .13, deep=.55, letters=True), b


def nothing(s, n, N, a):
    if n >= 8:
        return s.shader("iris", a=look(s, a), centre=(1, -4), radius=180.0, under="#05062A"), a
    j = np.random.default_rng(90 + n)
    p = look(s, a, place(a, at=tuple(j.uniform(-34, 34, 2) * (n not in (2, 3, 6)))), strip=(90, 60 if n in (0, 4, 5) else 0, n, .5))
    return blend(s, p, look(s, a, place(a, at=tuple(j.uniform(-70, 70, 2)))), 0), a


def like_this(s, n, N, a, b):
    if n < 4:
        return look(s, a, ring=ring(a, n, push=90), duo=[W, "#808080", K] if n == 1 else None), a
    if n < 8:
        return look(s, b, ring=ring(b, n - 4, push=70)), b
    return blend(s, look(s, a), look(s, b), 2), b


MAZE = [(419, -110), (419, 28), (379, 28), (379, 125), (334, 125), (334, 248), (379, 248), (379, 330)]


def exit_(s, n, N, a):
    if n < 4:
        return glowing(s, a, look(s, a, ring=ring(a, n, push=30)), gap=900, run=n * .3, deep=.45), a
    if n < 6:
        x, y = -473 + 14 * (n - 4), 20
        return crop(s, a, x, y, 3.0), [((-197 - x) * 3, (-10 - y) * 3, 40)]
    u = (n - 6) / 4.4
    d = [0.0]
    for p, q in zip(MAZE, MAZE[1:]):
        d.append(d[-1] + abs(p[0] - q[0]) + abs(p[1] - q[1]))
    x, y = (np.interp(u * d[-1], d, [p[i] for p in MAZE]) for i in (0, 1))
    return crop(s, a, 430, 60 + 26 * (n - 6), 3.4), [((x - 430) * 3.4, (y - 60 - 26 * (n - 6)) * 3.4, 46)]


def quit_(s, n, N, a, b):
    if n < 5:
        return double(s, a, turn=at(n, .05, .03, .016, .007, 0), grow=.01, ring=ring(a, n)), a
    return s.shader("glowing", a=look(s, b, ring=ring(b, n - 5)), field=art(s, b)[1], centre=(-314, 94), gap=300, run=(n - 5) * .24, deep=.6, by=0.0, **place(b)), b


def cancel(s, n, N, a, under):
    p = look(s, a, strip=(46, at(n, 190, 70, 20, 0, 0, 0, 30, 60, 90, 130, 200), 3 + n // 2, .55))
    return (blend(s, p, look(s, under), 3) if n < 2 else p), a


def undo(s, n, N, a, b, *back):
    if n < 4:
        return look(s, a, ring=ring(a, n)), a
    if n < 7:
        return look(s, b, inks=cycle(b.inks, n)), b
    c = back[min(n - 7, len(back) - 1)]
    return look(s, c, place(c, at=(0, 0)), strip=(38, 46, n, .35)), c


def halt(s, n, N, a):
    return look(s, a, place(a, zoom=at(n, 1.07, 1.0))), a


def esc(s, n, N, a, b):
    if n < 6:
        return look(s, a, flow=(at(n, 30, 24, 18, 14), 170, n * .16, 400), ring=ring(a, n, push=40)), a
    u = (n - 6) / 5
    w = place(b, at=(1500 * u * u, -820 * u * u), zoom=1 + .5 * u, rot=-.12 * u)
    x, y = onto(w, *b.dot[:2])
    return blend(s, look(s, b, w, mirror=0), look(s, b, place(b, at=(1500 * u * u * .8, -820 * u * u * .8), zoom=1 + .4 * u, rot=-.1 * u), mirror=0, gain=.35), 0), [(x, y, b.dot[2], b.name)]


def abort(s, n, N, a, b):
    if n < 4:
        return look(s, a, ring=ring(a, n, push=60)), a
    if n < 8:
        return look(s, b, ring=ring(b, n - 4, push=30)), b
    return look(s, a, inks=["#0A14E8", "#F8EBD0", "#F0A018", K]), a


def logout(s, n, N, a, b):
    if n < 4:
        return double(s, a, turn=at(n, .04, .02, .007, 0), dark=True, ring=ring(a, n)), a
    if n < 7:
        x, y = at(n - 4, (0, -370), (-855, 310), (-230, 330))
        return crop(s, a, x, y, 2.7), [(0, 0, 60)]
    return look(s, b, inks=["#7A1BFF", "#B6FF00", K] if n < 9 else None, ring=ring(b, n - 7)), b


CRACK = [(0, 404), (75, 413), (150, 402), (260, 393), (380, 418), (440, 421), (560, 400), (640, 391), (770, 416), (890, 419), (940, 390), (1060, 374), (1170, 365), (1280, 369)]


def break_(s, n, N, a, behind):
    line = [(x * 2 - 1280, y * 2 - 720) for x, y in CRACK]
    k = at(n, 0, 0, 0, 0, 1, 1.15, 1.2, 1.25, 2.4, 3.6, 5.2)
    by, lean = (-70 * k, 60 * k + 12 * k * k), .012 * k * k
    under = s.shader("blend", a=flat(s, K), b=look(s, behind), how=4.0, amount=1.0)
    p = s.shader("crack", a=look(s, a, ring=ring(a, n, push=34)), b=under, line=line, by=by, lean=lean)
    c, z = np.cos(lean), np.sin(lean)
    x, y, r = a.dot
    return p, [(c * x - z * y + by[0], z * x + c * y + by[1], r)]


def shutdown(s, n, N, a, b):
    if n < 4:
        return look(s, a, ring=ring(a, n)), a
    if n < 6:
        return look(s, b, ring=ring(b, n - 4)), b
    p = look(s, b)
    return s.shader("tunnel", a=p, b=p, centre=(-266, 494), deep=[.25, .8, 1.6, 2.6, 3.8][min(n - 6, 4)], ratio=.34, dim=.96, lean=0.0), [(-266, 494, 30 + 30 * (n - 6))]


def stop(s, n, N, a):
    k = n if n < 11 else n - 11
    p = look(s, a, ring=ring(a, k, push=56 if n < 11 else 40, flash=.9, start=420, speed=330))
    x, y, r = a.dot
    return p, [(x, y, r * at(k, 1.07, .97, 1.01, 1))]


def cant(s, n, N, a, b):
    c = a if n < 11 else b
    k = n if n < 11 else n - 11
    if c is a:
        return look(s, a, ring=ring(a, n), inks=cycle(a.inks, n // 2)), a
    return echo(s, b, look(s, b, ring=ring(b, k)), ["#F0288F", "#F2E61E", "#21D5EE", "#2A3CF0"], run=17 * k, reach=2000, gap=26, wide=12, veil=1.0, under=K), b


def someone(s, n, N, a):
    flow = (7, 210, n * .22, 0)
    if n < 11:
        return warp(s, look(s, a, ring=ring(a, n, push=36)), heat=flow), a
    u = (n - 10) / 10
    hair = warp(s, look(s, a, inks=[a.inks[0], a.inks[0], a.inks[2], a.inks[0]]), heat=flow)
    words = warp(s, look(s, a, inks=[K, a.inks[1], K, a.inks[3]]), centre=a.dot[:2], heat=flow, drain=4.2 * u ** 2.2, edge=0.0, fray=900 * u)
    return blend(s, hair, words, 0), a


def control(s, n, N, a):
    step = [0, .5, 1, 1.5, 3, 3.5, 4, 4.5, 6, 6.5, 7][min(n, 10)]
    dials = [(-21, -331, 250, step * .30), (-21, -338, 372, -step * .17), (-21, -344, 482, step * .0873), (246, 375, 212, -step * .34), (246, 372, 300, step * .2), (246, 372, 362, -step * .0873), (0, 0, 0, 0), (0, 0, 0, 0)]
    rims = [(146, .885), (252, .855), (374, .80), (104, .98), (214, .955), (302, .955), (0, 1), (0, 1)]
    return s.shader("dials", a=look(s, a, ring=ring(a, n, push=24)), dials=dials, rims=rims, n=6), a


def locked(s, n, N, a):
    p = look(s, a, ring=ring(a, n), inks=cycle(a.inks[:3], n // 2) + a.inks[3:])
    if n < 5:
        return p, a
    return s.shader("tunnel", a=p, b=look(s, a), centre=(0, 0), deep=-.5 * (n - 5) ** 1.25 + 8, ratio=.46, dim=.9, lean=0.0), [(0, 0, 40)] if n > 20 else a


def whos(s, n, N, a):
    g, k = a.inks[0], at(n, .30, .17, .09, .05, .16, .10, .06, .03, .12, .08, .05)
    only = [g, g, *a.inks[2:]]
    strings = blend(s, look(s, a, place(a, rot=k, pivot=(0, 0)), inks=only), look(s, a, place(a, rot=-k * .8, pivot=(0, 0)), inks=only), 0)
    return window(s, a, flat(s, W), blend(s, strings, look(s, a, inks=only), 0)), a


def could(s, n, N, a, b):
    lit = "xlblboBbxboBo"[min(n, 12)]   # l only the line, b all of it, o off, B the other drawing
    if lit == "B" or n in (8, 9):
        return look(s, b, gain=1.15), b
    p = look(s, a, gain=1.6 if n in (2, 7) else 1.3)
    dark = look(s, a, gain=.10)
    return (p if lit == "b" else dark if lit == "o" else window(s, a, p, dark)), a


def please(s, n, N, a):
    rays = s.shader("rays", centre=(-16, -476), spin=n * .035 + .2, count=84.0, light=at(n, 3, 1.6, .8, .3, 1.5, .8, .4, .2, 1.2, .6, .3), tint=["#1420F0", "#FF2092", "#1420F0", "#00B47A"])
    z = place(a, zoom=at(n, 1.05, 1.015, 1))
    return window(s, a, look(s, a, z), rays, where=z, rim=5.0, line=K), a


def help_(s, n, N, a, b):
    c, k = (a, b)[(n // 2) % 2], n // 2
    j = np.random.default_rng(40 + k)
    w = place(c, zoom=1 + .05 * k, at=tuple(j.uniform(-40, 40, 2)), rot=j.uniform(-.03, .03), pivot=(0, 0))
    x, y = onto(w, *c.dot[:2])
    return look(s, c, w), [(x, y, c.dot[2], c.name)]


def plug(s, n, N, a):
    p = look(s, a, ring=ring(a, n), inks=cycle(a.inks, n // 2, 3))
    if n < 8:
        return p, a
    return look(s, a, duo=[K, "#06302E", "#0E5C57"], gain=at(n - 8, 1, .7, .5)), a


def power(s, n, N, a, b):
    g = at(n, 2.2, 1.2, .25, 1.3, 1, 1, 1.5, .08, .6, .04, .02)
    c = a if n < 6 else b
    return look(s, c, gain=g), c


def burn(s, n, N, a, b):
    c = a if n < 7 else b
    p = look(s, c, gain=at(n % 3, 1.25, 1, 1.1), ring=ring(a, n, push=50))
    return warp(s, p, heat=(16 + 3 * n, 130, n * .55, 1.0)), c


def screen(s, n, N, a, b):
    c = a if n < 5 else b
    p = look(s, c, strip=(at(n, 90, 46, 30, 30, 30, 120, 60, 40, 40, 70, 44), at(n, 260, 60, 0, 0, 60, 300, 90, 20, 0, 160, 420), n, .6))
    return s.shader("smear", a=p, way=(1.0 if n % 2 else -1.0, 0.0), long_=at(n, 900, 300, 30, 1, 260, 1300, 500, 160, 40, 900, 2000), strip=5.0, seed=float(n), dark=0.0), c


def finished(s, n, N, a):
    return s.shader("lace", a=look(s, a, ring=ring(a, n, push=40)), centre=(-3, -5), long_=465.0, flow=.0066 * n, first=78.0), a


def delete(s, n, N, a):
    p = look(s, a, ring=ring(a, n, push=30))
    return (p if n < 3 else s.shader("drip", a=p, wide=26.0, far=[0, 120, 360, 760, 1300, 2000, 3000, 4600][min(n - 3, 7)], seed=4.0, behind="#0A10F0")), a


def sleep(s, n, N, a):
    p = warp(s, look(s, a), heat=(9, 420, n * .05, 0))
    return (p if n < 12 else s.shader("lid", a=p, open=at(n - 12, .9, .78, .62, .44, .27, .12, .03, 0, 0), mid=120.0, skin="#03020F", rim="#B9A4FF")), a


WALL = [f"{n}-{k}" for k, names in ((1, "no quiet like_this exit esc abort break stop cant control locked whos could please plug power screen finished million last watching no_door too_loud lost_it tomaranai the_end talking logout funny game_over"),
                                     (2, "said goodbye why quit cancel undo halt shutdown someone help burn delete sleep not_me let_me_out tasukete owari watching last no_door the_end cant screen like_this exit logout abort"))
        for n in names.split()]


def million(s, n, N, a):
    if n < 3:
        return look(s, a, ring=ring(a, n)), a
    across, (x, y, r) = float(at(n - 3, 1.25, 1.7, 2.4, 3.4, 4.9, 7.2, 10.5, 15)), a.dot
    return s.shader("wall", a=look(s, a), sheet=wall(s, WALL, (8, 7)), cells=(8, 7), mine=(2, 2), centre=(x, y), across=across, gapx=0.0), [(x, y, max(r / across, 30))]


def last(s, n, N, a, b):
    if n < 11:
        return s.shader("wave", a=look(s, a, ring=ring(a, n)), by=34.0, horizon=-700.0, phase=n * .55), a
    k = n - 11
    p = look(s, b, ring=ring(b, k, push=40))
    return (p if k < 3 else warp(s, p, centre=(-925, -560), reach=1500, swirl=.05 * (k - 2) ** 1.5, drain=.02 * (k - 2) ** 2, edge=1.0)), b


def watching(s, n, N, a, b):
    wide = at(n, 1, 1, 1, 1, 1, 1, .92, .6, .2, 0, .25, .8, 1, 1, 1, 1, 1, .7, .3, .05, 0)
    c = a if n < 10 else b
    p = look(s, c, place(c, rot=.0 if n < 10 else .004 * (n - 10)), ring=ring(c, n if n < 10 else n - 11, push=34) if n != 10 else None)
    x, y, r = c.dot
    r *= at(n, 1.2, .95, 1, 1, 1, 1, 1, 1, 1, 1, .7, .7, .8, 1.0, 1.15, 1.25, 1.3, 1.3, 1.3)
    return (p if wide == 1 else s.shader("lid", a=p, open=float(wide), mid=0.0, skin="#03120E", rim="#FBF0D0")), ([(x, y, r)] if wide > .15 else None)


def funny(s, n, N, a):
    u = ease((n - 3) / 5)   # it turns upside down and says the same
    return look(s, a, place(a, rot=np.pi * u, zoom=1 + .35 * np.sin(np.pi * u)), ring=ring(a, n if n < 8 else n - 8)), a


SEAM = [(-1280, 196), (-560, 200), (-420, 184), (-260, 138), (-100, 88), (60, 62), (280, 62), (450, 92), (700, 116), (1280, 132)]


def not_me(s, n, N, a):
    if n < 4:
        return look(s, a, ring=ring(a, n, push=50)), a
    k = at(n - 4, 60, 140, 260, 430, 680, 1000, 1400)   # TALKING goes, in its three inks; THIS ISN'T ME stays
    return s.shader("leave", a=look(s, a), c_=(-k, .10 * k), m_=(k, .16 * k), y_=(.12 * k, .55 * k), seam=SEAM), a


def let_me_out(s, n, N, a):
    k, hit = n % 4, 1 + n // 4
    return warp(s, look(s, a, gain=at(k, 1.3, 1.1, 1)), centre=at(n // 4, (-500, 250), (420, 180), (-20, 40)), reach=420 + 190 * hit, lens=at(k, .5, .3, .14, .05) * (.7 + .25 * hit)), a


def no_door(s, n, N, a, b):
    if n < 5:
        return look(s, a, ring=ring(a, n, push=30)), a
    if n < 11:
        x, y, z = ((-740, -330, 3.4), (760, 180, 3.0))[(n - 5) // 3]
        return crop(s, a, x + 10 * n, y, z), [(0, at(n - 5, 250, 250, 250, 180, 180, 180), 44)]
    if n < 15:
        return look(s, b, ring=ring(b, n - 11, push=30)), b
    p = look(s, b)
    return s.shader("tunnel", a=p, b=p, centre=(190, 300), deep=[.1, .4, .9, 1.5, 2.2, 3][min(n - 15, 5)], ratio=.30, dim=1.0, lean=0.0), [(190, 300, 40)]


def game_over(s, n, N, a, before):
    p = look(s, a, place(a, at=(0, at(n - 6, 10, -5, 0) if n >= 6 else 0)))
    if n >= 6:
        return p, a
    cols = [-1280, -642, 0, 645, 1281, -1280, -645, -11, 595, 1281]
    return s.shader("flap", a=look(s, before), b=p, rows=[(-720, -350, 0), (0, 338, 721)], cols=cols, t=at(n, .2, .5, .8, 1.1, 1.35, 1.6), spread=.6), a


def too_loud(s, n, N, a, b):
    j = np.random.default_rng(n).uniform(-26, 26, 2) * (n % 4 < 2)
    if 4 <= n < 7:
        return look(s, b, place(b, at=tuple(j), zoom=at(n - 4, 1.08, 1.03, 1))), b
    p = look(s, a, place(a, at=tuple(j), zoom=at(n % 7, 1.08, 1.03, 1)), inks=[K, "#FFF000", "#FF1E90", W, "#22D0F0"] if n == 7 else None)
    for x, y in ((-242, -284), (718, -282), (-456, 370)):
        p = warp(s, p, centre=(x, y), reach=300, lens=at(n % 4, .55, .25, .1, 0))
    return p, a


def lost_it(s, n, N, a):
    p = look(s, a, ring=ring(a, n, push=60))
    u = max(0, n - 2) / 8
    return warp(s, p, centre=(-180, 20), reach=900, swirl=5.5 * u ** 2, heat=(150 * u ** 1.5, 340, n * .2, 0)), a


def tasukete(s, n, N, a, b):
    if n < 4:
        return look(s, a, place(a, zoom=at(n, 1.12, 1.03, 1)), gain=at(n, 1.6, 1.1, 1)), a
    if n < 8:
        return look(s, b, place(b, zoom=at(n - 4, 1.08, 1.02, 1))), b
    return look(s, b, inks=[W, K, "#FF2E9A", "#27E0FF"]), b


def tomaranai(s, n, N, a, b):
    if n < 6:
        return double(s, a, grow=at(n, .12, .07, .04, .02, .05, .02), dark=True, pivot=(-45, 55), ring=ring(a, n)), a
    return look(s, b, place(b, zoom=1 + .03 * (n - 6)), inks=[b.inks[0]] + cycle(b.inks[1:3], n // 2, 0) + [W]), b


def owari(s, n, N, a):
    p = look(s, a, place(a, zoom=at(n, 1.1, 1.02, 1)), ring=ring(a, n, push=30))
    return (p if n < 3 else echo(s, a, p, ["#EFB23C", "#9AA6B4", "#EFB23C", "#9AA6B4"], run=9 * (n - 3), reach=2000, gap=27, wide=10, veil=1.0, under=W)), a


def the_end(s, n, N, a, b):
    if n < 11:
        return double(s, a, turn=at(n, .05, .024, .008, 0, 0, 0, .002, .006, .012, .02, .03), pivot=(0, -4), ring=ring(a, n)), a
    x, y, r = b.dot
    p = look(s, b, ring=ring(b, n - 11, push=50))
    left = np.interp(n, [14, 20, 26, 30, 32], [2600, 1500, 700, 240, r])
    return (p if n < 15 else s.shader("iris", a=p, centre=(x, y), radius=float(left) if n < 32 else 1.0, under=K)), [(x, y, r * at(n - 11, 1.15, .95, 1), b.name)]


SCENES = [
    (1, no, "no-1 no-2"), (1, said, "said-2"), (1, goodbye, "goodbye-2"), (1, why, "why-2 why-1"), (2, talking, "talking-1"), (2, quiet, "quiet-1 quiet-2"),
    (1, nothing, "nothing-1"), (1, like_this, "like_this-1 like_this-2"), (1, exit_, "exit-1"), (1, quit_, "quit-2 quit-1"), (1, cancel, "cancel-2 quit-1"),
    (1, undo, "undo-2 undo-1 cancel-2 quit-1 exit-1 like_this-1"), (1, halt, "halt-2"), (1, esc, "esc-1 esc-2"), (1, abort, "abort-1 abort-2"), (1, logout, "logout-1 logout-2"),
    (1, break_, "break-1 shutdown-1"), (1, shutdown, "shutdown-1 shutdown-2"), (2, stop, "stop-1"), (2, cant, "cant-2 cant-1"), (2, someone, "someone-1"), (1, control, "control-1"),
    (1, locked, "locked-1"), (1, whos, "whos-1"), (1, could, "could-1 could-2"), (1, please, "please-1"), (1, help_, "help-2 help-1"), (1, plug, "plug-1"), (1, power, "power-1 power-2"),
    (1, burn, "burn-2 burn-1"), (1, screen, "screen-1 screen-2"), (2, finished, "finished-1"), (1, delete, "delete-1"), (2, sleep, "sleep-2"), (1, million, "million-1"),
    (2, last, "last-1 last-2"), (2, watching, "watching-1 watching-2"), (1, funny, "funny-2"), (1, not_me, "not_me-2"), (1, let_me_out, "let_me_out-2"), (2, no_door, "no_door-1 no_door-2"),
    (1, game_over, "game_over-1 no_door-2"), (1, too_loud, "too_loud-1 too_loud-2"), (1, lost_it, "lost_it-1"), (1, tasukete, "tasukete-2 tasukete-1"), (1, tomaranai, "tomaranai-1 tomaranai-2"),
    (1, owari, "owari-2"), (3, the_end, "the_end-1 the_end-2")]
STARTS, total = [], 0
for length, *_ in SCENES:
    STARTS.append(frame_at(START + total))
    total += length
FIRST, LAST, CUTS = STARTS[0], frame_at(START + total + 2), STARTS[1:]
STILL = {"halt"}                       # the full stop stays until the very end of these
FLY = {"nothing": 1, "not_me": 2, "power": 2}   # frames it is on its way, else 3
RIM = {"why": "#3A0418", "help": W, "too_loud": K, "let_me_out": K, "burn": "#1A0B45", "undo": "#1D0903", "locked": K}   # a line round it where the card is nearly as red


def where(dot):
    return None if dot is None else dot.dot if isinstance(dot, Card) else dot[0][:3]


def play(s, i, f):
    length, fn, names = SCENES[i]
    end = STARTS[i + 1] if i + 1 < len(STARTS) else LAST
    return fn(s, f - STARTS[i], end - STARTS[i], *map(card, names.split()))


def draw(s, f):
    i = max(k for k, a in enumerate(STARTS) if a <= f)
    n, end = f - STARTS[i], STARTS[i + 1] if i + 1 < len(STARTS) else LAST
    picture, dot = play(s, i, f)
    here = where(dot)
    if here is None or here[2] <= 0:
        return picture
    name = SCENES[i][1].__name__.strip("_")
    left, fly, rim = end - f, FLY.get(name, 3), dict(rim=RIM.get(name, K), wide=11.0 if name in RIM else 0.0)
    if i + 1 < len(SCENES) and left <= fly and name not in STILL:
        target = card(SCENES[i + 1][2].split()[0]).dot
        high = (120 if i % 2 else -160) + (-1 if i % 3 else 1) * 90
        def way(u):
            e = u * u * (1.6 - .6 * u)
            r = here[2] + (target[2] - here[2]) * u + 14   # it never leaves the frame
            x, y = here[0] + (target[0] - here[0]) * e, here[1] + (target[1] - here[1]) * e + high * 4 * u * (1 - u)
            return float(np.clip(x, r - 1280, 1280 - r)), float(np.clip(y, r - 720, 720 - r))
        u = (fly - left + 1) / (fly + 1)
        r0, r1 = here[2] + (target[2] - here[2]) * (u - 1 / (fly + 1)), here[2] + (target[2] - here[2]) * u
        return comet(s, picture, way(u - 1 / (fly + 1)), way(u), r0, min(r1, max(here[2], target[2])), **rim)
    if isinstance(dot, Card) and n < 4 and name not in STILL:
        long = at(n, 1.16, .93, 1.03, 1)
        return s.ball(picture, [(*here[:2], here[2] * at(n, 1.1, .98, 1.01, 1), long, 0.0)], **rim)
    return s.ball(picture, [(*b[:3], 1.0, 0.0) for b in ([here] if isinstance(dot, Card) else dot)], **rim)


def light(f):
    return dict(bloom=.05, grain=.03)
