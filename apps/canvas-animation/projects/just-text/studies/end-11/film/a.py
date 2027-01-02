"""Beats 16 to 48: NO. to STOP."""
import engine as N  # N.W, N.H, N.K: the size of the canvas that is being drawn on
from engine import *


class No(Shot):
    """The full stop that filled the screen races into a dark room; the word hits it with its light."""
    name, at, bloom, fly, bow, near = "no_first", (16, 1), .07, .5, .05, 2.2
    def look(s, b):
        if b < .06: im = mix(pic(s.name, 1), pic(s.name, 2), 1.) * 1.3
        else: im = pic(s.name) * (1 + 1.7 * hit(b, .1, .55))
        return s.lit(im, b)
    def cam(s, b):
        k = hit(b, .08, .5); return Cam(1.004 + .09 * k, 14 * k * noise(1, b, 9), 10 * k * noise(2, b, 9), 0, 620, 720)
    def up(s, b): t = part(b, .5, .5); return 4 * t * (1 - t)  # it hops, so that it comes down with the next drum
    def ball(s, b): x, y, r = super().ball(b); u = s.up(b); return x, y - 210 * u, r * (1 + .06 * u)
    def halo(s, b): return super().halo(b) * (1 - min(1, 3.2 * s.up(b)))


class Page(Shot):
    """A sheet of thick paper. I SAID strikes it with the first drum, THE END falls past us and strikes it with the second; waves run through the paper as through water, and the ball is the full stop that comes down with the words."""
    name, at, bloom, glow, big, subs, shutter = "page8", (17, 2), .03, .12, 1.3333, 4, .34
    AT = [(345, 140), (900, 455)]                                                                     # where the two strike
    PLACE = (1562, 604, 108)                                                                          # the full stop of THE END
    def wave(s, i):
        """What a blow does to the light on the paper, as a logarithm; where the letters lie it is filled in from around them."""
        def make():
            h = pic(f"page_hit{i + 1}"); q = np.log(np.clip(blur(h, 1.2) / np.maximum(blur(pic("page_bare"), 1.2), .02), .25, 3.)); m = np.clip(blur(np.clip(s.ink(0, h) + s.ink(1, h), 0, 1), 11) * 3, 0, 1)[..., None]
            return q * (1 - m) + m * blur(q * (1 - m), 34) / np.maximum(blur((1 - m)[..., 0], 34), .03)[..., None]
        return s.own(("wave", i), make)
    def ink(s, i, im=None):
        """How much of a letter there is: i = 0 for I SAID, 1 for THE END."""
        def cover(p): k = np.clip((.62 - luma(p) / np.maximum(luma(pic("page_bare")), .02)) / .36, 0, 1); x, y = grid(); up_ = ramp(y - (262 - .07 * (x - 60)), 6) * ramp(x - 640, 6); return (k * (up_ if i == 0 else 1 - up_)).astype(F)
        return cover(im) if im is not None else s.own(("ink", i), lambda: cover(pic("page", 1)))
    def run(s, i, q):
        """The waves q beats after the blow: they are there at once, run outwards and die away."""
        return 0. if q < 0 else warp(s.wave(i), Cam(1 + .30 * out(part(q, 0, 1.1), 1.7), 0, 0, 0, *s.AT[i]).m()) * (1.7 * math.exp(-q / .8))
    def fall(s, b):
        """THE END on its way down: how much closer it is to us than the paper, and where it comes from."""
        u = part(b, .60, .40); h = .80 * (1 - u ** 1.7); return 1 / (1 - h), h
    def look(s, b):
        im = pic("page_bare") * np.exp(s.run(0, b) * (1 - .6 * part(b, 1, .2)) + s.run(1, b - 1))
        for i in (0, 1):  # a letter that lies there, with the paper pressed in around it
            if b < i: continue
            k = math.exp(-(b - i) / .5); hitp, still_ = pic(f"page_hit{i + 1}"), pic("page", 1); near = s.own(("near", i), lambda: blur(np.clip(blur(s.ink(i), 16) * 3, 0, 1), 12)); im = mix(im, mix(still_, hitp, k), near)
        if .60 < b < 1:
            z, h = s.fall(b); z1, h1 = s.fall(min(.999, b + .022)); cx, cy = s.AT[1]; a = s.own("loose", lambda: np.dstack([pic("page", 1) * s.ink(1)[..., None], s.ink(1)]))
            shade = blur(move(s.ink(1), 120 * h, 200 * h, 1 + .34 * h, cx=cx, cy=cy, edge=cv2.BORDER_REPLICATE), 5 + 44 * h); im = im * (1 - .74 * shade * (1 - .30 * h))[..., None]  # it is behind us at first: then there is only its shadow
            if h < .40: f = burst(blur(a, 1 + 26 * h), z1, z, cx, cy, cv2.BORDER_CONSTANT); im = im * (1 - f[..., 3:]) + f[..., :3]
        im = im * (.94 + .22 * hit(b, 0, .3) + .30 * hit(b, 1, .3))
        x, y, r, h = s.fly_(b); gx, gy = grid(); u, v = gx - x - (.55 + 1.5 * h) * r, gy - y - (.86 + 2.3 * h) * r; d = np.hypot((u * .9 + v * .3) / 1.35, (v * .95 - u * .22) / .42) / r  # it is glass: a shadow with red light in it
        im = im * (1 - .8 / (1 + 2.5 * h) * np.exp(-(d / (.95 + 1.2 * h)) ** 2)[..., None] * F([.55, .93, .95])) + (.5 / (1 + 5 * h) * np.exp(-(np.hypot(u + .1 * r, (v - .05 * r) / .34) / r / (.5 + .8 * h)) ** 2))[..., None] * F([1., .12, .03])
        return im
    def near_(s, b): return mixf(1.36, 1., both(part(b, .58, .42)))                                   # the camera: near I SAID first, then pushed back by THE END
    def fly_(s, b):
        """x, y, r as it is seen, and how high it is over the paper."""
        X, Y, R = s.PLACE
        if b < 1:  # thrown up by the first blow, down again with the second; its way is laid out on the screen
            x0, y0, r0 = s.before.seen(s.before.at[1]); t = b; h = 4 * t * (1 - t); z = s.near_(b); x, y, r = mixf(x0, X, t) - 30 * h, mixf(y0, Y, t) - 300 * h, mixf(r0, R, t) * (1 + .34 * h); return (x - 120) / z + 120, (y - 90) / z + 90, r / z, h
        if b < 1.4: t = (b - 1) / .4; h = 4 * t * (1 - t) * .18; return X + 14 * t, Y - 170 * h, R * (1 + .62 * h), h
        t = (b - 1.4) / .6; h = 4 * t * (1 - t) * .7; return mixf(X + 14, 1290, t), mixf(Y, 880, t) - 270 * h, mixf(R, 62, t) * (1 + .5 * h), h
    def ball(s, b): return s.fly_(b)[:3]
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def cam(s, b):
        k, j = hit(b, 0, .35), hit(b, 1, .45); z = s.near_(b); q = k + j
        return Cam(z + .05 * k + .07 * j, 13 * q * noise(4, b, 9), 15 * q * noise(5, b, 9), -1.1 * k + 1.3 * j * math.cos(9 * b), 120, 90)


class Talking(Shot):
    """A microphone that spits its words onto the wall, one on every drum."""
    name, at, bloom, near, subs = "talking_mic", (22, 4), .06, 1.9, 4
    HITS = [.12, 1., 2., 3.]
    def setup(s): s.fly = .3
    def word(s, i):
        """What the wall keeps of its light behind word i."""
        def make():
            o = (s.name, 0, 1, .22); _, box_ = words(*o, 10, 0); mid = [((q[0] + q[2]) / 2, (q[1] + q[3]) / 2) for q in box_]
            row = [0 if y < 225 - .1 * (x - 1400) else 1 if y < 465 - .05 * (x - 1200) else 2 if y < 686 else 3 for x, y in mid]
            t = 1 - np.clip(1.12 * (1 - np.clip(pic(s.name, 0) / (pic(s.name, 1) + .003), 0, 1.)) - .12, 0, 1)
            return 1 - (1 - t ** 1.4) * area(s.name, tuple(k + 1 for k, r in enumerate(row) if r == i), 0, 1, .22, 3, 10, 0)[..., None]
        return s.own(i, make)
    def look(s, b):
        near = min((abs(b - h) if b >= h else 9) for h in s.HITS); v = s.drum(b, "voice")
        im = pic(s.name, 1) * (.6 + .5 * v + 1.0 * hit(near, 0, .4) if b > .12 else .35 + 3 * b)
        for i, h in enumerate(s.HITS):
            t = (b - h + .24) / .24
            if t <= 0: continue
            w = s.word(i)
            if t < 1.9:
                n = 30 if t < 1.2 else 6; gate = np.zeros_like(w); dark = 1 - w; way = []
                for j in range(n + 1):  # blurred along its flight
                    u = t + j / n * .19; z = max(.12, .12 + .88 * over(u, 1.4)); k = 1 - min(1., u) ** 1.5 if u < 1 else 0; way.append((z, 1500 * (1 - z) - (1500 - 434) * k * .8, 560 * (1 - z) - (560 - 466) * k * .8))
                soft = {}
                for (z, mx, my), (z1, mx1, _) in zip(way, way[1:]):
                    q = 2 * int(abs(1440 * (z1 - z) + mx1 - mx) * K / z / 2) + 1  # every step closes the gap to the next one
                    if q not in soft: soft[q] = cv2.blur(dark, (q, 1)) if q > 1 else dark
                    gate += 1 - warp(soft[q], np.float64([[z, 0, mx], [0, z, my]]), cv2.BORDER_CONSTANT)
                im = im * (gate / n)
            else:
                a = (.6 + 2.2 * part(b, 3.4, .6)) * v; im = im * warp(w, Cam(1, a * 3 * noise(i, b, 9), a * 2 * noise(i + 9, b, 9)).m(), cv2.BORDER_REPLICATE)
        return dolly(s.lit(im, b) if b < .5 else s.lit(im, 1), depth("still_talking-1"), x=s.slide(b), rest=.25)
    def slide(s, b): return mixf(-22, 26, b / 4)  # the camera passes slowly behind the microphone
    def ball(s, b): x, y, r = s.travel(b, s.place()); d = s.own("near", lambda: float(depth("still_talking-1")[int(466 * K), int(400 * K)])); return x + s.slide(b) * (d - .25), y, r
    def cam(s, b):
        n = max((h for h in s.HITS if h <= b), default=0.); i = s.HITS.index(n) if n in s.HITS else 0; k = hit(b, n, .35) if b >= .12 else 0
        return Cam(1.02 + .045 * k + .01 * i, 12 * k * noise(3, b, 9), 9 * k * noise(4, b, 9), (.9 if i % 2 else -.9) * k, 1560, 540)


class Quiet(Shot):
    """It shouts; a finger comes and closes its mouth. Then nothing moves."""
    name, at, bloom, glow, fly = "quiet", (26, 2), .03, .1, .3
    def look(s, b):
        keys = [(0, 0), (.22, 0), (.34, 4), (.44, 1), (.5, 0), (.7, 0), (.8, 4), (.88, 8), (1., 12), (9, 12)]
        for (a, p), (c, q) in zip(keys, keys[1:]):
            if a <= b < c: pos = mixf(p, q, (b - a) / (c - a)); break
        im = between(s.name, pos if pos < .5 else max(pos, 3))
        return s.lit(im, b) * (1 - .12 * both(part(b, 1.05, .5)))
    def cam(s, b):
        if b < .8: a = (1 if b < .25 or .45 < b < .74 else .35); return Cam(1.02 + .03 * s.drum(b, "voice"), 13 * a * noise(5, b, 9), 11 * a * noise(6, b, 9), .7 * a * noise(7, b, 9), 966, 420)
        k = hit(b, 1., .3); return Cam(1 + .05 * k, 0, 10 * k, 0, 966, 372)
    def ball(s, b):  # it sits in the open mouth, then it is the nail of the finger
        x, y, r = s.travel(b, (966, 512, 46)); y += 22 * noise(8, b, 9) * (b < .8); t = out(part(b, .84, .2)); q = s.place()
        return mixf(x, q[0], t), mixf(y, q[1], t) - 120 * 4 * t * (1 - t) * .5, mixf(r, q[2], t)
    def halo(s, b): return both(part(b, .98, .1))


class Nothing(Shot):
    """A white wall, seen square: I TRY TO SAY, small words that come out of it one by one. Then the camera tips over until it looks along the wall, and NOTHING rises out of it, and every one of its letters pushes us further back."""
    name, at, bloom, glow, big = "nothing", (28, 5), .02, .12, 1.3333
    EDGE = [(60, 90), (193, 200), (322, 330), (472, 466), (682, 678), (822, 824), (1188, 1196), (1990, 1990)]
    HITS = [1.5, 2., 2.5, 3., 3.5, 4., 4.5]
    SAID = [(0., 440, 544), (.5, 544, 893), (.75, 893, 1148), (1., 1148, 1500)]                            # the small words: when, and where they stand on the wall
    TIP, LONG = 1.25, .25                                                                             # when the camera tips over
    SQUARE, SLANT = [(480, 470.2), (1440, 470.2), (1440, 609.8), (480, 609.8)], [(117, 562.5), (354, 438.6), (341.4, 491.4), (113.4, 596.4)]  # the small line: seen square, and in the big picture
    def setup(s): s.fly = .3; s.ON = [s.on(h) for h in s.HITS]; s.SAID = [(s.on(h) if h else 0., u, v) for h, u, v in s.SAID]
    def zone(s, i):
        def make():
            (a, c), (d, e) = s.EDGE[i], s.EDGE[i + 1]; a, c = (-400, -400) if i == 0 else (a, c); m = poly([(a + 26, -60), (d + 26, -60), (e, 1160), (c, 1160)], 58)
            return m * (1 - s.line_()) if i < 3 else m
        return s.own(i, make)
    def line_(s): return s.own("line", lambda: poly([(60, 566), (360, 424), (392, 500), (106, 634)], 10))
    def square(s, b):
        """The wall from the front."""
        def make():
            a = pic("nothing_line", 0); m = blur(box(446, 436, 1484, 660, 12), 8)[..., None]; wall = blur(a * (1 - m), 70) / np.maximum(blur(1 - m[..., 0], 70), 1e-3)[..., None]; grain = a - blur(a, 5); k = int(236 * N.K); bare = a + (wall + np.roll(grain, -k, 0) - a) * m; return bare, a - bare
        bare, line = s.own("square", make); x, _ = grid(); k = sum(ramp(u - x, 10) * ramp(x - v, 10) * over(part(b, h - .07 * (h > 0), .20), 3.) for h, u, v in s.SAID); j = hit(b, s.SAID[-1][0], .4); return np.maximum(bare + (1.6 * line + 1.7 * j * luma(line)[..., None] * F([.92, .96, 1.12])) * k[..., None], 0) * (.90 + .17 * hit(b, max(h for h, *_ in s.SAID if h <= b + 1e-6), .3) + .10 * j)  # with the drum the whole line jumps further out of the wall
    def along(s, b):
        """The wall as we look along it."""
        a, c = pic(s.name, 1), pic(s.name, 0); d = s.own("d", lambda: c - a); k = np.zeros(d.shape[:2], F)
        for i, h in enumerate(s.ON):
            if b > h - .08: k += s.zone(i) * over(part(b, h - .08, .25), 2.6)
        small = s.own("small", lambda: (pic(s.name, 2) - a) * 1.3); n = max([i for i, h in enumerate(s.ON) if h <= b + 1e-6], default=0); return np.maximum(a + d * k[..., None] + small, 0) * (.90 + (.30 if n % 2 else .12) * hit(b, s.ON[n], .3))
    def tip(s, b):
        """The camera tipping over: what it does to the wall seen square, 3 x 3 (1920), and how far it is."""
        t = both(part(b, s.TIP, s.LONG)); end = np.vstack([s.back(b).m(), [0, 0, 1]]) @ np.c_[np.float64(s.SLANT), np.ones(4)].T; p = np.float64(s.SQUARE) * (1 - t) + end[:2].T * t; return cv2.getPerspectiveTransform(np.float32(s.SQUARE), np.float32(p)), t
    def look(s, b):
        if b < s.TIP - .047: return s.square(b)
        if b >= s.TIP + s.LONG: return s.lit(s.along(b), b)
        one, two = s.square(b), s.along(b); S = np.diag([N.K, N.K, 1.]); back = np.linalg.inv(cv2.getPerspectiveTransform(np.float32(s.SQUARE), np.float32(s.SLANT))); show = lambda im, m: cv2.warpPerspective(im, S @ m @ np.linalg.inv(S), (N.W, N.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); got = 0.
        for i in range(24): m, t = s.tip(b + .047 * (i + .5) / 24); got = got + mix(show(one, m), show(two, m @ back), both(part(t, .12, .6))) / 24
        return got
    def back(s, b):
        """The camera that looks along the wall, and is pushed back."""
        zs = [2.5, 2.2, 1.95, 1.72, 1.5, 1.32, 1.14, 1.]; z = zs[0]; n = s.ON[0]
        for i, h in enumerate(s.ON): z = mixf(z, zs[i + 1], part(b, h - .19, .19) ** 2.2); n = h if b >= h - 1e-6 else n
        q = (z - 1) / 1.5; k = hit(b, n, .3) * (3.2 if s.ON.index(n) % 2 else .7) if b > s.ON[0] - 1e-6 else 0  # a drum and an off-beat in turn
        return Cam(z * (1 + .022 * k), (960 - 215) * q * .62 + 9 * k * noise(8, b, 9), -18 * q + 15 * k * noise(9, b, 9), .35 * k * (1 if k and s.ON.index(n) % 2 else -1), 215 + 30 * (1 - q), 600 + 110 * (1 - q))
    def cam(s, b):
        if b >= s.TIP + s.LONG: return s.back(b)
        if b >= s.TIP - .047: return Cam()
        h = [h for h, *_ in s.SAID if h <= b + 1e-6][-1]; last = h == s.SAID[-1][0]; k = hit(b, h, .55 if last else .3) * part(s.TIP - .05 - b, 0, .1) * (2.9 if last else 1); return Cam(1. + .07 * k, 0, 14 * k * noise(19, b, 9), 0, 960, 540)
    def ball(s, b):
        xs = [(386, 474, 9), (300, 770, 17), (420, 842, 21), (566, 896, 28), (762, 922, 35), (930, 930, 42), (1300, 944, 53), s.place()]; x, y, r = xs[0]  # where it lands the next letter comes out of the wall
        for i, h in enumerate(s.ON):
            t = part(b, h - .36, .36)
            if t > 0: u = t; q = xs[i + 1]; x, y, r = mixf(x, q[0], u), mixf(y, q[1], u) - 4 * t * (1 - t) * (26 + 16 * i), mixf(r, q[2], u)
        if b >= s.TIP + s.LONG: return x, y, r
        px_ = list(zip([h for h, *_ in s.SAID], (556, 906, 1160, 1498))); u, v, w = s.travel(b, (px_[0][1], 590, 19))  # the full stop behind the small words
        for h, e in px_[1:]: t = part(b, h - .2, .2); u = mixf(u, e, t); v -= 46 * 4 * t * (1 - t)
        if b < s.TIP - .047: return u, v, w
        m, t = s.tip(b); q = m @ [u, v, 1]; c = s.back(b); z = c.m() @ [x, y, 1]; return mixf(q[0] / q[2], z[0], t), mixf(q[1] / q[2], z[1], t), mixf(w, r * c.z, t)
    def halo(s, b): return both(part(b, 4.72, .12))


class Prism(Shot):
    """A small white sentence goes in and comes out like THIS."""
    name, at, bloom, near, big = "prism", (33, 4), .08, 2.5, 1.3333
    X = [578, 1013, 1313, 1518, 2100]; HITS = [1., 1.5, 2., 2.5]
    def look(s, b):
        x, y = grid(); ray = ramp(x - mixf(-60, 2200, into(part(b, .0, .34), 1.3)), 50); im = mix(pic(s.name, 1), pic(s.name, 2), ray) * (1 + .5 * hit(b, .26, .4))
        col, hot = pic(s.name, 0), pic(s.name, 3)
        if b > 3: t = b - 3; col = s.turn(col, t); hot = s.turn(hot, t)
        for i, h in enumerate(s.HITS):
            if b < h - .05: continue
            m = ramp(s.X[i] - x, 12) * ramp(x - s.X[i + 1], 12)
            n = max([h] + [h + q * .5 for q in range(1, 9) if h + q * .5 <= b and q * .5 + h >= 3]); k = hit(b, n, .5) * (.95 if b < 3 else .6)
            im = mix(im, mix(col, hot, k) * (1 + .6 * k), m * out(part(b, h - .05, .14)))
        return s.lit(im, b)
    def turn(s, im, t):  # the rainbow runs through the colours, light and dark stay
        h = cv2.cvtColor(np.clip(im / 3, 0, 1), cv2.COLOR_RGB2HSV); h[..., 0] = (h[..., 0] - 360 * out(t, 1.4) * 1.) % 360; return cv2.cvtColor(h, cv2.COLOR_HSV2RGB) * 3
    def ball(s, b): x, y, r = s.travel(b, s.place()); return x, y, r * (1 + .45 * hit(b, max((h for h in [*s.HITS, 3., 3.25, 3.5, 3.75] if h <= b), default=-9), .3))
    def cam(s, b):
        n = max((h for h in [*s.HITS, 3., 3.5] if h <= b), default=-9); k = hit(b, n, .3); t = 1 - out(part(b, .84, .3), 4)  # first close to the small sentence
        return Cam(1.005 + .05 * k + 1.5 * t, 10 * k * noise(10, b, 9) + 862 * t - 30 * t * part(b, 0, .84), 6 * k * noise(11, b, 9) - 200 * t, 0, 600, 768)


class Exit(Shot):
    """The light from the door closes around the ball."""
    name, at, bloom, fly = "exit", (37, 1), .05, .3
    V = 1394, 872
    def look(s, b):
        x, y = grid(); a = np.degrees(np.arctan2(s.V[1] - y, s.V[0] - x)); w = 118 * (1 - into(part(b, .34, .62), 1.15)) - 9
        left = ramp(a - w, 2.5) ; im = mix(pic(s.name, 1), pic(s.name, 0) * (1 + 1.3 * hit(b, 0, .45)), np.where(x < s.V[0], left, ramp(180 - a - w * 1.1 + 0 * a, 2.5)) if w < 105 else np.ones_like(a))
        return s.lit(im, b)
    def cam(s, b): k = hit(b, 0, .4); return Cam(1.0 + .08 * k + .05 * into(part(b, .3, .7)), 0, 0, 0, *s.V)


class Quit(Shot):
    """Somebody flips the switch again and again; the lamp does not care."""
    name, at, bloom, glow, fly, bow = "quit", (38, 1), .02, .1, .24, .1
    HITS = [.27, .5, .74]
    def look(s, b):
        n = sum(b >= h for h in s.HITS); tilted = n % 2; im = pic(s.name, 2 if n and b - s.HITS[n - 1] < .09 else tilted); return mix(s.lit(im, b), im, .9 * (tilted and im is pic(s.name, 1)))
    def cam(s, b):
        n = max([h for h in [0, *s.HITS] if h <= b]); k = hit(b, n, .2); i = [0, *s.HITS].index(n); return Cam(1.01 + .045 * k, (8 if i % 2 else -8) * k, 12 * k, (.9 if i % 2 else -.9) * k)
    def dim(s, b): return 1.


class Cancel(Shot):
    """Thick paint rolls over the word, with a lip that hangs over and throws its shadow ahead; the ball is driven along in front of it."""
    name, at, bloom, glow, shutter = "cancel", (39, 1), .02, .0, .12
    def front(s, b): return -190 + 2330 * both(part(b, .02, .98)) ** 1.05
    def edge_(s, b):
        """How far the paint has come in every row: broad tongues, each at a speed of its own."""
        def make(): rng = np.random.default_rng(12); y = np.arange(-400, 1500); f = lambda q: (lambda v: v / np.abs(v).max())(np.convolve(rng.standard_normal(len(y) + 6 * q), np.exp(-(np.arange(-3 * q, 3 * q + 1) / q) ** 2), "valid")); return y, f(150), f(66), f(150)
        y, slow, fine, late = s.own("tongues", make); k = clip(b); return lambda q: np.interp(q, y, s.front(b) + 96 * (slow * (1 - k) + late * k) + 30 * fine)
    def paint(s, b):
        """The wall with the paint on it, at one instant."""
        x, y = grid(); dry, wet = pic(s.name, 1), pic(s.name, 4); face = s.own("face", lambda: blur(ramp(luma(pic(s.name, 1)) - .035, .03), 1.5)); rows = y[:, 0]; e = s.edge_(b); at = F(e(rows))[:, None]; lean = F(np.gradient(e(rows), rows))[:, None]; go = 1 / np.sqrt(1 + lean * lean)
        d = (at + 17 * face - x) * go; R = 30.; u = np.clip(d / R, 0, 40); h = np.where(u < 1, np.sqrt(np.clip(u * (2 - u), 0, 1)), .30 + .70 * np.exp(-((u - 1) / 1.5) ** 2))  # a round lip that sinks into the coat behind it
        hx = np.gradient(h * R, axis=1) * N.K; hy = np.gradient(blur(h * R, 1.2), axis=0) * N.K; n = 1 / np.sqrt(hx * hx + hy * hy + 1); light_ = (.52 * hx + .58 * hy + .63) * n; half = (.30 * hx + .36 * hy + .885) * n  # the lamp hangs at the upper left
        bare = np.clip(light_ / .63, .10, 1.45); shine = np.clip(half, 0, 1) ** 70 * (u > .02) * (u < 4.5); coat = wet * mixf(1, bare, np.exp(-np.maximum(u - 3, 0) / 1.2))[..., None] + (1.5 * shine)[..., None] * F([.80, 1., .97])
        reach = F(e(rows - 46))[:, None]; fall = lambda far, soft: ramp(x - reach - far + 14 * face, soft); dark = .46 * fall(104 - 40 * face, 46) + .40 * fall(50 - 14 * face, 24); return mix(dry * (1 - dark)[..., None], coat, ramp(-d, 2.))
    def look(s, b):
        n = int(clip((s.front(b + .010) - s.front(b)) / 2.5, 1, 20)); return sum(s.paint(b + .010 * (i + .5) / n) for i in range(n)) / n
    def cam(s, b): k = hit(b, 0, .35); return Cam(1.0 + .06 * k, 8 * part(b, .1, .8), 0, 0, 200, 540)
    def ball(s, b):
        x0, y0, r0 = s.entry(); t = out(part(b, 0, .3)); y = 590 - 190 * abs(math.sin(b * 9.4)); f = float(s.edge_(b + .005)(y)) + 62
        return mixf(x0, max(f, 60), t), mixf(y0, y, t), mixf(r0, 52, t)
    def halo(s, b): return 0


class Undo(Shot):
    """The light runs back along the road that it drew, and takes the word with it."""
    name, at, bloom, near = "undo", (40, 1), .06, 2.
    def way(s): return s.own("way", lambda: path_map(s.name, 0, ((1862, 246),), .30, 5))
    def track(s):
        def make():
            w = cv2.resize(s.way(), (480, 270), interpolation=cv2.INTER_AREA); l = cv2.resize(luma(pic(s.name)), (480, 270), interpolation=cv2.INTER_AREA); m = l > .3 * np.percentile(l, 99.5); pts, p = [], np.float32([1875, 237])
            for f in np.linspace(0, 1, 90):
                y, x = np.where(m & (np.abs(w - f) < .016))
                if len(x):
                    q = np.stack([x, y], 1) * 4. + 2; n = q[np.hypot(*(q - p).T) < 190]; n = n if len(n) else q[np.argsort(np.hypot(*(q - p).T))[:6]]; p = p * .35 + n.mean(0) * .65
                pts.append(p.copy())
            return np.array(pts)
        return s.own("track", make)
    def front(s, b): return 1.12 * part(b, .16, .8) ** 1.15
    def look(s, b):
        w, f = s.way(), s.front(b); on = ramp(f - w, .03); head = np.exp(-((w - f) / .035) ** 2) * (b > .16) * (f < 1.1)
        return dusk(mix(pic(s.name, 1), pic(s.name, 0) * (1 + 1.4 * hit(b, 0, .4) + 2.6 * head)[..., None], on), (.06, .12, 1.), .26)
    def cam(s, b): k = hit(b, 0, .4); t = s.front(b); return Cam(1.03 + .07 * k, 26 - 52 * t, -10 + 20 * t, 1.1 - 2.2 * t)
    def ball(s, b):
        t = s.track(); f = clip(s.front(b)) * 89; i = min(88, int(f)); p = t[i] + (t[i + 1] - t[i]) * (f - i); q = s.travel(b, (1875, 237, 24), 0, .17); k = part(b, .15, .08); return mixf(q[0], p[0], k), mixf(q[1], p[1], k), q[2] + 16 * s.front(b)
    def halo(s, b): return 0


class Esc(Shot):
    """The key goes down on the beat and nothing happens. So the dot leaps up and stamps on it; the key throws it into the air."""
    name, at, bloom = "esc", (42, 1), .07
    UP, DOWN = F([0, 115, 168, 235, 829, 881, 1080]), F([0, 266, 316, 389, 907, 940, 1080])  # rows of the same things in both states: rim, edge, letters, floor
    X, R = 960, 44
    def down(s, b): return max((1 - both(part(b, h + .13, .16)) if b >= h else both(part(b, h - .09, .09))) for h in (0., .5))
    def key(s, t):
        """The key pressed down by t: both drawings are brought to the same height, then their light is mixed."""
        if t < .01 or t > .99: return pic(s.name, int(t > .5))
        x, y = grid(); at = mixf(s.UP, s.DOWN, t); m = s.own("key", lambda: poly([(378, -9), (1534, -9), (1534, 120), (1729, 900), (1729, 940), (188, 940), (188, 900), (378, 120)], 12)); m = np.maximum(m, ramp(at[5] - y, 6))
        get = lambda i, rows: cv2.remap(pic(s.name, i), F(x * K - .5), F((y + m * (F(np.interp(y, at, rows)) - y)) * K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return mix(get(0, s.UP), get(1, s.DOWN), t)
    def look(s, b):
        t = [s.down(b + k * .0234 / 8) for k in range(-8, 9)]; d = t[8]; im = s.key(d) if max(t) - min(t) < .02 else sum(s.key(v) for v in t) / 17
        return im * (.72 + 1.5 * d ** 2 * (1 + .6 * max(hit(b, 0, .3), hit(b, .5, .3))))
    def cam(s, b): k = s.down(b); return Cam(1.02 - .02 * k, 0, 78 + 16 * max(hit(b, 0, .16), hit(b, .5, .16)), 0, 960, 870)
    def halo(s, b): return 0
    def ball(s, b):
        x0, y0, r0 = s.entry(); top = lambda d: mixf(150, 298, d) - s.R; r = mixf(r0, s.R, out(part(b, 0, .2)))
        if b < .41:
            t = max(b, 0) / .41; u, v = math.sqrt(y0 + 8), math.sqrt(top(0) + 8); return mixf(x0, s.X, t ** .8), y0 - 2 * u * (u + v) * t + ((u + v) * t) ** 2, r
        if b < .7: return s.X, top(s.down(b)), r
        t = (b - .7) / .3; return s.X + 50 * t, mixf(top(s.down(.7)), -8, 1 - (1 - t) ** 2), r


class Abort(Shot):
    name, at, bloom, glow, fly = "abort", (43, .5), .02, .1, .2
    def look(s, b): return s.lit(pic(s.name, 0), b) if s.i > 1 else pic(s.name, [1, 2][s.i])
    def cam(s, b): k = hit(b, .16, .3) if s.i > 1 else .6; return Cam(1.02 + .13 * k, -20 * k, 16 * k, -2.4 * k, 1573, 886)


class Close(Shot):
    """Two doors; the last light between them is the missing letter."""
    name, at, bloom, near = "close", (43.5, .5), .09, 3.
    def look(s, b):
        i = s.i; gap = [640, 250, 0, 0, 0, 0][min(5, i)]
        if gap:
            x, y = grid(); c = 915; im = np.zeros((H, W, 3), F); glow = np.exp(-np.abs(x - c) / (gap * .9)) * np.clip(1.25 - np.abs(y - 500) / 900, 0, 1); im += (glow[..., None] * F([3.2, .30, 1.35])) ; im += (np.exp(-np.abs(x - c) / (gap * .28)) * 2.2)[..., None] * F([1., .55, .85])
            p = mix(pic(s.name, 1), pic(s.name, 0), .55); l, r = move(p, x=-gap / 1, edge=cv2.BORDER_REPLICATE), move(p, x=gap / 1, edge=cv2.BORDER_REPLICATE); im = mix(im, l, ramp(x - (c - gap), 3)); im = mix(im, r, ramp((c + gap) - x, 3))
            fl = np.clip((y - 968) / 40, 0, 1) * np.exp(-np.abs(x - c) / (gap * 1.3)); return im * (1 - .0 * fl[..., None]) + fl[..., None] * F([1.1, .05, .4])
        if i < 4: return s.lit(pic(s.name, 0) * (1.9 - .25 * i), b)
        return s.lit(pic(s.name, 1), b)
    def cam(s, b): k = hit(b, .18, .22) + .8 * hit(b, .375, .2); return Cam(1.01 + .05 * k, 12 * k * noise(12, b, 9), 9 * k * noise(13, b, 9), 0, 915, 540)


class Ctrl(Shot):
    """Two blocks crash together; the plus is the spark."""
    name, at, bloom = "ctrl", (44, .5), .07
    def look(s, b):
        i = s.i
        if i < 2:
            g = [560, 170][i]; x, _ = grid(); p = pic(s.name, 1); l, r = move(p, x=-g), move(p, x=g * .8); l, r = smear(l, 190, 0), smear(r, 150, 0)
            return l * ramp(x - 1352, 90)[..., None] + r * ramp(1352 - x, 90)[..., None]
        k = hit(b, .18, .3); return s.lit(pic(s.name, 0) * (1 + .5 * k) + (pic(s.name, 0) - pic(s.name, 1)).clip(0) * 4 * k, b)
    def cam(s, b): k = hit(b, .18, .25); return Cam(1.01 + .07 * k, 16 * k * noise(14, b, 9), 10 * k * noise(15, b, 9), 0, 1357, 620)


class LogOut(Shot):
    """LOG OUT stands still, and the ball gets away through the O; then we go after it."""
    name, at, bloom, glow, fly, big = "log_out", (44.5, .5), .02, .05, .12, 1.3333
    def cam(s, b): t = part(b, .32, .19); k = hit(b, 0, .22); z = (1.02 + .035 * k) * math.exp(1.35 * into(t, 1.5)); return Cam(z, (960 - 300) * t * .5, (540 - 574) * t, -12 * into(t, 2), 300, 574)
    def look(s, b): return s.lit(pic(s.name), b)
    def halo(s, b): return both(part(b, .08, .06)) * (1 - both(part(b, .17, .05)))  # its light leaves with it
    def ball(s, b): x, y, r = s.travel(b, s.place()); t = part(b, .15, .36); return x + 105 * t, y - 62 * t, r * (1 - .74 * t)


class Break(Shot):
    """The ball is the hammer."""
    name, at, bloom, fly, bow = "break_it", (45, .5), .07, .1, .0
    def look(s, b):
        i = s.i; k = hit(b, .09, .3)
        if i < 1: return dusk(pic(s.name, 1) * 1.6, s.DIM)
        return s.lit(dusk(pic(s.name, 0) * (1 + 1.8 * k), s.DIM), 1) if i < 3 else dusk(pic(s.name, 2) * (1.25 + .3 * k), s.DIM)
    DIM = 1., .0, .45  # what the yellow light fades into
    def cam(s, b): k = hit(b, .09, .3); return Cam(1.01 + .08 * k + .05 * part(b, .28, .2), 14 * k * noise(16, b, 9), 12 * k * noise(17, b, 9), 0, 733, 412)


class Off(Shot):
    """The bulbs go on one after the other and off all at once; one of them stays."""
    name, at, bloom, fly = "off", (45.5, 1), .09, .3
    def bulbs(s):
        """For every pixel: when its nearest bulb comes on, that bulb's own number, and how much it belongs to the bulb itself."""
        l = luma(pic(s.name, 0)) - luma(pic(s.name, 1)); m = cv2.erode(((l > 1.15 * blur(l, 15)) & (l > .8)).astype(np.uint8), np.ones((3, 3), np.uint8))
        n, lab, st, mid = cv2.connectedComponentsWithStats(m, connectivity=4); far, v = cv2.distanceTransformWithLabels((lab == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        t = np.zeros(v.max() + 1, np.int32); t[v[lab > 0]] = lab[lab > 0]; x, y = (mid / K).T
        way = np.where(x < 1120, (np.arctan2(y - 480, x - 560) / math.pi + 1) * .30, .62 + (x - 1120) / 2100); q = np.random.default_rng(5).random(n)
        return F(way + q * .12)[t[v]], F(q)[t[v]], ramp(far / K - 5, 5)
    def look(s, b):
        way, q, near = s.own("bulbs", s.bulbs); front = 1.15 * part(b, .03, .47); on = ramp(way - front, .05) * (1 + .8 * np.exp(-((way - front) / .1) ** 2))
        if front < 1.14:  # metal and floor are lit by the bulbs around them
            around = lambda m: blur(m, 40) + .03 * blur(m, 260) + 1e-4; l = around(on * near) / s.own("all", lambda: around(near)); on = l + (on - l) * near
        on = on * (1 + .22 * np.sin(q * 50 + b * 40) * near * (b > .5)) * (1 + 1.3 * hit(b, .5, .3))
        if b > .75: on = on * math.exp(-(b - .75) / .045) + .10 * math.exp(-(b - .75) / .2)
        return s.lit(dusk(pic(s.name, 1) + (pic(s.name, 0) - pic(s.name, 1)) * ember(on, 1, 1.45, 2.4), (.06, .12, 1.), .34), b)
    def halo(s, b): return both(part(b, .36, .08)) * (b < .75)
    def cam(s, b): k = hit(b, 0, .3) + 1.3 * hit(b, .5, .3); return Cam(1.01 + .05 * k, 0, 0, -.8 * k, 1714, 974)


class ShutDown(Shot):
    """Somebody lets the shutter down."""
    name, at, bloom, fly = "shut_down", (46.5, .5), .05, .2
    def look(s, b):
        x, y = grid(); f = mixf(-120, 946, into(part(b, .06, .36), 1.5)); return s.lit(dusk(mix(pic(s.name, 1), pic(s.name, 0) * (1 + .7 * hit(b, 0, .2)), ramp(f - y, 46)), (.75, .0, 1.), .40), b)
    def cam(s, b): k = hit(b, .42, .15); return Cam(1.01, 0, 12 * k)


class Stop(Shot):
    """The ball drops into the middle of the word and is its O. Everything holds its breath."""
    name, at, bloom, glow, flat = "stop_big", (47, 1), .06, .0, True
    PLACE = 1157, 565, 247
    def place(s): return s.PLACE
    def setup(s): s.fly = .22
    def look(s, b):
        x, y, r = s.PLACE; im = s.own("dark", lambda: still(s.name) * (1 - disc(x, y, r + 15, 10))[..., None]); k = part(b, .14, .05) * (1 + 2.6 * hit(b, .19, .5)); return (im + blur(im[..., 1], 1.2)[..., None] * F([1.05, 1.05, 1.3]) * (1.9 + 1.6 * hit(b, .19, .6))) * k  # the faces of the letters are a little less black
    def cam(s, b): k = hit(b, .2, .35); return Cam(1. + .045 * k, 0, 16 * k, 0, 1157, 565)
    def halo(s, b): return 1
    def cut(s): return None


LIST_A = [No, Page, None, Talking, Quiet, Nothing, Prism, Exit, Quit, Cancel, Undo, None, Esc, Abort, Close, Ctrl, LogOut, Break, Off, ShutDown, Stop]
