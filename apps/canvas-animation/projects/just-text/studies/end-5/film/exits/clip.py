"""Beats 37 to 48: every way out, and none works. What was tried stays open as a window, until everything jams into STOP.

    37 EXIT    the I is a door; behind it hangs the same sign, turned a quarter   | kick 37.13, bass 37.35, 37.67
    38 QUIT    walks out on one side and comes in on the other
    39 CANCEL  every stroke strikes out the strokes before it
    40 UNDO    plays the film backwards behind itself
    41 HALT    brakes, stands dead still, barriers slam on it
    42 ESC     a key pushed so hard that the sheet dents
    43 ABORT   the button works as a siren
    44 CLOSE   closing one window leaves a trail of them                          | 44.5 CTRL+C copies itself
    45 LOG OUT thrown against the edge of the picture                             | 45.5 BREAK, 46 OFF flips back on
    46.5 SHUT DOWN  the only blue: everything pressed to one white line           | 47 STOP
"""
from math import cos, pi, sin
from pathlib import Path

import numpy as np

import shapes
from stage import frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
import film  # noqa: E402  the flat looks
from film import fit, ink, solid, stack  # noqa: E402

film.SHAPES = HERE / "output-shapes"

FIRST, LAST = frame_at(37), frame_at(48)
W, K, R, CRASH = "#FFFFFF", "#000000", "#FF2A1F", "#0018FF"
FULL = (1235, 680)


def light(f):
    return dict(bloom=0.0, grain=0.012)


def at(n, *values):
    return values[min(max(n, 0), len(values) - 1)]


DOOR = (300, 0, 355, 632)


def exit_(s, n):
    return s.shader("exit", word="exit", door=DOOR, ajar=at(n, 0, .45, 1), deep=at(n, 0, 0, 0, .03, .07, .5, 1.0, 1.03, 1.07, 1.5, 2.0), run=n * .12, size=FULL)


def quit_(s, n):
    return s.shader("quit", word="quit", rows=at(n, 1, 1, 1, 1, 2, 2, 2, 5, 5, 5, 5), go=at(n, 0, 0, 0, 0, .10, .13, .16, .27, .31, .35, .39), trail=at(n, 90, 34, 0, 0, 70, 70, 70, 80, 80, 80, 80),
                    size=FULL, ground=K, face=W, bar=R, echo=R)


STROKES = [(.32, 0, 150), (-.42, -60, 130), (1.25, 300, 170), (-1.15, -330, 150), (.1, 420, 90), (.1, -430, 110), (.9, -700, 120), (-.8, 700, 130), (1.57, 60, 80), (.55, 330, 70), (-.6, -420, 80), (1.45, -760, 90), (1.7, 850, 100)]


def cancel(s, n):
    done = at(n, 0, 0, 1, 2, 2, 3, 4, 6, 8, 11, 13)
    bars = [(a, o, w, .5 if n > 2 and i >= at(n - 1, 0, 0, 1, 2, 2, 3, 4, 6, 8, 11, 13) and i % 2 else 1.0) for i, (a, o, w) in enumerate(STROKES)] + [(0, 9e4, 1, 0)] * (20 - len(STROKES))
    return s.shader("cancel", word="cancels", bar=bars, n=done, base=0, size=FULL, slip=at(n, 0, 0, 34, 34, 34, 30, 26, 20, 16, 12, 10))


def undo(s, n):
    back = [None, None, None, None, (cancel, 9), (cancel, 9), (cancel, 5), (cancel, 5), (quit_, 2), (quit_, 2), (exit_, 2)][min(n, 10)]
    word = fit("undo", *(2 * x for x in FULL))
    if back is None:
        return s.layers([stack("undo", [R, W, K, K], step=(at(n, 60, 40, 22, 14), 0), n=14, **word), solid("undo", K, grow=16, **word), ink("undo", [W, R], **word)], ground=W)
    return s.shader("rewind", word="undo", src=back[0](s, back[1]), size=(1180, 600), tear=at(n - 4, 60, 60, 40, 40, 80, 80, 30), run=(n // 2) * .37, trail=at(n - 4, 0, 10, 18, 25, 31, 36, 40), a=W, b=[R, K][n > 7])


def halt(s, n):
    return s.shader("halt", word="halt", skid=at(n, 900, 170, 0), lean=at(n, .5, -.22, 0), size=FULL)


def gates(s, src, n):
    return s.shader("gates", src=src, beams=at(n, 0, 0, 0, 0, 0, 1, 2, 3, 4, 5, 5), shake=at(n, 0, 0, 0, 0, 0, 60, 60, 60, 60, 60, 0))


def esc(s, n):
    return s.shader("esc", word="esc", tall=at(n, 1.32, .50, .60, .56, .57, .92, .34, .44, .38, .24, .20), dent=at(n, 0, .5, .3, .36, .34, 0, .8, .55, .65, .9, .95),
                    rows=11, run=n * .5, key=(850, 520), away=at(n, (0, 90), (0, 0), (40, 20), (40, 20), (40, 20), (0, 60), (-120, 40), (-90, 40), (-90, 40), (60, -50), (60, -50)), pitch=(700, 440))


BUTTON = (-14, -10, 594)


def abort(s, n):
    return s.shader("abort", word="abort", button=BUTTON, down=at(n, 0, 1), flash=at(n, 0, 1, 0), shock=at(n, 0, 660, 860, 1100, 1500, 660, 900, 1300, 660, 900, 1400), force=at(n, 0, 120, 130, 120, 80, 120, 130, 100, 130, 140, 120),
                    beam=at(n, 0, 0, .30, .36, .42, -.55, -.49, -.43, .75, .81, .87), wide=at(n, 0, 0, .28, .28, .28, .34, .34, .34, .42, .42), gap=64, run=n * .12, size=FULL)


# ---- what was tried stays open

NAMES = ["exit", "quit", "cancels", "undo", "halt", "esc", "abort"]
TRIED = [exit_, quit_, cancel, undo, halt, esc, abort]
HOLD = [2, 3, 6, 2, 7, 3, 5]  # the frame of each picture that is recognised in a small window
# each new attempt has less room: what the window of attempt 1, 2, ... leaves free at the left, top, right and foot
ROOM = [None, (110, 70, 0, 0), (110, 70, 150, 100), (250, 160, 150, 100), (250, 160, 300, 200), (390, 250, 300, 200), (390, 250, 440, 300)]


def frame_of(k, z=1.0):
    l, t, r, b = ROOM[k]
    return (l - r) / 2 * (2 - z), (t - b) / 2 * (2 - z), (2560 - l - r) / 2 * z, (1440 - t - b) / 2 * z


def windows(s, under, rects, looks, pictures, names, bar=54, edge=8):
    n = len(rects)
    pad = [(0, 0, 0, 0)] * (64 - n)
    named = {f"s{i}": pictures[i if i < len(pictures) else 0] for i in range(6)} | {f"t{i}": names[i if i < len(names) else 0] for i in range(6)}
    return s.shader("wins", under=under, rect=list(rects) + pad, look=list(looks) + pad, n=n, bar=bar, edge=edge, **named)


AGAIN = [None, 2, 7, 5, 8, 3, 9]  # the EXIT sign at the very back goes on being tried, one door per drum


def rim(s, under, k, n):
    """Attempt k in its window, on top of all the windows before it."""
    if not k:
        return under
    pics = [TRIED[i](s, HOLD[i]) for i in range(1, k)] + [under]
    z = at(n, 1.16, 1.0)
    if k == 6:  # the button blows its own window open
        z = at(n, 1.62, 1.0, 1.12, 1.18, 1.22, 1.30, 1.36, 1.40, 1.50, 1.56, 1.6)
    rects = [frame_of(i) for i in range(1, k)] + [frame_of(k, z)]
    return windows(s, exit_(s, AGAIN[k]), rects, [(i, 0, -1, i % 3) for i in range(k)], pics, NAMES[1:k + 1], bar=66)


# ---- twice as fast

def close(s, n):
    pics = [TRIED[i](s, HOLD[i]) for i in (0, 1, 2, 4, 6)]
    word = fit("closes", 2440, 1330)
    pics.append(s.layers([ink("closes", [K, R], **word)], ground=W))
    rects, looks = [], []
    count = at(n, 0, 9, 22, 38, 56)
    for i in range(count):  # the way a hanging window is dragged about
        t = i / 9
        rects.append((-760 + 2000 * abs((t * .8) % 2 - 1) - 260, 460 * sin(t * 2.3 + 1.2) + 40 * cos(t * 5), 420, 270))
        looks.append((i % 5, 0, 1, i % 3))
    z = at(n, 1.0, .80, .72, .66, .62)
    rects.append((at(n, 0, -60, 90, -40, 30), at(n, 0, 40, -30, 30, -10), 1255 * z, 705 * z))
    looks.append((5, at(n, 0, -.03, .03, -.02, .02), 1, 0))
    return windows(s, pics[4], rects, looks, pics, ["exit", "quit", "cancels", "halt", "abort", "closes"], bar=74, edge=10)


def copy(s, n):
    return s.shader("copies", word="ctrlc", level=at(n, 0, 1, 3, 4, 5), seed=.7, chance=.72, pad=40)


def logout(s, n):
    return s.shader("thrown", word="logout", come=at(n, -500, 0), squash=at(n, 0, 0, 0, .25, .6, .9), streak=at(n, 150, 60, 40, 60, 90, 120), run=n * 1.0, size=(1220, 675), ground=W, a=K, b=R, e1=R, e2=K)


def jam(s, n):
    """Everything so far, heaped up."""
    pics = [TRIED[i](s, HOLD[i]) for i in (0, 1, 2, 3, 4, 6)]
    r = np.random.default_rng(5)
    rects = [(x, y, 330 * z, 200 * z) for x, y, z in zip(r.uniform(-1200, 1200, 46), r.uniform(-640, 640, 46), r.uniform(.6, 1.3, 46))]
    looks = [(i % 6, r.uniform(-.25, .25), 1, i % 3) for i in range(46)]
    return windows(s, pics[0], rects, looks, pics, ["exit", "quit", "cancels", "undo", "halt", "abort"])


def break_(s, n):
    return s.shader("snap", word="breaks", under=jam(s, n), open_=at(n, 0, 90, 150, 210, 300), slide=at(n, 0, 40, 70, 90, 130), turn_=at(n, 0, .02, .035, .05, .08), size=FULL, ground=R, face=W, lip=W)


def off(s, n):
    return s.shader("switch", ff="ff", o="o", cells=[(1, 1), (1, 1), (2, 2), (5, 5), (5, 5)][min(n, 4)], tick=0, knob=0, seed=3)


def shut(s, n):
    return s.shader("press", word="shut", under=jam(s, n), top=at(n, -330, 0), foot=at(n, 330, 0), flat_=at(n, 1, 1, 1, .8, .3, .02), wide=at(n, 1280, 1280, 1280, 1280, 1280, 1100), ground=CRASH, face=W)


HOLE = (178, 5)


def well(s, n, **k):
    return s.shader("stop", word="stop", w0="exit", w1="quit", w2="cancels", w3="undo", w4="halt", w5="esc", w6="abort", run=-n * .5, ratio=1.42, spin=0, hole=HOLE, at=(0, 0), size=FULL, **k)


def stop(s, n):
    if n < 2:
        return well(s, n, swell=at(n, .84, .95), swap_=0, rim=34)
    if n < 4:
        return s.shader("filled", word="stop", in_=s.layers([], ground=R), out_=jam(s, n), swell=at(n - 2, .92, 1.0), rim=40, size=FULL, at=(0, 0), r1=W, r2=K)
    if n < 6:
        z = at(n - 4, .94, 1.0)
        return s.over(jam(s, n), s.layers([solid("stopmad", K, grow=30, scale=z), ink("stopmad", [W, R], scale=z)], ground=None))
    # the sign comes up out of the well
    src = s.shader("stop", word="stop", w0="exit", w1="quit", w2="cancels", w3="undo", w4="halt", w5="esc", w6="abort", run=-n * .16, ratio=1.42, spin=0, hole=(0, 0), at=(0, 0), size=FULL, swell=.01, swap_=0, rim=0)
    return s.shader("sign", word="stop", src=src, big=at(n - 6, 330, 520, 860, 1250), echo=n > 8, at=(0, 0))


SCENES = [(37, exit_, 0), (38, quit_, 1), (39, cancel, 2), (40, undo, 3), (41, halt, 4), (42, esc, 5), (43, abort, 6), (44, close, 0), (44.49, copy, 0), (45, logout, 0), (45.49, break_, 0), (46, off, 0), (46.5, shut, 0), (47, stop, 0)]
CUTS = [frame_at(b) for b, *_ in SCENES[1:]]


def draw(s, f):
    b, scene, k = next(x for x in reversed(SCENES) if f >= frame_at(x[0]))
    n = f - frame_at(b)
    p = rim(s, scene(s, n), k, n)
    return gates(s, p, n) if scene is halt and n > 4 else p
