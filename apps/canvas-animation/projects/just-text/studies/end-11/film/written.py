"""The typed scenes: words on a dark screen, and the full stop, which has a will of its own.

It belongs to "The end." and cannot sit still; it leaves the sentence open and comes at us. After STOP it lies there as if it had worked. It tries to stay calm, and runs away. At the very end it comes back, and with the last note it is the full stop of a sentence that is not finished.
The screen stands on a dark, polished floor: what the dot touches answers with its light. Everything is counted in beats from the start of the scene."""
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import engine as E
from engine import F, RED, Shot, beat_at, both, clip, develop, grid, mixf, noise, out, part

FONT = Path(__file__).resolve().parents[4] / "title-sequence-study/fonts/IBMPlexMono-Regular.ttf"
SIZE, LEFT, STEP, LINE = 63., 360., 37.8, 97.65              # the type, in a picture of 1920 x 1080: as in the other typed scenes
BASE = [497.3, 497.3 + LINE, 497.3 + 2 * LINE]               # the lines stand on these
DOT, FLOOR, LOW = 9.5, 664., 3.                              # the dot as a full stop; the floor: a ball of r pixels touches it at FLOOR + LOW r
FAR = 1600.                                                  # how long the lens is
WHITE = 2.2


def spot(line, i):
    """Where the full stop sits when it is character i of a line."""
    return LEFT + STEP * (i + .5), BASE[line] - DOT


def touch(r):
    """The middle of a ball of that size when it lies on the floor."""
    return FLOOR + LOW * r - r


@lru_cache(6)
def font(k):
    return ImageFont.truetype(str(FONT), int(round(SIZE * k)))


@lru_cache(12)
def print_(size, letters, block, zoom=1.):
    """How much white there is in every pixel. letters: (character, x of its middle, y of its foot) in 1/100 pixels; block: the cursor, left, top, right, bottom; zoom: how much larger the type is."""
    w, h = size; k = 3; q = k * w / 1920; up, tall = (300, 620) if zoom == 1 else (0, 1080); im = Image.new("L", (w * k, tall * k * h // 1080)); d = ImageDraw.Draw(im); up = up * h // 1080
    for c, x, y in letters: d.text((x / 100 * q, y / 100 * q - up * k), c, fill=255, anchor="ms", font=font(q * zoom))
    if block: x0, y0, x1, y1 = [v / 100 * q for v in block]; d.rectangle((x0, y0 - up * k, x1 - 1, max(y0, y1 - 1) - up * k), fill=255)
    m = np.zeros((h, w), F); part_ = cv2.resize(np.asarray(im), (w, im.size[1] // k), interpolation=cv2.INTER_AREA).astype(F) / 255; m[up:up + part_.shape[0]] = part_; m.setflags(write=False); return m


class Written(Shot):
    """lines: when a line starts (or a list: when each letter comes) and what it says. hops: where the dot touches something, see way()."""
    lines, quick, name, mirror = [], .125, None, .06         # mirror: how clearly the floor shows the words
    bloom = .075

    # ---- the words
    def when(s, k):
        t, text = s.lines[k]; return [t + s.quick * i for i in range(len(text))] if np.isscalar(t) else t
    def words(s, b):
        """The letters that are there, and where the cursor is."""
        got, at, busy = [], (0, 0), False
        for k, (_, text) in enumerate(s.lines):
            t = s.when(k); n = sum(v <= b for v in t)
            if n: at, busy = (k, n), n < len(text)
            got += [(c, k, i) for i, c in enumerate(text[:n]) if c != " "]
        return got, at, busy
    def nudge(s, b, k, i): return 0., 0.                     # a letter that is pushed out of its place
    def block(s, b, at, busy):
        """The cursor: left, top, right, bottom."""
        if not (busy or b % 1 < .5): return None
        x = LEFT + STEP * (at[1] + .6); return x - 17, BASE[at[0]] - 61.7, x + 17, BASE[at[0]] + 3.9
    def shake(s, b): return 0., 0.
    def bright(s, b): return 1.                              # how bright the words are
    def more(s, im, b, x, y): return im                      # x, y: what is seen at every pixel
    def cam(s, b): return 1., 0., 0.                         # how close the camera is, and the point that stays where it is when it comes closer

    # ---- the dot
    def way(s, b): raise NotImplementedError                  # x, y, r, where the floor is below it, width, height, light
    def hop(s, b, p, q, high):
        """From one touch to the next; p, q: (beat, x, y, r)."""
        t = part(b, p[0], q[0] - p[0]); r = 1 / mixf(1 / p[3], 1 / q[3], t); k = t if p[3] == q[3] else (1 / p[3] - 1 / r) / (1 / p[3] - 1 / q[3]); return mixf(p[1], q[1], k), mixf(p[2], q[2], t) - 4 * high * t * (1 - t), r
    def press(s, b, at, r, k=.30):
        """Flat for a moment when it touches."""
        d = min([abs(b - t) for t in at] or [9]); u = k * max(0, 1 - d / .075); return 1 + .55 * u, 1 - u
    touches = []                                             # (beat, x, r, how hard): light on the floor
    def seen(s, b): x, y, r, *_ = s.way(b); return x, y, r

    def raw(s, i, n):
        W, H = E.W, E.H; b = beat_at(n + .5) - s.at[0]; db = beat_at(1) - beat_at(0); zoom, cx, cy = s.cam(b); K = E.K * zoom; gx, gy = grid()
        if zoom != 1: gx, gy = cx + (gx - cx) / zoom, cy + (gy - cy) / zoom                                                                # from here on everything is measured in the scene, K pixels to a unit
        px, py = (lambda v: (cx + zoom * (v - cx)) * E.K), (lambda v: (cy + zoom * (v - cy)) * E.K)
        p, q = s.way(b - .25 * db), s.way(b + .25 * db); m = int(clip(zoom * (math.hypot(q[0] - p[0], q[1] - p[1]) + abs(q[2] - p[2])), 1, 40)) + 1; balls = [s.way(b + db * (j / max(1, m - 1) - .5) * .5) for j in range(m)]; x, y, r, foot, _, _, lamp = s.way(b)
        got, at, busy = s.words(b); block = s.block(b, at, busy); seen = lambda v, c: int(round(100 * (c + zoom * (v - c))))
        key = tuple((c, seen(LEFT + STEP * (j + .5) + d[0], cx), seen(BASE[k] + d[1], cy)) for c, k, j in got for d in [s.nudge(b, k, j)])
        ink, bar = print_((W, H), key, None, zoom) * s.bright(b), print_((W, H), (), tuple(seen(v, c) for v, c in zip(block, (cx, cy, cx, cy))), zoom) * s.bright(b) if block else None
        im = np.zeros((H, W, 3), F); glow = (r * 1.1 + 10) ** 2; near = clip(1 - r / 300)
        red = np.minimum(lamp * glow * 3.2 / ((gx - x) ** 2 + (gy - y) ** 2 + glow * 3.2), 1)                                             # its light on the letters
        im += (ink * WHITE)[..., None] * (1 - red[..., None] * F([.12, 1, 1]) * .8)
        if bar is not None: im += (bar * WHITE)[..., None] * (1 - red[..., None] * F([.05, 1, 1]) * .45); ink = ink + bar
        # the floor: a dull mirror
        j = int(round(py(BASE[2]))); low = H - j; up = ink[j - low:j][::-1]; d = (gy[j:] - BASE[2])[..., None]
        if s.mirror and up.any(): im[j:] += (cv2.GaussianBlur(up, (0, 0), sigmaX=3.4 * K, sigmaY=6 * K)[..., None] * np.exp(-d / 46) + cv2.GaussianBlur(up, (0, 0), sigmaX=9 * K, sigmaY=17 * K)[..., None] * 1.2 * (1 - np.exp(-d / 46))) * np.exp(-d / 105) * WHITE * s.mirror * F([.93, .96, 1.1])
        f = int(round(py(FLOOR + 4))); rr = (gy[f:] - FLOOR) / LOW; X, Z = (gx[f:] - 960) / rr, FAR / rr                     # the floor, measured in balls
        for bx, by, br, bf, *_ in balls[:: max(1, m // 3)]:
            far = (bf - FLOOR) / LOW; h = (bf - by) / far; d2 = (X - (bx - 960) / far) ** 2 + (Z - FAR / far) ** 2; im[f:] += (lamp * near * .62 * (br / far) ** 2 * h / (d2 + h * h) ** 1.5 / len(balls[:: max(1, m // 3)]))[..., None] * RED
        ring = np.zeros((H - f, W), F)
        for t, tx, tr, hard in s.touches:                                                                                    # where it touched, rings of light run out; a large ball does not wait for them
            a = b - t
            if 0 <= a < 1.6: d = np.hypot(X - (tx - 960) / tr, Z - FAR / tr); g = 1.3 + 17 * a ** .8; w = .55 + 2.1 * a; ring += hard * .34 * math.exp(-a / (.30 - .17 * clip(tr / 60))) * np.exp(-((d - g) / w) ** 2) * clip(tr / 24, .5, 1)
        im[f:] += cv2.GaussianBlur(ring, (0, 0), sigmaX=.6 * K + .01, sigmaY=2.2 * K)[..., None] * RED
        lay, cov, low_ = np.zeros((H, W), F), np.zeros((H, W), F), np.zeros((H, W), F); R = max(v[2] for v in balls) * 1.6 + 3
        for bx, by, br, bf, sx, sy, _ in balls:
            for to, mid, c in ((cov, by, 1), (low_, 2 * bf - by, 0)):
                y0, y1, x0, x1 = [int(clip(v, 0, n_)) for v, n_ in ((py(mid - R), H), (py(mid + R) + 1, H), (px(bx - R), W), (px(bx + R) + 1, W))]
                if y0 >= y1 or x0 >= x1: continue
                u, v = (gx[y0:y1, x0:x1] - bx) / sx, (gy[y0:y1, x0:x1] - mid) / sy; d = np.hypot(u, v); al = np.clip((br - d) * K + .5, 0, 1) / len(balls); to[y0:y1, x0:x1] += al; br_ = br * zoom
                if c: e = np.clip(d / br, 0, 1); lay[y0:y1, x0:x1] += al * (1. - .42 * e ** 4 * clip(br_ / 30) + .12 * np.exp(-((u / br + .34) ** 2 + (v / br + .42) ** 2) / .12) * clip(br_ / 40))
        high = (foot - y) / r; soft = 5. + .07 * r + .16 * max(0, foot - y - r); low_[: max(0, int(py(FLOOR)))] = 0
        low_ *= .8 * np.exp(-np.maximum(0, gy - foot) / r)                                                                   # the mirror image gets lost in the depth, or there would be two dots
        im += (cv2.GaussianBlur(low_, (0, 0), sigmaX=max(.6, soft * .45 * K), sigmaY=max(.6, soft * K)) * lamp * (.17 + .6 * clip(r / 60)) * near / (1 + .09 * max(0, high - 1) ** 1.3))[..., None] * RED
        im += (lamp * .085 * near * glow / ((gx - x) ** 2 + (gy - y) ** 2 + glow) * (1 - cov))[..., None] * RED                # the air around it
        im = im * (1 - cov[..., None]) + lay[..., None] * RED * 1.5 * min(1.15, .2 + .8 * lamp)
        im = s.more(im, b, gx, gy)
        dx, dy = s.shake(b)
        if abs(dx) + abs(dy) > .05: im = cv2.warpAffine(im, np.float64([[1, 0, dx * E.K], [0, 1, dy * E.K]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return develop(im, s.bloom, n)


HOME = spot(2, 21)                                            # where the last sentence ends: there the dot is when the film begins, and when it is over


class Opening(Written):
    """The end. Finally. Quiet. What's that?"""
    at = (-.929, 16.929); Z = .929
    lines = [(1.929, "The end"), (7.929, "Finally. Quiet."), (14.929, "What's that?")]
    last = (1010, 540, 890)
    SIT = spot(0, 7)
    # what it touches, on the notes of the music box: beat of the song, x, y, size; how high it goes after that
    WAY = [(0., HOME[0], HOME[1], DOT, 74), (1., 905, HOME[1], DOT, 120), (2., *SIT, DOT, 15), (2.76, *SIT, DOT, 0), (6.76, *SIT, DOT, 9), (7.3, *SIT, DOT, 0), (8., *SIT, DOT, 15), (9., *SIT, DOT, 34), (10., *SIT, DOT, 66), (11., *SIT, DOT, 190),
           (12., 1180, touch(18), 18, 330), (13.1, 560, touch(32), 32, 350), (14., 1300, touch(60), 60, 470), (15.17, 770, touch(95), 95, 120), (15.52, 1130, touch(165), 165, 60), (16., 1010, 540, 4000, 0)]
    touches = [(0. + Z, HOME[0], DOT, 1.), (1. + Z, 905, DOT, 1.), (12. + Z, 1180, 18, 1.5), (13.1 + Z, 560, 32, 1.6), (14. + Z, 1300, 60, 1.6), (15.17 + Z, 770, 95, 1.9), (15.52 + Z, 1130, 165, 2.)]
    PULSE = [(4., .8), (5., .8), (6., .9)]
    def seen(s, b): return s.last if b >= s.at[1] else super().seen(b)
    def words(s, b):
        got, at, busy = super().words(b)
        if at[0] == 0 and b - s.Z >= 2: at = (0, 8)           # the dot has come: the cursor makes room
        return got, at, busy
    def block(s, b, at, busy): return None if b < s.Z else super().block(b - s.Z, at, busy)
    def way(s, b):
        t = b - s.Z; n = max([i for i, p in enumerate(s.WAY) if p[0] <= t] or [-1])
        if n < 0: x, y, r = *HOME, DOT
        elif n == len(s.WAY) - 1: x, y, r = s.WAY[-1][1:4]
        else: x, y, r = s.hop(t, s.WAY[n][:4], s.WAY[n + 1][:4], s.WAY[n][4])
        sx, sy = s.press(t, [p[0] for p in s.WAY[:-1] if p[0] != 2.76], r, .34 if t > 11.5 else .22)
        if n == len(s.WAY) - 2: k = 1 - part(t, 15.6, .2); sx, sy = 1 + (sx - 1) * k, 1 + (sy - 1) * k
        lamp = 1 + sum(h * math.exp(-(t - p) / .3) for p, h in s.PULSE if t >= p); big = 1 + .10 * sum(math.exp(-(t - p) / .16) for p, h in s.PULSE if t >= p)
        return x, y + r * (1 - sy), r * big, max(FLOOR + LOW * r, y + r), sx, sy, lamp
    def nudge(s, b, k, i):
        t = b - s.Z; d = [0., 0.]
        for p, x, hard in ((2., SIT_X, 1.6), (15.17, 770, 7.), (15.52, 1130, 13.)):  # what it does to the words: they jump where it strikes
            a = t - p
            if a >= 0 and (p > 3 or k == 0): w = math.exp(-a / .22) * hard; d[1] -= w * abs(math.sin(a * 13 + .9 + .35 * i)) * (math.exp(-(8 - i) / 2.2) if p < 3 else 1); d[0] += .35 * w * noise(i + 31 * k, a * 9, 1) * (p > 3)
        return d
    def shake(s, b): t = b - s.Z; a = sum(h * math.exp(-(t - p) / .12) for p, h in ((13.1, 2.), (14., 4.), (15.17, 11.), (15.52, 18.)) if t >= p); return a * noise(3, t, 11), a * noise(4, t, 11)


SIT_X = Opening.SIT[0]


class Still(Written):
    """Did it work? STOP has gone out and its O lies on the floor and does not move. Then it twitches. No. And it is off, in three jumps to the first letter of I CAN'T STOP."""
    at = (48, 8)
    lines = [([1., 1.12, 1.24, 1.4, 1.5, 1.62, 1.8, 2., 2.12, 2.24, 2.36, 2.5], "Did it work?"), ([6., 6.12, 6.3], "No.")]
    X, R = 1300., 30.
    OFF = [(7.05, 1300., touch(30.), 30.), (7.42, 1030., touch(48.), 48.), (7.69, 745., touch(76.), 76.), (8.01, 441., 488.5, 109.)]; HIGH = [150, 170, 250]
    touches = [(1.02, 1300., 30., 2.), (5.28, 1300., 30., .7), (7.05, 1300., 30., 1.5), (7.42, 1030., 48., 1.7), (7.69, 745., 76., 2.)]
    def setup(s): s.start = s.before.seen(s.before.at[1]) if s.before else (1157, 565, 247)
    def way(s, b):
        sx = sy = lamp = 1.
        if b < 1.02: x, y, r = s.hop(max(b, .34), (.34, *s.start), (1.02, s.X, touch(s.R), s.R), 30)                       # alone in the dark for a moment, then it drops
        elif b < 7.05: x, y, r = s.X, touch(s.R), s.R; t = part(b, 5.01, .27); y -= 4 * 20 * t * (1 - t)
        else: n = max(i for i, p in enumerate(s.OFF[:-1]) if p[0] <= b); x, y, r = s.hop(b, s.OFF[n], s.OFF[n + 1], s.HIGH[n])
        if b > .9: sx, sy = s.press(b, [1.02, 5.28, 7.05, 7.42, 7.69], r, .32)
        lamp += .6 * math.exp(-max(0, b - 1.02) / .25) * (b >= 1.02) + .5 * math.exp(-max(0, b - 5.01) / .2) * (b >= 5.01)
        return x, y + r * (1 - sy), r, max(FLOOR + LOW * r, y + r), sx, sy, lamp
    def nudge(s, b, k, i):
        d = [0., 0.]
        for p, hard in ((1.02, 0.), (7.42, 7.), (7.69, 15.)):
            if b >= p: w = math.exp(-(b - p) / .22) * hard; d[1] -= w * abs(math.sin((b - p) * 13 + .9 + .35 * i)); d[0] += .35 * w * noise(i + 31 * k, b * 9, 1)
        return d
    def shake(s, b): a = sum(h * math.exp(-(b - p) / .12) for p, h in ((1.02, 9.), (7.42, 7.), (7.69, 13.)) if b >= p); return a * noise(7, b, 11), a * noise(8, b, 11)


class Calm(Written):
    """Okay. Stay calm. The dot does its breathing exercise: in, out, and in, and out, and faster and faster. It holds its breath while the next line says I'm in control, lets go, is its full stop for a moment, and runs away."""
    at = (88, 16)
    lines = [([0., .12, .24, .36, .5, .9, 1., 1.12, 1.24, 1.36, 1.8, 2., 2.12, 2.24, 2.36, 2.5], "Okay. Stay calm."), ([8., 8.1, 8.2, 8.4, 8.5, 8.6, 8.8, 9., 9.12, 9.24, 9.36, 9.48, 9.6, 9.72], "I'm in control")]
    X, R, FOOT, END = 1360., 20., FLOOR + LOW * 20., spot(1, 14)
    COME = [(1.04, 1296., touch(24.), 24.), (1.51, 1344., touch(21.), 21.), (2., 1360., touch(20.), 20.)]; HIGH = [200, 44, 9]
    BREATH = [(2.5, 20), (4., 132), (5.25, 24), (6., 114), (6.5, 32), (6.75, 90), (7., 42), (7.25, 98), (7.5, 48), (7.75, 108), (8., 146)]      # how large it is, between the notes
    GO, SITS = 10.5, 11.
    RUN = [(13., *END, DOT), (13.5, 985., touch(12.), 12.), (14., 1085., touch(14.), 14.), (14.5, 1225., touch(16.), 16.), (15., 1395., touch(18.), 18.), (15.25, 1505., touch(19.), 19.), (15.5, 1630., touch(20.), 20.), (15.75, 1780., touch(21.), 21.), (16., 1965., touch(22.), 22.)]; LEAP = [125, 84, 92, 100, 40, 42, 44, 46]
    touches = [(1.04, 1296., 24., 1.4), (1.51, 1344., 21., .7)] + [(t, 1360., 20., h) for t, h in ((4., .9), (6., .8), (6.75, .6), (7.25, .6), (7.75, .7), (10.5, 1.6))] + [(t, x, r, 1.3) for t, x, _, r in RUN[1:]]
    def setup(s): s.start = s.before.seen(s.before.at[1]) if s.before else (786.5, 814.5, 35.5)
    def breath(s, b):
        n = max([i for i, k in enumerate(s.BREATH) if k[0] <= b] or [0]); p, q = s.BREATH[n], s.BREATH[min(n + 1, len(s.BREATH) - 1)]; return mixf(p[1], q[1], both(part(b, p[0], max(1e-3, q[0] - p[0]))))
    def way(s, b):
        sx = sy = lamp = 1.; foot = 0
        if b < 1.04: x, y, r = s.hop(max(b, .5), (.5, *s.start), s.COME[0], s.HIGH[0]); lamp = both(part(b, .0, .12))         # the hall is dark; the dot is the one lamp that goes on again
        elif b < 2.: n = max(i for i, p in enumerate(s.COME[:-1]) if p[0] <= b); x, y, r = s.hop(b, s.COME[n], s.COME[n + 1], s.HIGH[n + 1])
        elif b < s.GO:
            r = s.breath(b); held = (.8 + 3.6 * part(b, 8., 2.5) ** 2) * (b >= 8); x = s.X + held * noise(4, b, 19); r += held * .8 * noise(3, b, 17) - 5 * hold(b); lamp = .72 + .75 * (r - s.R) / 120 + .5 * part(b, 8., 2.5)     # it gets harder and harder
            return x, s.FOOT - r, r, s.FOOT, 1., 1., lamp
        elif b < s.SITS: p = s.breath(s.GO) - 5 * hold(s.GO); x, y, _ = s.hop(b, (s.GO, s.X, s.FOOT - p, 1.), (s.SITS, *s.END, 1.), 130); t = part(b, s.GO, s.SITS - s.GO); r = p * (DOT / p) ** t; foot = mixf(s.FOOT, FLOOR + LOW * DOT, t)
        elif b < 13.: x, y = s.END; r = DOT; t = part(b, 12.03, .42); y -= 4 * 26 * t * (1 - t)
        else: n = max(i for i, p in enumerate(s.RUN[:-1]) if p[0] <= b); x, y, r = s.hop(b, s.RUN[n], s.RUN[n + 1], s.LEAP[n])
        sx, sy = s.press(b, [1.04, 1.51, s.SITS, 12.03, 12.45] + [p[0] for p in s.RUN], r, .30)
        lamp += sum(h * math.exp(-(b - p) / .25) for p, h in ((s.SITS, .9), (12.03, .8), (13., 1.)) if b >= p)
        return x, y + r * (1 - sy), r, foot or max(FLOOR + LOW * r, y + r), sx, sy, lamp
    def words(s, b):
        got, at, busy = super().words(b); return got, (1, 15) if b >= s.SITS else at, busy                                      # the dot has come: the cursor makes room
    def nudge(s, b, k, i):
        if k != 1: return 0., 0.
        return 0., -sum(h * math.exp(-(b - p) / .2) * abs(math.sin((b - p) * 13 + .9 + .35 * i)) for p, h in ((s.SITS, 1.6), (13., 5.)) if b >= p) * math.exp(-(13 - i) / 2.4)


def hold(b):
    """How much air it has lost while it holds its breath, in jerks with the words: it is not easy."""
    return sum(out(part(b, t, .12)) - .6 * part(b, t + .15, .3) for t in (8.5, 9., 9.54))


class Ending(Written):
    """Wait. Is it stopping? What will happen to m"""
    at = (192, 21); quick = .134
    lines = [(.85, "Wait."), (2.7, "Is it stopping?"), ([6 + .32 * i + .16 / 19 * i * (i - 1) / 2 for i in range(21)], "What will happen to m")]
    REST, CLOSE, LAST, DARK = 1700., 14., 15.16, 17.62         # where it lies; the camera is close; the last note; the words go out, and we are far away again
    ZOOM, CRUSH = 5.8, .26                                     # how close; how long it takes to press the cursor flat
    AWAY = [(1.25, 1290, 58), (2., 1440, 34), (2.5, 1530, 23), (2.77, 1572, 18.5), (3., 1602, 15.5), (3.13, 1617, 14.2), (3.22, 1626, 13.6)]; HIGH = [300, 120, 44, 13, 6, 2.2]  # the last drum kicks it away; it jumps lower and lower
    BACK = [(8., 1700.), (9., 1642.), (10., 1582.), (11., 1518.), (12., 1448.), (13., 1366.), (14., 1274.)]; RISE = [40, 50, 62, 78, 98, 124]  # and on every note of the piano it comes one hop nearer
    touches = [(t, x, r, h) for (t, x, r), h in zip(AWAY, (1.9, 1.6, 1.4, .9, .7, .4, .3))] + [(t, x, DOT, .9) for t, x in BACK] + [(LAST + CRUSH, HOME[0], DOT, 1.6)]
    def setup(s): s.start = s.before.seen(s.before.at[1]) if s.before else (1060, 810, 100)
    def cam(s, b): return (s.ZOOM, *HOME) if s.on(s.CLOSE) <= b < s.on(s.DARK) else (1., 0., 0.)                        # the cursor stays where it is when the camera jumps closer, and the dot where it is when it jumps back
    def seen(s, b): x, y, r = super().seen(b); k, cx, cy = s.cam(b); return cx + k * (x - cx), cy + k * (y - cy), k * r
    def way(s, b):
        sx = sy = lamp = 1.; x0, y0, r0 = s.start; L = s.LAST
        if b < s.AWAY[0][0]: x, y, r = s.hop(b, (0., x0, y0, r0), (s.AWAY[0][0], s.AWAY[0][1], touch(s.AWAY[0][2]), s.AWAY[0][2]), s.HIGH[0])
        elif b < s.AWAY[-1][0]: n = max(i for i, p in enumerate(s.AWAY) if p[0] <= b); p, q = s.AWAY[n], s.AWAY[n + 1]; x, y, r = s.hop(b, (p[0], p[1], touch(p[2]), p[2]), (q[0], q[1], touch(q[2]), q[2]), s.HIGH[n + 1] if n + 1 < len(s.HIGH) else 1.)
        elif b < 8: p = s.AWAY[-1]; u = out(part(b, p[0], 1.5), 2.2); x, r = mixf(p[1], s.REST, u), mixf(p[2], DOT, u); y = touch(r)
        elif b < 14: n = max(i for i, p in enumerate(s.BACK) if p[0] <= b); p, q = s.BACK[n], s.BACK[n + 1]; x, y, r = s.hop(b, (p[0], p[1], HOME[1], DOT), (q[0], q[1], HOME[1], DOT), s.RISE[n])
        elif b < L: x, y, r = s.hop(b, (14., s.BACK[-1][1], HOME[1], DOT), (L, HOME[0], BASE[2] - 61.7 - DOT, DOT), 250)
        else: x, r = HOME[0], DOT; y = mixf(BASE[2] - 61.7 - DOT, HOME[1], out(part(b, L, s.CRUSH), 1.6))
        if b < 8: sx, sy = s.press(b, [p[0] for p in s.AWAY[:4]], r, .30)
        elif b < L: sx, sy = s.press(b, [p[0] for p in s.BACK], r, .24)
        else: u = .30 * math.exp(-(b - L) / .16); sx, sy = 1 + .55 * u, 1 - u
        lamp *= 1 - .72 * (both(part(b, 4.9, .9)) - both(part(b, 6., .35)))                                                  # it lies there and goes to sleep, until the next word wakes it
        lamp *= 1 + .55 * sum(math.exp(-(b - t) / .2) for t, _ in s.BACK if b >= t) + (.9 * math.exp(-(b - L) / .3) if b >= L else 0)
        if b > s.DARK: lamp *= 1 - .55 * math.sin(math.pi * part(b, s.DARK + .55, 2.1)) ** 2                                # alone in the dark it breathes once, like the lamp of a machine that is asleep
        foot = BASE[2] if b >= 8 else FLOOR + LOW * r; return x, y + r * (1 - sy), r, max(foot, y + r), sx, sy, lamp
    def block(s, b, at, busy):
        if b < .5: return None
        if b < 14.02: return super().block(b, at, busy)
        u = out(part(b, s.LAST, s.CRUSH), 1.6)                                                                               # it waits for the next letter; then the dot comes down on it
        if u >= 1: return None
        x = HOME[0]; w = 17 * (1 + 1.5 * u ** 2); return x - w, BASE[2] - 61.7 * (1 - u), x + w, BASE[2] + 3.9
    def nudge(s, b, k, i):
        a = b - s.LAST - .14 - .028 * (20 - i)
        if k < 2 or a < 0: return 0., 0.
        return 0., -13 * math.exp(-(20 - i) / 9) * math.exp(-a / .22) * abs(math.sin(a * 11))                                # the blow runs back through the sentence
    def bright(s, b): return float(b < s.on(s.DARK))
    def more(s, im, b, x, y):
        """The light is pressed out of the cursor and runs off over the floor."""
        a = b - s.LAST - s.CRUSH * .5
        if not 0 <= a < .4: return im
        wide, d = 24 + 95 * out(part(a, 0, .34), 2), y - BASE[2]; q = math.exp(-a / .05); return im + (2.4 * math.exp(-a / .075) * np.exp(-((x - HOME[0]) / wide) ** 2 - (d / (.17 * wide)) ** 2 * np.where(d < 0, 6, 1)))[..., None] * F([1, .80 * q, .76 * q]) * WHITE
    def shake(s, b): a = 22 * math.exp(-(b - s.LAST - .06) / .13) if b >= s.LAST + .06 else 0.; return a * noise(5, b, 11), a * noise(6, b, 11)
