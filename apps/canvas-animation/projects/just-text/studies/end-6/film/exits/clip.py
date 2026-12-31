"""Beats 37 to 48: every way out, and none works. The full stop is thrown from one to the next, twice as fast from 43 on, until it is the stop sign itself."""
from math import cos, hypot, pi, sin
from pathlib import Path

import numpy as np

import shapes
from stage import flight, frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
import film  # noqa: E402  the flat looks
from film import fit, ink, solid, stack  # noqa: E402

film.SHAPES = HERE / "output-shapes"

FIRST, LAST = frame_at(37), frame_at(48)
W, K, RED = "#FFFFFF", "#000000", "#FF2A1F"
BLUE, LEMON, LIME, PINK, CYAN, VIOLET, ORANGE, ICE, GREEN = "#2010FF", "#FFED00", "#ACFF00", "#FF1E9E", "#00E5FF", "#6500CC", "#FF8A00", "#C9F8FF", "#00A84F"
F = frame_at
HUBQ = (-618, -20)  # the middle of the Q in its drawing


def light(f):
    return dict(bloom=0.0, grain=0.012)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def after(f, *at):
    """Which of these beats we are after, and how many frames ago it was."""
    k = max(i for i, b in enumerate(at) if f >= F(b))
    return k, f - F(at[k])


def bar(x1, y1, x2, y2, w, c):
    return dict(look="flat", colours=[c], clipBox=((x1 + x2) / 2, (y1 + y2) / 2, hypot(x2 - x1, y2 - y1) / 2, w / 2), clipRot=float(np.arctan2(y2 - y1, x2 - x1)))


# ---- where the full stop is
HEAD, HUB = (-292, -210), (-582, -14)
STROKE = [(-1180, 230), (1130, -250), (-1130, -330), (1120, 60)]
HINGE, ARM = (0, -500), 900  # the gate of HALT, and how far from its hinge the lamp hangs
CLOSER, CORNER = (-1090, -560), (1280, -720)
WAY = [
    (F(37), *HEAD, 104), (F(38) - 1, *HEAD, 104),
    (F(39), *STROKE[0], 100), (F(39) + 4, *STROKE[1], 100), (F(39) + 7, *STROKE[2], 100), (F(39) + 10, *STROKE[3], 100),
    (F(40), 1120, 60, 110, 60), (F(40) + 1, 1120, 60, 110), (F(40) + 2, 590, -440, 110), (F(40) + 3, -80, -490, 110, 30), (F(40) + 4, -330, -490, 110), (F(40) + 5, -560, -490, 114), (F(40) + 6, -760, -500, 120), (F(40) + 7, -880, -505, 128), (F(41) - 1, -900, -500, 130),
    (F(42) + 5, 520, -430, 160), (F(42) + 6, 660, -560, 130), (F(42) + 7, 800, -640, 116), (F(43) - 3, 930, -665, 110), (F(43) - 1, 1070, -625, 102), (F(43), 1090, -590, 100), (F(43) + 1, 900, -470, 96, 0), (F(43) + 2, 330, -250, 92), (F(43) + 3, -330, -290, 88), (F(43) + 4, -930, -480, 84), (F(43.5), *CLOSER, 84),
    (F(44.5) - 1, *CLOSER, 84), (F(44.5), -760, -470, 92), (F(44.5) + 1, -20, -250, 96), (F(44.5) + 2, 720, -70, 100), (F(44.5) + 3, 1206, 30, 150), (F(44.5) + 4, 560, -330, 104, 60), (F(45), 20, -560, 106, 40),
    (F(45) + 1, -20, -450, 110), (F(45) + 2, -70, -190, 116), (F(45) + 3, -210, 60, 128), (F(45) + 4, -420, 70, 160), (F(45.5), -630, 0, 300),
]


def ball(s, f, picture, **k):
    x, y, r, long, lean = flight(f, WAY)
    return s.ball(picture, x, y, r, k.pop("long", long), k.pop("lean", lean), **k)


LEGS = [  # neck to hip, both arms, both legs: a man who runs, in two drawings
    [((30, -150), (-45, 130), 190), ((30, -115), (200, 5), 120), ((200, 5), (345, -110), 110), ((10, -115), (-185, -50), 120), ((-185, -50), (-280, 115), 110), ((-45, 120), (190, 235), 150), ((190, 235), (165, 560), 130), ((-45, 130), (-185, 345), 150), ((-185, 345), (-470, 420), 130)],
    [((20, -160), (-20, 130), 190), ((20, -120), (95, 60), 120), ((95, 60), (265, 25), 110), ((10, -120), (-130, 40), 120), ((-130, 40), (-90, 215), 110), ((-20, 120), (85, 350), 150), ((85, 350), (-10, 640), 130), ((-20, 130), (30, 370), 150), ((30, 370), (-240, 500), 130)]]


def runner(s, x, pose):
    """The X of EXIT, up and running, with the full stop for a head."""
    man = None
    for c, more in ((GREEN, 40), (W, 0)):
        bars = [bar(x + p[0], p[1], x + q[0], q[1], w + more, c) for p, q, w in LEGS[pose]]
        ends = [(x + e[0], e[1], (w + more) / 2, 1, 0) for p, q, w in LEGS[pose][:5] for e in (p, q)][:8], [(x + e[0], e[1], (w + more) / 2, 1, 0) for p, q, w in LEGS[pose][5:] for e in (p, q)][:8]
        part = s.ball(s.ball(s.layers(bars, ground=None), ends[0], colour=c), ends[1], colour=c)
        man = part if man is None else s.over(man, part)
    return s.ball(man, x + 75, -330 - 24 * pose, 112, 1.0, 0)


def exit_(s, f, n):
    """The sign that hangs over every door. The X runs out through the door and comes in again on the left."""
    k, g = after(f, 37, 37.35, 37.67, 37.93)
    z = pick(n, 1.10, .965, .985)
    at = lambda bits, c=W, **q: solid("exit", c, cellBits=bits, scale=z, **q)
    room = dict(look="flat", colours=[K], clipBox=(382 * z, 0, 222 * z, 676 * z))
    if k in (0, 3):
        return s.ball(s.layers([at(0b1001), room, at(0b0100), at(0b0010)], ground=GREEN), HEAD[0] * z, HEAD[1] * z, 104 * z, 1.0, 0)
    x, pose = [(-40, 0), (200, 1), (440, 0)][min(g, 2)] if k == 1 else [(-1230, 1), (-860, 0), (-560, 1)][min(g, 2)]
    man = runner(s, x, pose)
    stage = s.over(s.layers([at(0b1001), room], ground=GREEN), s.shader("inside", src=man, box=(382 * z, 0, 205 * z, 660 * z)), s.layers([at(0b0100)], ground=None))
    return s.over(stage, s.shader("inside", src=man, box=(-1280 + .5 * (1280 + 145 * z), 0, .5 * (1280 + 145 * z), 720)))


def quit_(s, f, n):
    """The Q drops off the sign, lands and rolls out of the word like a wheel. The full stop was its hub, and is left behind."""
    z, floor = .80, 604
    x = pick(n, HEAD[0], -296, -302, -312, -352, -480, -720, -1010, -1400, -1900)
    flat = pick(n, 1.0, .90, 1.05, .985, 1.0)
    y = HEAD[1] if n == 0 else floor - 545 * flat + pick(n, 0, 0, -34, 0)
    wheel = solid("quit2", LEMON, cellBits=1, pivot=HUBQ, pos=(x, y), stretch=(z / flat ** .5, z * flat), rot=-(HEAD[0] - x) / 535)
    kick = n - 4  # when it starts to roll the other letters are shoved the other way
    rest = solid("quit2", LEMON, cellBits=0b1110, pivot=(1263, 674), pos=(1246, floor), stretch=(.835, .90 * pick(n, 1.08, .97, 1.0, 1.0, .92, 1.04, .985, 1.0)), skew=pick(kick, .07, -.03, .01, 0) if kick >= 0 else 0)
    ball_ = (x, y, 136, pick(n, 1.0, 1.12, .92, 1.0), pi / 2 if n < 4 else 0) if n < 8 else (pick(n - 8, -1165, -1192), pick(n - 8, 96, 196), pick(n - 8, 126, 112), pick(n - 8, 1.12, 1.18), pi / 2)
    return s.ball(s.layers([rest, wheel], ground=K), *ball_)


def cancel(s, f, n):
    """It strikes the word out, and strikes out the stroke, and strikes that out."""
    word = s.layers([solid("cancels", K, **fit("cancels", 2480 * pick(n, 1.08, .98, 1.0), 1300 * pick(n, 1.08, .98, 1.0)))], ground=PINK)
    x, y, r, long, lean = flight(f, WAY)
    points = [(-1500, STROKE[0][1] + 66), STROKE[0]] + [q for q, m in zip(STROKE[1:], (4, 7, 10)) if n >= m] + [(x, y)]
    word = s.over(word, s.layers([bar(*a, *b, 150, W) for a, b in zip(points, points[1:]) if hypot(a[0] - b[0], a[1] - b[1]) > 1], ground=None))
    return s.ball(s.ball(word, [(*p, 75, 1, 0) for p in points[1:]], colour=W), x, y, r, long, lean)


GONE = np.load(HERE / "output-plates/undo-gone.npy")


def undo(s, f, n):
    """The letters are tape. The full stop runs back along their tops and winds them up from below, and what is left of undo is do."""
    x, y, r, long, lean = flight(f, WAY)
    big = pick(n, 0, 0, 0, 196, 226, 262, 298, 326, 334)
    tip, hang = pick(n - 6, (560, 1.88), (420, 2.60), (210, 3.35), (0, 0)) if n > 5 else (0, 0)  # the loose end of the tape: how long, and where on the reel
    turned = 2 * pi * ((big - 63) / 84 - .5) - hang if tip else (x + 80) / 190
    word = s.shader("unwind", word="undo", gone=s.table(GONE), now=n + .6, zoom=pick(n, 1.08, 1.0), reel=(x, y, big, turned), hub=r + 22, ground=VIOLET, one=W, two=CYAN)
    if tip:
        a, b = (cos(hang), sin(hang)), (sin(hang), -cos(hang))
        word = s.over(word, s.layers([bar(x + a[0] * d, y + a[1] * d, x + a[0] * d + b[0] * tip, y + a[1] * d + b[1] * tip, 43, c) for d, c in ((big - 105, CYAN), (big - 63, W), (big - 21, CYAN))], ground=None))
    return s.ball(word, x, y, r, *((pick(n, .72, .92), 0) if n < 2 else (long, lean) if n < 3 else (1.0, 0)))


def halt(s, f, n):
    """One striped gate with the full stop for a lamp at its tip. It swings through under the word from one side to the other, as a railwayman swings his lantern."""
    a = pi - pick(n, -.10, .06, .34, .86, 1.50, 2.12, 2.62, 2.95, 3.14, 3.24)
    ux, uy = cos(a), sin(a)
    x, y = HINGE[0] + ARM * ux, HINGE[1] + ARM * uy
    lean = pick(n, .30, -.10, .03, -.04, -.09, -.06, .02, .05, .02, 0)
    word = s.layers([solid("halt2", K, skew=lean, **fit("halt2", 2500, 890, y=250))], ground=ORANGE)
    along = lambda t, w, half, c, tilt=0: bar(HINGE[0] + ux * (t - half) , HINGE[1] + uy * (t - half), HINGE[0] + ux * (t + half), HINGE[1] + uy * (t + half), w, c)
    arm = [bar(HINGE[0] - 210 * ux, HINGE[1] - 210 * uy, x, y, 178, ORANGE), bar(HINGE[0] - 190 * ux, HINGE[1] - 190 * uy, x, y, 138, W), *[along(t, 138, 46, K) for t in range(-144, 760, 184)]]
    picture = s.ball(s.over(word, s.layers(arm, ground=None)), [(*HINGE, 118, 1, 0), (x, y, 216, 1, 0)], colour=ORANGE)
    picture = s.ball(picture, [(*HINGE, 96, 1, 0), (x, y, 196, 1, 0)], colour=K)
    return s.ball(picture, x, y, pick(n, 150, 138, 136))


def esc(s, f, n):
    """The full stop comes down on a fat key and holds it, until the key itself escapes: it jumps off its spring and throws the full stop into the corner of the next sheet."""
    off = n - 6
    if off < 0:
        sunk, long = pick(n, 30, 44, 34, 36, 56, 48), pick(n, .60, 1.10, .90, 1.0, .70, .92)
        key = s.shader("key", word="esc", sunk=sunk, loose=0., cap=(0, 0, 0, 1), spring=(0, 0), ground=BLUE, hole_=K, side=CYAN, top_=W, face=BLUE)
        return s.ball(key, 520, 110 + sunk - 34 - 420 + 52 - 160 * long, 160, long, pi / 2)
    cap = pick(off, (-50, -150, -.10, 1.06), (-210, -330, -.34, 1.22), (-560, -620, -.72, 1.45), (-1250, -1050, -1.15, 1.75), (-9000, 0, 0, 1))
    key = s.shader("key", word="esc", sunk=0., loose=1., cap=cap, spring=pick(off, (430, -20), (900, -150), (660, 170), (790, -130), (720, 80)), ground=BLUE, hole_=K, side=CYAN, top_=W, face=BLUE)
    return ball(s, f, key)


def abort(s, f, n):
    """The sheet is taken away by its corner before anybody has done what it says."""
    x, y, r, *_ = flight(f, WAY)
    z = pick(n, 1.05, .985, 1.0)
    letters = [((0, 1), -1006), ((2,), -406), ((3, 4), 68), ((5,), 706), ((6,), 1029)]  # the pieces of each letter, and its middle
    word = [solid("abort2", K, cellBits=sum(1 << i for i in bits), pivot=(m, 687), pos=(-40 + (m * .925 + 0) * z, 690), stretch=(.835 * z, .80 * z)) for bits, m in letters]
    return s.ball(s.shader("fold", src=s.layers(word, ground=LEMON), corner=CORNER, to=(x, y), back=W, under=CYAN, dark=K), x, y, r)


def close(s, f, n):
    """The window falls shut round its close button."""
    t = pick(n, 0, .10, .34, .62, .90, 1.0)
    a = (-1230, -690, 1200 + (CLOSER[0] + 130 - 1200) * t, 660 + (CLOSER[1] + 130 - 660) * t)
    return s.ball(s.shader("window", word="closes", a=a, bar=250, ground=CYAN, frame_=K, title=K, paper=W, one=K, two=K), *CLOSER, 84)


SHEETS = [W, LEMON, PINK, CYAN, LIME, ORANGE]


def copy(s, f, n):
    """Sheet upon sheet. The full stop cannot be copied."""
    many = pick(n, 1, 2, 4, 7, 11, 16)
    out = []
    for i in range(many - 1, -1, -1):
        dx, dy = 90 * (many - 1 - i) - 40 * (many > 4) * (many - 5), 74 * (many - 1 - i) - 30 * (many > 4) * (many - 5)
        z = .80
        place = dict(scale=z, pos=(-190 + 66 * i - 12 * many, -120 + 54 * i - 10 * many))
        c = SHEETS[i % 6]
        out.append((i, [solid("ctrlc", K, grow=26, **place), ink("ctrlc", [c, c], **place)]))
    flat = [x for _, xs in out for x in xs]
    return s.ball(s.layers(flat, ground=BLUE), *CLOSER, 84, rim=K, wide=18)


def logout(s, f, n):
    """Thrown at the edge of the picture; the edge does not give."""
    z, shove = pick(n, 1.05, .985, 1.0), pick(n - 3, .10, -.05) if n >= 3 else 0
    word = s.layers([ink("logout", [K, K], pivot=(1280, 0), pos=(1280 - 60 * (n < 3), 0), stretch=((.94 - .06 * (n == 3)) * z, .94 * z), skew=shove)], ground=LIME)
    return ball(s, f, word, **(dict(long=.42, lean=0) if n == 3 else {}))


def break_(s, f, n):
    """It lands on the word, and the word snaps."""
    word = s.shader("snapped", word="breaks", at=-60, open_=pick(n, 0, 0, 70, 150, 230, 320), turn_=pick(n, 0, 0, .04, .09, .14, .18), size=(1240, pick(n, 660, 610, 660)), ground=W, face=VIOLET, lip=ORANGE)
    return ball(s, f, word, **(dict(long=pick(n, .72, .8), lean=pi / 2) if n < 2 else {}))


def off(s, f, n):
    """OFF; and then it switches itself back, and what it says is NO."""
    left = F(46) - f
    if left > 0:
        z = pick(n, 1.08, .97, 1.0)
        plate = s.shader("toggle", word="ff", at=(440 * z, 0), size=(620 * z, 400 * z), pill=(0, 0, 1190 * z, 560 * z), ground=PINK, rim=K, track=W, face=K)
        x = [-630, -120][left == 1]
        return s.ball(s.ball(plate, x * z, 0, pick(n, 430, 550, 520) * z), x * z, 0, pick(n, 0, 150, 200) * z, colour=W)
    z = pick(f - F(46), 1.10, .97, 1.0)
    plate = s.shader("toggle", word="poster:bowlby:N", at=(-500 * z, 0), size=(500 * z, 380 * z), pill=(0, 0, 1190 * z, 560 * z), ground=LEMON, rim=K, track=LIME, face=K)
    return s.ball(s.ball(plate, 630 * z, 0, 520 * z), 630 * z, 0, 200 * z, colour=LIME)


def shut(s, f, n):
    """The blue of a crash. It falls together into a line, and the line into a dot."""
    page = s.layers([solid("shut", W, **fit("shut", 2440 * pick(n, 1.05, 1), 1330 * pick(n, 1.05, 1)))], ground=BLUE)
    if n < 3:
        return page
    if n < 4:
        return s.shader("tube", src=page, high=.012, wide=1.0, glow_=W)
    return s.ball(s.layers([], ground=K), 0, 0, pick(n - 4, 60, 46), pick(n - 4, 3.4, 1.0), 0)


def stop(s, f, n):
    """The dot grows eight straight edges."""
    k, g = after(f, 47, 47.40, 47.67, 47.87)
    r = [pick(n, 300, 690, 640, 655), pick(g, 780, 740, 750), pick(g, 960, 910), pick(g, 1500, 1500)][k]
    return s.shader("octagon", word="stop", r=r, round_=pick(n, .8, 0), rim=26 * r / 650, letters=1.0 if n else 0., turn_=pick(n, .2, -.05, .02, 0), at=(0, 0), ground=CYAN, red=RED, edge=W, face=W)


SCENES = [(37, exit_), (38, quit_), (39, cancel), (40, undo), (41, halt), (42, esc), (43, abort), (43.5, close), (44, copy), (44.5, logout), (45, break_), (45.5, off), (46.5, shut), (47, stop)]
CUTS = [frame_at(b) for b, _ in SCENES[1:]]


def draw(s, f):
    b, scene = next(x for x in reversed(SCENES) if f >= frame_at(x[0]))
    return scene(s, f, f - frame_at(b))
