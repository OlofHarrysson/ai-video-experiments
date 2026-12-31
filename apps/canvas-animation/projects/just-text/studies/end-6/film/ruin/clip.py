"""Beats 176 to 192: everything breaks. Twenty-two last words, then the end in every language it knows, then one character that shuts on us.

Every picture is a function of its own frame n (0 is the frame on its attack), so the next one can call it again and tear it up.
"""
from math import pi
from pathlib import Path

import numpy as np

import film
import shapes
from film import hatch, ink, line, rays, rings, solid, stack
from stage import frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
film.SHAPES = HERE / "output-shapes"

W, K = "#FFFFFF", "#000000"
PINK, YELLOW, RED, BLUE, CYAN, ORANGE, VIOLET, LIME, GREEN = "#FF1E8C", "#FFE100", "#FF2A1F", "#1F3BFF", "#00D5FF", "#FF6A00", "#7A1FFF", "#B8FF00", "#00C46A"
NIGHT, PLUM, WINE, NAVY = "#14003A", "#3A0068", "#5A0018", "#050A4A"
CREAM = "#FFF4DC"
# Inks of the same lightness: at a quarter of a beat a picture only the hue may jump, or it is a strobe lamp. Hard against each other all the same.
TEAL, JADE, SKY, LILAC = "#00A3B8", "#00AE55", "#2E86FF", "#B050FF"

HOLE = (182.5, -43.5, 213.5, 350.5)  # the opening of 口 in the shape deguchi
WORDS = {}   # name: (beat, function)
ORDER = []


def word(beat):
    def keep(fn):
        WORDS[fn.__name__] = fn
        ORDER.append((frame_at(beat), fn.__name__))
        return fn
    return keep


def flat(s, c):
    return s.layers([], ground=c)


def was(s, name):
    """The last frame of an earlier picture."""
    i = [x[1] for x in ORDER].index(name)
    return WORDS[name](s, ORDER[i + 1][0] - ORDER[i][0] - 1)


def at(list_, n):
    return list_[min(n, len(list_) - 1)]


def plate(s, name):
    return s.image(HERE / f"output-plates/{name}.png")


# ------------------------------------------------------------------ short words

@word(176)
def full_stop(s, n):
    r = at([560, 640, 610, 615, 640, 700], n)
    return s.shader("dot", word="poster:bowlby:FULL/STOP", r=r, many=at([0, 0, 90, 230, 400, 560], n), zoom=at([.8, 1.04, 1, 1, 1.02, 1.08], n), ground=PINK, black=K, face=PINK)


@word(176.5)
def dead_end(s, n):
    return s.shader("crash", word="poster:anton:DEAD/END", crush=at([.05, .45, .8, 1, .96, 1], n), folds=11, trail=VIOLET, ground=K, wall=RED, a=YELLOW, b=ORANGE, dark=K)


@word(177)
def game_over(s, n):
    # four columns; the letters of OVER swallow the letters of GAME, one a frame, until there is no game left
    tops, foots, low, high = [SKY, PINK, JADE, LILAC], [RED, TEAL, ORANGE, SKY], [NIGHT, NIGHT, NIGHT, NIGHT], [ORANGE, JADE, RED, PINK]
    out = []
    for i in range(4):
        g, x = at([0, 0, .55, 1], max(n - i + 1, 0)), -960 + 640 * i
        edge = -720 * g                                      # the line between the two tiles
        a, b = (edge + 720) / 720, (720 - edge) / 720        # height of the upper and the lower tile
        out += [dict(look="flat", colours=[tops[i]], clipBox=(x, 0, 320, 720))]
        if a > .01:
            out += [solid("board", high[i], crop=(x - 320, -720, x + 320, 0), pivot=(0, -720), pos=(0, -720), stretch=(1, a))]
        out += [dict(look="flat", colours=[foots[i]], clipBox=(x, (edge + 720) / 2, 320, (720 - edge) / 2)), solid("board", low[i], crop=(x - 320, 0, x + 320, 720), pivot=(0, 720), pos=(0, 720), stretch=(1, b))]
    return s.layers(out)


@word(177.5)
def end_it(s, n):
    # the I comes down through the word like a press, lifts and comes down again; the pieces fly further apart at every blow
    y = at([-900, 0, -420, 0, 40], n)
    c = at([13, -12, -14, -24, -30], n)
    d = at([0, 1, 1.4, 3, 3.8], n)
    word_ = dict(crop=(-1280, -720, 452, 720), pivot=(-1280, 720), pos=(-1280 - 16 * d, 720 - 6 * d), rot=-.022 * d, stretch=(.93, 1), grow=(c, 0))
    t = dict(crop=(585, -720, 1280, 720), pivot=(620, 720), pos=(626 + 5 * d, 720 + 10 * d), rot=.022 * d, stretch=(.92, 1), grow=(c, 0))
    shade = lambda k: ink("end-it", [K, None], **{**k, "pos": (k["pos"][0] + 24, k["pos"][1] + 24)})
    bar = lambda col, w, h: dict(look="flat", colours=[col], clipBox=(462, y + h, w, 720 if h == 0 else 50))
    return s.layers([rays("end-it", [SKY, TEAL], count=28, duty=1, phase=.5 * n, centre=(462, 720), region=0), shade(word_), shade(t), ink("end-it", [RED, None], **word_), ink("end-it", [RED, None], **t),
                     bar(K, 92, 0), bar(K, 132, 670), bar(W, 74, 0), bar(W, 114, 676)])


@word(178)
def whos_there(s, n):
    return s.shader("shadow", word="poster:anton:WHO'S THERE?", reach=at([300, 430, 560, 650, 715], n), lean=at([0, .1, -.25, .45, .9], n), foot=0, sky=ORANGE, sun=PINK, floor_=VIOLET, black=NIGHT)


@word(178.5)
def trapped(s, n):
    # the walls come in, one blow each, and every wall is the room before
    k = at([1, .84, .70, .58, .52, .5], n)
    boxes = [1, .86, .73, .62, .55, .52]
    c = [RED, ORANGE, SKY, PINK, LILAC, RED]
    out = [solid("trapped", ORANGE, scale=1.9)]
    for i, b in enumerate(boxes[:n + 1]):
        out += [dict(look="flat", colours=[c[i]], clipBox=(0, 0, 1280 * b, 720 * b)), solid("trapped", [ORANGE, PINK, LILAC, RED, SKY, PINK][i], scale=2.1 * b, rot=.12 * (-1) ** i, clipBox=(0, 0, 1280 * b, 720 * b)), dict(look="flat", colours=[K], clipBox=(0, 0, 1280 * k + 14, 720 * k + 14))]
    return s.layers([*out, dict(look="flat", colours=[BLUE], clipBox=(0, 0, 1280 * k, 720 * k)), ink("trapped", [W, W], stretch=(k * .985, k * .985))], ground=c[0])


@word(179)
def too_loud(s, n):
    # the three O are cones; their rings run into each other and shake the letters
    cones = [(-28., -290., 0.), (822., -290., 0.), (-428., 418., 0.)]
    g = s.shader("loud", word="too-loud", cone=cones, gap=at([110, 84, 84, 72, 72, 60], n), phase=n * .37, amp=at([46, 14, 30, 10, 24, 10], n), one=RED, two=ORANGE, face=W, second=YELLOW, line_=K)
    return g


@word(179.5)
def not_me(s, n):
    return s.shader("plates", a="poster:anton:NOT", b="poster:anton:ME", c="poster:anton:NOT", at=[at([(0, 0, 0), (-40, -30, -.02), (-150, -160, -.05), (-420, -480, -.12), (-700, -860, -.2)], n), at([(1900, 500, .2), (120, 40, .04), (30, 10, .01), (0, 0, 0), (0, 0, 0)], n), (0., 0., 0.)], size=(1, 1), dots=0, use3=0, paper=CREAM, inkA="#FF2458", inkB="#00C2F0", inkC=YELLOW)


@word(180)
def lights_out(s, n):
    return s.shader("beam", word="poster:bebas:LIGHTS/OUT", lamp=(-1180, 640), dir=at([-.5, -.55, -.42, -.2, -.12, -.1], n), wide=at([.62, .34, .3, .16, .07, .02], n), fall=6000, lit=YELLOW, night=K, faint="#1A0A66", body=K)


@word(180.5)
def let_go(s, n):
    k = dict(pivot=(0, -720), pos=(0, -720), stretch=(1, at([1, 1.12, 1.3], n)))
    return s.layers([stack("let-go", [BLUE, BLUE, VIOLET, VIOLET], step=(7, 11), n=24, **k), ink("let-go", [PINK, YELLOW], pivot=(0, -720), pos=(0, -720), stretch=(1, at([1, 1.12, 1.3], n)))], ground=SKY)


@word(180.75)
def upside_down(s, n):
    a = at([1.9, pi, pi + .05], n)
    k = at([.72, 1, 1], n)
    return s.layers([solid("let-go", TEAL, rot=a, scale=1.5), solid("upside", K, grow=22, rot=a, scale=k), ink("upside", [[PINK, ORANGE], [ORANGE, PINK]][n == 2], rot=a, scale=k)], ground=SKY)


@word(181)
def wrong(s, n):
    a = s.layers([ink("wrong", [JADE, RED])], ground=LILAC)
    return s.shader("tiles", src=a, grid=(5, 3), wrong=at([0, .3, .45], n), seed=float(3 + n), line_=at([0, 5, 5], n), joint=K)


@word(181.25)
def inside_out(s, n):
    return s.layers([solid("inside-out", K, grow=24), ink("inside-out", [[ORANGE, SKY], [SKY, ORANGE], [ORANGE, PINK]][n % 3], scale=1)], ground=[JADE, LILAC, JADE][n % 3])


@word(181.5)
def make_it_end(s, n):
    return s.shader("press", word="poster:anton:MAKE IT/END", block=was(s, "inside_out"), high=at([1, .62, .26], n), ground=TEAL, face=RED, edge=K)


@word(181.75)
def slipping(s, n):
    x = at([-70, 0, 50], n)
    p = dict(pos=(x, x * .45))
    return s.layers([stack("slipping", [ORANGE, RED, PINK, LILAC], step=(at([52, 70, 84], n), at([-60, -72, -84], n)), n=20, **p), solid("slipping", K, grow=22, **p), ink("slipping", [W, SKY], **p)], ground=JADE)


@word(182)
def lost_it(s, n):
    turns = [0, .5, -.45, 1.1, 2.3, -1.4, 3.0, 1.8][:at([4, 6, 8], n)]
    return s.layers([*[ink("lost-it", [None, [RED, ORANGE, LILAC, PINK][i % 4]], pivot=(560, 0), pos=(560 - 120 * i, 0), rot=a, scale=1 + .12 * i) for i, a in reversed(list(enumerate(turns)))],
                     solid("lost-it", K, grow=20, cellBits=-1, crop=(-1280, -720, 250, 720)), ink("lost-it", [W, YELLOW])], ground=NAVY)


@word(182.25)
def who_am_i(s, n):
    # its face is the question; then the question is taken away
    return s.shader("face", word="ask-me", wiped=at([0, 0, 0, 2, 3, 3], n), zoom=at([1, 1.02, 1.03, 1.05, 1.08, 1.3], n), run=.25 * n, skin=W, ink_=NIGHT, one=SKY, two=TEAL, line_=K)


@word(182.75)
def scream(s, n):
    g = at([0, 1, 2], n)
    return s.layers([rings("scream", [RED, ORANGE, PINK, ORANGE], gap=at([70, 54, 40], n), phase=-.5 * g, lo=0, wob=at([20, 46, 70], n), wobsize=60), solid("scream", K, grow=16, scale=1 + .05 * g), ink("scream", [[RED, YELLOW], [PINK, YELLOW], [RED, YELLOW]][g], scale=1 + .05 * g)], ground=RED)


@word(183)
def gone(s, n):
    j = s.shader("jam", a=plate(s, "p1"), b=plate(s, "l2"), c=plate(s, "p3"), d=plate(s, "o2"), e=plate(s, "p5"), seed=float(n + 2), tilt=.12, rim=W)
    return s.shader("cutout", word="poster:bowlby:GONE", src=j, depth=at([(30, 30), (60, 60), (90, 80)], n), grow=at([0, 10, 24], n), behind=K, wall=W)


@word(183.25)
def snap(s, n):
    d = at([0, 110, 190], n)
    a, b = dict(pos=(d, -.3 * d), rot=.0009 * d), dict(pos=(-d, .3 * d), rot=.0009 * d)
    return s.layers([ink("snap", [K, None], pos=(d + 26, 30 - .3 * d), rot=.0009 * d), ink("snap", [None, K], pos=(26 - d, 30 + .3 * d), rot=.0009 * d), ink("snap", [YELLOW, None], **a), ink("snap", [None, W], **b)], ground=[PINK, LILAC, PINK][n % 3])


@word(183.5)
def blank(s, n):
    k = at([1, .6, .25], n)
    return s.layers([stack("poster:bowlby:BLANK", [K], step=(2.2 * k, 2.2 * k), n=24), solid("poster:bowlby:BLANK", W)], ground=W)


@word(183.75)
def void(s, n):
    return s.shader("void", r=at([46, 110, 420], n), ground=W, black=K, word="mono:150:V ID")


# ------------------------------------------------------------------ the end, in every language it knows

@word(184)
def st_stop(s, n):
    x = at([420, 372, 372], n)
    k = at([.36, .46, .43], n)
    return s.layers([solid("poster:anton:STOP", SKY, cellBits=0b1011), solid("tei", K, grow=60, stretch=(k, 1), pos=(x, 0)), solid("tei", W, stretch=(k, .96), pos=(x, 0))], ground=RED)


@word(184.25)
def tei(s, n):
    x = at([-70, 0, 0], n)
    return s.layers([stack("brake", [ORANGE, ORANGE, RED, RED], step=(at([90, 60, 34], n), 0), n=22, pos=(x, 0)), solid("brake", K, grow=26, pos=(x, 0)), solid("brake", PINK, pos=(x, 0))], ground=TEAL)


@word(184.5)
def tomare(s, n):
    return s.shader("sign", word="tomare", size=at([1.25, 1, 1.02], n), phase=n * .5, red=RED, white=W, field=SKY, other=TEAL)


@word(184.75)
def geuman(s, n):
    c = [LILAC, SKY, PINK, LILAC, SKY]
    y = at([(-1, 1), (0, 0), (0, 0)], n)
    return s.layers([solid("geuman", K, pos=(34, 34)), solid("geuman", c, byCell=1, shift=n, slices=(at([240, 0, 480], n), at([500, 0, 60], n), 3, pi / 2))], ground=ORANGE)


@word(185)
def ekkeutd(s, n):
    a = s.layers([solid("poster:anton:END", RED)], ground=SKY)
    b = s.layers([solid("kkeut", K, stretch=(.36, 1), pos=(-20, 0))], ground=ORANGE)
    return s.shader("rip", src=a, under=b, rips=[(pi / 2 + .05, at([20, 0, 0], n), at([210, 330, 350], n), at([-40, 50, 0], n))] * 4, n=1, seed=float(n // 2), core=60, paper=W)


@word(185.25)
def owari(s, n):
    a, b, c = [(PINK, JADE, ORANGE), (ORANGE, PINK, JADE), (JADE, ORANGE, PINK)][n % 3]
    panel = lambda x0, x1, c: dict(look="flat", colours=[c], clipBox=((x0 + x1) / 2, 0, (x1 - x0) / 2, 720))
    return s.layers([panel(-1280, -290, a), panel(-290, 610, b), panel(610, 1280, c), solid("owari", K, grow=18, pos=(0, at([-60, 20, 0], n))), ink("owari", [SKY, RED, LILAC], pos=(0, at([-60, 20, 0], n)))])


@word(185.5)
def kan(s, n):
    spots = [(-900, -380, .5, -.35), (850, 420, .55, .4), (780, -430, .42, .2), (-820, 440, .46, .25), (0, 0, 1.12, -.1), (0, 0, 0, 0), (0, 0, 0, 0)]
    keep = [4, 5, 5][n]
    return s.shader("stamp", word="kan", at=[spots[i] for i in ([0, 1, 2, 3, 4] if n else [0, 1, 4])] + [(0., 0., 0., 0.)] * (0 if n else 2), dry=at([.1, .35, .5], n), paper=JADE, ink_=RED, seed=float(n))


@word(185.75)
def kyumei(s, n):
    k = dict(scale=at([1.12, 1, 1.04], n))
    return s.layers([rays("kyumei", [RED, ORANGE], count=36, duty=1, phase=n * .5, centre=(-300, 900), region=0), stack("rescue", [K], step=(-3, 6), n=22, **k), solid("rescue", K, grow=20, **k), ink("rescue", [SKY], **k)])


@word(186)
def tasukete(s, n):
    return s.shader("drag", word="cry", pull=(0., -at([60, 420, 900, 1300, 1650, 2000], n)), streak=52, seed=2., bands=130, minimum=.25, ground=TEAL, face=W, one=RED, two=PINK, size=(1, at([1, .9, .8, .72, .65, .58], n)), at=(0, at([0, 60, 130, 190, 240, 290], n)))


@word(186.5)
def sallyeo(s, n):
    c = 58
    return s.layers([film.board("sallyeo", [ORANGE, PINK, ORANGE][n % 3], SKY, cell=c, radius=.47)], ground=K)


@word(186.75)
def eid(s, n):
    return s.shader("moire", word="eid", one=(-300., 0., 0., 1.), two=(-300. + 90. * n, 60. * n, 0., 1.05), gap=46, mode=0, a=CYAN, b=K, c_=RED, line_=W)


@word(187)
def deguchi(s, n):
    return s.shader("nest", word="deguchi", hole=HOLE, phase=at([.0, .2, .8], n), start=0, turn_=0., ground=[JADE, PINK, SKY, RED], face=[W, SKY, RED, W])


@word(187.25)
def naga(s, n):
    return s.shader("room", word="naga", eye=at([(-260., -90.), (120., 60.), (300., -120.)], n), near=at([.62, .52, .44], n), run=0., back=ORANGE, face=NAVY, wall=PINK, print_=ORANGE, dark=VIOLET)


@word(187.5)
def dare(s, n):
    k = at([190, 90, 260], n)
    return s.shader("plates", a="dare", b="dare", c="dare", at=[(-k, -k * .4, .05), (k, k * .2, -.04), (0., k * .5, .0)], size=(1, 1), dots=0, use3=1, paper="#FFD9E6", inkA="#FFE600", inkB="#FF2A8C", inkC="#18B4FF")


@word(187.75)
def tingbu(s, n):
    out, w = [], 640
    for i, (c, g) in enumerate([(W, RED), (K, RED), (RED, K), (K, W)]):
        y = at([(-500, 420, -900, 700), (-160, 130, -420, 300), (-40, 30, -150, 110)], n)[i]
        box = dict(clipBox=(-960 + 640 * i, 0, 320, 720))
        out += [dict(look="flat", colours=[g], **box), solid("tingbu", c, tile=(1e6, 1440, 0, 0), scroll=(0, y), **box)]
    return s.layers(out)


@word(188)
def tomaranai(s, n):
    if n < 3:
        return s.shader("drag", word="unstoppable", pull=(-at([300, 900, 1500], n), -at([10, 40, 80], n)), streak=34, seed=5., bands=210, minimum=.2, ground=RED, face=W, one=K, two=K, size=(1, 1), at=(at([60, 20, 0], n), 0))
    rows = []
    for i in range(3):
        y = -480 + 480 * i
        g, c = [(K, W), (RED, W), (W, K)][i]
        rows += [dict(look="flat", colours=[g], clipBox=(0, y, 1280, 240)), solid("tomaranai", c, stretch=(1, .33), pos=(0, y), scroll=((n - 3) * [-150, 130, -170][i] + [100, -300, 500][i], 0), tile=(2560, 1e6, 0, 0), clipBox=(0, y, 1280, 240))]
    return s.layers(rows)


@word(188.5)
def shund(s, n):
    a = s.layers([ink("shund", [W, W, W])], ground=K)
    b = s.layers([ink("end3", [RED, W, W])], ground=K)
    return s.shader("lace", a=a, b=b, h=at([96, 72, 54], n), slip=at([700, 260, 120], n), seed=float(n), share=at([.45, .62, .8], n))


@word(188.75)
def konets(s, n):
    k = dict(rot=-.2, scale=at([1.05, .9, .92], n), skew=.1)
    return s.layers([dict(look="hatch", colours=[RED], A=(at([700, 520, 400], n), .5, pi / 2 - .2, n * .3)), stack("konets", [K], step=(-4, 7), n=26, **k), solid("konets", K, grow=20, **k), solid("konets", W, **k)], ground=K)


@word(189)
def tei3(s, n):
    d = at([860, 780, 680], n)
    out = []
    for x, c, r in ((-d, W, at([0, -.1, -.16], n)), (d, W, at([0, .1, .16], n)), (0, RED, 0)):
        out += [solid("brake", K, grow=30, pos=(x, 0), rot=r, stretch=(.46, .98)), solid("brake", c, pos=(x, 0), rot=r, stretch=(.46, .98))]
    return s.layers(out)


@word(189.25)
def three(s, n):
    return s.layers([solid(["kkeut", "shu", "kan"][n], W, pos=(-330, 0), stretch=(.92, 1)), solid("ask", K, grow=30, pos=(840, 0), stretch=(.8, 1)), solid("ask", RED, pos=(840, 0), stretch=(.8, 1))])


@word(189.5)
def kowai(s, n):
    r = np.random.default_rng(n + 3)
    return s.layers([*[line("scared", [W, RED, W][i % 3], w=7, pos=tuple(r.uniform(-60, 60, 2)), rot=r.uniform(-.05, .05), scale=1 + .05 * i) for i in range(6)], solid("scared", K, grow=6), solid("scared", W)])


@word(189.75)
def museo(s, n):
    k = at([1, 1.1, 1.24], n)
    return s.layers([solid("museo", RED, grow=40, scale=k), solid("museo", K, grow=14, scale=k), solid("museo", W, scale=k)], ground=K)


@word(190)
def buyao(s, n):
    a = s.layers([solid("refuse", RED)], ground=K)
    return s.shader("slabs", src=a, under=flat(s, W), cuts=[(-.5, 60., at([0, 60, 130], n), at([0, 14, 30], n)), (.9, -100., at([0, 40, 90], n), at([0, 10, 24], n))] + [(0., 0., 0., 0.)] * 4, n=2, edge=0, blade=W)


@word(190.25)
def kie(s, n):
    return s.shader("rub", word="vanish", gone=at([0, .27, .42, .6, .82], n), wide=205, lean=.12, seed=4., ground=K, face=W, ghost=RED)


@word(190.75)
def shu6(s, n):
    out = []
    for i in range(6):
        g, c = [(W, K), (K, W), (RED, W)][(i + i // 3) % 3]
        box = dict(clipBox=(-853.3 + 853.3 * (i % 3), -360 + 720 * (i // 3), 426.7, 360))
        out += [dict(look="flat", colours=[g], **box), solid("shu", c, stretch=(.42, .48), pos=box["clipBox"][:2], rot=0 if n < 2 else [.2, -.15, .1, -.25, .15, -.1][i], **box)]
    return s.layers(out)


@word(191)
def shu(s, n):
    return s.shader("jaw", word="fangs", deep="shu", open_=at([0, 0, 40, 170, 420, 640, 660, 520, 260, 40, 0], n), zoom=at([.97, 1, 1.02, 1.08, 1.2, 1.3, 1.34, 1.34, 1.3, 1.24, 1.2], n), teeth=150, run=at([0, 0, .1, .2, .35, .55, .8, 1.05, 1.3, 1.5, 1.6], n), crack=at([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1], n), night=K, bone=W, red=RED)


FIRST, LAST = frame_at(176), frame_at(192)


# How each foreign word is broken: kind, then its numbers. tear: angle, place, half width. slip: line height, travel, share. off: how far the plates stand apart.
BROKEN = {
    "tei": dict(tear=(1.35, -760, 130)), "geuman": dict(off=(0, 0)), "owari": dict(slip=(20, 110, .3)), "kan": dict(off=(16, 0)), "kyumei": dict(tear=(-.25, 420, 90)),
    "sallyeo": dict(off=(14, 0)), "deguchi": dict(tear=(.12, -520, 100)), "naga": dict(slip=(36, 160, .2)),
    "tingbu": dict(tear=(-.1, 60, 70)), "konets": dict(slip=(40, 220, .22)), "tei3": dict(tear=(-.5, 200, 110)), "three": dict(slip=(30, 300, .25)),
    "kowai": dict(tear=(.08, 610, 70)), "museo": dict(slip=(22, 420, .3)), "buyao": dict(tear=(.62, 900, 110)), "shu6": dict(slip=(18, 260, .25)),
}


def draw(s, f):
    start, name = max(x for x in ORDER if x[0] <= f)
    n = f - start
    a = WORDS[name](s, n)
    if name not in BROKEN:
        return a
    b = BROKEN[name]
    before = was(s, [x[1] for x in ORDER][[x[1] for x in ORDER].index(name) - 1]) if "tear" in b else a
    t, h = b.get("tear"), b.get("slip")
    return s.shader("broken", src=a, under=before, tear=(t[0], t[1] + 60 * n, t[2] * (1.5, 1, .55)[min(n, 2)], 1) if t else (0, 0, 0, 0), slip=(h[0], h[1] * (1.2, .3, .7)[min(n, 2)], h[2] * (1.2, .7, .9)[min(n, 2)], 1) if h else (1, 0, 0, 0),
                    off=b.get("off", (0, 0)), seed=float(start % 97 + n), paper=W)


ORDER.sort()
CUTS = sorted({x[0] for x in ORDER[1:]})


def light(f):
    return dict(bloom=0.0, grain=0.012)
