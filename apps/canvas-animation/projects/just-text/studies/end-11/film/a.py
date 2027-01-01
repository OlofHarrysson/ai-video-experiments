"""Beats 16 to 48: NO. to STOP."""
from engine import *


class No(Shot):
    """The full stop that filled the screen races into a dark room; the word hits it with its light."""
    name, at, bloom, fly, bow, near = "no_first", (16, 1), .07, .5, .05, 2.2
    def look(s, b):
        if b < .06: im = mix(pic(s.name, 1), pic(s.name, 2), 1.) * 1.3
        else: im = pic(s.name) * (1 + 1.7 * hit(b, .1, .55)) * (1 - .55 * (.80 < b < .88))
        return s.lit(im, b)
    def cam(s, b):
        k = hit(b, .08, .5); return Cam(1.004 + .09 * k, 14 * k * noise(1, b, 9), 10 * k * noise(2, b, 9), 0, 620, 720)


class Page(Shot):
    """The sentence lies there, the ball drops onto its end; then the page is turned and the ball rolls off."""
    name, at, bloom, glow, fly, near = "page8", (17, 2), .03, .25, .3, 2.
    def look(s, b):
        if b < .62: im = pic("page", 1)
        else: im = pic("page8", min(7, int(8 * into(part(b, .62, 1.34), 1.35))))  # drawn step by step
        x, y, r = s.ball(b); k = s.halo(b)
        if k > 0:  # it is glass: a shadow with red light in it
            gx, gy = grid(); u, v = gx - x - .55 * r, gy - y - .86 * r; d = np.hypot((u * .9 + v * .3) / 1.35, (v * .95 - u * .22) / .42) / r; im = im * (1 - k * np.exp(-(d / .95) ** 2)[..., None] * F([.55, .93, .95])) + (k * .5 * np.exp(-(np.hypot(u + .1 * r, (v - .05 * r) / .34) / r / .5) ** 2))[..., None] * F([1., .12, .03])
        return im
    def cam(s, b):
        k = hit(b, 0, .4); j = hit(b, .33, .3); t = both(part(b, .7, 1.2)); return Cam(1.01 + .07 * k + .05 * t, 0, 9 * j, -1.2 * k + 1.5 * t, 1000, 600)
    def ball(s, b):
        x, y, r = s.travel(b, s.place())
        t = max(0, b - .66); return x + 560 * t ** 1.9, y + 60 * t + 760 * t ** 2.6, r * (1 + .35 * t)
    def halo(s, b): return both(part(b, .2, .14)) * (1 - both(part(b, .66, .16)))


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
    """A white wall. Every letter that is pushed out of it pushes us back."""
    name, at, bloom, glow, big = "nothing", (28, 5), .02, .12, 1.3333
    EDGE = [(60, 90), (193, 200), (322, 330), (472, 466), (682, 678), (822, 824), (1188, 1196), (1990, 1990)]
    HITS = [1.5, 2., 2.5, 3., 3.5, 4., 4.5]
    def setup(s): s.fly = .4
    def zone(s, i):
        def make():
            (a, c), (d, e) = s.EDGE[i], s.EDGE[i + 1]; a, c = (-400, -400) if i == 0 else (a, c); m = poly([(a + 26, -60), (d + 26, -60), (e, 1160), (c, 1160)], 58)
            return m * (1 - s.line_()) if i < 3 else m
        return s.own(i, make)
    def line_(s): return s.own("line", lambda: poly([(60, 566), (360, 424), (392, 500), (106, 634)], 10))
    def look(s, b):
        a, c = pic(s.name, 1), pic(s.name, 0); d = s.own("d", lambda: c - a); k = np.zeros(d.shape[:2], F)
        x, _ = grid(); steps = [(0, 128), (.35, 196), (.75, 258), (1.02, 372)]; front = 90
        for t, e in steps: front = mixf(front, e, out(part(b, t, .18)))
        for i, h in enumerate(s.HITS):
            if b > h - .1: k += s.zone(i) * over(part(b, h - .1, .36), 2.6)
        small = s.own("small", lambda: (pic(s.name, 2) - a) * 1.3)
        return s.lit(np.maximum(a + d * k[..., None] + small * ramp(x - front, 14)[..., None], 0), b)
    def cam(s, b):
        zs = [2.5, 2.2, 1.95, 1.72, 1.5, 1.32, 1.14, 1.]; z = zs[0]; n = 0
        for i, h in enumerate(s.HITS): z = mixf(z, zs[i + 1], out(part(b, h - .04, .24), 4)); n = h if b >= h - .04 else n
        q = (z - 1) / 1.5; k = hit(b, n, .25) if b > 1.4 else 0
        return Cam(z, (960 - 215) * q * .62, -18 * q + 7 * k * noise(9, b, 9), 0, 215 + 30 * (1 - q), 600 + 110 * (1 - q))
    def ball(s, b):  # every letter knocks it on
        xs = [(386, 474, 9), (300, 770, 17), (420, 842, 21), (566, 896, 28), (762, 922, 35), (930, 930, 42), (1300, 944, 53), s.place()]; x, y, r = s.travel(b, xs[0])
        for i, h in enumerate(s.HITS):
            t = part(b, h - .06, .34)
            if t > 0: u = out(t, 2); q = xs[i + 1]; x, y, r = mixf(x, q[0], u), mixf(y, q[1], u) - 4 * t * (1 - t) * (26 + 16 * i), mixf(r, q[2], u)
        return x, y, r
    def halo(s, b): return both(part(b, 4.72, .12))


class Prism(Shot):
    """A small white sentence goes in and comes out like THIS."""
    name, at, bloom, near, big = "prism", (33, 4), .08, 2.5, 1.3333; most = 110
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
    """Paint rolls over the word; the ball rides on its front."""
    name, at, bloom, glow, shutter = "cancel", (39, 1), .02, .0, .32
    def front(s, b): return -140 + 2240 * both(part(b, .02, .98)) ** 1.05
    def look(s, b):
        x, y = grid(); f = s.front(b); e = f + 46 * np.sin(y / 74 + b * 7) + 26 * np.sin(y / 31 - b * 9) + 13 * np.sin(y / 15.5 + 2 + b * 13); d = e - x  # > 0: under the paint
        dry, wet = pic(s.name, 1), pic(s.name, 4); body = ramp(-d, 2.5)
        bulge = np.exp(-((d - 13) / 9) ** 2) * 1.0 + np.exp(-((d - 34) / 20) ** 2) * .30; edge = np.exp(-np.maximum(d, 0) / 9) * (d > 0) * .45
        slope = np.clip(.55 + .45 * np.sin(y / 74 + b * 7 + 1.2), 0, 1)
        im = wet * (1 - edge[..., None]) + (bulge * slope)[..., None] * F([.55, .95, .85]); shade = 1 - .62 * np.exp(-np.maximum(-d, 0) / 34) * (d <= 0)
        return mix(dry * shade[..., None], im, body)
    def cam(s, b): k = hit(b, 0, .35); return Cam(1.0 + .06 * k, 8 * part(b, .1, .8), 0, 0, 200, 540)
    def ball(s, b):
        x0, y0, r0 = s.entry(); t = out(part(b, 0, .3)); f = s.front(b + .02) + 34; w = 46 * math.sin(560 / 74 + b * 7)
        return mixf(x0, max(f + w, 60), t), mixf(y0, 590 - 190 * abs(math.sin(b * 9.4)), t), mixf(r0, 52, t)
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
        return mix(pic(s.name, 1), pic(s.name, 0) * (1 + 1.4 * hit(b, 0, .4) + 2.6 * head)[..., None], on)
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
    name, at, bloom, glow, fly, big = "log_out", (44.5, .5), .02, .05, .12, 1.3333; most = 60
    def cam(s, b): t = part(b, .32, .19); k = hit(b, 0, .22); z = (1.02 + .035 * k) * math.exp(1.35 * into(t, 1.5)); return Cam(z, (960 - 300) * t * .5, (540 - 574) * t, -12 * into(t, 2), 300, 574)
    def look(s, b): return s.lit(pic(s.name), b)
    def halo(s, b): return both(part(b, .08, .06)) * (1 - both(part(b, .17, .05)))  # its light leaves with it
    def ball(s, b): x, y, r = s.travel(b, s.place()); t = part(b, .15, .36); return x + 105 * t, y - 62 * t, r * (1 - .74 * t)


class Break(Shot):
    """The ball is the hammer."""
    name, at, bloom, fly, bow = "break_it", (45, .5), .07, .1, .0
    def look(s, b):
        i = s.i; k = hit(b, .09, .3)
        if i < 1: return pic(s.name, 1) * 1.6
        return s.lit(pic(s.name, 0) * (1 + 1.8 * k), 1) if i < 3 else pic(s.name, 2) * (1.25 + .3 * k)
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
        way, q, near = s.own("bulbs", s.bulbs); front = 1.15 * part(b, .03, .36); on = ramp(way - front, .05) * (1 + .8 * np.exp(-((way - front) / .1) ** 2))
        if front < 1.14:  # metal and floor are lit by the bulbs around them
            around = lambda m: blur(m, 40) + .03 * blur(m, 260) + 1e-4; l = around(on * near) / s.own("all", lambda: around(near)); on = l + (on - l) * near
        on = on * (1 + .22 * np.sin(q * 50 + b * 40) * near * (b > .4)) * (1 + .5 * hit(b, .5, .3))
        if b > .7: on = on * math.exp(-(b - .7) / .045) + .10 * math.exp(-(b - .7) / .2)
        return s.lit(pic(s.name, 1) + (pic(s.name, 0) - pic(s.name, 1)) * on[..., None], b)
    def halo(s, b): return both(part(b, .36, .08)) * (b < .7)
    def cam(s, b): k = hit(b, 0, .3) + .7 * hit(b, .5, .3); return Cam(1.01 + .05 * k, 0, 0, -.8 * k, 1714, 974)


class ShutDown(Shot):
    """Somebody lets the shutter down."""
    name, at, bloom, fly = "shut_down", (46.5, .5), .05, .2
    def look(s, b):
        x, y = grid(); f = mixf(-120, 946, into(part(b, .06, .36), 1.5)); return s.lit(mix(pic(s.name, 1), pic(s.name, 0) * (1 + .7 * hit(b, 0, .2)), ramp(f - y, 46)), b)
    def cam(s, b): k = hit(b, .42, .15); return Cam(1.01, 0, 12 * k)


class Stop(Shot):
    """The ball drops into the middle of the word and is its O. Everything holds its breath."""
    name, at, bloom, glow, flat = "stop_big", (47, 1), .06, .0, True
    PLACE = 1157, 565, 247
    def place(s): return s.PLACE
    def setup(s): s.fly = .22
    def look(s, b):
        x, y, r = s.PLACE; im = s.own("dark", lambda: still(s.name) * (1 - disc(x, y, r + 15, 10))[..., None]); k = part(b, .14, .05) * (1 + 2.6 * hit(b, .19, .5)); return im * k
    def cam(s, b): k = hit(b, .2, .35); return Cam(1. + .045 * k, 0, 16 * k, 0, 1157, 565)
    def halo(s, b): return 1
    def cut(s): return None


LIST_A = [No, Page, None, Talking, Quiet, Nothing, Prism, Exit, Quit, Cancel, Undo, None, Esc, Abort, Close, Ctrl, LogOut, Break, Off, ShutDown, Stop]
