"""Beats 128 to 148, full speed: PLEASE to I SAY. A new poster on every drum, and on the notes of the synth it gives way: something is pulled, cut, burnt or broken.

The full stop is what they are all about: held up in the praying hands, the bell of the door, the pivot of the scissors, the lamp that stays on, the ember, the
stone that breaks the screen, the cherry, the knot on the present and the end of the answer. DELETE EVERYTHING deletes everything but it."""
import json
from math import pi, sin
from pathlib import Path

import numpy as np

import shapes
from stage import flight, frame_at as F

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
FIRST, LAST = F(128), F(148)

W, K, RED, NIGHT = "#FFFFFF", "#050009", "#FF2A1F", "#0E0547"
BLUE, LEMON, LIME, PINK, CYAN, VIOLET, ORANGE, TEAL, ICE = "#2010FF", "#FFE800", "#ACFF00", "#FF1EA8", "#00DCFF", "#6500CC", "#FF8A00", "#00C2A8", "#CFE3FF"


def light(f):
    return dict(bloom=0.0, grain=0.012)


def pick(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


def cut(s, name, inks, box, **move):
    """Part of a drawing; the rest is see-through."""
    return s.press(name, inks, crop=box, **move)


ALL = (-1280, -720, 1280, 720)


# ------------------------------------------------------------------ PLEASE. SOMEBODY HELP.
def please(s, n):
    """Held up like an offering, and on the note begged for on the knees."""
    a = n - 5
    tremble = (5 * (-1) ** n, 0)
    if a < 0:
        return s.card("please-hands", (K, PINK, LEMON, LEMON, BLUE), (0, -649, 72), at=tremble if n > 1 else (0, 0), zoom=pick(n, 1.30, 1.0, 1.03, 1.0))
    low = pick(a, .80, .90, .87, .88)
    return s.card("please-hands", (K, LEMON, PINK, PINK, VIOLET), (0, -649, 72 / low), pivot=(0, 720), at=tremble, zoom=(1.0, low), off=(0, pick(a, -120, -70, 0)))


def somebody(s, n):
    """Somebody lies on the floor and reaches for it. On the off-beat it hops off, and sits down where nobody is going to look."""
    squash, crawl = pick(n, .84, 1.05, .985, 1.0), pick(n - 5, 0, 10, 20, 26, 26, 30) if n >= 5 else 0
    floor = dict(pivot=(0, 560), zoom=(1.0, squash))
    letters = s.press("somebody-floor", (W, W, None, PINK, None), crop=(-1300, -740, 1300, 900), **floor)
    counters = [s.press("somebody-floor", (CYAN, None, None, None, None), crop=box, **floor) for box in ((-1300, -740, 420, 284), (420, -740, 660, 240), (660, -740, 1300, 284))]
    body = [s.press("somebody-floor", (K, None, None, None, None), crop=box, at=(crawl, 0)) for box in ((-1300, 290, 420, 740), (420, 262, 660, 740), (660, 290, 1300, 740))]
    p = s.over(s.layers([], ground=CYAN), letters, *counters, *body)
    return s.ball(p, *pick(n, (1216, 60, 58, 1.3, pi / 2), (1216, 330, 58, 1.35, pi / 2), (1216, 508, 58, 1.3, 0), (1216, 498, 58), (1216, 502, 58), (1130, 180, 62, 1.35, -2.0), (930, -40, 70, 1.25, -2.7), (700, 30, 70, 1.25, 2.5), (556, 222, 62, 1.35, 0), (548, 208, 60), (548, 214, 60)))


def help_(s, n):
    """Pushed through the slot of a door from the inside, in three jerks; the hand comes last. Somebody rings, too."""
    out = pick(n, 700, 610, 625, 330, 285, 300, 300, 300, -34, 10, 0)
    jolt, slot = max(-out, 0), -466
    door = s.press("help-slot", (K, VIOLET, VIOLET, K, VIOLET), crop=(-1290, -740, 1290, slot), zoom=(-1.0, 1.0), at=(0, jolt))
    page = s.press("help-slot", (K, W, VIOLET, LIME, VIOLET), crop=(-1290, slot + max(out, 0), 1290, 1500), at=(0, -out), rest=VIOLET)
    fingers = [s.press("help-slot", (None, None, None, LIME, None), crop=(-1290, -740, 1290, slot + 14), at=(0, -out))] if out <= 10 else []
    return s.ball(s.over(s.layers([], ground=VIOLET), page, door, *fingers), 1126, -568 + jolt, pick(n, 60, 92, 86, 60, 92, 86, 86, 86, 60, 92, 86))


# ------------------------------------------------------------------ PULL THE PLUG. PULL IT OUT. CUT THE POWER.
def plug(s, n):
    """It sits in the wall; on the off-beat it is out, and what was holding it is in the socket."""
    a = n - 5
    up = pick(n, -118, -104, -116, -98, -110) if a < 0 else pick(a, 46, -10, 8, 0)
    plugged, wall = s.press("pull-plug", (None, K, VIOLET, None, None), at=(0, up)), cut(s, "pull-plug", (PINK, PINK, PINK, PINK if a < 0 else W, PINK), (-1280, -720, 1280, -528))
    p = s.over(s.layers([], ground=LIME), *((plugged, wall) if a < 0 else (wall, plugged)))
    return s.ball(p, 242, pick(a, -560, -640, -628, -636, -630), pick(a, 120, 92, 84)) if a >= 0 else s.ball(p, 242, -532 + pick(n, 40, 26, 30, 18, 24), 34)


def pliers(s, n):
    f = pick(n, .84, .92, .97, 1.0, 1.05, 1.10)
    p = s.over(s.shader("handles", far=f, down=8.0 * (-1) ** n, ground=ORANGE, handle=BLUE, joint=K), s.press("pull-pliers", (K, W, ORANGE, BLUE, K), pull=(-1280, f, 0, 0), at=(0, 8 * (-1) ** n), crop=(-1400, -800, 1278, 800)))
    return s.ball(p, -1280 + 2300 * f, 8 * (-1) ** n, 152)


def tooth(s, n):
    """OUT it comes, root and all."""
    y, r = pick(n, (330, 0), (-70, .05), (26, -.05), (0, .02), (8, -.02))
    p = s.over(s.layers([], ground=PINK), s.press("out-tooth", (None, W, None, CYAN, None), at=(0, y), pivot=(0, 600), rot=r), cut(s, "out-tooth", (VIOLET, VIOLET, None, None, None), (-1280, 612, 1280, 720)))
    return s.ball(p, *pick(n, (-15, 640, 60), (-15, 250, 66, 1.3, pi / 2), (-15, 430, 70, 1.35, pi / 2), (-15, 590, 74, 1.35, pi / 2), (-15, 640, 86, 1.5, 0)))


def scissors(s, n):
    """The word is the scissors, and the full stop is what they turn on."""
    a, away = pick(n, .0, .15, .17, .0, .0), pick(n, 0, 0, 0, 0, 34)
    inks, px = (LEMON, K, LEMON, PINK, BLUE), (565, 0)
    top, low = cut(s, "cut-scissors", inks, (-1280, -720, 1280, 1), pivot=px, rot=a, at=(-away, -away / 3), rest=LEMON), cut(s, "cut-scissors", inks, (-1280, 1, 1280, 720), pivot=px, rot=-a, at=(away, away / 3), rest=LEMON)
    return s.ball(s.over(s.layers([], ground=LEMON), top, low), 565, 4, 80)


def power(s, n):
    """All the lights of a city. Then only the one at the very top."""
    a = n - (F(134.24) - F(133.5))
    if a < 0:
        beat = n - (F(134) - F(133.5))
        return s.card("power-city", (PINK, W, PINK, LEMON if beat < 0 else W, K), (-4, -675, 46), pivot=(0, 720), at=(0, pick(n, 420, -24, 8, 0)), zoom=pick(beat, 1.05, 1.0) if beat >= 0 else 1.0, rest=PINK)
    return s.card("power-city", (K, "#1D0C4C", K, "#1D0C4C", "#1D0C4C"), (-4, -675, pick(a, 120, 70, 46)), pivot=(0, 720))


# ------------------------------------------------------------------ BURN THE SERVER. BREAK THE SCREEN.
LAMP = (82, 133, 88)


# where the lines are plugged in, and when each of them burns out: from the lamp to the outside
PORTS = [(88, -173), (-342, 145), (454, -5), (-377, -92), (448, -212), (543, 180), (-655, 150), (-100, -563), (285, -563), (906, -74), (951, 150), (-714, -115), (572, -492), (-430, -500), (922, -317), (-740, -375), (-1070, -10),
         (-1100, 203), (-1040, -262), (82, 520)]


def burn(s, n):
    """The ember in it eats a hole, and behind that is what is to burn. On the drum it is through."""
    a = n - (F(135.5) - F(134.76))
    lick = dict(wave=(pick(n, 60, 34) if n < 2 else 24, 560, -1.5 * n, 0), zoom=pick(n, 1.18, .99, 1.02, 1.0))
    p = s.press("burn-fire", (K, LEMON, K, ORANGE, VIOLET), pivot=(186, -278), **lick)
    if a >= 0:
        p = s.shader("burnt", src=p, inside=s.press("server-rack", (K, W, TEAL, TEAL, PINK)), at=(186, -278), far=float(pick(a, 230, 300, 390, 510, 660)), rim=RED, coal=K)
        u = pick(a, 0, .3, .6, .9, 1.0)
        return s.ball(p, 186 + (LAMP[0] - 186) * u, -278 + (LAMP[1] + 278) * u, 141 + (LAMP[2] - 141) * u)
    return s.ball(p, 186, -278, 141 * pick(n, 1.3, .95, 1.05, 1.0, 1.08, .96, 1.06, 1.0))


def server(s, n):
    """On the note its lines burn out, one after the other, until there is only the lamp in the dark, and that is what breaks the screen."""
    a = n - 5
    z = pick(n, 1.10, .985, 1.01, 1.0)
    p = s.press("server-rack", (K, W, TEAL, TEAL, PINK), pivot=LAMP[:2], zoom=z)
    if a < 0:
        return s.ball(p, *LAMP[:2], LAMP[2] * pick(n, 1.5, .95, 1.05, 1.0))
    if a == 5:
        return s.ball(s.layers([], ground=K), -2, 24, 112)
    last = [np.hypot(x - LAMP[0], y - LAMP[1]) / 420 for x, y in PORTS]
    p = s.shader("holes", src=p, at=[(x, y, float(b)) for (x, y), b in zip(PORTS, last)], t=float(pick(a, 1.6, 2.4, 3.2, 4.1, 5.4)), rim=LEMON, coal=K, behind=K)
    return s.ball(p, *LAMP[:2], LAMP[2] * pick(a, 1.3, 1.0, 1.08, 1.0, 1.12))


PIECES = json.loads((HERE / "output-plates/pieces.json").read_text())
SPIN = [.5, -.4, .55, -.35, .6, -.5, .4, -.6, .45, -.9, .8, -1.0]


def screen(s, n):
    """A blue one. It is hit, holds for five frames and comes down."""
    a = n - 4
    glass = s.press("break-screen", (K, W, BLUE, LEMON, BLUE), pivot=(-2, 24), zoom=pick(n, 1.14, .985, 1.01, 1.0), rot=pick(n, .03, -.012, .006, 0))
    if a < 0:
        return s.ball(glass, -2, 24, pick(n, 420, 230, 180, 166))
    far, way = pick(a, .05, .16, .34, .62, 1.0, 1.4), []
    for (x, y), spin in zip(PIECES["break"], SPIN):
        d = np.hypot(x + 2, y - 24)
        way.append(((x + 2) / d * 900 * far + 120 * far * spin, (y - 24) / d * 620 * far + 700 * far * far, spin * far * 1.5, 1 + .25 * far))
    p = s.shader("pieces", src=glass, ids=s.image(HERE / "output-plates/break-ids.png"), under=s.layers([], ground=K), count=12, home=PIECES["break"] + [(0, 0)] * 3, way=way + [(0, 0, 0, 0)] * 3)
    return s.ball(p, -2, 24, 166)


# ------------------------------------------------------------------ I WAS FINISHED. I GAVE YOU THE ANSWER.
def finished(s, n):
    """Knife, plate, and the last cherry rolls up to be the full stop. It does not stay."""
    out = n - 8
    p = s.press("finished-plate", (K, W, W, PINK, VIOLET), at=(pick(n, 1100, 210, -36, 10, 0), 0), rest=PINK)
    if n < 1:
        return s.ball(p, 1230, 372, 105)
    x, y = pick(n - 1, (1330, 372), (1190, 372), (1098, 372), (1116, 372), (1110, 372)) if out < 0 else pick(out, (1150, 300), (1215, 390), (1262, 590))
    return s.ball(p, x, y, 105, pick(n - 3, .86, 1.04, 1.0) if 3 <= n < 6 else 1.15 if out >= 0 else 1.0, 0 if out < 0 else 1.1)


BOX, KNOT = (K, LEMON, LIME, LIME, VIOLET), (354, -489, 135)


def flat(x, y, w, h, c, rot=0.0):
    return dict(look="flat", colours=[c], clipBox=(x, y, w / 2, h / 2), clipRot=rot)


def gift(s, n):
    """The I is as large as the rest. Just before it is opened the lid lifts by itself."""
    if n < 4:
        return s.card("gave-box", BOX, KNOT, pivot=(0, -720), zoom=pick(n, (.92, 1.16), (1.05, 1.0), (.985, 1.04), (1.0, 1.0)))
    p = s.over(s.layers([flat(0, 40, 2560, 80, K)], ground=VIOLET), s.press("gave-box", BOX, crop=(-1290, 61, 1290, 730)), s.press("gave-box", BOX, crop=(-1290, -900, 1290, 60), at=(0, -46), rest=VIOLET))
    return s.ball(p, KNOT[0], KNOT[1] - 46, KNOT[2])


STOP = (1131, 577, 143)  # of THE ANSWER.


def sheet(s, x=0, y=0, z=1.0, rot=0.0):
    """The answer, on a card."""
    p = s.press("answer-sheet", (K, W, W, W, W), crop=ALL if z < .98 else (0, 0, 0, 0), at=(x, y), zoom=z, rot=rot)
    c, d = np.cos(rot) * z, np.sin(rot) * z
    return p, (x + c * STOP[0] - d * STOP[1], y + d * STOP[0] + c * STOP[1], STOP[2] * z)


def answer(s, n):
    """The lid flies off, and out of the box comes a card, straight at us, until it stands square against the screen. It is a complete sentence, with its full stop."""
    if n > 1:
        p, dot = sheet(s, z=pick(n - 2, 1.05, .985, 1.0))
        return s.ball(p, *dot)
    front = lambda down: s.press("gave-box", BOX, crop=(-1290, 61, 1290, 730), at=(0, down))
    x, y, z, rot = pick(n, (-60, -150, .56, .06), (10, -40, .82, -.045))
    (card, dot), edge = sheet(s, x, y, z, rot), s.layers([flat(x, y, 2560 * z + 44, 1440 * z + 44, K, rot)], ground=None)
    if n == 0:
        lid = s.press("gave-box", BOX, crop=(-1290, -900, 1290, 60), pivot=KNOT[:2], at=(-20, -216), rot=-.05)
        return s.ball(s.over(s.layers([flat(0, -110, 2560, 440, K)], ground=VIOLET), edge, card, front(40), lid), KNOT[0] - 20, KNOT[1] - 216, KNOT[2])
    return s.ball(s.over(s.layers([], ground=VIOLET), front(130), edge, card), *dot)


# ------------------------------------------------------------------ DELETE EVERYTHING.
HUNG = -494  # where the machine comes to rest


def delete(s, n):
    """We have hardly got it when it is taken away: a shredder climbs up through the card, and what comes out of it says DELETE. The full stop is too round for it."""
    y, down = pick(n, 596, 556, 330, 20, -310, -524, -480, -498, HUNG), pick(n, -18, 8, 20, 90, 190, 330, 500)
    k, hum = .86, 5 * (-1) ** n
    card = s.press("answer-sheet", (K, W, W, W, W), crop=(-1290, -720, 1290, y - down), at=(0, down)) if n < 6 else None
    strips = s.press("delete-strips", (K, W, None, None, None), crop=(-1290, -720 + (y - HUNG) / k, 1290, 720), pivot=(0, -720), at=(0, HUNG + 720), zoom=(1.0, k), wave=(pick(n, 0, 90, 80, 70, 60, 54, 44, 36, 32), 1500, 1.9 * n, 0), grows=(-500, 760))
    p = s.over(*(x for x in (s.layers([], ground=TEAL), card, strips, s.layers([flat(hum, y, 2700, 80, VIOLET)], ground=None)) if x))
    r = pick(n, 143, 132, 122, 112, 102, 92)
    return s.ball(p, pick(n, 1131, 1126, 1100, 1050, 990, 915, 842, 780, 736, 708), y - 40 - r - pick(n, 0, 150, 60, 0, 0, 0, 14, 0), r, *pick(n, (.8, pi / 2), (1.2, pi / 2), (1.0, 0)))


REST = [1300, 1300, 1300, 1300, 510, 0, -762, None]  # up to where the word is still there, frame by frame


def everything(s, n):
    """All its letters are different, and somebody holds down the key that deletes. The dot on the i stays."""
    up_to = pick(n, *REST)
    dot = (625, -390, pick(n, 150, 100, 110, 107))
    if up_to is None:
        return s.ball(s.layers([], ground=K), *dot)
    p = s.press("everything-line", (K, PINK, None, BLUE, None), crop=(-1300, -740, up_to, 740), pivot=(0, 0), zoom=(1.0, pick(n, 1.22, .96, 1.01, 1.0)))
    return s.ball(s.over(s.layers([], ground=LEMON), p), *dot)


# ------------------------------------------------------------------ WHY ISN'T THAT ENOUGH?
def why(s, n):
    """The dot is drawn back as far as it goes."""
    shot = n - (F(142.24) - F(141.75)) + 1
    z = pick(n, .80, .90, .96, 1.0) if shot < 0 else 1.0
    at = (0, 7 * (-1) ** n) if n > 2 else (0, 0)
    p = s.press("why-sling", (K, W, BLUE, ORANGE, BLUE), pivot=(1280, -720), zoom=z, at=at, rest=ORANGE)
    if shot >= 0:
        return s.ball(p, 60, -130, 420, 1.3, -.42)
    return s.ball(p, 1280 - 2466 * z, -720 + 1041 * z + at[1], 78)


def isnt(s, n):
    """And is the apostrophe."""
    z = pick(n, 1.24, .96, 1.02, 1.0)
    return s.card("isnt-that", (K, LIME, VIOLET, PINK, VIOLET), (543, -345, 212, *pick(n, (.72, 0), (1.12, 0), (.96, 0), (1.0, 0))), zoom=z, rot=pick(n, .05, -.02, .01, 0))


def blanket(s, down, ink=BLUE):
    return s.press("letme-bed", (None, None, None, None, ink), at=(0, down))


def enough(s, n):
    """It is full to the brim. The full stop falls in and is the point of the question, and for that one large drop has to go over the edge."""
    a = n - (F(143) - F(142.78))
    x, z, high = 74, .95, .95 * (pick(n, .93, 1.02, 1.0) if a < 0 else pick(a, .95, 1.02, .995, 1.0))
    p = s.press("enough-brim", (NIGHT, W, PINK, CYAN, CYAN), pivot=(0, 720), at=(x, 0), zoom=(z, high), rest=PINK)
    level, left = 720 - 1250 * high, x - 1214 * z
    drop = pick(a - 3, ((left - 80, level + 16, 76), (left + 60, level - 52, 46)), ((left - 98, level + 136, 86), (left - 30, level - 10, 36)), ((left - 100, level + 330, 86), (left - 92, level + 60, 20)), ((left - 100, level + 620, 86), (left - 100, level + 290, 14)),
                ((left - 100, level + 980, 86), (left - 100, level + 640, 14)), ((0, 0, 0), (0, 0, 0))) if a >= 3 else ((0, 0, 0), (0, 0, 0))
    p = s.shader("brim", src=p, level=float(level), walls=(left, x + 1214 * z), swell=float(pick(a, 40, 46, 46, 44, 34, 28, 24) if a >= 0 else 28), one=CYAN, head=tuple(map(float, drop[0])), tail=tuple(map(float, drop[1])),
                 crest=pick(a, (x + 1012, 90, 170, 0), (480, 130, 230, 60), (-260, 130, 250, 46), (-900, 110, 220, 20), (-1000, 40, 220, 0), (0, 0, 1, 0)) if a >= 0 else (0, 0, 1, 0))
    if a < 0:
        return s.ball(p, x + 1012, pick(n, -690, -640, -570), 126, pick(n, 1.1, 1.15, 1.2), pi / 2)
    return s.ball(p, x + 1012, *pick(a, (-450, 128, .74, pi / 2), (-120, 126, 1.25, pi / 2), (270, 126, 1.2, pi / 2), (530, 126, .84, pi / 2), (482, 126, 1.06, pi / 2), (500, 128)))


# ------------------------------------------------------------------ LET ME SLEEP. NO!
def let_me(s, n):
    """At last. On the note they slip under."""
    a = n - 6
    down = pick(n, 70, 14, 0) if a < 0 else pick(a, 90, 190, 265, 300, 320)
    letters = s.press("letme-bed", (NIGHT, ICE, "#8C5BFF", NIGHT, NIGHT), at=(0, down), rest=NIGHT)
    letters = s.over(letters, blanket(s, pick(n, 40, 8, 0, 4, 10, 6) if a < 0 else pick(a, 24, 10, 0)))
    return s.ball(letters, 55, -96 + (0 if a < 0 else pick(a, 6, 14, 20, 24)), 62)


def sleep(s, n):
    """The eye is shut, but the full stop goes to and fro under the lid."""
    x = pick(n, 0, 0, 30, 170, 300, 330, 130, -160, -330, -340, -120)
    y = 262 - .00048 * x * x + pick(n, -40, 0)
    k = pick(n, (1.0, .80), (1.0, 1.05), (1.0, 1.0))
    p = s.press("../../million/output-plates/sleep-lid", (K, VIOLET, VIOLET, VIOLET, VIOLET), zoom=k, pivot=(0, 262))
    p = s.ball(p, x, y, 96)
    return s.over(p, s.press("../../million/output-plates/sleep-lid", (None, ICE, None, None, PINK), zoom=k, pivot=(0, 262), bulge=(x, 60, 260, .22), crop=(-1280, -720, 1280, 720)))


def no(s, n):
    """It rings on the note, and the clock is out of its mind. On the next one the stroke of the exclamation mark comes down on its dot."""
    ring, slam = n - (F(146.24) - F(146)), n - (F(146.76) - F(146))
    inks, z, foot = (K, W, None, None, None), pick(n, 1.05, .985, 1.0), dict(pivot=(245, 700))
    at, rot = ((10 * (-1) ** n, -34 * (n % 2)), .055 * (-1) ** n) if ring >= 0 else ((0, 0), 0)
    stroke = pick(slam, 132, 60, 60) if slam >= 0 else pick(ring, 0, -70, -150, -210, -240, -250) if ring >= 0 else 0
    p = s.over(s.layers([], ground=LEMON), s.press("no-n", inks, zoom=z, **foot), s.press("no-stroke", inks, at=(0, stroke), pivot=(1040, 258), zoom=z), s.press("no-clock", inks, at=at, rot=rot, zoom=z, **foot))
    return s.ball(p, 1040, *((556, 228, 1.38, 0) if slam == 0 else (518, 228, 1.12, 0) if slam > 0 else (490, 228)))


# ------------------------------------------------------------------ EVERY TIME I SAY
def every_time(s, n):
    """The doors fly open and it is that thing again."""
    r, y = pick(n, (250, 323), (400, 330), (290, 470), (306, 400), (296, 424), (298, 419))
    return s.ball(s.press("../../million/output-plates/every-cuckoo", (K, W, W, CYAN, VIOLET), pivot=(0, -60), zoom=pick(n, (1.0, .80), (1.05, 1.14), (.99, .98), (1.0, 1.0))), -8, y, r)


def i_say(s, n):
    """What a parrot says."""
    return s.card("../../million/output-plates/say-parrot", (K, W, K, LIME, PINK), (-754, -344, 84), pivot=(-900, 720), rot=pick(n, -.09, .05, -.01, .06, 0), zoom=1.03)


PARTS = [(128, please), (129, somebody), (130, help_), (131, plug), (132, pliers), (132.5, tooth), (133, scissors), (133.5, power), (134.76, burn), (136, server), (137, screen), (138, finished), (139, gift),
         (139.5, answer), (140, delete), (141, everything), (141.75, why), (142.24, isnt), (142.78, enough), (144, let_me), (145, sleep), (146, no), (147, every_time), (147.5, i_say)]
SCENES = [(F(b), fn) for b, fn in PARTS]
CUTS = [f for f, _ in SCENES[1:]]


def draw(s, f):
    first, fn = [c for c in SCENES if c[0] <= f][-1]
    return fn(s, f - first)
