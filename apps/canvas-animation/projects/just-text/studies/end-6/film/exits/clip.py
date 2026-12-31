"""Beats 37 to 48: every way out, and none works. The full stop is thrown from one to the next, twice as fast from 43 on, until it is the stop sign itself."""
from math import hypot, pi, sin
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
HEAD, KEYBAR = (-292, -210), (-652, -578)
STROKE = [(-1180, 230), (1130, -250), (-1130, -330), (1130, 360), (-300, 470)]
LAMP = [(-210, -500), (210, -500)]
CLOSER = (-1090, -560)
WAY = [
    (F(37), *HEAD, 104), (F(37) + 3, *HEAD, 104),
    (F(38) - 1, *HEAD, 104), (F(38), *KEYBAR, 92, 60),
    (F(38.30), *KEYBAR, 92, 190), (F(38.55), *KEYBAR, 92, 170), (F(38.86), *KEYBAR, 92, 230), (F(39), *STROKE[0], 100, 200),
    (F(39) + 2, *STROKE[1], 100), (F(39.40), *STROKE[1], 100), (F(39.40) + 2, *STROKE[2], 100), (F(39.64), *STROKE[2], 100), (F(39.64) + 2, *STROKE[3], 100), (F(40) - 1, *STROKE[3], 100),
    (F(40), 1120, 60, 110, 60), (F(40.25), 1120, 60, 110), (F(40.25) + 1, 560, 60, 110), (F(40.49), 520, 60, 110), (F(40.49) + 1, -40, 60, 110), (F(40.85), -80, 60, 110), (F(40.85) + 1, -640, 40, 110),
    (F(41), *LAMP[0], 118, 60),
]


def ball(s, f, picture, **k):
    x, y, r, long, lean = flight(f, WAY)
    return s.ball(picture, x, y, r, k.pop("long", long), k.pop("lean", lean), **k)


def exit_(s, f, n):
    """The sign that hangs over every door. The X runs out through the door and comes in again on the left."""
    k, g = after(f, 37, 37.35, 37.67)
    dx = pick(n, 0, 0, 0) if k == 0 else pick(g, 330, 690, 1000) if k == 1 else pick(g, -760, -330, -60, 0)
    lean = 0 if k == 0 or dx == 0 else (.22, -.22)[n % 2]
    z = pick(n, 1.10, .965, .985)
    at = lambda bits, c=W, **q: solid("exit", c, cellBits=bits, scale=z, **q)
    man = dict(pos=(dx, 0), skew=lean)
    room = dict(look="flat", colours=[K], clipBox=(382 * z, 0, 222 * z, 676 * z))
    x, y = (HEAD[0] + dx) * z, HEAD[1] * z
    if k < 2:
        body = [at(0b0010, grow=16, c=GREEN, clipBox=(-1280 + 726 + 13, 0, 726, 720), **man), at(0b0010, clipBox=(-540, 0, 713, 720), **man), at(0b0010, clipBox=(382 * z, 0, 205 * z, 660 * z), **man)] if k else [at(0b0010)]
        under = s.layers([at(0b1001), *body[:0], room, at(0b0010, clipBox=(382 * z, 0, 205 * z, 660 * z), **man), at(0b0100), *([at(0b0010, clipBox=(-570, 0, 710, 720), **man)] if k else [at(0b0010)])], ground=GREEN)
        if k and dx > 900:
            return under
        if k and x > 160:  # its head is in the doorway
            head = s.ball(s.layers([], ground=None), x, y, 104 * z, 1.0, 0)
            return s.over(under, s.shader("inside", src=head, box=(382 * z, 0, 205 * z, 660 * z)))
        return s.ball(under, x, y, 104 * z, 1.0, 0)
    under = s.layers([at(0b1101), room, at(0b0100), *([at(0b0010, c=GREEN, grow=26, **man)] if dx else []), at(0b0010, **man)], ground=GREEN)
    return s.ball(under, x, y, 104 * z, 1.0, 0)


def quit_(s, f, n):
    """The power button as a trampoline: every time it is pressed it comes back up."""
    k, g = after(f, 38, 38.30, 38.55, 38.86)
    down = pick(g, 170, 60, 0)
    ground, face = [(K, LIME), (LIME, K)][k % 2]
    at = dict(scale=.88, pivot=(0, 660))
    x, y, r, long, lean = flight(f, WAY)
    word = s.layers([ink("quit", [face, None], pos=(0, 690), **at), ink("quit", [None, face], pos=(0, 690 + down), **at)], ground=ground)
    return s.ball(word, x, y + down, r, .78 if g == 0 else long, pi / 2 if g == 0 else lean)


def cancel(s, f, n):
    """It strikes the word out, and strikes out the stroke."""
    word = s.layers([solid("cancels", K, **fit("cancels", 2480 * pick(n, 1.08, .98, 1.0), 1300 * pick(n, 1.08, .98, 1.0)))], ground=PINK)
    x, y, r, long, lean = flight(f, WAY)
    ends = [STROKE[0]] + ([STROKE[1]] if f >= F(39) + 2 else []) + ([STROKE[2]] if f >= F(39.40) + 2 else []) + ([STROKE[3]] if f >= F(39.64) + 2 else [])
    points = [(-1500, STROKE[0][1] + 66)] + ends + [(x, y)]
    word = s.over(word, s.layers([bar(*a, *b, 150, W) for a, b in zip(points, points[1:]) if a != b], ground=None))
    return s.ball(s.ball(word, [(*p, 75, 1, 0) for p in points[1:]], colour=W), x, y, r, long, lean)


def undo(s, f, n):
    """Runs back over its own letters and takes them away, one on every push."""
    k, g = after(f, 40, 40.25, 40.49, 40.85)
    edge = [1280, 700, -20, -590][k]
    z = pick(n, 1.08, .97, .98)
    word = s.layers([ink("undo", [W, CYAN], scale=z, crop=(-1280, -720, edge, 720))], ground=VIOLET)
    if k == 1:
        word = s.ball(word, 880 * z, 62 * z, 515 * z, .81, 0, colour=VIOLET)
    return ball(s, f, word)


def halt(s, f, n):
    """A level crossing: it jumps from one lamp to the other."""
    k, g = after(f, 41, 41.39, 41.61, 41.90)
    z = pick(n, 1.0, 1.0, 1.0)
    word = fit("halt", 2500, 900, y=245)
    lean = pick(n, .35, -.12, .04, 0)
    picture = s.layers([bar(-520, -500, 520, -500, 90, K), ink("halt", [K, W], skew=lean, **word)], ground=ORANGE)
    picture = s.ball(picture, [(*LAMP[0], 188, 1, 0), (*LAMP[1], 188, 1, 0)], colour=K)
    return s.ball(picture, *LAMP[k % 2], pick(g, 150, 126, 134, 132))


def esc(s, f, n):
    """A fat key, hit again and again."""
    k, g = after(f, 42, 42.32, 42.52, 42.77)
    high = [pick(g, 14, 40, 120), pick(g, 10, 60), pick(g, 8, 50, 110), pick(g, 0, 12, 60)][k]
    key = s.shader("key", word="esc", high=high, ground=BLUE, hole_=K, side=CYAN, top_=W, face=BLUE)
    hop = [pick(g, 0, 40, 190), pick(g, 0, 160), pick(g, 0, 90, 230), pick(g, 0, 60, 300)][k]
    y = 90 - high - 34 - 430 - 60
    return s.ball(key, pick(k, 330, 180, 330, 520) + 0, y - hop, 170, pick(g, .7, 1.12, 1.0), pi / 2)


def abort(s, f, n):
    """The red button."""
    z = pick(n, 1.10, .95, .985, 1.0)
    word = s.layers([ink("abort", [K, None], scale=z)], ground=LEMON)
    x, y, r = -14 * z, -10 * z, 594 * z
    word = s.ball(word, x, y + 30, r + 24, colour=W)
    word = s.ball(word, x, y + 46, r * .97, colour="#000000")
    return s.ball(word, x, y + pick(n, 40, 10, -20, 34, -10), r * pick(n, .90, .95, .97, .90, .96))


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
    come, squash = pick(n, -700, -90, 0, 0, 0, 0), pick(n, 0, 0, .15, .55, .35, .2)
    word = s.shader("thrown", word="logout", come=come, squash=squash, streak=pick(n, 60, 40, 20, 8, 4), run=n * 1.0, size=(1220, 675), ground=LIME, a=K, b=K, e1=K, e2=LIME)
    x = pick(n, 300, 960, 1190, 1190, 900, 500)
    return s.ball(word, x, pick(n, -40, 10, 40, 60, -60, -180), 100, pick(n, 1.35, 1.3, .62, .8, 1.3, 1.3), pick(n, 0, 0, 0, 0, .6, .6))


def break_(s, f, n):
    """It is hit and snaps."""
    word = s.shader("snapped", word="breaks", at=-60, open_=pick(n, 0, 60, 150, 200, 240), turn_=pick(n, 0, .03, .09, .13, .16), size=(1240, 660), ground=W, face=VIOLET, lip=ORANGE)
    return s.ball(word, pick(n, 0, -20, -40, -50, -60), pick(n, -560, -200, 180, 420, 640), 110, pick(n, .75, 1.3), pi / 2)


def off(s, f, n):
    """OFF; and then it switches itself back, and what it says is NO."""
    if f < F(46):
        z = pick(n, 1.08, .97, 1.0)
        plate = s.shader("toggle", word="ff", at=(440 * z, 0), size=(620 * z, 400 * z), pill=(0, 0, 1190 * z, 560 * z), ground=PINK, rim=K, track=W, face=K)
        return s.ball(s.ball(plate, -630 * z, 0, 520 * z), -630 * z, 0, 200 * z, colour=W)
    z = pick(f - F(46), 1.10, .97, 1.0)
    plate = s.shader("toggle", word="poster:bowlby:N", at=(-500 * z, 0), size=(500 * z, 380 * z), pill=(0, 0, 1190 * z, 560 * z), ground=LEMON, rim=K, track=LIME, face=K)
    return s.ball(s.ball(plate, 630 * z, 0, 520 * z), 630 * z, 0, 200 * z, colour=LIME)


def shut(s, f, n):
    """The blue of a crash. It falls together into a line, and the line into a dot."""
    page = s.layers([solid("shut", W, **fit("shut", 2440, 1330))], ground=BLUE)
    if n < 2:
        return page
    if n < 4:
        return s.shader("tube", src=page, high=pick(n - 2, .30, .012), wide=1.0, glow_=W)
    return s.ball(s.layers([], ground=K), 0, 0, pick(n - 4, 60, 46), pick(n - 4, 2.6, 1.0), 0)


def stop(s, f, n):
    """The dot grows eight straight edges."""
    k, g = after(f, 47, 47.40, 47.67, 47.87)
    r = [pick(n, 300, 690, 640, 655), pick(g, 780, 740, 750), pick(g, 960, 910), pick(g, 1500, 1500)][k]
    return s.shader("octagon", word="stop", r=r, round_=pick(n, .8, 0), rim=26 * r / 650, letters=1.0 if n else 0., turn_=pick(n, .2, -.05, .02, 0), at=(0, 0), ground=[W, CYAN, LEMON, K][k], red=RED, edge=W, face=W)


SCENES = [(37, exit_), (38, quit_), (39, cancel), (40, undo), (41, halt), (42, esc), (43, abort), (43.5, close), (44, copy), (44.5, logout), (45, break_), (45.5, off), (46.5, shut), (47, stop)]
CUTS = [frame_at(b) for b, _ in SCENES[1:]]


def draw(s, f):
    b, scene = next(x for x in reversed(SCENES) if f >= frame_at(x[0]))
    return scene(s, f, f - frame_at(b))
