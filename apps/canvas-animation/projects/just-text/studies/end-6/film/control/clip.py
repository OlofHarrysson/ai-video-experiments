"""Beats 104 to 128. I'M IN CONTROL, said by one exact instrument after another until every one of them slips, shuts or turns out to hang on strings;
then eight naked voices, hardly lit: YOU COULD STOP THIS. WHY DON'T YOU STOP IT?

Cold inks only. The one warm thing in every picture is the full stop. In THIS. it falls onto the line of the player, where the film really is at that moment;
in YOU it is the print of the finger that could stop it."""
from math import cos, pi, sin
from pathlib import Path

import cv2
import numpy as np

import shapes
from film import solid
from stage import SONG, frame_at as F

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
import film  # noqa: E402
film.SHAPES = HERE / "output-shapes"

FIRST, LAST = F(104), F(128)
AH = [F(b) for b in (120, 121, 121.97, 122.98, 123.97, 124.96, 125.96, 126.97)]  # the frames in which the voices start
CUTS = [F(b) for b in range(105, 120)] + AH
W, K, ICE, BLUE, DEEP, NAVY, RED = "#FFFFFF", "#000000", "#A6E6FF", "#1FA4FF", "#06243F", "#0B4C80", "#FF2A1F"
WHOLE = 2275  # frames of the film


def light(f):
    return dict(bloom=0.0, grain=0.012) if f < AH[0] else dict(bloom=0.05, grain=0.03)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def ago(s, b):
    return s.f - F(b)


def plate(name):
    """How much black, white, red, green and blue there is at every place of a drawing."""
    x = cv2.cvtColor(cv2.imread(str(HERE / f"output-plates/{name}.png")), cv2.COLOR_BGR2RGB).astype("f4") / 255
    w = x.min(2)
    c = x - w[..., None]
    return np.dstack([1 - w - c.sum(2), w, c])


def once(s, key, make):
    if key not in s.images:
        s.images[key] = make()
    return s.images[key]


def outline(s, name):
    """Everything in a drawing that the black round it does not reach."""
    def make():
        black = (plate(name)[..., 0] > .5).astype("u1")
        for x, y in ((0, 0), (2559, 0), (0, 1439), (2559, 1439), (1279, 0)):
            if black[y, x] == 1:
                cv2.floodFill(black, None, (x, y), 2)
        return s.table((black != 2).astype("f4"))
    return once(s, ("outline", name), make)


def oiled(s):
    """The tin with the letters in it black; its rim stays white."""
    def make():
        x = cv2.cvtColor(cv2.imread(str(HERE / "output-plates/imin-tin.png")), cv2.COLOR_BGR2RGB).astype("f4") / 255
        n, c, stats, mid = cv2.connectedComponentsWithStats((x.min(2) > .5).astype("u1"))
        for i in range(1, n):
            if stats[i, 2] < 1400 and stats[i, 4] > 2000:  # the rim is as wide as the tin
                near = cv2.dilate((c == i).astype("u1"), np.ones((5, 5))) > 0
                x[near] -= x[near].min(1, keepdims=True)
        return s.table(x)
    return once(s, "oiled", make)


def letters(s, half):
    """The seven letters of CONTROL on its springs, one to a colour channel, four in the first picture and three in the second."""
    def make():
        white = plate("control-springs")[..., 1]
        n, c, stats, mid = cv2.connectedComponentsWithStats((white > .5).astype("u1"))
        big = sorted((i for i in range(1, n) if stats[i, 4] > 20000), key=lambda i: mid[i][0])
        assert len(big) == 7, len(big)
        return s.table(np.dstack([white * cv2.dilate((c == i).astype("u1"), np.ones((3, 3))) for i in big[4 * half:4 * half + 4]] + [0 * white] * half))
    return once(s, ("letters", half), make)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ in control
HINGE = [(-108, -533, 4), (-108, -533, 5), (837, -533, 6), (837, -533, 7)]


def compasses(s, n):
    """Two pairs of compasses step out an M; on the note the board turns negative."""
    a = ago(s, 104.5)
    w = pick(n, .30, .12, -.03, 0) if a < 0 else pick(a, -.16, .05, 0)
    legs = [(*h, t) for h, t in zip(HINGE, (-w, w, -w, w))]
    look = dict(ground=K, rule=DEEP, one=W, two=BLUE, pencil="#0E5C96") if a < 0 else dict(ground=ICE, rule="#6FCBF2", one=K, two="#0077D9", pencil=W)
    z = 1.0 if a < 0 else .93
    p = s.shader("draft", word="im", leg=legs, run=n * 40, slip=0.0, arcs=pick(n, .2, .8, 1.6, 2.4, 3.2), reach=1225, zoom=z, tilt=0, at=(0, 0), **look)
    return s.ball(p, 837 * z, -533 * z, 62)


RANK = {0: 1, 3: 2, 1: 3, 2: 4, 4: 1, 6: 2, 7: 3, 5: 4}


def terrace(s, n):
    """IN comes up out of the board in steps, and on the note we stand on the other side of it."""
    a = ago(s, 105.5)
    lift = np.zeros(16)
    up = pick(n, 0, .45, 1.1, .97, 1) if a < 0 else pick(a, 1.25, 1.0)
    for k, r in RANK.items():
        lift[k] = up * (55 * r + 25) * (1 + (.30 * sin(n * 1.05 - r * 1.2) if n > 2 else 0))
    yaw, pitch, scale = (0, 0, 1) if n == 0 else (-.52, .56, .86) if a < 0 else (.52, .56, .86)
    p = s.shader("terrace", word="in", lift=list(map(float, lift)), yaw=yaw, pitch=pitch, scale=scale, spin=0, run=0, unit=80, bands=26, at=(0, 40), one=W, two=BLUE, wall1="#0A5FA8", wall2=K, ground=ICE, rule="#5CBFEA")
    if n == 0:  # on its way down it is the contact in the plug
        return s.ball(p, -190, 42, 74)
    x, y = (-1010 + 105 * n, 560 - 34 * n) if a < 0 else (-1010 + 96 * a, 470 + 22 * a)
    return s.ball(p, x, y - pick((n if a < 0 else a) % 4, 0, 46, 60, 40), 66)


def gauges(s, n):
    a = pick(n, -2.3, -1.2, .3, 1.35, 1.0, 1.0, 1.9, 2.35, 2.2)
    p = s.shader("gauges", word="control", stretch=(1.0, pick(n, 1.9, 1.62, 1.68)), at=(0, 0), needle=[a, a], run=n * 20, slip=0, big=pick(n, 500, 1000, 700), warn=0, one=W, two=BLUE, ground=K, rule=DEEP, back=NAVY, hand=W)
    return s.ball(p, 721, -20, 46)


def gears(s, n):
    a = n * .16 + (.5 if ago(s, 107.5) >= 0 else 0) + .1 * max(0, ago(s, 107.5))
    p = s.shader("gears", word="clock", wheel=[(-332, -368, 370, a), (3, 308, 490, -a * .75)], rock=.12 * sin(n * 1.3), pump=pick(n % 5, 0, 60, 110, 60, 0), zoom=pick(n, 1.10, .98, 1), run=n * .25, roll=0, at=(0, 0), one=W, two=BLUE, ground="#04182C", rule=K)
    return s.ball(p, 3, 308, 96)


def wheel(s, n):
    """The wheel. On the note it goes round, and nobody has it."""
    a = ago(s, 108.5)
    turn = pick(n, -.05, .02, 0) if a < 0 else pick(a, .09, .24, .46, .74, 1.06, 1.42)
    x = 0 if a < 0 else pick(a, 60, -90, 130, -170, 220)
    return s.press("im-wheel", (K, W, RED, RED, BLUE), at=(x, 0), dial=(-14, -5, 736, turn), zoom=pick(n, 1.44, 1.14, 1.20))


def slot(s, n):
    """IN takes coins. The full stop goes into the I, edge first; on the note the N lights up, and it comes rolling down through it."""
    a = ago(s, 109.5)
    inks = (K, W, RED, NAVY, DEEP) if a < 0 else (K, W, RED, W, BLUE)
    p = s.press("in-slot", inks, at=(0, 0 if a < 0 else pick(a, 22, -9, 0)), zoom=pick(n, 1.06, .985, 1.0) if a < 0 else pick(a, 1.035, .995, 1.0), rest=inks[4])
    if a < 0:
        turned, high = pick(n, (0, 1), (.62, 1), (1.12, 1), (pi / 2, 1), (pi / 2, .56))
        return s.shader("coin", src=p, at=(-681., -2.), r=452., turned=float(turned), thick=72., high=float(high), one=RED, mill=K)
    y = pick(a, -500, -330, -60, 260, 500, 484)
    return s.ball(p, 163 + (y + 339) / 1.266, y, 150)


def skid(s, n):
    """The full stop itself writes CONTROL, skidding, and shoots out of the picture."""
    front = pick(n, -760, 120, 1000, 1400)
    back = pick(n, 1400, 1400, 1400, 1400, 500, -80, -400)
    out = pick(n - 6, 200, 760, 1400) if n > 5 else -300
    p = s.shader("trail", src=s.image(HERE / "output-plates/control-skid.png"), k_=K, w_=BLUE, b_=ICE, front=float(front), back=float(back), out_=float(out))
    x, y, lean = pick(n, (-760, 330, -1), (120, -300, -.6), (1000, -560, -.9), (1010, 20, 1.9), (500, 270, 2.9), (-90, 470, 2.6), (260, 560, 0), (800, 470, 0), (1080, 560, .5), (1300, 700, .5))
    return s.ball(p, x, y, 92, 1.3, lean)


def springs(s, n):
    """The clockwork behind it. Every letter jumps on its own spring, higher and higher, and then they are out."""
    a = ago(s, 111.5)
    if a < 0:
        lift = [pick(n, -190, 40, -25, 0, 0) + (n > 1) * 62 * sin(1.9 * n + 1.75 * i) for i in range(7)]
        spring = lift
    else:
        lift = [(110 + 78 * (i * 3 % 7)) * (a + 1) ** 1.35 for i in range(7)]
        spring = [230 * cos(2.6 * a + 1.3 * i) * .74 ** a for i in range(7)]
    hop = 0 if a < 0 else 160 * (a + 1) ** 1.2
    p = s.shader("springs", src=s.image(HERE / "output-plates/control-springs.png"), mask1=letters(s, 0), mask2=letters(s, 1), k_=K, w_=W, s_=BLUE, t_=ICE, lift=list(map(float, lift)), spring=list(map(float, spring)), hop=float(hop))
    return s.ball(p, -628, -583 - hop, 62) if a < 0 else s.ball(p, pick(a, -430, -200, 60, 330, 640), pick(a, -560, -620, -560, -330, 40), pick(a, 70, 84, 104, 132, 176), 1.15, pick(a, -.4, 0, .4, .9, 1.0))


# ------------------------------------------------------------------ locked in
def tin(s, n):
    """In a tin. On the note the lid is rolled shut."""
    a = ago(s, 112.5)
    shut = 0 if a < 0 else pick(a, 210, 430, 640, 820, 960)
    p = s.shader("lid", src=oiled(s), tin=outline(s, "imin-tin"), k_=K, w_=W, r_=NAVY, g_=ICE, b_=BLUE, lid1=BLUE, lid2="#1A86D6", shut=float(shut))
    k = max(shut, 0)
    return s.ball(p, -1158 + .10 * k, -520 + k, 76)


def bottle(s, n):
    """In a bottle, and the full stop is the cork. On the note it pops; they all want out at once, and the N gets stuck in the neck."""
    a = ago(s, 113.5)
    if a < 0:
        roll, z = pick(n, .05, -.02, .012, -.02, .03), pick(n, 1.10, .96, .98)
        p = s.press("imin-bottle", (DEEP, W, ICE, BLUE, BLUE), rest=ICE, at=(-26, 0), zone=(1190, -20, 105, 150), inks2=(ICE, W, ICE, BLUE, BLUE), rot=roll, zoom=z, wave=(16, 900, 1.1 * n, 1), grows=(150, 420))
        x, y = 1160 * z - 26, -20 * z
        return s.ball(p, x * cos(roll) - y * sin(roll), x * sin(roll) + y * cos(roll), pick(n, 112, 112, 112, 118, 126))
    p = s.press("bottle-jam", (DEEP, W, BLUE, ICE, ICE), rest=BLUE, pivot=(-1280, 0), at=(pick(a, 30, -34, 16, -8, 0), 0), zoom=(pick(a, .99, .955, .985, .97, .975), .98), rot=pick(a, .012, -.02, .012, -.006, 0),
                bulge=(1160, -8, 210, pick(a, .05, .34, .10, .24, .16)), wave=(16, 900, 1.1 * n, 1), grows=(150, 420))
    return s.ball(p, *pick(a, (1130, -330, 124, 1.35, -.9), (1184, -560, 108, .74, 0), (930, -618, 116, 1.25, .1), (700, -560, 112, 1.2, .5), (520, -604, 108, 1.1, -.4)))


def vault(s, n):
    """On the note the door falls shut."""
    a = ago(s, 114.5)
    wide = pick(n, 1.0, 1.0, 1.0, .96, .92) if a < 0 else pick(a, 1.5, 2.7, 4.42, 4.30, 4.34)
    p = s.shader("door", src=s.image(HERE / "output-plates/im-vault.png"), k_=K, w_=W, r_=NAVY, g_=ICE, b_=BLUE, dot_=RED, wide=wide, spin=0. if a < 0 else pick(a, .3, .8, 1.5, 2.2, 2.6))
    return p


def locked(s, n):
    """Three bolts, then the padlock, and we go in through its keyhole."""
    m = ago(s, 115.5)
    if m < 0:
        p = s.shader("bolts", word="locked", apart=pick(n, 70, 16, 0), shot=pick(n, .2, .75, 1), run=-n * 60, one=W, two=BLUE, ground=K, rule="#0A4A80", hole=K, zoom=pick(n, 1.05, 1.0, .97, .98, .975), at=(pick(n, 14, -10, 5, 0), 0))
        return s.ball(p, -622, -8, 74)
    z = pick(m, .86, .90, 1.35, 3.2, 9.0, 20.)
    k = ease((z - .9) / 1.6)
    return s.shader("padlock", word="padlock", open_=pick(m, 240, 0), zoom=z, light_=1.0, at=(28 * k, -150 * k), run=m * .3, one=W, two=BLUE, ground=ICE, rule="#5CBFEA", inside_=RED)


def cage(s, n):
    """The other side of the keyhole: the letters are bars, and the full stop is in there too."""
    a = ago(s, 116.5)
    ball = pick(n, (60, 0, 900, 1), (40, 20, 420, 1), (10, 30, 330, 1), (-40, 10, 322, 1), (-120, -10, 318, 1)) if a < 0 else pick(a, (-560, -60, 330, .72), (-380, 0, 330, 1), (-60, 40, 330, 1.06), (330, 30, 330, 1.04), (640, 0, 330, .74), (500, 20, 330, 1))
    return s.shader("cage", word="bars", run=-n * .15, thick=pick(n, .05, .3, .42, .40, .38), zoom=pick(n, 1.12, .985, 1.0) if a < 0 else pick(a, 1.04, 1.0, 1.0, 1.0, 1.04, 1.0), gap=9, at=(0, 0), face=W, side_=BLUE, behind=K, rule=NAVY, ball=ball, red_=RED)


# ------------------------------------------------------------------ who's in control?
def whose(s, n):
    """A hand has WHO'S by the hair, and strings run down from it."""
    a = ago(s, 117.5)
    y = pick(n, 520, -30, 12, 0) if a < 0 else pick(a, -90, -40, -150, -520, -1050)
    return s.press("whos-hand", (K, W, BLUE, RED, K), at=(0, y), rot=0 if a < 0 else pick(a, .03, -.015, 0))


def limp(s, n):
    """The strings end in IN: two puppets, and one has a ball at its foot. On the note they are jerked up."""
    a = ago(s, 118.5)
    y = pick(n, 760, 40, -26, 0) if a < 0 else pick(a, -190, -110, -150, -90, -40)
    r = 0 if a < 0 else pick(a, .05, -.03, .02, 0)
    p = s.press("in-puppets", (BLUE, W, K, NAVY, BLUE), at=(0, y), rot=r)
    return s.ball(p, 1130 + 20 * (a >= 0), 560 + y * .8, 100)


def strings(s, n):
    """CONTROL? hangs on a hand, and the hand hangs on strings too."""
    a = ago(s, 119.5)
    y = pick(n, 620, -34, 18, 0) if a < 0 else pick(a, -120, -40, -76, -56, -60)
    z = pick(n, 1.0, 1.05, .985, 1.0) if a < 0 else pick(a, 1.10, 1.03, 1.05)
    return s.press("control-hand", (K, W, RED, ICE, BLUE), at=(0, y), zoom=z, wave=(0 if a < 0 else pick(a, 34, 20, 12, 6, 0), 900, 1.7 * n, 1), grows=(-60, 160))


# ------------------------------------------------------------------ you could stop this. why don't you stop it?
ROWS = {}


def cols(name):
    if name not in ROWS:
        z = np.load(shapes.SHAPES / f"{name}.npz")
        c, d, out = z["cell"], z["sil"], []
        for k in np.unique(c[d < 0]):
            y, x = np.where((c == k) & (d < 0))
            out.append([x.min() - 1282, x.max() - 1277, y.min() - 722, y.max() - 717, 1 << int(k)])
        out = sorted(out)
        for a, b in list(zip(out, out[1:]))[::-1]:  # signs that stand over each other turn together
            if b[0] < a[1] - .5 * min(a[1] - a[0], b[1] - b[0]):
                a[1], a[2], a[3] = max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3])
                a[4] |= b[4]
                out.remove(b)
        ROWS[name] = out
    return ROWS[name]


def voice(s):
    return max(.035, min(1.0, s.hear("voice") * 1.12) ** 1.6)


def standing(s, name, poses, **k):
    c = cols(name)
    pad = lambda x, z: (list(x) + [z] * 8)[:8]
    base = dict(depth=60, lens=1500, roll=0, back=0, tones=0, bright=1.5, reach=2600, pool=0, spot=(0, 0), face=W, sides=BLUE, ground="#0E6FB8", glow=ICE, floor_=max(q[3] for q in c))
    base.update(k)
    return s.shader("stand", word=name, col=np.array(pad([q[:4] for q in c], [0, 1, 0, 1]), "f4"), own=pad([q[4] for q in c], 0), pose=np.array(pad(poses, (0, 0, 0, 0)), "f4"), letters=len(c), **base)


LINE, LEFT, RIGHT = 640, -1200, 1200  # the line of the player


def here(f):
    """Where on that line the film is at frame f."""
    return LEFT + (RIGHT - LEFT) * f / WHOLE


def player(s, picture, f, r=30, y=LINE):
    x = here(f)
    rail = lambda a, b, c: dict(look="flat", colours=[c], clipBox=((a + b) / 2, LINE, (b - a) / 2, 6))
    return s.ball(s.over(picture, s.layers([rail(x, RIGHT, "#5A6670"), rail(LEFT, x, RED)], ground=None)), x, y, r)


def you(s, f):
    """A finger that comes straight at us, and the full stop on its tip."""
    n = f - AH[0]
    p = s.press("you-point", (K, W, K, ICE, BLUE), dial=(10, 108, 380, .035 * n), zoom=1.0 + .012 * n, bulge=(20, 120, 520, .05 + .035 * n))
    return s.ball(s.shader("voice", src=p, v=voice(s)), 24, 122, 62 + 5 * n)


def could(s, f):
    """It nearly touches it."""
    n = f - AH[1]
    p = s.press("could-finger", (K, W, K, K, BLUE), at=(pick(n, -460, -250, -140, -84, -54, -38, -28, -22, -18, -15, -13), 0), zone=(1000, 0, 292, 330), inks2=(K, K, K, K, K))
    return s.ball(s.shader("voice", src=p, v=voice(s)), 996, -10, 288 + 2 * (n % 2))


EMBER = (258, 0, 330)  # the O of STOP: middle and radius


def stop(s, f):
    """The full stop is the O, and there is no other light."""
    n = f - AH[2]
    return s.shader("ember", word="poster:chango:STOP", at=EMBER, one=RED, power=voice(s) * 1.5, zoom=.96 + .006 * n)


def this(s, f):
    """The lamp stays when the letters have gone. Then it falls onto the line of the player."""
    n = f - AH[3]
    c = cols("this")[-1]
    x, y, r, z = (c[0] + c[1]) / 2, (c[2] + c[3]) / 2, (c[1] - c[0]) / 2 - 2, pick(n, 1.06, .97, .95)
    out = [3, 4, 5, 6]  # the frames in which T, H, I and S go dark
    if n < 7:
        left = sum(n < q for q in out) / 4
        return s.shader("lamp", word="this", at=(x, y), radius=r, lit_=[1.0 if n < q else 0.0 for q in out], ambient=left, power=2.0 * (.15 + .85 * left) if left else .12, run=n * .03, one=RED, two="#FFD9D0", zoom=z)
    m = n - 7
    path = [(x, y, r), (x - 420, y - 330, r * .8), (here(f) + 90, 250, r * .55), (here(f), LINE, 34)]
    bx, by, br = path[min(m, 3)]
    return s.ball(s.layers([], ground=K), bx, by, br, 1.0 if m in (0, 3) else 1.15, pick(m, 0, .4, 1.3, 0)) if m < 3 else player(s, s.layers([], ground=K), f, 40)


def why(s, f):
    n = f - AH[4]
    lean = pick(n, -.12, -.25, -.35, -.41, -.45, -.48, -.50, -.52, -.54, -.56, -.58)
    p = standing(s, "why", [(-.05, lean, 0, 0), (0, lean, 0, 0), (.05, lean, 0, 0)], depth=110, cam=(0, 610, -1250), aim=(0, -130, 0), lens=1050, lamp=(150, 900, -1500), power=voice(s), tones=5, bright=2.6, reach=1300, sides=RED)
    return player(s, p, f)


def dont(s, f):
    n = f - AH[5]
    p = standing(s, "dont", [(2.3 * (1 - ease((n - .6 * i + 1.2) / 4.5)), 0, 0, 0) for i in range(5)], cam=(0, 330, -2150 + 40 * n), aim=(0, 30, 0), lens=1500, lamp=(1300, -900, -2300), power=voice(s), sides=RED, pool=1700, ground="#0A4A80")
    return player(s, p, f)


def mirror(s, f):
    """YOU, and where you should be a black mirror. The full stop leaves its line and is pressed against the glass: it is your own finger, and it stays when the light goes."""
    n = f - AH[6]
    z = 1.0 + .010 * n
    p = player(s, s.shader("voice", src=s.press("you-mirror", (K, W, DEEP, DEEP, DEEP), pivot=(0, -200), zoom=z, at=(0, -40)), v=voice(s)), f, 30 if n < 1 else 0)
    x, y = -15 * z, -240 + 12 * z  # the middle of the mirror
    if n < 3:
        return s.ball(p, *pick(n, (0, 0, 0), (120, 230, 62, 1.35, -1.8), (x, y, 118))) if n else p
    size = .62 * z * pick(n - 3, .66, 1.06, .985, 1.0)
    return s.over(p, s.press("finger-print", (None, None, RED, None, None), pivot=(2, -5), at=(x - 2, y + 5), zoom=size))


def stopit(s, f):
    n, left = f - AH[7], LAST - f
    z = pick(n, 1.16, 1.0, .97, .98, .98)
    p = s.shader("voice", src=s.layers([solid("stopit", W, scale=z * .92, pos=(0, -46))], ground=K), v=voice(s))
    return player(s, p, f) if left > 3 else s.ball(p, here(f), LINE, pick(3 - left, 420, 1300, 3200))


SCENES = [compasses, terrace, gauges, gears, wheel, slot, skid, springs, tin, bottle, vault, locked, cage, whose, limp, strings]
VOICES = [you, could, stop, this, why, dont, mirror, stopit]


def draw(s, f):
    if f >= AH[0]:
        return VOICES[max(i for i in range(8) if f >= AH[i])](s, f)
    k = max(i for i in range(16) if f >= F(104 + i))
    return SCENES[k](s, f - F(104 + k))
