"""Beats 163 to 176: being seen. The film looks back at the viewer. See ../PLAN.md for the hand-overs.

163.0  DO YOU KNOW          the letters are squeezed out of the black hole, which is the O of YOU
163.5  WHAT IT'S LIKE       the hole becomes a peephole and the words lean into it
164.0  TO, 164.5 ONLY       the O of TO is a spotlight; in it stands ONLY, tiny, and throws three long shadows of itself at us
165.0  EXIST                a body of flesh as long as all of it is seen; then only where the gaze falls; the gaze shuts
166.0  WHILE SOMEONE IS     the closed eyelid. 166.5 it flies up: WATCHING is the white of the eye and again the iris; it follows, blinks, is many, shuts
168.0  IT'S ALMOST, 168.5 FUNNY    the letters are one laughing face; at 168.75 the same word is another, ugly one
169.0  WHY AREN'T, 169.5 YOU, 170.0 LAUGHING?   knives; an O that stares; a laugh that will not stop
171.0  THIS ISN'T ME (upper teeth) TALKING (lower teeth)   bites, chatters, opens on another mouth; 172 we go through it; 173 it bites the frame shut
173.0  LET ME, 173.5 OUT, 174.0 OUT   the picture is a skin and is beaten from behind; 174.25 it tears, behind the tear is light and a door
174.6  THERE IS NO DOOR     175 the door opens on wall, 175.5 the wall's door opens on wall, then pink
"""
import json
from math import atan2, pi
from pathlib import Path

import numpy as np

import shapes
from engine import linear
from film import ink, line, rays, rings, solid, stack
from stage import beats, frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)

FIRST, LAST = frame_at(163), frame_at(176)
CUTS = [frame_at(b) for b in (165, 166, 168, 169, 171, 173, 174.55)]

W, K = "#FFF6DC", "#000000"
YELLOW, GOLD, FLESH, PINK, RED, WINE, SICK, SKIN = "#FFE100", "#FFB800", "#FF9E9E", "#FF1E8C", "#D4001F", "#4A0010", "#9BE800", "#FF6F7D"


def light(f):
    return dict(bloom=0.0, grain=0.012)


def at(seq, n):
    return seq[min(max(n, 0), len(seq) - 1)]


# ---------------------------------------------------------------- DO YOU KNOW WHAT IT'S LIKE TO ONLY EXIST

def know(s, n):
    z = at([.40, .80, .96, 1.0, 1.02, 1.22, 1.55, 2.1], n)
    p = s.layers([rings("know", [YELLOW, GOLD], gap=64, phase=-.35 * n, lo=0, scale=z), stack("know", [K, RED, K, YELLOW], zoom=.955, n=60, per=2, scale=z), solid("know", K, grow=16, scale=z), ink("know", [W, RED], scale=z)], ground=YELLOW)
    return p


def like(s, n):
    z = at([.9, 1.0, 1.0, 1.0, 1.0, 1.02], n)
    return s.layers([rays(None, [WINE, K], count=30, phase=n * .4, twist=1.6, region=0), solid("like", K, grow=14, scale=z), ink("like", [FLESH, W], scale=z, rot=at([-.40, -.03, -.02, .15, .14, -.05], n))], ground=K)


def only(s, n, size=.40):
    return s.shader("only", word="only", size=size, foot=60, sway=[-1.5, -1.1, -.7, -.25, .2, .3][n % 6] if n >= 0 else -1.6, spread=1.5, long_=640, pool=430, run=.4 * n, floor_=RED, line_=WINE, wall_=RED, one=W, two=FLESH, shade=K, light_=GOLD)


def start(s, b, f):
    if b < 163.5:
        n = f - FIRST
        return s.shader("lens", src=know(s, n), inner=know(s, 0), at=(0, -2), to=(0, 0), radius=at([210, 176, 170, 172, 176], n), zoom=1, barrel=0, rim=0, inner_on=0, rim1=K, rim2=K)
    if b < 164:
        n = f - frame_at(163.5)
        return s.shader("lens", src=know(s, 5 + (n > 2)), inner=like(s, n), at=at([(0, 0), (0, 0), (0, 0), (-170, 0), (-165, 0), (60, 0)], n), to=(0, 0), radius=at([430, 700, 706, 700, 704, 760], n), zoom=at([.62, 1.0, 1.0, 1.02, 1.04, 1.1], n), barrel=at([.2, .1, .0, .0, .3, .8], n), rim=20, inner_on=1, rim1=K, rim2=GOLD)
    n = f - frame_at(164)
    stand = only(s, n - (frame_at(164.5) - frame_at(164)), .42)
    o = (480, -25)
    if b < 164.5:
        z = at([1.9, 1.08, 1.0, 1.0, 1.02], n)
        at_ = dict(scale=z, pivot=o, pos=(o[0] * at([.4, .9, 1, 1, .96], n), -25))
        ground = s.layers([rings("to", [FLESH, SKIN], gap=40, phase=-.6 * n, lo=0, **at_), solid("to", K, grow=18, **at_), rings("to", [RED, WINE], gap=34, duty=1, phase=.5 * n, hi=0, **at_), line("to", W, w=9, off=-16, **at_)], ground=FLESH)
        c = at_["pos"]
        # the opening of the O is the only light
        return s.shader("lens", src=ground, inner=stand, at=c, to=(0, 40), radius=476 * z, zoom=.62 * z, barrel=0, rim=14, inner_on=1, rim1=K, rim2=W)
    return stand


def exist(s, b, f):
    n = f - frame_at(165)
    late = n - (frame_at(165.5) - frame_at(165))
    spots = [(0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (60, -20), (-760, 10), (-700, 20), (740, 0), (250, 0), (0, 0)]
    spans = [(1, 1)] * 4 + [(1500, 900), (1050, 640), (800, 640), (780, 600), (820, 640), (1100, 260), (1330, 46)]
    size = at([1.12, 1.02, 1.0, 1.0, 1.0], n)
    gaze, span, loose = np.array(at(spots, n)), np.array(at(spans, n)), at([0, 0, 0, 0, .25, .5, .8, 1.0, 1.0, 1.15, 1.4], n)
    crumbs = s.layers([], ground=K)
    if n >= 4:
        xy, which = s.inside("exist", 5200, 5)
        rng = np.random.default_rng(9)
        r, turn = rng.random((5200, 3)), rng.normal(size=(5200, 3))
        v = np.abs(xy - gaze) / span
        away = np.clip((v[:, 1] + v[:, 0] ** 2 - 1) * span[1] / 700, 0, 1.6)[:, None] ** .8 * loose
        out = (xy - gaze) / (np.linalg.norm(xy - gaze, axis=1, keepdims=True) + 1)
        place = np.c_[xy + away * (out * 260 * r[:, :1] + turn[:, :2] * 170), turn[:, 2] * 500 * away[:, 0]]
        inks_ = np.array([linear(x)[:3] for x in (SKIN, FLESH, RED, GOLD)])
        which = np.digitize(xy[:, 0], [-740, -190, 130, 520])
        crumbs = s.swarm(crumbs, "EXIST", place, (46 + 40 * r[:, 1]) * np.clip(1.25 - .85 * away[:, 0], .22, 1.2), inks_[(r[:, 2] * 4).astype(int)], which=which, turns=turn * away * 1.6)
    return s.shader("exist", word="exist", gaze=at(spots, n), span=at(spans, n), all_=float(n < 4), crumbs=crumbs, run=-.3 * n, size=size, flesh=FLESH, fold=RED, glow=GOLD)


# ---------------------------------------------------------------- WHILE SOMEONE IS WATCHING

def eye(s, b, f):
    n = f - frame_at(166)
    m = n - (frame_at(166.5) - frame_at(166))
    if m < 0:
        o, low, look = at([0, 0, 0, 0, 0], n), at([900, 800, 790, 790, 640], n), (0, 0)
    else:
        #        166.5 up ...              167 darts .................  167.5 many ................ shut
        o = at([.62, 1.05, 1.0, 1.0, 1.0, .97, 1.02, 1.0, .30, 1.0, 1.04, 1.0, 1.0, 1.0, .5, .06], m)
        low = at([300, 0], m)
        look = at([(0, -20), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (-430, 40), (-470, 40), (-100, 60), (440, -50), (470, -50), (-1100, -560), (-300, 200), (500, 420), (900, -300), (900, 0)], m)
    many = 1.0 if m < 11 else 3.0
    late = m >= 11
    pal = dict(skin1=FLESH, skin2=SKIN, line_=RED, white_=W, iris1=GOLD, iris2=K, vein=RED, back=K)
    if 3 <= m < 6:
        pal |= dict(iris1=RED, skin1=GOLD)
    if m >= 6:
        pal |= dict(iris1=SICK)
    if late:
        pal |= dict(skin1=GOLD, skin2=FLESH, iris1=SICK if m % 2 else YELLOW)
    R = at([250, 262, 270, 340, 330, 325, 262, 262, 262, 290, 290, 330], m)
    P = R * at([.70, .56, .40, .80, .76, .72, .30, .30, .4, .62, .60, .5], m)
    word = s.layers([solid("exist", RED, scale=.9)], ground=K)
    return s.shader("eye", up="while", down="watching", ring="iris", seen=word, ball="eye", lower=low, open=o, spin=.12 * m, pupil=P, many=many, run=-.25 * n, veins=.25 + .06 * max(m, 0), near_=at([1, 1, 1, 1, 1, 1, 1.42, 1.36, 1.2, 1.3, 1.34, 1], m) if m >= 0 else 1, fade_seen=at([1, 1, 1, 1, 1, 1, 0], m), irisr=R, gaze=look, **pal)


# ---------------------------------------------------------------- IT'S ALMOST FUNNY. WHY AREN'T YOU LAUGHING?

def funny(s, b, f):
    n = f - frame_at(168)
    if b < 168.5:
        lean = at([-.14, .05, -.02, .03, .10], n)
        k = dict(rot=lean, scale=at([1.05, .94, .92, .92, .90], n), skew=at([.2, -.1, .04, -.05, -.16], n))
        p = s.layers([rings("almost", [PINK, SKIN], gap=70, phase=-.4 * n, lo=0, **k), stack("almost", [WINE, K], step=(5, 12), n=16, per=16, **k), solid("almost", K, grow=15, **k), ink("almost", [GOLD, W], **k)], ground=PINK)
        return s.shader("shake", src=p, jerk=at([0, 0, 0, 16, -30, 50], n), bandy=1100, swell=at([0, 0, 0, .12, .25, .42], n), seedy=n * 2, pull=(-10, 160))
    n = f - frame_at(168.5)
    if n < 3:
        k = dict(scale=at([1.12, .96, .98], n), rot=at([.05, -.03, .02], n))
        return s.layers([rays(None, [PINK, RED], count=26, phase=.5 * n, centre=(0, 200), region=0), solid("funny", K, grow=22, **k), ink("funny", [GOLD, W], **k)], ground=RED)
    n -= 3
    k = dict(scale=at([1.0, 1.0, 1.05], n), stretch=at([(1.0, .96), (1.0, 1.0), (1.0, 1.1)], n))
    p = s.layers([rings("ugly", [WINE, K, RED, K], gap=22, phase=.7 * n, lo=0, **k), stack("ugly", [RED, K], step=(0, 16), n=14, per=2, **k), solid("ugly", K, grow=12, **k), ink("ugly", [SICK, W], **k)], ground=K)
    return s.shader("shake", src=p, jerk=at([26, 0, 60], n), bandy=300, swell=at([.25, .3, .45], n), seedy=n * 1.7, pull=(-180, 260))


def laugh(s, n):
    k = dict(scale=at([.70, .98, .96, .97, .98], n))
    return s.layers([rings("laughing", [GOLD, YELLOW], gap=54, phase=-.6 * n, lo=0, **k), stack("laughing", [K, WINE], step=(-6, 12), n=12, per=12, **k), solid("laughing", K, grow=12, **k), ink("laughing", [RED, W], **k)], ground=GOLD)


def why(s, b, f):
    n = f - frame_at(169)
    foot = (40, 712)
    if b < 169.5:
        k = dict(pivot=foot, pos=foot, scale=at([1.7, 1.12, 1.0, 1.0, 1.02], n))
        if n > 2:
            k["scale"] = at([1.22, 1.16], n - 3)
            k["rot"] = at([.05, .03], n - 3)
            return s.layers([rays(None, [SICK, "#6FB800"], count=34, phase=.5 * n, centre=foot, region=0), stack("why", [K], zoom=.90, n=20, per=1, centre=foot, **k), solid("why", K, grow=14, **k), ink("why", [RED, W], **k)], ground=SICK)
        return s.layers([rays(None, [RED, K], count=34, phase=.5 * n, centre=foot, region=0), stack("why", [WINE, K], zoom=.90, n=20, per=1, centre=foot, **k), solid("why", K, grow=14, **k), ink("why", [SICK, W], **k)], ground=K)
    if b < 170:
        n = f - frame_at(169.5)
        c = (-70, 28)
        z = at([1.0, 1.04, 1.07, 1.12, 1.5, 3.4], n)
        k = dict(pivot=c, pos=(c[0] * at([1, 1, 1, .8, .5, 0], n), c[1] * at([1, 1, 1, .8, .5, 0], n)), scale=z)
        p = s.layers([rings("you", [SICK, K], gap=46, phase=-.5 * n, lo=0, **k), solid("you", K, grow=20, **k), rings("you", [FLESH, SKIN], gap=30, phase=.4 * n, hi=0, **k), ink("you", [None, W], **k)], ground=SICK)
        r = at([215, 70, 62, 58, 150, 400], n)
        return s.shader("lens", src=p, inner=laugh(s, 0), at=k["pos"], to=(0, 0), radius=r * (1 if n < 4 else 1.7), zoom=at([.1, .1, .1, .1, .28, .8], n), barrel=0, rim=26 if n < 5 else 60, inner_on=float(n > 3), rim1=RED, rim2=K)
    n = f - frame_at(170)
    if b < 170.5:
        p = laugh(s, n)
        return s.shader("shake", src=p, jerk=at([0, 34, 0, -26, 10], n), bandy=520, swell=at([-.2, .16, 0, .1, 0], n), seedy=n * 1.3, pull=(0, 0))
    n = f - frame_at(170.5)
    k = dict(scale=at([1.0, 1.0, 1.04, 1.3, 2.2], n), pivot=(890, -480) if n > 2 else (0, 0), pos=(at([0, 0, 0, 700, 300], n), at([0, 0, 0, -330, -80], n)))
    p = s.layers([rings("cackle", [RED, WINE], gap=30, phase=.6 * n, lo=0, **k), stack("cackle", [K, SICK], step=(9, 9), n=12, per=3, **k), solid("cackle", K, grow=10, **k), ink("cackle", [RED, W], **k)], ground=RED)
    return s.shader("shake", src=p, jerk=at([-46, 0, 60, 0, 0], n), bandy=at([420, 700, 330, 500, 500], n), swell=at([.2, 0, .25, .1, 0], n), seedy=2 + n * 2.3, pull=at([(0, 0), (0, 0), (-500, 0), (0, 0)], n))


# ---------------------------------------------------------------- THIS ISN'T ME TALKING

def jaws(s, gape, pal, n, deep=None, deepsize=0.0, tilt=0.0, slip=(0, 0), twist=2.0, bend=.45, hop=0.0, hopseed=0.0, size=1.0):
    t1, t2, g1, g2, a, b = pal
    return s.shader("teeth", up="upper", down="lower", gape=gape, bend=bend, hop=hop, hopseed=hopseed, run=.35 * n, tilt=tilt, twist=twist, slip=slip, tooth1=t1, tooth2=t2, gum1=g1, gum2=g2, ink_=K, throat1=a, throat2=b,
                    deep=deep or s.last("nothing"), deepsize=deepsize if gape > 100 else 0, upat=(0, -264), downat=(0, 116), size=(size, .82 * size))


PALS = [(W, W, RED, WINE, WINE, K), (FLESH, GOLD, SICK, "#2F6B00", K, "#1E4A00"), (W, SICK, PINK, RED, RED, K), (W, W, RED, WINE, GOLD, K)]


def talking(s, b, f):
    n = f - frame_at(171)
    if b < 172:
        gape = at([0, 0, 190, 0, 0, 230, 540, 560, 260, 300, 320], n)
        slip = at([(0, 0), (0, 0), (-14, 0), (10, 0), (0, 0), (20, 0), (0, 0), (0, 0), (-24, 0), (24, 0), (0, 0)], n)
        inner = jaws(s, at([80, 80, 60, 0, 0, 0, 0, 200, 40, 260, 0], n), PALS[1], n)
        return jaws(s, gape, PALS[3 if b >= 171.5 else 0], n, inner, .20 + .012 * max(n - 5, 0), slip=slip, hop=at([0, 0, 40, 0, 0, 60, 0, 0, 150, 150, 150], n), hopseed=1.37 * (n if n < 8 else 8), tilt=at([0, 0, .01, -.01, 0, .02, 0, 0, -.02, .02, 0], n))
    n = f - frame_at(172)
    m = f - frame_at(172.5)
    if m < 0:
        z = at([.72, 1.0], n)
        mouth = jaws(s, at([420, 440, 430, 60, 80], n), PALS[1], n, jaws(s, 0, PALS[2], n), .24, hopseed=n * 1.37, slip=(at([0, 16, 0, -20, 20], n), 0), hop=at([0, 40, 60, 130, 150], n))
        return jaws(s, 1150, PALS[3], n + 11, mouth, z) if z < 1 else mouth
    # the teeth come loose and hammer one by one, then the bite
    return jaws(s, at([330, 300, 240, 210, 0, 0], m), PALS[2], n, hopseed=1.37 * (m // 2), hop=at([420, 380, 400, 340, 0, 0], m), tilt=at([.17, .15, -.15, -.13, 0, 0], m), size=at([1.22, 1.18, 1.16, 1.14, 1, 1], m), bend=.2, twist=5)


# ---------------------------------------------------------------- LET ME OUT. THERE IS NO DOOR.

def press(s, b, f):
    n = f - frame_at(173)
    a, c = frame_at(173.5) - frame_at(173), frame_at(174) - frame_at(173)
    k = dict(tear=0, behind=s.last("nothing"), size=.94, shine=W, dark=K, run=0)
    if n < a:                                            # letters L E T M E
        blows = [[280, 280, 280, 60, 60], [220, 220, 220, 60, 60], [150, 150, 150, 280, 280], [140, 140, 140, 230, 230], [130, 130, 130, 200, 200]]
        k |= dict(word="letme", punch=at(blows, n), dome=at([420, 280, 420, 300, 260], n), at=at([(0, -360), (0, -360), (0, 360), (0, 360), (0, 360)], n), light_=(-.6, -.8), one=FLESH, two=RED, low1=WINE, low2=K, angle=pi / 2, gap=52)
    elif n < c:
        m = n - a
        blows = [[290, 160, 160], [200, 150, 150], [150, 170, 290], [140, 150, 230], [130, 140, 200]]
        k |= dict(word="out", punch=at(blows, m) + [0, 0], dome=at([460, 300, 440, 330, 290], m), at=at([(-820, 0), (-820, 0), (860, 0), (860, 0), (860, 0)], m), light_=(.6, -.8), one=GOLD, two=K, low1=RED, low2=WINE, angle=pi / 2 + .5, gap=52)
    else:
        m = n - c
        k |= dict(word="out", punch=[at([330, 240, 300, 230, 200, 180], m)] * 3 + [0, 0], dome=at([800, 420, 560, 300, 160, 60], m), at=(0, 0), light_=(-.1, -1), one=W, two=PINK, low1=RED, low2=K, angle=0, gap=46, size=.98,
                  tear=at([0, 10, 80, 190, 360, 700], m), behind=door(s, frame_at(174.55) - 1))
    return s.shader("press", **k)


def door(s, f):
    n = f - frame_at(175)
    if f >= LAST - 2:
        return s.layers([], ground=PINK)
    m = f - frame_at(175.5)
    one = at([.62, 1.25, 1.62, 1.75, 1.85], n) if n >= 0 else 0
    two = at([.75, 1.6, 1.9], m) if m >= 0 else 0
    #        1870 (in the tear) ...... 175 .......................... 175.5
    x = at([-1500, -1420, -1250, -980, -620, -240, 560, 760, 640, 420, 200, -160, -60, 0, 0], n + 6)
    z = at([-1150, -1180, -1260, -1340, -1400, -1420, -1240, -1120, -1090, -1080, -1070, -960, -720, -470, -60], n + 6)
    look = at([-80, -80, -60, -40, -20, 0, 0, 60, 40, 20, 0, 0, 0, 0, 0], n + 6)
    yaw = atan2(x - look, -z)
    walls = [RED, SKIN, PINK] if n < 0 else [K, SKIN, PINK]
    return s.shader("door", word="door", no="no", swing=[one, two], cam=(x, 0, z), yaw=yaw, depth=130, slam=at([1, .4, 0], n) if n >= 0 else 0, paint=[GOLD, W], back_=[WINE, PINK], knob=PINK, black_=K, trim=W,
                    face=walls, side=[WINE if n < 0 else RED, RED, RED], joint=[K if n < 0 else GOLD, WINE, RED])


def draw(s, f):
    b = beats(f)
    for until, scene in ((165, start), (166, exist), (168, eye), (169, funny), (171, why), (173, talking), (174.55, press)):
        if b < until:
            return scene(s, b, f)
    return door(s, f)
