"""The typed scenes: words on a dark screen, and the full stop, which has a will of its own.

At first it is white like any other. Then it turns red, pulls until it is free, and comes at us. After STOP it lies there as if it had worked. "I'm in control" it stops again and again, until the sentence says something else. At the very end it comes back, and with the last note it is the full stop of a sentence that is not finished.
The screen stands on a dark, polished floor: what the dot touches answers with its light. Everything is counted in beats from the start of the scene."""
import math
import os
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
TYPED, FLAT = 4.5, 33.3                                      # the full stop of the typeface itself; the height of a small letter
FAR = 1600.                                                  # how long the lens is
WHITE = 2.2


def spot(line, i):
    """Where the full stop sits when it is character i of a line."""
    return LEFT + STEP * (i + .5), BASE[line] - DOT


def sit(line, i, r):
    """The same for a full stop of r pixels: all of them stand on the line."""
    return LEFT + STEP * (i + .5), BASE[line] - r + .7


def touch(r):
    """The middle of a ball of that size when it lies on the floor."""
    return FLOOR + LOW * r - r


def mix_(a, b, k): return a + (b - a) * k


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
    def light(s, b, k): return 1., 0., 0.                    # how bright a line is, how far out of focus, and how far it is smeared along its way
    def foot(s, b, k): return BASE[k]                        # what a line stands on
    def squash(s, b, k, i): return None                      # a letter that is pressed flat: how wide and how high it is then
    def bend(s, ink, b, x, y): return ink                    # what happens to all the words at once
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
    def pale(s, b): return 0.                                # 1: white like the letters
    def body(s, lamp): return min(1.15, .2 + .8 * lamp)      # how bright the dot itself is, when it gives that much light
    def spill(s, b): return 1.                               # how far its light gets on the letters
    def tail(s, b): return None                              # what holds it: where that is, how thick it is there and in between
    def press(s, b, at, r, k=.30):
        """Flat for a moment when it touches."""
        d = min([abs(b - t) for t in at] or [9]); u = k * max(0, 1 - d / .075); return 1 + .55 * u, 1 - u
    touches = []                                             # (beat, x, r, how hard): light on the floor
    def seen(s, b): x, y, r, *_ = s.way(b); return x, y, r

    def raw(s, i, n):
        W, H = E.W, E.H; b = beat_at(n + .5) - s.at[0]; db = beat_at(1) - beat_at(0); zoom, cx, cy = s.cam(b); K = E.K * zoom; gx, gy = grid()
        if zoom != 1: gx, gy = cx + (gx - cx) / zoom, cy + (gy - cy) / zoom                                                                # from here on everything is measured in the scene, K pixels to a unit
        px, py = (lambda v: (cx + zoom * (v - cx)) * E.K), (lambda v: (cy + zoom * (v - cy)) * E.K)
        p, q = s.way(b - .25 * db), s.way(b + .25 * db); m = int(clip(zoom * (math.hypot(q[0] - p[0], q[1] - p[1]) + abs(q[2] - p[2])), 1, 40)) + 1; open_ = [b + db * (j / max(1, m - 1) - .5) * .5 for j in range(m)]; balls = [s.way(t) for t in open_]; x, y, r, foot, _, _, lamp = s.way(b); pale = s.pale(b)
        got, at, busy = s.words(b); block = s.block(b, at, busy); seen = lambda v, c: int(round(100 * (c + zoom * (v - c))))
        rows = {}
        for c, k, j in got:
            d = s.nudge(b, k, j); q = s.squash(b, k, j); u, v = LEFT + STEP * (j + .5) + d[0], s.foot(b, k) + d[1]; rows.setdefault((*s.light(b, k), q and (*q, u, v)), []).append((c, seen(u, cx), seen(v, cy)))
        ink = np.zeros((H, W), F)
        for (level, soft, fast, q), letters in rows.items():
            mask = print_((W, H), tuple(letters), None, zoom)
            if q: u, v, x_, y_ = q; mask = cv2.warpAffine(mask, np.float64([[u, 0, px(x_) * (1 - u)], [0, v, py(y_) * (1 - v)]]), (W, H), flags=cv2.INTER_AREA)
            if fast: mask = cv2.blur(cv2.blur(mask, (int(fast * K) | 1, 1)), (int(.5 * fast * K) | 1, 1))
            ink += (cv2.GaussianBlur(mask, (0, 0), soft * K) if soft * K > .3 else mask) * level
        ink = s.bend(ink * s.bright(b), b, gx, gy); bar = print_((W, H), (), tuple(seen(v, c) for v, c in zip(block, (cx, cy, cx, cy))), zoom) * s.bright(b) if block else None
        im = np.zeros((H, W, 3), F); glow = (r * 1.1 + 10) ** 2; near = clip(1 - r / 300)
        wide = glow * 3.2 * s.spill(b); red = np.minimum(lamp * wide / ((gx - x) ** 2 + (gy - y) ** 2 + wide), 1)                        # its light on the letters
        im += (ink * WHITE)[..., None] * (1 - red[..., None] * F([.12, 1, 1]) * .8)
        if bar is not None: im += (bar * WHITE)[..., None] * (1 - red[..., None] * F([.05, 1, 1]) * .45); ink = ink + bar
        # the floor: a dull mirror
        j = int(round(py(BASE[2]))); low = H - j; up = ink[j - low:j][::-1]; d = (gy[j:] - BASE[2])[..., None]
        if s.mirror and up.any(): im[j:] += (cv2.GaussianBlur(up, (0, 0), sigmaX=3.4 * K, sigmaY=6 * K)[..., None] * np.exp(-d / 46) + cv2.GaussianBlur(up, (0, 0), sigmaX=9 * K, sigmaY=17 * K)[..., None] * 1.2 * (1 - np.exp(-d / 46))) * np.exp(-d / 105) * WHITE * s.mirror * F([.93, .96, 1.1]) * (1 - red[j - low:j][::-1][..., None] * F([.0, 1, 1]) * .85)
        f = int(round(py(FLOOR + 4))); rr = (gy[f:] - FLOOR) / LOW; X, Z = (gx[f:] - 960) / rr, FAR / rr                     # the floor, measured in balls
        for bx, by, br, bf, *_ in balls[:: max(1, m // 3)]:
            far = (bf - FLOOR) / LOW; h = (bf - by) / far; d2 = (X - (bx - 960) / far) ** 2 + (Z - FAR / far) ** 2; im[f:] += (lamp * near * .62 * (br / far) ** 2 * h / (d2 + h * h) ** 1.5 / len(balls[:: max(1, m // 3)]))[..., None] * RED
        ring = np.zeros((H - f, W), F)
        for t, tx, tr, hard in s.touches:                                                                                    # where it touched, rings of light run out; a large ball does not wait for them
            a = b - t
            if 0 <= a < 1.6: d = np.hypot(X - (tx - 960) / tr, Z - FAR / tr); g = 1.3 + 17 * a ** .8; w = .55 + 2.1 * a; ring += hard * .34 * math.exp(-a / (.30 - .17 * clip(tr / 60))) * np.exp(-((d - g) / w) ** 2) * clip(tr / 24, .5, 1)
        im[f:] += cv2.GaussianBlur(ring, (0, 0), sigmaX=.6 * K + .01, sigmaY=2.2 * K)[..., None] * RED
        lay, cov, low_ = np.zeros((H, W), F), np.zeros((H, W), F), np.zeros((H, W), F); R = max(v[2] for v in balls) * 1.6 + 3
        for t, (bx, by, br, bf, sx, sy, _) in zip(open_, balls):
            hold = s.tail(t)
            for to, mid, c in ((cov, by, 1), (low_, 2 * bf - by, 0)):
                far = R + (math.hypot(hold[0] - bx, hold[1] - by) if hold and c else 0); y0, y1, x0, x1 = [int(clip(v, 0, n_)) for v, n_ in ((py(mid - far), H), (py(mid + far) + 1, H), (px(bx - far), W), (px(bx + far) + 1, W))]
                if y0 >= y1 or x0 >= x1: continue
                u, v = (gx[y0:y1, x0:x1] - bx) / sx, (gy[y0:y1, x0:x1] - mid) / sy; d = np.hypot(u, v); al = np.clip((br - d) * K + .5, 0, 1); br_ = br * zoom
                if hold and c:                                                                                               # drawn out like honey
                    hx, hy, thick, thin = hold; ax, ay = bx - hx, by - hy; qx, qy = gx[y0:y1, x0:x1] - hx, gy[y0:y1, x0:x1] - hy; l = np.clip((qx * ax + qy * ay) / max(ax * ax + ay * ay, .01), 0, 1); al = np.maximum(al, np.clip((thin + (thick - thin) * (1 - l) ** 2.4 + (br * .95 - thin) * l ** 2.4 - np.hypot(qx - l * ax, qy - l * ay)) * K + .5, 0, 1))
                al = al / len(balls); to[y0:y1, x0:x1] += al
                if c: e = np.clip(d / br, 0, 1); lay[y0:y1, x0:x1] += al * (1. - .42 * e ** 4 * clip(br_ / 30) + .12 * np.exp(-((u / br + .34) ** 2 + (v / br + .42) ** 2) / .12) * clip(br_ / 40))
        high = (foot - y) / r; soft = 5. + .07 * r + .16 * max(0, foot - y - r); low_[: max(0, int(py(FLOOR)))] = 0
        low_ *= .8 * np.exp(-np.maximum(0, gy - foot) / r)                                                                   # the mirror image gets lost in the depth, or there would be two dots
        im += (cv2.GaussianBlur(low_, (0, 0), sigmaX=max(.6, soft * .45 * K), sigmaY=max(.6, soft * K)) * lamp * (.17 + .6 * clip(r / 60)) * near / (1 + .09 * max(0, high - 1) ** 1.3))[..., None] * RED
        im += (lamp * .085 * near * glow / ((gx - x) ** 2 + (gy - y) ** 2 + glow) * (1 - cov))[..., None] * RED                # the air around it
        im = im * (1 - cov[..., None]) + lay[..., None] * (RED * 1.5 * s.body(lamp) if pale <= 0 else mix_(RED * 1.5, WHITE, pale))
        im = s.more(im, b, gx, gy)
        dx, dy = s.shake(b)
        if abs(dx) + abs(dy) > .05: im = cv2.warpAffine(im, np.float64([[1, 0, dx * E.K], [0, 1, dy * E.K]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return develop(im, s.bloom, n)


HOME = sit(2, 21, DOT)                                        # where the last sentence ends


class Opening(Written):
    """The end. Finally. Quiet. And then the full stop after "The end" turns red. What's that? It tugs, as if it had heard the question, it pulls, it gets loose, and it comes at us."""
    at = (-.929, 16.929); Z = .929                            # everything here in beats of the song: the notes of the music box
    ASK = [0., .09, .18, .28, .38, .47, .52, .58, .66, .74, .83, 1.02]
    if os.environ.get("INTRO") == "small":                    # two ways to pace it, until Olof has chosen: about half a second for every step, or nearly a whole one
        RED_, lines = 6.77, [([1., 1.12, 1.24, 1.36, 1.5, 1.62, 1.74, 1.98], "The end."), ([2.99, 3.11, 3.23, 3.35, 3.47, 3.59, 3.71, 3.99, 4.5, 4.99, 5.11, 5.23, 5.35, 5.47, 5.77], "Finally. Quiet."), ([7.99 + .8 * v for v in ASK], "What's that?")]
    else:
        RED_, lines = 4.99, [([0., .12, .24, .36, .5, .62, .74, .98], "The end."), ([1.99, 2.09, 2.19, 2.29, 2.39, 2.49, 2.59, 2.77, 2.88, 2.99, 3.09, 3.2, 3.3, 3.41, 3.77], "Finally. Quiet."), ([6.99 + v for v in ASK], "What's that?")]
    last = (1010, 540, 890)
    LOOSE = 12.02
    TUGS = [(9.98, 13., .16, .22), (10.78, 19., .09, .09), (10.98, 30., .11, .16)]                        # when it pulls, how far, how long it gets there, how long it takes to be back
    PULL = 11.38, 62.                                          # then once more, and now it does not let go
    WAY = [(13., 1050., touch(28.), 28., 350), (13.99, 1300., touch(60.), 60., 470), (15.17, 770., touch(95.), 95., 120), (15.52, 1130., touch(165.), 165., 60), (16., 1010., 540., 4000., 0)]  # what it touches: beat, x, y, size; how high it goes after that
    touches = [(13. + Z, 1050, 28, 1.5), (13.99 + Z, 1300, 60, 1.6), (15.17 + Z, 770, 95, 1.9), (15.52 + Z, 1130, 165, 2.)]
    def seen(s, b): return s.last if b >= s.at[1] else super().seen(b)
    def when(s, k): return [v + s.Z for v in super().when(k)]
    def words(s, b): got, at, busy = super().words(b); return [g for g in got if b - s.Z < s.RED_ or g[1:] != (0, 7)], at, busy
    def block(s, b, at, busy): return super().block(b - s.Z, at, busy)
    def size(s, t): return mixf(TYPED, 7.2, over_(part(t, s.RED_, .34))) + 2.6 * math.sin(math.pi * part(t, s.RED_, .9)) ** 2 + (DOT - 7.2) * both(part(t, 10.8, 1.2))
    def pale(s, b): return 1 - part(b - s.Z, s.RED_, .16)
    def body(s, lamp): return clip(.9 + .1 * lamp, .9, 1.15)
    def pull(s, t):
        """How far it is from its place."""
        d = 0.
        for a, far, go, back in s.TUGS:
            if t >= a: u = t - a - go; d += far * out(part(t, a, go), 2.2) if u < 0 else far * math.exp(-u / (back * .42)) * math.cos(u / back * 2.6)
        a, far = s.PULL; k = part(t, a, s.LOOSE - a); return d - 7 * math.sin(math.pi * part(t, a - .12, .3)) * (t < a + .2) + far * (.62 * out(part(t, a, .24), 2.4) + .38 * into_(part(t, a + .2, s.LOOSE - a - .2))) * (t >= a) + k * 1.6 * noise(21, t, 26)
    def way(s, b):
        t = b - s.Z; sx = sy = 1.
        if t < s.RED_: return *sit(0, 7, TYPED), .01, FLOOR + LOW, 1., 1., 0.
        if t < s.LOOSE: r = s.size(t); x, y = sit(0, 7, r); d = s.pull(t); return x + d, y - .16 * abs(d), r, FLOOR + LOW * r, 1. + min(.16, abs(d) / 240), 1. - min(.10, abs(d) / 380), .22 + .5 * part(t, 10.7, 1.3) + 1.5 * both(part(t, s.RED_, .2)) * math.exp(-(t - s.RED_) / .55)
        x, y = sit(0, 7, DOT); start = (s.LOOSE, x + s.PULL[1], y - .16 * s.PULL[1], DOT); n = max([i for i, p in enumerate(s.WAY) if p[0] <= t] or [-1])
        if n == len(s.WAY) - 1: x, y, r = s.WAY[-1][1:4]
        else: p = s.WAY[n] if n >= 0 else start; x, y, r = s.hop(t, p[:4], s.WAY[n + 1][:4], p[4] if n >= 0 else 330)
        sx, sy = s.press(t, [p[0] for p in s.WAY[:-1]], r, .34)
        if n == len(s.WAY) - 2: k = 1 - part(t, 15.6, .2); sx, sy = 1 + (sx - 1) * k, 1 + (sy - 1) * k
        return x, y + r * (1 - sy), r, max(FLOOR + LOW * r, y + r), sx, sy, .72 + .28 * part(t, s.LOOSE, .5) + .7 * math.exp(-(t - s.LOOSE) / .2)
    def tail(s, b):
        t = b - s.Z
        if not s.TUGS[0][0] <= t < s.LOOSE + .2: return None
        r = s.size(t); x, y = sit(0, 7, r)
        if t < s.LOOSE: k = clip(abs(s.pull(t)) / (s.PULL[1] * 1.04)); return x, y, r * (1 - .62 * k), r * (1 - .9 * k ** .7)
        bx, by, *_ = s.way(b); k = out(part(t, s.LOOSE, .2), 2); return mixf(x, bx, k), mixf(y, by, k), r * .38 * (1 - k), r * .10 * (1 - k)                                   # it has torn: the rest follows
    def nudge(s, b, k, i):
        t = b - s.Z; d = [0., 0.]
        if k == 0 and t >= s.LOOSE: d[0] -= 15 * math.exp(-(t - s.LOOSE) / .16) * math.cos((t - s.LOOSE) * 15) * math.exp(-(6 - i) / 4.)                                       # the word jerks back when it lets go
        for p, x, hard in ((15.17, 770, 7.), (15.52, 1130, 13.)):                                        # what it does to the words: they jump where it strikes
            if t >= p: w = math.exp(-(t - p) / .22) * hard; d[1] -= w * abs(math.sin((t - p) * 13 + .9 + .35 * i)); d[0] += .35 * w * noise(i + 31 * k, (t - p) * 9, 1)
        return d
    def shake(s, b): t = b - s.Z; a = sum(h * math.exp(-(t - p) / .12) for p, h in ((s.LOOSE, 3.), (13., 2.), (13.99, 4.), (15.17, 11.), (15.52, 18.)) if t >= p); return a * noise(3, t, 11), a * noise(4, t, 11)


def over_(t, s=2.2): t = clip(t) - 1; return 1 + (s + 1) * t ** 3 + s * t * t
def into_(t, p=2.): return clip(t) ** p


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
    """Okay. Stay calm. I'm in control. Its full stop turns red. With every note the machine writes the sentence once more, and every time the dot holds the line. And then it writes: I'm in a loop. Quickly two more that say the right thing; it is dark; and the next one says: I'm not in control. Where the dot is, the next drum puts the hub of the steering wheel."""
    at = (88, 16)
    lines = [([0., .12, .24, .36, .5, .9, 1., 1.12, 1.24, 1.36, 1.8, 2., 2.12, 2.24, 2.36, 2.5], "Okay. Stay calm."), ([4., 4.12, 4.25, 4.4, 4.5, 4.62, 4.8, 5., 5.12, 5.25, 5.37, 5.5, 5.62, 5.75, 6.], "I'm in control.")]
    NOTES = [0., .5, 1., 1.25, 1.5, 1.75, 2., 2.25, 2.5, 3., 3.25, 3.5, 3.7, 4., 4.5, 5., 5.25, 5.5, 5.75, 6., 6.25, 6.5, 7., 7.25, 7.5]  # the music box: the cursor is nervous
    CLOSE, RED_, ZOOM, HUB, TIGHT = 8., 8.5, 1.7, (1292., 723.), 78.                                   # the camera comes closer; the full stop turns red; how close; where the wheel will have its hub; from line to line
    SAYS, SLIP, LOOP = "I'm in control", "I'm in a loop", 13.                                          # what it says; what it says once; when
    AGAIN = [(9., 9.5), (9.99, 10.24), *[(None, e) for e in (10.5, 10.99, 11.25, 11.5, 11.99, 12.5, LOOP, 14., 14.26)]]  # on the notes: from when a line is typed (or it comes flying), when it runs into the dot
    NOT = [(14.49, "I'm"), (15.01, "not"), (15.25, "in"), (15.5, "control")]
    FADE = [(1., 0.), (.25, .5), (.12, 1.1), (.06, 1.8), (.03, 2.6), (0., 3.4)]                           # a line that has others below it loses its light and its edge
    def setup(s):
        one = beat_at(1) - beat_at(0); s.AGAIN = [(s.on(e) - 1.5 * one if a is None else s.on(a) - .09, s.on(e), a is None, e == s.LOOP) for a, e in s.AGAIN]; s.NOT = [(s.on(a), w) for a, w in s.NOT]; s.LOOP = s.on(s.LOOP)
        s.end = sit(2, 14, DOT); s.blows = [(e, mixf(5., 15., m / 10)) for m, (_, e, *_) in enumerate(s.AGAIN)] + [(s.NOT[3][0], 26.)]
    def close(s, b): return b >= s.on(s.CLOSE)
    def cam(s, b):
        if not s.close(b): return 1., 0., 0.
        z = s.ZOOM; return z, (z * s.end[0] - s.HUB[0]) / (z - 1), (z * s.end[1] - s.HUB[1]) / (z - 1)
    def seen(s, b): x, y, r = super().seen(b); k, cx, cy = s.cam(b); return cx + k * (x - cx), cy + k * (y - cy), k * r
    def words(s, b):
        """From the camera's jump on: line 10 is the sentence, 11 and up are the ones after it, 30 is the last."""
        if not s.close(b): return super().words(b)
        got, at, busy = [(c, 10, i) for i, c in enumerate(s.SAYS) if c != " "], (2, 14), False
        for m, (a, e, flies, slip) in enumerate(s.AGAIN):
            if b < a: break
            text = s.SLIP if slip else s.SAYS; done = len(text) if flies or b >= e - 1e-6 else int(len(text) * part(b, a, e - a)); got += [(c, 11 + m, i + 14 - len(text)) for i, c in enumerate(text[:done]) if c != " "]; at, busy = (2, done), done < len(text)
        i = -4
        for t, w in s.NOT:
            if b >= t: got += [(c, 30, i + n) for n, c in enumerate(w)]; at, busy = (2, i + len(w)), i + len(w) < 14
            i += len(w) + 1
        return [g for g in got if g[1] == 30 or s.light(b, g[1])[0] > .01], at, busy
    def age(s, b, k): return sum(out(part(b, a, e - a if flies else .1), 1.3) for a, e, flies, _ in s.AGAIN[k - 10:])       # how many lines there are below it
    def foot(s, b, k): return BASE[k] if k < 10 else BASE[2] if k == 30 else BASE[2] - s.TIGHT * s.age(b, k)
    def light(s, b, k):
        if k < 10 or k == 30: return 1., 0., 0.
        a = min(s.age(b, k), len(s.FADE) - 1 - 1e-6); i = int(a); p, q = s.FADE[i], s.FADE[i + 1]; gone = part(b, s.NOT[0][0] - .09, .08); way = 0.
        if s.AGAIN[k - 11][1] < s.LOOP - .01 or k == 10: gone = max(gone, part(b, s.LOOP - .09, .08))                         # when it says what is true, all the others are gone
        if k > 10 and s.AGAIN[k - 11][2]: way = 420. * (b < s.AGAIN[k - 11][1] - 1e-6)
        return round(mixf(p[0], q[0], a - i) * (1 - gone), 3), round(mixf(p[1], q[1], a - i), 2), way
    def block(s, b, at, busy):
        if s.close(b): return super().block(b, at, True) if busy else None
        on = busy or any(t <= b < t + .15 for t in s.NOTES); return super().block(b, at, on) if on else None
    def push(s, b): return sum(h * math.exp(-max(0, b - e) / .10) for e, h in s.blows if b >= e - .03)           # every line runs into the dot, and the dot gives way a little
    def nudge(s, b, k, i):
        if k > 10 and k < 30 and s.AGAIN[k - 11][2] and b < s.AGAIN[k - 11][1] - 1e-6: return -330., 0.            # one picture before it is there
        return (s.push(b) if k == 30 and b >= s.NOT[3][0] or 10 <= k < 30 and s.age(b, k) == 0 else 0.), 0.
    def pale(s, b): return 1 - part(b, s.RED_, .16)
    def way(s, b):
        if not s.close(b): return *sit(1, 14, TYPED), .01, FLOOR + LOW, 1., 1., 0.
        r = mixf(TYPED, DOT, over_(part(b, s.RED_, .34))); x, y = sit(2, 14, r); p = s.push(b); u = clip(p / 30); held = part(b, s.NOT[3][0], .5); x += p + 1.6 * held * noise(4, b, 24); rise = part(b, 9., 6.5)
        beat = sum(math.exp(-(b - t) / .12) for t in (13.24, 13.51, 13.75) if b >= t)                                         # it says: I'm in a loop. Three notes, and only the dot answers them
        return x, y, r * (1 + .14 * min(1, beat)), BASE[2], 1 - .30 * u, 1 + .22 * u, (0. if b < s.RED_ else .5 + .9 * math.exp(-(b - s.RED_) / .3)) + .4 * rise + (.5 + .6 * rise) * clip(p / 12) + .8 * beat + 1.2 * held
    def spill(s, b):
        rise = part(b, 9., 5.25); return 1 + rise * (12 + 90 * sum(math.exp(-(b - e) / .14) for e, _ in s.blows if b >= e - 1e-6) * (b < s.NOT[0][0] - .1)) * (1 - part(b, s.NOT[0][0] - .1, .1)) + 420 * part(b, s.NOT[3][0] - .02, .5) ** 1.5
    def shake(s, b): a = sum(h * math.exp(-(b - t) / .10) for t, h in ((s.LOOP, 6.), (s.NOT[1][0], 5.), (s.NOT[2][0], 4.), (s.NOT[3][0], 15.)) if b >= t); return a * noise(9, b, 11), a * noise(10, b, 11)


class Ending(Written):
    """Wait. Is it stopping? What will happen to me. On the last note the dot comes down on the e, and then it breathes in, and all the words with it."""
    at = (192.5, 20.5); Z = -.5; quick = .134                    # everything here in beats after the last drum
    lines = [(.85, "Wait."), (2.7, "Is it stopping?"), ([6 + .25 * i for i in range(9)] + [8 + .30 * i + .0065 * i * i for i in range(1, 14)], "What will happen to me")]
    REST, CLOSE, LAST, DARK = 1700., 13., 13.97, 15.75         # where it lies; the camera is close, for the last two notes; the dot is on the e; the breath is over, and we are far away again
    ZOOM, CRUSH = 5.8, .12                                     # how close; how long it takes to press the letter flat
    BREATH, AGAIN, GONE = (15., .72), 17.6, 20.1                # it breathes in; it is a white full stop again; it goes out
    AWAY = [(1.25, 1290, 58), (2., 1440, 34), (2.5, 1530, 23), (2.77, 1572, 18.5), (3., 1602, 15.5), (3.13, 1617, 14.2), (3.22, 1626, 13.6)]; HIGH = [300, 120, 44, 13, 6, 2.2]  # the last drum kicks it away; it jumps lower and lower
    BACK = [(8., 1700.), (9., 1633.), (10., 1560.), (11., 1480.), (12., 1390.), (13., 1285.)]; RISE = [40, 52, 66, 84, 106]   # and on every note of the piano it comes one hop nearer
    touches = [(t - .5, x, r, h) for (t, x, r), h in zip(AWAY, (1.9, 1.6, 1.4, .9, .7, .4, .3))] + [(t - .5, x, DOT, .9) for t, x in BACK] + [(LAST + CRUSH - .5, HOME[0], DOT, 1.6)]
    def setup(s): s.start = s.before.seen(s.before.at[1]) if s.before else (1060, 810, 100)
    def moment(s, t): return s.on(t + s.Z) - s.Z
    def closer(s, t): return s.moment(s.CLOSE) <= t < s.moment(s.DARK)
    def when(s, k): return [v + s.Z for v in super().when(k)]
    def cam(s, b): return (s.ZOOM, *HOME) if s.closer(b - s.Z) else (1., 0., 0.)                           # the last letter stays where it is when the camera jumps closer, and the dot where it is when it jumps back
    def seen(s, b): x, y, r = super().seen(b); k, cx, cy = s.cam(b); return cx + k * (x - cx), cy + k * (y - cy), k * r
    def way(s, b):
        t = b - s.Z; sx = sy = lamp = 1.; x0, y0, r0 = s.start; L = s.LAST; top = BASE[2] - FLAT - DOT
        if t < s.AWAY[0][0]: x, y, r = s.hop(t, (.5, x0, y0, r0), (s.AWAY[0][0], s.AWAY[0][1], touch(s.AWAY[0][2]), s.AWAY[0][2]), s.HIGH[0])
        elif t < s.AWAY[-1][0]: n = max(i for i, p in enumerate(s.AWAY) if p[0] <= t); p, q = s.AWAY[n], s.AWAY[n + 1]; x, y, r = s.hop(t, (p[0], p[1], touch(p[2]), p[2]), (q[0], q[1], touch(q[2]), q[2]), s.HIGH[n + 1] if n + 1 < len(s.HIGH) else 1.)
        elif t < s.BACK[0][0]: p = s.AWAY[-1]; u = out(part(t, p[0], 1.5), 2.2); x, r = mixf(p[1], s.REST, u), mixf(p[2], DOT, u); y = touch(r)
        elif t < s.BACK[-1][0]: n = max(i for i, p in enumerate(s.BACK) if p[0] <= t); p, q = s.BACK[n], s.BACK[n + 1]; x, y, r = s.hop(t, (p[0], p[1], HOME[1], DOT), (q[0], q[1], HOME[1], DOT), s.RISE[n])
        elif t < L: x, y, r = s.hop(t, (*s.BACK[-1], HOME[1], DOT), (L, HOME[0], top, DOT), 100)
        elif t < s.moment(s.DARK) - .03: x, r = HOME[0], DOT; y = mixf(top, HOME[1], out(part(t, L, s.CRUSH), 1.6)); k = s.breath(t); r *= 1 + .42 * out(k, 1.6) + .05 * k * noise(6, t, 14); y -= r - DOT; lamp += 1.1 * k
        else: r = mixf(DOT, 7., both(part(t, s.AGAIN, .8))) * (1 - both(part(t, s.GONE, .3))) + .01; x, y = sit(2, 21, r); lamp = 1 - both(part(t, s.AGAIN, .8))
        if t < 8: sx, sy = s.press(t, [p[0] for p in s.AWAY[:4]], r, .30)
        elif t < L: sx, sy = s.press(t, [p[0] for p in s.BACK], r, .24)
        else: u = .30 * math.exp(-(t - L) / .16); sx, sy = 1 + .55 * u, 1 - u
        lamp *= 1 - .72 * (both(part(t, 4.9, .9)) - both(part(t, 6., .35)))                                                  # it lies there and goes to sleep, until the next word wakes it
        lamp *= 1 + .55 * sum(math.exp(-(t - p) / .2) for p, _ in s.BACK if t >= p) + (.9 * math.exp(-(t - L) / .3) if t >= L else 0)
        foot = BASE[2] if t >= 8 else FLOOR + LOW * r; return x, y + r * (1 - sy), r, max(foot, y + r), sx, sy, lamp
    def pale(s, b): return both(part(b - s.Z, s.AGAIN, .8))
    def words(s, b): got, at, busy = super().words(b); return [g for g in got if b - s.Z < s.LAST + s.CRUSH or g[1:] != (2, 21)], at, busy
    def block(s, b, at, busy): return super().block(b - s.Z, at, busy) if b - s.Z < s.moment(s.CLOSE) else None
    def squash(s, b, k, i): u = out(part(b - s.Z, s.LAST, s.CRUSH), 1.6) if (k, i) == (2, 21) else 0; return (1 + .7 * u, 1 - u) if u else None
    def nudge(s, b, k, i):
        a = b - s.Z - s.LAST - .14 - .028 * (20 - i)
        return 0., (-13 * math.exp(-(20 - i) / 9) * math.exp(-a / .22) * abs(math.sin(a * 11)) if k == 2 and a >= 0 else 0.)  # the blow runs back through the sentence
    def breath(s, t): return part(t, *s.BREATH)
    def strip(s):
        """The sentence as it is now, in one long picture, as large as the camera sees it."""
        q = s.ZOOM * E.K; im = Image.new("L", (int((HOME[0] - LEFT + 20) * q), int(90 * q))); d = ImageDraw.Draw(im)
        for i, c in enumerate(s.lines[2][1][:21]): d.text((STEP * (i + .5) * q, 65 * q), c, fill=255, anchor="ms", font=font(q))
        return np.asarray(im).astype(F) / 255
    def bend(s, ink, b, x, y):
        """It is drawn into the dot, all of it: shorter and shorter, and through a funnel."""
        t = b - s.Z; db = beat_at(1) - beat_at(0)
        if s.breath(t + db / 4) <= 0 or not s.closer(t): return ink
        q = s.ZOOM * E.K; strip = s.own("strip", s.strip); u = HOME[0] - x; n = 36; im = np.zeros(ink.shape, F)
        for j in range(n):
            a = t + db * .16 * ((j + .5) / n - .5); k = s.breath(a); mid = s.way(a + s.Z)[1]; f = np.clip(u / (9 + 150 * k), .004, 1) ** .8
            im += cv2.remap(strip, F((HOME[0] - LEFT - u / max(.003, (1 - k) ** 1.7)) * q), F((mid + (y - mid) / f - BASE[2] + 65) * q), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0) * (u > 0) / n
        return im
    def bright(s, b): return float(b - s.Z < s.moment(s.DARK))
    def more(s, im, b, x, y):
        """The light is pressed out of the letter and runs off over the floor."""
        a = b - s.Z - s.LAST - s.CRUSH * .5
        if not 0 <= a < .4: return im
        wide, d = 24 + 95 * out(part(a, 0, .34), 2), y - BASE[2]; q = math.exp(-a / .05); return im + (2.4 * math.exp(-a / .075) * np.exp(-((x - HOME[0]) / wide) ** 2 - (d / (.17 * wide)) ** 2 * np.where(d < 0, 6, 1)))[..., None] * F([1, .80 * q, .76 * q]) * WHITE
    def shake(s, b): a = b - s.Z - s.LAST - .06; a = 22 * math.exp(-a / .13) if a >= 0 else 0.; return a * noise(5, b, 11), a * noise(6, b, 11)
