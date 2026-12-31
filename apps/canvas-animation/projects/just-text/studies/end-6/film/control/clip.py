"""Beats 104 to 128. I'M IN CONTROL as an exact instrument that slips, locks and turns out to hang on strings; then eight naked voices that turn towards us."""
from math import cos, exp, pi, sin
from pathlib import Path
from random import Random

import cv2
import moderngl
import numpy as np

import shapes
from film import ink, rings, solid, stack
from rig import Theatre
from stage import Picture, beats, frame_at as F

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
import film
film.SHAPES = HERE / "output-shapes"

FIRST, LAST = F(104), F(128)
AH = [F(b) for b in (120, 121, 121.97, 122.98, 123.97, 124.96, 125.96, 126.97)]  # the frames in which the voices start
CUTS = [F(b) for b in (106, 108, 110, 112, 114.5, 117, 118, 119)] + AH
W, K, ICE, BLUE, DEEP, RED, WINE = "#FFFFFF", "#000000", "#A6E6FF", "#1FA4FF", "#06243F", "#FF1A1A", "#7A0008"


def light(f):
    return dict(bloom=0.0, grain=0.012) if f < F(120) else dict(bloom=0.05, grain=0.03)


def at(table, n):
    return table[min(max(n, 0), len(table) - 1)]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ in control
HINGE = [(-108, -533, 4), (-108, -533, 5), (837, -533, 6), (837, -533, 7)]


def im(s, f):
    """The compasses step out an M."""
    n = f - F(104)
    w = at([.30, .12, -.03, 0, 0], n) if n < 5 else at([-.16, .05, 0, 0, 0], n - 5)
    legs = [(*h, t) for h, t in zip(HINGE, (-w, w, -w, w))]
    look = dict(ground=K, rule=DEEP, one=W, two=BLUE, pencil="#0E5C96") if n < 5 else dict(ground=ICE, rule="#6FCBF2", one=K, two="#0077D9", pencil="#FFFFFF")
    return s.shader("draft", word="im", leg=legs, run=n * 40, slip=0.0, arcs=at([.2, .8, 1.6, 2.4, 3.2], n % 5 + (n > 9)), reach=1225, zoom=[1.0, .93][n >= 5], tilt=0, at=(0, 0), **look)


def im2(s, f):
    """The same board, ruled twice; the legs no longer agree."""
    n = f - F(108)
    e = .03 + .013 * n
    legs = [(*h, t) for h, t in zip(HINGE, (.16 + e, -.10 - .4 * e, .22 + e, .34 + 2 * e))]
    late = n >= 6
    look = dict(ground=ICE, rule="#5CBFEA", one=K, two="#0077D9", pencil=W) if not late else dict(ground=K, rule="#0C4A7A", one=W, two=BLUE, pencil="#1677BD")
    return s.shader("draft", word="im", leg=legs, run=n * 40, slip=.012 + .012 * n, arcs=3.2, reach=1225, zoom=.93 + .015 * n, tilt=.02 + .012 * n, at=(-10 * n, 12 * n), **look)


RANK = {0: 1, 3: 2, 1: 3, 2: 4, 4: 1, 6: 2, 7: 3, 5: 4}


def terrace(s, n, wrong):
    lift = np.zeros(16)
    if not wrong:
        up = at([0, .45, 1.1, .97, 1, 1], n) if n < 6 else at([1.25, 1.0], n - 6)
        for k, r in RANK.items():
            lift[k] = up * (55 * r + 25) * (1 + (.30 * sin(n * 1.05 - r * 1.2) if n > 2 else 0))
        yaw, pitch, scale = (0, 0, 1) if n == 0 else (-.52, .56, .86) if n < 6 else (.52, .56, .86)
        spin, run, look = 0, 0, dict(one=W, two=BLUE, wall1="#0A5FA8", wall2="#000000", ground=ICE, rule="#5CBFEA")
        where = (0, 40)
    else:
        r_ = Random(5)
        for k, r in RANK.items():
            lift[k] = max(20, 55 * r + 25 + (r_.random() - .35) * 75 * (n + 1))
        yaw, pitch, scale = -.52 + .10 * n, .56 + .02 * n, .86 + .01 * n
        spin, run, look = .02 + .022 * n, 0, dict(one=W, two=BLUE, wall1="#0A5FA8", wall2="#04223A", ground=K, rule="#0C4A7A")
        where = (0, 40)
    return s.shader("terrace", word="in", lift=list(map(float, lift)), yaw=yaw, pitch=pitch, scale=scale, spin=spin, run=run, unit=80, bands=26 if n % 11 else 1e6, at=where, **look)


def control(s, f):
    n = f - F(106)
    if f < F(107):
        a = at([-2.3, -1.2, .3, 1.35, 1.0, 1.0, 1.9, 2.35, 2.2, 2.2, 2.2], n)
        return s.shader("gauges", word="control", stretch=(1.0, at([1.9, 1.62, 1.68], n)), at=(0, 0), needle=[a, a], run=n * 20, slip=0, big=at([500, 1000, 700], n), warn=0, one=W, two=BLUE, ground=K, rule=DEEP, back="#0B4C80", hand=W)
    n = f - F(107)
    if f < F(107.5):
        a = n * .21
        return s.shader("gears", word="clock", wheel=[(-332, -368, 370, a), (3, 308, 490, -a * .75)], rock=.12 * sin(n * 1.3), pump=at([0, 60, 110, 60, 0], n), zoom=at([1.06, 1, 1], n), run=n * .25, roll=0, at=(0, 0), one=W, two=BLUE, ground="#04182C", rule=K)
    n = f - F(107.5)
    return s.shader("moire", word="op", copy_=[(0, 0, 1.0 + .012 * max(0, n - 2), 0), (0, 0, at([2.0, 1.4, 1.0], n), 0), (0, 0, 1, 0), (0, 0, 1, 0)], copies=2 if n < 2 else 1, fat=0, one=W, two=BLUE, back=K)


def control2(s, f):
    n = f - F(110)
    if f < F(111):
        r = Random(n)
        a = 2.2 + .9 * n + r.random()
        p = s.shader("gauges", word="control", stretch=(1.0, 1.66), at=(0, 0), needle=[a, -a * 1.3], run=n * 20, slip=0, big=700 + 40 * n, warn=0, one=W, two=BLUE, ground=K, rule=DEEP, back="#0B4C80", hand=W)
        return s.shader("slipped", src=p, cell=320, reach=.34, off=.10 + .11 * n, twist=.16 + .05 * n, seed=3, fall=0 if n < 6 else 14 * (n - 5), step_=4, under="#0A5AA0", line_="#0C4A7A")
    n = f - F(111)
    e = .016 + .0045 * n
    copies = [(0, 0, 1, 0), (-3 * n, 2 * n, 1 + e, e * 1.5), (5 * n, -3 * n, 1 - .6 * e, -e * 1.9), (0, 0, 1, 0)]
    return s.shader("moire", word="op", copy_=copies, copies=2 if n < 5 else 3, fat=[0, 3][n >= 5], one=W, two=BLUE, back=K)


# ------------------------------------------------------------------ locked in
def squeeze(s, f):
    n = f - F(112)
    k = [F(b) - F(112) for b in (112.5, 113, 113.5, 114)]
    size = [(1290, 730), (980, 660), (820, 540), (600, 520), (400, 270)]
    i = sum(n >= x for x in k)
    since = n - ([0] + k)[i]
    a, b = size[max(i - 1, 0)], size[i]
    t = at([.85, 1.05, 1.0, .995, .99, .985], since) if i else 1 - .01 * n
    w, h = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) if i else (b[0] * t, b[1] * t)
    word = "tight" if i < 2 else "tightb" if i < 4 else "im"
    dx = at([18, -10, 0], since) * (i > 0)
    return s.shader("vice", word=word, jaw=(w, h, dx, 0), gap=[60, 60, 48, 40, 34][i], word_space=[(224, 250), (224, 250), (189, 270), (189, 270), (0, 0)][i], dent=0 if i > 3 else [20, 24, 26, 30][i] + 17 * since, run=n * .10, fat=0 if i < 4 else 6, duty=.5, face=W, back=K, one=BLUE, two=W if i > 1 else BLUE)


def lock(s, f):
    n = f - F(114.5)
    if f < F(115.5):
        m = f - F(115)
        apart = at([170, 90, 34, 14, 12], n) if m < 0 else 0
        shot = 0 if m < 0 else at([.5, .85, 1], m)
        return s.shader("bolts", word="locked", apart=apart, shot=shot, run=-n * 60, one=W, two=BLUE, ground=K, rule="#062036" if m < 0 else "#0A4A80", hole=K, zoom=at([1.05, 1.0, .97, .98, .975, .97], m) if m >= 0 else 1.0, at=(at([14, -10, 5, 0], m) if m >= 0 else 0, 0))
    m = f - F(115.5)
    open_ = at([330, 190, 0], m)
    z = at([.86, .86, .94, 1.35, 3.2, 9.0, 20.], m)
    k = ease((z - .9) / 1.6)
    return s.shader("padlock", word="padlock", open_=open_, zoom=z, light_=0, at=(28 * k, -150 * k), run=m * .3, one=W, two=BLUE, ground=ICE if m < 2 else ICE, rule="#5CBFEA", inside_=RED)


def cage(s, f):
    n = f - F(116)
    m = f - F(116.5)
    return s.shader("cage", word="bars", run=-n * .15, red=0 if m < 0 else 1, thick=at([.05, .3, .42, .40, .38], n) if m < 0 else .10, zoom=at([1.12, .985, 1.0], n) if m < 0 else at([1.03, 1.0, 1.04, 1.25, 1.8], m), gap=9, at=(0, 0) if m < 0 else (at([0, 0, 0, -120, -420], m), 0), face=W, side_=BLUE if m < 0 else K, behind=K, rule="#0A4A80", hot=RED)


# ------------------------------------------------------------------ who's in control?
def live(s):
    if "theatre" not in s.images:
        t = s.gl.texture((2560, 1440), 2, dtype="f4")
        t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR, moderngl.LINEAR), False, False
        s.images["theatre"] = Theatre(), Picture(type("Live", (), {"color_attachments": [t]})()), t
    return s.images["theatre"]


def wrap(a):
    return (a + pi) % (2 * pi) - pi


def bends(theatre, name, pose):
    """Turns for every limb out of raised angles: 0 hangs straight down, pi/2 straight out to its own side, pi straight up."""
    eyes, _, limbs = theatre.parts[name]
    mid, out, arms = np.mean(eyes, 0)[0], [], len(limbs) - 2
    for i, (a, b, c, *_) in enumerate(limbs):
        side = (-1, 1)[i - arms] if i >= arms else (1 if a[0] > mid else -1)
        up, low = pose[(0 if side < 0 else 1) + (2 if i >= arms else 0)]
        now = [np.arctan2(q[1] - p[1], q[0] - p[0]) for p, q in ((a, b), (b, c))]
        u = wrap(pi / 2 - side * up - now[0])
        out.append((u, wrap(pi / 2 - side * low - now[1] - u)))
    return out


# left arm, right arm, left leg, right leg; each upper and lower
HANG = [(.18, .05), (.18, .05), (.05, 0), (.05, 0)]
STAR = [(2.2, 2.6), (2.2, 2.6), (.9, .5), (.9, .5)]
MARCH = [(1.5, 2.9), (.3, .2), (1.5, .1), (.1, .0)]
HCRAM = [(.3, .2), (1.5, 2.9), (.1, .0), (1.5, .1)]
SHRUG = [(1.2, 2.6), (1.2, 2.6), (.5, -.5), (.5, -.5)]
KICK = [(1.9, 1.2), (.7, 2.2), (.0, -.1), (1.7, 1.5)]
KCIK = [(.7, 2.2), (1.9, 1.2), (1.7, 1.5), (.0, -.1)]
CRUX = [(1.57, 1.57), (1.57, 1.57), (.12, -.05), (.12, -.05)]
YANK = [(2.9, 3.0), (2.9, 3.0), (1.3, 2.2), (1.3, 2.2)]


def mix(a, b, t):
    return [tuple(x + (y - x) * t for x, y in zip(p, q)) for p, q in zip(a, b)]


WIDE = 3.25
CLAWS = [(x, 509) for x in (-1027, -704, -333, -96, 307, 976)]  # the holes in the points of WHO'S


def puppets(s, f):
    theatre, picture, texture = live(s)
    b = beats(f)
    boss = dict(boss="whos")
    if f < F(118):
        n = f - F(117)
        y, z = at([-120, 30, -14, 0, 0, -10, -90, -300, -450, -545, -545], n), at([1.25, 1.0, 1.03, 1.0, 1.0, .98, .86, .60, .40, .30, .30], n)
        wide = at([1, 1, 1, 1, 1, 1, 1.12, 1.6, 2.5, 3.25, 3.25], n)
        turn = at([.05, -.03, .012, 0], n)
        cords = [(c[0] * z * wide, c[1] * z + y - 10, c[0] * z * wide, c[1] * z + y + at([0, 0, 0, 0, 300, 800, 1400, 2000], n) + 1) for c in CLAWS]
        texture.write(np.zeros((1440, 2560, 2), "f4").tobytes())
        flip = n >= 5
        if not flip:
            boss = dict(boss="whosb")
        return s.shader("strings", troupe=picture, bossat=(0, y, z, turn), wide=wide, cord=np.array((cords + [cords[0]] * 24)[:24], "f4"), cords=6 if n > 4 else 0, thick=7, bow=0, ringgap=70 if not flip else 0, run=-n * .3, shadow=0, zoom=1, at=(0, 0),
                        ground=RED if not flip else K, rays="#C40010" if not flip else "#38000A", body=W, string_=RED if flip else K, joint=RED, bossink=K if not flip else RED, fan=0 if not flip else 40, eyes=0, **boss)
    t = b % 1
    if f < F(119):
        n = f - F(118)
        steps = [(0, YANK), (1, STAR), (3, HANG), (5, STAR), (8, MARCH)]
        names, span, size, x0 = "IN", 760, 1.12, 0
        ylift = at([90, -40, 20, 0, 0, -40, 0, 0, -20], n)
        rail = (0, -545, .30, .03 * sin(n * .9))
        look = dict(ground="#8A000C", string_=K, joint=RED, body=W, bossink=K, rays="#16000A")
    else:
        n = f - F(119)
        steps = [(0, STAR), (2, SHRUG), (3, MARCH), (5, KICK), (6, HCRAM), (8, KCIK), (9, HANG)]
        names, span, size, x0 = "CONTRoL?", 314, .93, 0
        ylift = at([240, 0, 12, -14, 0, -20, -4, -30, -60, -520], n)
        rail = (0, at([-515, -560, -548], n) - 3 * n, .30, .03 * sin(n * 1.7))
        flip = n >= 5
        look = dict(ground=K, string_=RED, joint=RED, body=W, bossink=RED, rays=WINE) if not flip else dict(ground=RED, string_=K, joint=RED, body=W, bossink=K, rays="#C40010")
    k = sum(n >= a for a, _ in steps) - 1
    now, before = steps[k], steps[max(k - 1, 0)]
    pose = mix(before[1], now[1], at([.7, 1.0, 1.06, 1.0], n - now[0]) if k else 1.0)
    cast = []
    for i, name in enumerate(names):
        wave = sin(i * 1.9 + n * .8)
        cast.append((name, size, x0 + (i - (len(names) - 1) / 2) * span, -235 + ylift + 26 * wave * (names != "IN"), .05 * wave, bends(theatre, name, [(u + .12 * wave, l - .15 * wave) for u, l in pose])))
    white, red, hooks = theatre.draw(cast)
    texture.write(np.dstack([white, red]).astype("f4").tobytes())
    rx, ry, rz, rt = rail
    cords = []
    ends = [h for pair in hooks for h in pair]
    for i, e in enumerate(ends):
        c = min(CLAWS, key=lambda c: abs(c[0] * WIDE * rz * (.6 if len(ends) < 5 else 1) - e[0]))
        q = np.array([[cos(rt), -sin(rt)], [sin(rt), cos(rt)]]) @ (np.array(c) * (WIDE * rz, rz)) + (rx, ry)
        cords.append((*q, *e))
    return s.shader("strings", troupe=picture, bossat=rail, wide=WIDE, cord=np.array((cords + [cords[0]] * 24)[:24], "f4"), cords=len(cords), thick=5.5, bow=5 * (n % 3 == 0), ringgap=0, run=n * .37, shadow=60 if look["ground"] == RED else 0, zoom=1, at=(0, 0), fan=40 if look["ground"] == RED else 0, eyes=1.0, ghost=(0, 0, 0) if look["ground"] == RED else (1.9, 260 * sin(n * .5), 330), **boss, **look)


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


def you(s, f):
    n = f - AH[0]
    turn = at([1.42, 1.3, 1.05, .62, .22, .05, 0, 0, 0], n)
    p = standing(s, "you", [(turn * (1 + .10 * i), 0, 0, 0) for i in range(3)], cam=(0, 150, -2700 + 45 * n), aim=(0, 90, 0), lamp=(-1500, -1500, -2300), power=voice(s), pool=1500, sides=ICE)
    return s.shader("fallen", src=p, down=500 + 300 * n, ground_y=520, power=voice(s) ** .5, string_=RED)


def could(s, f):
    n = f - AH[1]
    reach = at([110, 230, 400, 620, 900, 1250, 1750, 2500, 3600, 5000], n)  # length of the shadows; they pass under us at 1200
    return standing(s, "could", [(0, 0, 0, 0)] * 5, depth=30, cam=(0, -330, -3300 + 60 * n), aim=(0, 330, 0), lens=1500, lamp=(0, 690 - 1400 * (1500 + reach) / reach, 1500), power=voice(s), back=1, tones=6, reach=2300, ground=ICE)


def stop(s, f):
    n, v = f - AH[2], voice(s)
    return s.shader("skin", word="poster:chango:STOP", press=1.0 * at([.35, .8, 1.05, 1.15, 1.2, 1.2, 1.15, 1.0, .8, .6], n), gap=30, width=3.2 + 3 * v, sway=.25, seed=n * .05, amp=125, size=(.95, .95), one=(v ** 2.6, v ** 1.15, v ** .72), two=(.02 * v, .15 * (.1 + v), .32 * (.12 + v)))


def this(s, f):
    n, v = f - AH[3], voice(s)
    c = cols("this")[-1]
    out = [3, 5, 7, 8]  # the frames in which T, H, I and S go dark
    left = sum(n < x for x in out) / 4
    return s.shader("lamp", word="this", at=((c[0] + c[1]) / 2, (c[2] + c[3]) / 2), radius=(c[1] - c[0]) / 2 - 2, lit_=[1.0 if n < x else 0.0 for x in out], ambient=left, power=2.0 * (.15 + .85 * left) if left else .12, run=n * .03, one=RED, two="#FFD9D0", zoom=at([1.06, .97, .95, .94, .93, .92, .91, .90, .89, .88, .87], n))


def why(s, f):
    n = f - AH[4]
    lean = at([-.12, -.25, -.35, -.41, -.45, -.48, -.50, -.52, -.54, -.56, -.58], n)
    return standing(s, "why", [(-.05, lean, 0, 0), (0, lean, 0, 0), (.05, lean, 0, 0)], depth=110, cam=(0, 610, -1250), aim=(0, -130, 0), lens=1050, lamp=(0, 900, -1500), power=voice(s), tones=5, bright=2.6, reach=1300, sides=RED)


def dont(s, f):
    n = f - AH[5]
    p = [(2.3 * (1 - ease((n - .6 * i + 1.2) / 4.5)), 0, 0, 0) for i in range(5)]
    return standing(s, "dont", p, cam=(0, 330, -2150 + 40 * n), aim=(0, 30, 0), lens=1500, lamp=(1300, -900, -2300), power=voice(s), sides=RED, pool=1700, ground="#0A4A80")


def anchors(name, count):
    """Points on the letters from which a string can run straight out of the frame without crossing another."""
    if ("a", name) not in ROWS:
        d, out = np.load(shapes.SHAPES / f"{name}.npz")["sil"], []
        for i in range(count):
            a = 2 * pi * (i + .5) / count
            for r in list(range([330, 700][i % 2], 1500, 10)):
                x, y = r * cos(a) * 1.0, r * sin(a) * .8
                if abs(x) < 1270 and abs(y) < 700 and d[int(y + 720), int(x + 1280)] < -34:
                    out.append((x, y, 1900 * cos(a), 1900 * .8 * sin(a)))
                    break
        ROWS["a", name] = out
    return ROWS["a", name]


def you2(s, f):
    n, v = f - AH[6], voice(s)
    pts = anchors("younear", 20)
    return s.shader("taut", word="younear", cord=np.array((pts + [pts[0]] * 24)[:24], "f4"), cords=len(pts), zoom=at([.62, .84, .90, .92, .935, .95, .965, .98, .99, 1.0, 1.01], n), power=v, tremble=20 * v, run=n, at=(0, 0), face=W, string_=RED, deep="#06243F")


def stopit(s, f):
    n = f - AH[7]
    left = LAST - f
    grow = at([0, 4, 0, -4, -14, -30, -50, -80, -200], n)
    z = at([1.25, 1.02, 1.0, 1.0, 1.02, 1.05, 1.1, 1.2], n)
    if left <= 3:
        return s.layers([], ground=RED)
    return s.layers([rings("stopit", [WINE, RED], gap=60, phase=-n * .3, lo=0, scale=z), solid("stopit", K, grow=grow, scale=z)] if n < 5 else [solid("stopit", K, grow=grow, scale=z)], ground=RED)


PLAN = [(104, im), (105, lambda s, f: terrace(s, f - F(105), False)), (106, control), (108, im2), (109, lambda s, f: terrace(s, f - F(109), True)), (110, control2), (112, squeeze), (114.5, lock), (116, cage), (117, puppets),
        ]


def draw(s, f):
    return ([g for b, g in PLAN if f >= F(b)] if f < AH[0] else [g for a, g in zip(AH, (you, could, stop, this, why, dont, you2, stopit)) if f >= a])[-1](s, f)
