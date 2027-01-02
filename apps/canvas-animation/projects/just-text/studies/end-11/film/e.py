"""Beats 170 to 192: the fit. Two and then four pictures in every beat. Each of them has one hard move, and the dot is thrown from one to the next."""
import engine as N  # N.W, N.H, N.K: the size of the canvas that is being drawn on
from engine import *
from c import keys
from d import last, quake, rays, under
from rooms import Room

OPEN = .047  # how long the shutter is open, in beats


def along(b, *points):
    """Straight from place to place: (beat, x, y, r)."""
    return tuple(keys(b, *[(p[0], p[i]) for p in points]) for i in (1, 2, 3))


def spread(b, far, make, most=300):
    """The mean of the pictures while the shutter is open, make(beat): one for every 2.5 pixels of far, the longest way that anything goes in that time."""
    n = int(clip(far / 2.5, 1, most)); return sum(make(b + OPEN * (i + .5) / n) for i in range(n)) / n


def fill(a, hole, of, deg=3):
    """A smooth wall carried on over a hole in it; hole and of are masks, of says where the wall can be seen."""
    q = max(1, int(12 * N.K)); h, w = hole.shape; v, u = np.mgrid[0:h:q, 0:w:q]; keep = (of[::q, ::q] > .9) & (hole[::q, ::q] < .01); base = lambda u, v: np.stack([(u / w * 2 - 1) ** i * (v / h * 2 - 1) ** j for i in range(deg + 1) for j in range(deg + 1 - i)], -1)
    f = np.linalg.lstsq(base(u[keep], v[keep]), np.log(np.maximum(a[::q, ::q][keep], 1e-4)), rcond=None)[0]; wall = np.exp(np.clip(base(u, v) @ f, -9, 1.5)).astype(F)
    return mix(a, cv2.resize(wall, (w, h), interpolation=cv2.INTER_CUBIC), hole)


def strokes(lines):
    """Every pixel belongs to the nearest brush stroke. lines: the strokes as points in the order of writing. Returns which stroke, and how far along it (0..1)."""
    y, x = np.mgrid[0:270, 0:480].astype(F); best, who, far = np.full(x.shape, 1e12, F), np.zeros(x.shape, np.int32), np.zeros(x.shape, F)
    for k, l in enumerate(lines):
        p = np.float64(l); u = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.stack([np.interp(np.linspace(0, u[-1], 100), u, p[:, i]) for i in (0, 1)], 1).astype(F)
        d = (x[..., None] * 4 + 2 - q[:, 0]) ** 2 + (y[..., None] * 4 + 2 - q[:, 1]) ** 2; i = d.argmin(-1); m = np.take_along_axis(d, i[..., None], -1)[..., 0]; n = m < best; best[n], who[n], far[n] = m[n], k, (i / 99.)[n]
    return tuple(cv2.resize(a, (N.W, N.H), interpolation=cv2.INTER_NEAREST) for a in (who, far))


def brush(lines, times, lag=.5, rough=.8, shade=None):
    """When a brush paints every pixel, in beats. lines: the strokes in the order of writing, as points with half the width of the brush there; times: (start, length) of each.
    The middle of the brush goes ahead of its sides and every hair ends at a place of its own. Returns that and where the paint is, 0..1. shade: for letters with sides, which way those go from the front: (x, y) up to a place in the picture, (x, y) after it, that place."""
    y, x = np.mgrid[0:540, 0:960].astype(F) * 2 + 1; rng = np.random.default_rng(5); hairs = [cv2.GaussianBlur(rng.standard_normal((4, 400)).astype(F), (0, 0), sigmaX=q, sigmaY=.01) for q in (1.2, 3.5)]; hairs = [h / h.std() for h in hairs]; when, far, rest = np.full(x.shape, 1e9, F), np.full(x.shape, 1e9, F), np.zeros(x.shape, F)
    for k, (l, (a, n)) in enumerate(zip(lines, times)):
        p = np.float64(l); u = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; p = np.stack([np.interp(np.linspace(0, u[-1], max(14, int(u[-1] / 12))), u, p[:, i]) for i in range(3)], 1)
        for _ in range(4): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4  # no corners
        t = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; L = t[-1]; d, go, side, half = np.full(x.shape, 1e12, F), np.zeros(x.shape, F), np.zeros(x.shape, F), np.ones(x.shape, F)
        for i in range(len(p) - 1):
            v = p[i + 1, :2] - p[i, :2]; s = max(math.hypot(*v), 1e-3); v = v / s; w0, w1 = p[i, 2], p[i + 1, 2]; dx, dy = x - F(p[i, 0]), y - F(p[i, 1]); g = dx * F(v[0]) + dy * F(v[1]); c = dy * F(v[0]) - dx * F(v[1]); e = np.clip(g, 0 if i else -w0, s if i < len(p) - 2 else s + w1); w = np.maximum(w0 + (w1 - w0) * np.clip(e / s, 0, 1), 3); q = np.sqrt((g - e) ** 2 + c * c) / w; n_ = q < d  # where a stroke bends back on itself the wide part wins
            d[n_], go[n_], side[n_], half[n_] = q[n_], (t[i] + e)[n_], (c / w)[n_], w[n_]
        hair = sum(h[k % 4][np.clip(200 + side * 60, 0, 399).astype(int)] * q for h, q in zip(hairs, (.45, .55))); at = a + n * (go + half * (lag * np.minimum(d * d, 2) + rough * .5 * hair)) / L; when = np.where(d * half < half + 1, np.minimum(when, at), when); rest = np.where(d < far, at, rest); far = np.minimum(far, d)
    edge = lambda m, r: cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)) > 0; out_ = F(np.where(when < 1e8, when, rest)); front = edge(when < 1e8, 3)
    if shade:
        first = F(np.where(front, out_, 1e9))
        for (dx, dy), here in zip(shade[:2], (x < shade[2], x >= shade[2])):
            got = first; n = int(max(abs(dx), abs(dy)) / 2)
            for i in range(1, n + 1):
                q = cv2.warpAffine(first, np.float64([[1, 0, dx * i / n / 2], [0, 1, dy * i / n / 2]]), (960, 540), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=1e9); got = np.where(got > 1e8, q, got)
            side = here & (got < 1e8) & ~front; out_ = np.where(side, got, out_); front = front | side
    return cv2.resize(out_, (N.W, N.H), interpolation=cv2.INTER_LINEAR), blur(cv2.resize(edge(front, 4).astype(F), (N.W, N.H), interpolation=cv2.INTER_LINEAR), 3)


def painted(paint, b, fade=.45):
    """What of it is there while the shutter is open from b on. Around the letters, where there is only their light, it comes softly."""
    when, there = paint; m = blur(np.clip((b + OPEN * (1 - fade * .5) - when) / (OPEN * fade), 0, 1).astype(F), 1.2); return blur(m, 36) * (1 - there) + m * there


def reach(line, t):
    """The point at t (0..1) of a stroke."""
    p = np.float64(line)[:, :2]; u = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; return float(np.interp(t * u[-1], u, p[:, 0])), float(np.interp(t * u[-1], u, p[:, 1]))


class Quick(Shot):
    """One picture, one blow: the camera jumps towards `to` on every beat of `hits` and dies away."""
    fly, bow, glow = .13, .12, .5
    hits, punch, to, shake, tilt, flash = (0.,), .08, (960, 540), 12, 0., .35
    def show(s, b): return pic(s.name, 0)
    def look(s, b): return s.lit(s.show(b) * (1 + s.flash * hit(b, last(b, *s.hits), .2)), b)
    def cam(s, b): h = last(b, *s.hits); k = hit(b, h, .26); x, y = quake(b, h, s.shake, 80 + len(s.name)); return Cam(1.012 + s.punch * k, x, y, s.tilt * k, *s.to)


class TooLoud(Quick):
    """A loudspeaker. Its cone throws the words and the dot at us, twice."""
    name, at, hits, to, punch, shake = "too_loud", (170, .5), (0, .25), (956, 543), .06, 18
    def show(s, b):
        t = b - last(b, 0, .25)
        return burst(pic(s.name, 1), .95, 1.06, 956, 543) if t < .09 else burst(pic(s.name, 0), 1.05, 1., 956, 543) if t < .18 else pic(s.name, 0)
    def ball(s, b): x, y, r = s.travel(b, s.place()); k = math.exp(-(b - last(b, 0, .25)) / .07); return x, y, r * (1 + 3.2 * k * (b > .01))


class GameOver(Quick):
    """Letters of glass bricks. The dot goes through the R like a ball through a wall."""
    name, at, hits, to, punch, shake = "game_over", (170.5, .5), (0, .25), (1300, 560), .05, 22
    def show(s, b):
        if b < .13: return pic(s.name, 1)
        if b < .23: return mix(pic(s.name, 0), burst(pic(s.name, 0), 1., 1.03, 1400, 560), s.own("right", lambda: ramp(1180 - grid()[0], 160)))
        z = 1 + 1.1 * (b - .25) ** .8; return mix(pic(s.name, 2), burst(pic(s.name, 2), z, z * 1.045, 930, 660), s.own("more", lambda: ramp(960 - grid()[0], 120)))
    def ball(s, b): e = s.entry(); x, y, r = s.place(); return along(b, (0, *e), (.10, 1420, 470, 36), (.17, 1660, 560, 40), (.27, x, y, r), (.37, x + 50, y - 60, r), (.5, x + 90, y, r))
    def halo(s, b): return 0.


class NotMe(Quick):
    """ME is small. What it throws on the wall is not."""
    name, at, hits, to, punch, shake, near = "me_shadow", (171, .5), (0, .25), (1500, 800), .05, 20, 2.6
    FROM = 1837, 613
    def parts(s):
        def make():
            a = pic(s.name, 1); x, y = grid(); wall = ramp(y - (933 - .1845 * x), 4) * (1 - poly([(1080, 690), (1290, 660), (1920, 660), (1920, 1080), (1080, 1080)], 10)); hole = poly([(1060, 770), (1130, 395), (1330, 400), (1890, 510), (1890, 650), (1420, 700), (1290, 690), (1200, 740)], 24); clean = fill(a, hole, wall); dark = 1 - np.clip(pic(s.name, 0) / np.maximum(clean, .003), 0, 1)
            clean = mix(a, clean, ramp(y - (933 - .1845 * x), 4)); dark = np.clip(dark * 1.35 - .22, 0, 1) * ramp(y - (933 - .1845 * x), 4)[..., None] * ramp(-y, 24)[..., None]; return clean, dark, poly([(1272, 1000), (1352, 690), (1790, 692), (1748, 990)], 3)[..., None]
        return s.own("parts", make)
    def size(s, b): return keys(b, (0, .40), (.07, .46), (.16, .72), (.25, 1.08), (.33, .98), (.4, 1.))
    def show(s, b):
        if b > .40: return pic(s.name, 0)
        clean, dark, me = s.parts(); return mix(clean * (1 - burst(dark, s.size(b), s.size(b + OPEN), *s.FROM, cv2.BORDER_CONSTANT)), pic(s.name, 1), me[..., 0])


class Upside(Quick):
    """UPSIDE over DOWN, and the whole picture turns over. The dot is the hinge."""
    name, at, hits, to, punch, shake, near = "upside", (171.5, .5), (0, .27), (960, 570), .05, 16, 2.
    def turned(s, a):
        """The picture turned by a degrees round the line y = 570."""
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); q = lambda x, y: (960 + (x - 960) / (1 + (y - 570) * n / 1900), 570 + (y - 570) * c / (1 + (y - 570) * n / 1900)); return stand(pic(s.name, 0), [q(0, 0), q(1920, 0), q(1920, 1080), q(0, 1080)])
    def show(s, b): a = lambda t: keys(t, (0, 0), (.07, 0), (.26, 166), (.33, 193), (.43, 180)); return spread(b, 16 * abs(a(b + OPEN) - a(b)), lambda t: s.turned(a(t)))


class Gone(Quick):
    """Letters of sand, and a wind."""
    name, at, hits, to, punch, shake = "gone", (172, .5), (0, .25), (700, 560), .05, 8
    def show(s, b):
        if b > .37: return pic(s.name, 2)
        if b > .28: rest = pic(s.name, 2); d = (np.clip(between(s.name, 10) / np.maximum(rest, .02), .2, 1.3) - 1) * ramp(grid()[1] - 590, 70)[..., None]; return rest * (1 + .9 * cv2.blur(move(d, x=170, y=-12), (int(330 * N.K), max(1, int(14 * N.K))), borderType=cv2.BORDER_CONSTANT))  # the last of it, swept off in one gust
        p = keys(b, (0, 0), (.09, 2), (.18, 6), (.27, 10.5)); return mix(between(s.name, math.floor(p)), between(s.name, math.floor(p) + 1), p % 1)
    def ball(s, b): x, y, r = s.place(); d = 520 * max(0, b - .2) ** 1.3; return s.travel(b, (x, y, r)) if b < .2 else (x + d, y + .05 * d, r)
    def halo(s, b): return 0.


class Loop(Quick):
    """A tube of light without an end. The dot runs through it and drags the light along."""
    name, at, hits, punch, shake, near = "loop", (172.5, .5), (0, .40), .04, 8, 2.
    WAY = [(385, 355), (300, 480), (190, 645), (95, 790), (80, 850), (130, 885), (260, 850), (500, 768), (750, 690), (930, 628), (1010, 575), (1075, 495), (1125, 415), (1180, 335), (1240, 265), (1320, 215), (1420, 185), (1500, 168), (1552, 185), (1566, 235), (1548, 310), (1500, 365), (1400, 405), (1310, 430), (1240, 410), (1150, 360), (1050, 318), (960, 298), (860, 315), (720, 345), (620, 385), (540, 470), (470, 570), (445, 640), (480, 672), (589, 677)]
    def path(s):
        def make():
            p = np.float64(s.WAY); p = np.array([[np.interp(t, range(len(p)), p[:, i]) for i in (0, 1)] for t in np.linspace(0, len(p) - 1, 500)]); p = cv2.GaussianBlur(p, (1, 21), 4, borderType=cv2.BORDER_REPLICATE); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; p = np.stack([np.interp(np.linspace(0, l[-1], 400), l, p[:, i]) for i in (0, 1)], 1)
            y, x = np.mgrid[0:270, 0:480].astype(F); near = np.argmin((x[..., None] * 4 + 2 - F(p[:, 0])) ** 2 + (y[..., None] * 4 + 2 - F(p[:, 1])) ** 2, -1).astype(F) / 399; return p, cv2.resize(near, (N.W, N.H), interpolation=cv2.INTER_NEAREST)
        return s.own("path", make)
    def head(s, b): return keys(b, (0, 0), (.06, .06), (.40, 1))
    def show(s, b):
        d = s.own("light", lambda: np.maximum(pic(s.name, 0) - pic(s.name, 1), 0)); _, near = s.path(); h = s.head(b + OPEN / 2); k = np.where(near < h, .5 + 1.9 * np.exp(-(h - near) / .16), 0) if b < .40 else 1.15
        return pic(s.name, 1) + d * (blur(k.astype(F), 9)[..., None] if b < .40 else k)
    def ball(s, b): p, _ = s.path(); q = s.head(b) * 399; i = min(int(q), 398); x, y = p[i] + (p[i + 1] - p[i]) * (q - i); e = s.entry(); k = part(b, 0, .05); return mixf(e[0], x, k), mixf(e[1], y, k), mixf(e[2], 33, k)
    def halo(s, b): return 0.


class LightsOut(Quick):
    """All the light there is, and then none."""
    name, at, hits, punch, shake, flash, near = "lights_out", (173, .5), (0, .25), .06, 10, 0., 30.
    def show(s, b): return pic(s.name, 1) * 1.2 if b < .23 else pic(s.name, 0)
    def halo(s, b): return 0. if b < .23 else 1.


class Scream(Quick):
    """The word stands there for two pictures, and its R opens its mouth. Then its hole is torn into a throat as high as the picture, the other letters bend away from it, and we go down after the dot, faster and faster."""
    name, at, hits, punch, shake, flash, flat, glow = "scream_r", (173.5, .5), (0, .25), .02, 12, .6, True, .9
    HOLE = [(-1, 767, 389, 9), (.13, 767, 389, 9), (.17, 767, 548, 12), (.24, 825, 752, 16), (.40, 825, 752, 19), (.5, 825, 752, 44)]
    def show(s, b):
        z = lambda b: math.exp(5.07 * max(0, b - .2) ** 1.57); return pic(s.name, 0 if b < .1 else 2) if b < .2 else burst(pic(s.name, 3), z(b), z(b + .047), 825, 752)
    def ball(s, b): x, y, r = along(b, *s.HOLE); return s.travel(b, (x, y, r), 0, .1) if b < .1 else (x, y, r)
    def halo(s, b): return 0.
    def cam(s, b): x, y = quake(b, 0, s.shake, 86); return Cam(1.012 + s.punch * hit(b, 0, .2), x, y, 0, 800, 600)


class Fall(Quick):
    """Down a shaft, letter after letter, into the dot."""
    name, at, near = "fall", (174, .5), 2.
    def show(s, b): return pic(s.name, 0) * (1 + .5 * hit(b, 0, .15))
    def cam(s, b): t = part(b, 0, .5) ** 1.5; k = both(part(b, 0, .42)); x, y = quake(b, 0, 10, 91); return Cam(math.exp(2.3 * t), -441 * k + x, -151 * k + y, -38 * t, 1401, 691)


class Sink(Quick):
    """Letters of glass go down in the sea."""
    name, at, hits, shake, near, rind = "sink", (174.5, .5), (0, .25), 6, 2., 1.3
    LINE = 499
    def parts(s):
        def make():
            a, sky = pic(s.name, 1), pic(s.name, 2); return np.clip((sky[..., 1] - a[..., 1]) / np.maximum(.55 * sky[..., 1], .02), 0, 1) * ramp(grid()[1] - s.LINE, 2)
        return s.own("parts", make)
    def deep(s, b): return keys(b, (0, 0), (.05, .03), (.16, .22), (.26, .55), (.36, .84), (.46, 1))
    def show(s, b):
        x, y = grid(); al = s.parts(); wave = s.LINE + 9 * math.sin(math.pi * part(b, 0, .5)) * np.sin(x[0] / 70 + b * 46)[None]; up = ramp(y - wave, 3)[..., None]
        def one(t):
            h = s.deep(t); d = 590 * h; A = move(al, y=d); top = pic(s.name, 2) * (1 - A[..., None]) + move(pic(s.name, 1), y=d, edge=cv2.BORDER_REPLICATE) * A[..., None]
            low = cv2.remap(pic(s.name, 2), F(x * N.K - .5), F(np.minimum(np.maximum(y + 430 * (1 - h), 512), 1079) * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return low * (1 - up) + top * up
        im = pic(s.name, 2) if s.deep(b) >= 1 else spread(b, 590 * (s.deep(b + OPEN) - s.deep(b)), one); k = (1 - up[..., 0]) * ramp(im[..., 1] - .42, .5)  # under water glass is emerald, not olive
        r, g, c = cv2.split(im); return cv2.merge([r * F(1 - .72 * k), g * F(1 + .10 * k), c + F(.30 * k) * np.maximum(r - c, 0)])
    def cam(s, b): k = both(part(b, .05, .45)); q = hit(b, last(b, 0, .25), .26); x, y = quake(b, last(b, 0, .25), 8, 92); return Cam(1.012 + .22 * k + .03 * q, x, y - 118 * k, 1.5 * math.sin(b * 12), 960, 540)
    def ball(s, b): x, y, r = s.place(); return s.travel(b, (x, y, r), 0, .3)
    def halo(s, b): return both(part(b, .24, .1))


class Burnt(Quick):
    """A bulb whose wire is the writing. Too much current: bright, brighter, out."""
    name, at, hits, to, punch, shake, flash, bloom = "burnt", (175, .5), (0, .25), (1150, 560), .05, 14, 0., .10
    def show(s, b):
        d = s.own("light", lambda: np.maximum(pic(s.name, 0) - pic(s.name, 1), 0)); k = 1.5 if b < .13 else .45 if b < .23 else 4.5 if b < .33 else .16 if b < .42 else .05
        wire = np.clip(d.max(2, keepdims=True) / .25, 0, 1); dead = pic(s.name, 1); dead = dead + wire * (dead @ F([.5, .4, .1])[:, None] * F([.95, .22, 2.6]) - dead)  # the cold wire is violet
        im = dead + d * k * (F([1, .14, .8]) if k < .3 else 1); return im + rays(d, 1150, 560, 1.7, .9) * 1.4 if k > 4 else im
    def halo(s, b): return both(part(b, .1, .05))


class WhoAmI(Quick):
    """The question is there, the dot of the question mark falls into its place, and for one blow somebody stands in front of it."""
    name, at, hits, to, punch, shake, near, rind = "who_am_i", (175.5, .5), (0, .25), (1340, 620), .07, 12, 2.4, 1.12
    def show(s, b): return pic(s.name, 0 if .23 <= b < .40 else 1)
    def ball(s, b):
        x, y, r = s.place(); e = s.entry()
        if b < .1: t = out(part(b, 0, .1), 2); return mixf(e[0], x, t), mixf(e[1], 150, t) - 60 * math.sin(math.pi * t), mixf(e[2], r, t)
        t = part(b, .1, .14) ** 2; return x, mixf(150, y, t) - 46 * math.sin(math.pi * part(b, .25, .2)), r
    def halo(s, b): return float(b >= .24)


class HoldOn(Quick):
    """Balloons on a string, and the hand that lets it slip."""
    name, at, punch, shake, to = "hold_on", (176, .25), .07, 10, (1200, 450)
    def show(s, b): return pic(s.name, 0) if b < .09 else move(pic(s.name, 1), y=-130 * (b - .09), edge=cv2.BORDER_REPLICATE)


class LetGo(Quick):
    """Letters with claws that hold the dot; they open, and it is thrown out."""
    name, at, punch, shake, to, flat, flash = "let_go", (176.25, .25), .06, 16, (969, 583), True, .2
    def show(s, b): return still(s.name) if b < .12 else pic(s.name, 1)
    def halo(s, b): return 0.
    def dim(s, b): return 0. if b < .12 else 1.
    def ball(s, b): x, y, r = s.place(); t = part(b, .10, .15); return x + 420 * t, y + 130 * t - 260 * t * (1 - t), r * (1 + .5 * t)


class Lost(Quick):
    """LOST IT. The top of the head comes off."""
    name, at, punch, shake, to = "lost", (176.5, .25), .06, 18, (700, 500)
    fly = .10
    def show(s, b): return pic(s.name, 1 if b < .13 else 0)


class Echo(Quick):
    """ECHO, and what comes back of it."""
    name, at, punch, shake, to = "echo", (176.75, .25), .05, 8, (1758, 315)
    def show(s, b): return pic(s.name, 1) if b < .09 else burst(pic(s.name, 0), .93, 1., 1758, 315) if b < .2 else pic(s.name, 0)


class Stuck(Quick):
    """Two walls slam together on a word."""
    name, at, punch, shake, to, flash = "stuck", (177, .25), .05, 30, (955, 540), .15
    def show(s, b):
        if b > .10: return pic(s.name, 0)
        x = grid()[0]; a = pic(s.name, 1)
        def one(t): d = 175 * part(t, 0, .11); l, r = ramp(x - 604 - d, 5)[..., None], ramp(1318 - d - x, 5)[..., None]; return a * (1 - l - r) + move(a, x=d, edge=cv2.BORDER_REPLICATE) * l + move(a, x=-d, edge=cv2.BORDER_REPLICATE) * r
        return spread(b, 75, one)
    def cam(s, b): h = .12; k = hit(b, h, .22); return Cam(1.02 + .05 * k, 34 * k * math.cos(b * 95), 8 * k, 0, 955, 540)


class Nobody(Quick):
    """A hat, a coat, and the dot where a head should be."""
    name, at, punch, shake, to, fly = "nobody", (177.25, .25), .09, 14, (955, 438), .10
    def show(s, b): return pic(s.name, 0) if b < .12 else still(s.name)
    def dim(s, b): return 1. if b < .12 else 0.
    def halo(s, b): return 0.


class WhosThere(Quick):
    """A door opens a hand wide."""
    name, at, punch, shake, to, flash = "whos_there", (177.5, .25), .06, 10, (960, 450), .5
    def show(s, b): x = grid()[0]; w = 14 + 1500 * part(b, .05, .12); return pic(s.name, 1) + np.maximum(pic(s.name, 0) - pic(s.name, 1), 0) * ramp(np.abs(x - 958) - w, 10 + w * .2)[..., None]


class TooLate(Quick):
    """TOO LATE: the dot is the sun, and it goes down."""
    name, at, punch, shake, to, flash = "too_late", (177.75, .25), .04, 6, (877, 640), .2
    def down(s, b): return 60 * part(b, .04, .17)
    def show(s, b):
        im = mix(pic(s.name, 0), pic(s.name, 1), part(b, .03, .19)); x, y, r = s.place(); R = mixf(r, 46, part(b, 0, .1)); yy = s.down(b); gx, gy = grid()
        return mix(im, RED * 1.1, disc(x, y - 40 + yy, R, 2) * ramp(gy - 661, 2) * (1 - s.own("front", lambda: 1 - np.clip(luma(pic(s.name, 0)) * 30, 0, 1)))) + (ramp(np.abs(gx - x) - R * .8, 14) * ramp(662 - gy, 3) * np.exp(-np.maximum(gy - 662, 0) / 70) * (.55 + .45 * np.sin(gy * 1.1)) * .6 * (1 - part(b, .1, .14)))[..., None] * RED
    def ball(s, b): x, y, r = s.place(); return x, y - 40 + s.down(b), 46 * (1 - .5 * part(b, .1, .15))
    def dim(s, b): return 0.
    def halo(s, b): return 0.


class Hush(Quick):
    """A finger has written HUSH on a wet window."""
    name, at, punch, shake, to = "hush", (178, .25), .03, 3, (960, 540)
    def show(s, b): return blur(pic(s.name, 0), 16) * 1.5 if b < .13 else pic(s.name, 0)


class Record(Quick):
    """ROUND AND ROUND AND. The words turn, the dot is the middle of it."""
    name, at, punch, shake, to, flash, near = "record", (178.25, .25), .06, 6, (748, 520), .2, 1.2
    def show(s, b):
        disc_, arm = s.own("disc", lambda: (disc(736, 527, 694, 6)[..., None], poly([(-10, 80), (330, 158), (352, 196), (300, 212), (-10, 128)], 3)[..., None])); a = lambda t: keys(t, (0, 0), (.09, 0), (.165, 15), (.26, 95)); x = spin(pic(s.name, 0), a(b), a(b + OPEN), 736, 527)
        return mix(pic(s.name, 0), x, disc_ * (1 - arm))


class Storm(Shot):
    """The whole film once more, one picture to a frame, in the order of the rainbow, and all of it goes down the drain around the dot. The dot is the only thing that stands still. In the end the drain is as big as the picture, and that is the O of VOID."""
    at = 178.5, 1.5
    FILM = ("Talks", 9), ("Talks", 9), ("PullOut", 8), ("PullOut", 8), ("Server", 12), ("Answer", 7), ("Break", 3), ("Clash", 5), ("Loop", 4), ("Cut", 6), ("Esc", 7), ("Screen", 7), ("Ctrl", 4), ("Talking", 36), ("Where", 10), ("Out", 11)
    DRUMS, ASIDE = (0, 5, 11), {"Talks": (150, 60, 1), "Talking": (-60, 60, 1)}  # which place of a picture lies under the dot, and how much closer it is
    def old(s, name, k):
        """Frame k of a shot without its dot, in linear light."""
        import shots
        c = next(q for q in shots.LIST if type(q).__name__ == name); f = round(frame_at(c.at[0])) + k; im = c.raw(k, f) if hasattr(c, "raw") else develop(shoot(c, f), c.bloom, grain=0)
        x, y, r = c.seen(beat_at(f + .5) - c.at[0]); m = (disc(x, y, r * 1.35 + 5, 1) > .01).astype(np.uint8); im = light(cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA) if m.any() else im)
        if name == "Esc": im[..., 0] = np.minimum(im[..., 0], im[..., 1:].max(2) * .8 + .004)  # its red light would be a second dot
        return im
    def seen(s, b):
        x0, y0, r0 = s.before.seen(s.before.at[1]); t = out(part(b, 0, .34), 2); return mixf(x0, 839, t), mixf(y0, 540, t), mixf(mixf(r0, 58, t), 46, part(b, .9, .6))
    def hole(s, i): return (1.55 + .09 * i) * 52 if i < 12 else (190, 330, 590, 1010)[i - 12]
    def raw(s, i, n):
        x, y, r = s.seen(s.at[1] * (i + .5) / 16); im = s.old(*s.FILM[i]); u, v, near = s.ASIDE.get(s.FILM[i][0], (0, 0, 1)); gx, gy = grid(); dx, dy = gx - x, gy - y; d = np.hypot(dx, dy) + 1e-3; fall = np.exp(-d / 430)
        twist = lambda q: .55 + 5.2 * (q / 15) ** 1.6; h = s.hole(i); hit_ = math.exp(-min(i - q for q in s.DRUMS if q <= i) / 1.1); many = 12 + 2 * i
        def turned(t, rad):
            a = twist(i + .62 * t) * fall + .05 + .012 * i; z = near * (1.16 + .10 * hit_ + (.035 + .006 * i) * t); c, q, k = np.cos(a), np.sin(a), rad / d / z
            return cv2.remap(im, F((x + u + (c * dx + q * dy) * k) * N.K - .5), F((y + v + (c * dy - q * dx) * k) * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        a = sum(turned(t, d) for t in np.linspace(0, 1, many)) / many; there = clip((i + .6) / 4.6); there = there * there * (3 - 2 * there); ball = there * ramp(d - h, 3 + .02 * h + 60 * (1 - there))[..., None]; seen = luma(a)[d > h]; a = a * clip(.17 * (1 + .7 * hit_) / max(float(seen.mean()) if seen.size else 1., 1e-3), .4, 2.6)
        rim = np.clip(d / h, 0, 1); shine = turned(.5, np.minimum(h * h / d, 2600)) * (.55 * rim ** 9)[..., None]  # the drain is a black ball, and the storm is mirrored in its edge
        a = a * (1 - ball) + shine * ball; red = 1 / (1 + (d / (r * 1.5)) ** 2); a = a + (red * .10)[..., None] * RED; k = ramp(d - r, 1.5)[..., None]; return develop(a * (1 - k) + RED * k, .07, n)


class Void(Room):
    """VOID: the O falls shut, there is the word, and nothing moves; then the O swallows it, until only the dot is left."""
    at, scene = (180, 2), "void2"


class FullStop(Shot):
    """The dot that was left is a sun on the next drum, and the words stand in front of it. That was a stop once more, so the counter on top of them adds one; then the sun is everything there is."""
    name, at, bloom = "full_stop", (182, 2), .07
    STEPS = (0, 470), (.5, 660), (1., 880), (1.5, 1180), (1.75, 2400)
    def size(s, b):
        r = 43.
        for h, v in s.STEPS: r += (v - r) * over(part(b, h - .03, .17), 1.9) if b > h - .03 else 0
        return r
    def sun(s, b): r = s.size(b); k = clip((r - 43) / 798); return mixf(960, 956, k), mixf(540, 480, k), r
    def parts(s):
        def make():
            still_, a = pic(s.name, 0), pic(s.name, 1); x, y = grid(); d = np.hypot(x - 956, y - 480); n = 60; col = []
            for i in range(n): m = (np.abs(d - 841 * (i + .5) / n) < 9) & (y < 560) & (y > 8); col.append(np.median(still_[m], 0) if m.sum() > 50 else col[-1])
            col = F(col); col[-2:] = col[-3]; ideal = np.stack([np.interp(d, (np.arange(n) + .5) / n * 841, col[:, c]) for c in range(3)], -1).astype(F); words = box(482, 236, 1442, 818, 4); dark = 1 - (1 - np.clip(a[..., :1] / np.maximum(ideal[..., :1], .02) / .9, 0, 1)) * words[..., None]; shine = np.maximum(a - ideal, 0) * (words * ramp(.10 - (a[..., 1] - ideal[..., 1]), .05) * ramp(y - 812, 2))[..., None]; floor = a * ramp(816 - y, 2)[..., None]; i, j = int(215 * N.K), int(1700 * N.K); u, v = int(812 * N.K), int(828 * N.K); floor[u:v, :i], floor[u:v, j:] = floor[u:v, i:i + 1], floor[u:v, j:j + 1]
            return dark, floor, shine, col, [np.maximum(pic(s.name, i) - a, 0) * box(440, 200, 1480, 830, 50)[..., None] for i in (2, 3)]
        return s.own("parts", make)
    def look(s, b):
        dark, floor, shine, col, count = s.parts(); cx, cy, r = s.sun(b); x, y = grid(); d = np.hypot(x - cx, y - cy); n = len(col); q = np.stack([np.interp(d / max(r, 841) if r > 841 else d / r, (np.arange(n) + .5) / n, col[:, c]) for c in range(3)], -1).astype(F); q = mix(q, np.broadcast_to(RED * 1.08, q.shape), .25 + .75 * clip((300 - r) / 200) + .6 * clip((r - 1000) / 600) * (r > 1000) if r < 1400 else 1.)
        k = 1 + .5 * hit(b, last(b, *[h for h, _ in s.STEPS]), .2); up = ramp(y - 816, 2)[..., None]; glow = (.07 * clip(r / 500) / (1 + (np.maximum(d - r, 0) / (60 + .25 * r)) ** 2))[..., None] * RED
        im = (q * ramp(d - r, 2.5)[..., None] + glow * (1 - ramp(d - r, 2.5))[..., None]) * dark * up * k + (floor * (1 - ramp(y - 825, 6) * ramp(math.sqrt(max(r * r - (816 - cy) ** 2, 0)) - np.abs(x - cx), 40))[..., None] + shine) * (clip((r - 150) / 690) * k * (1.6 if r > 1000 else 1))
        if b > .22: lamp = 2.2 if b < .31 else .25 if b < .40 else 1 + 2.4 * hit(b, 1, .3); im = im + count[b >= .98] * (lamp * (1 + 2.5 * hit(b, 1, .4) * ramp(1290 - x, 6))[..., None] if b >= .98 else lamp)
        return im if b < 1.72 else mix(im, np.broadcast_to(RED * 1.05, im.shape), ramp(d - r * part(b, 1.70, .1), 4))
    def ball(s, b): x, y, r = s.sun(b); return x, y, min(r, 1500)
    def dim(s, b): return 0.
    def halo(s, b): return 1.
    def cam(s, b): h = last(b, *[q for q, _ in s.STEPS]); k = hit(b, h, .25); x, y = quake(b, h, {0: 24, .5: 12, 1.: 26}.get(h, 20), 93); return Cam(1.012 + (.08 if h in (0, 1.) else .04) * k + .03 * b, x, y, 0, 956, 500)


class Konets(Quick):
    """The end, in Russian, with the light behind it."""
    name, at, punch, shake, to, flash = "konets", (184, .25), .09, 20, (960, 700), .5
    def show(s, b): return burst(pic(s.name, 0), 1., 1.10, 960, 700) * 1.3 if b < .13 else pic(s.name, 0)


class Museowo(Quick):
    """I am scared, in Korean: a sheet falls over the letters."""
    name, at, punch, shake, to, flash = "museowo", (184.25, .25), .05, 10, (1100, 600), .15
    def show(s, b): return between(s.name, 2.4) if b < .07 else between(s.name, 5) if b < .16 else pic(s.name, 0)


class Ting(Quick):
    """Stop, in Chinese, on the floor of a pool. The dot drops in and the water shakes."""
    name, at, punch, shake, to, flash = "ting", (184.5, .25), .05, 8, (1400, 560), .2
    def show(s, b):
        x, y = grid(); X, Y, _ = s.place(); d = np.hypot(x - X, y - Y); t = max(0, b - .02); k = 26 * np.exp(-((d - 5200 * t) / 420) ** 2) * np.sin(d / 34 - b * 60) / np.maximum(d, 30); return cv2.remap(pic(s.name, 0), F((x + (x - X) * k) * N.K - .5), F((y + (y - Y) * k) * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


class Chukou(Quick):
    """Exit?, in Chinese. The sign flickers."""
    name, at, punch, shake, to, flash = "chukou", (184.75, .25), .14, 16, (960, 480), .7


class Geuman(Quick):
    """Enough, in Korean, one syllable and then the other."""
    name, at, punch, shake, to, flash = "geuman", (185, .25), .05, 16, (960, 540), .6
    def show(s, b): x = grid()[0]; return pic(s.name, 1) + np.maximum(pic(s.name, 0) - pic(s.name, 1), 0) * (ramp(x - 965, 30)[..., None] if b < .09 else 1)


class Wan(Quick):
    """Finished, in Chinese, written in cloud on the sky. The dot pulls the last stroke behind it."""
    name, at, punch, shake, to = "wan", (185.25, .25), .03, 6, (960, 560)
    TAIL = [(578, 540, 72), (527, 665, 64), (612, 859, 108), (771, 893, 114), (909, 895, 116), (1043, 892, 119), (1175, 866, 121), (1307, 821, 111), (1426, 757, 94), (1536, 682, 75), (1635, 592, 53), (1728, 491, 32), (1809, 384, 17), (1886, 275, 8)]
    def show(s, b):
        if b > .2: return pic(s.name, 0)
        tail = s.own("tail", lambda: brush([s.TAIL], [(.06, .13)])); near = s.own("near", lambda: np.minimum(1, 3 * blur(tail[1], 16)))
        sky = s.own("sky", lambda: pic(s.name, 1) * blur(pic(s.name, 0) * (1 - near)[..., None], 90) / np.maximum(blur(pic(s.name, 1) * (1 - near)[..., None], 90), 1e-5)); return mix(pic(s.name, 0), sky, near * (1 - painted(tail, b)))  # the two drawings of the sky are not equally bright
    def ball(s, b): h = part(b, .06, .13); x, y = reach(s.TAIL, h); e = s.entry(); k = part(b, 0, .06); g = s.place()[2]; return (mixf(e[0], x, k), mixf(e[1], y, k), mixf(e[2], 26, k)) if b < .06 else (x + 12 * h, y - 12 * h, mixf(26, g * 1.4, h))
    def halo(s, b): return 0.


class Kkeut(Quick):
    """The end, in Korean, cut out of many sheets of paper."""
    name, at, punch, shake, to, flash, tilt = "kkeut", (185.5, .25), .22, 14, (900, 560), .25, -7.
    fly = .10


class Jiuming(Quick):
    """Help!, in Chinese, in light: word, word, mark."""
    name, at, punch, shake, to, flash = "jiuming", (185.75, .25), .05, 22, (1100, 560), .5
    def show(s, b):
        who, _ = s.own("signs", lambda: strokes([[(250, 560), (330, 450), (600, 380), (560, 700), (150, 960), (560, 980), (850, 300), (900, 560), (1080, 740)], [(1180, 340), (1330, 120), (1620, 230), (1420, 330), (1180, 480), (1150, 570), (1500, 480), (1360, 610)], [(1860, 60), (1720, 380)]])); n = 1 if b < .09 else 2 if b < .19 else 3; y = grid()[1]
        return dusk(pic(s.name, 1) + np.maximum(pic(s.name, 0) - pic(s.name, 1), 0) * (blur((who < n).astype(F), 8)[..., None] if n < 3 else 1), (.40, .0, 1.), .5)
    def halo(s, b): return float(b > .09)


class Tasukete(Shot):
    """Help me, in Japanese: a brush of light, faster and faster, and the dot drops into the last stroke."""
    name, at, bloom, glow, near = "tasukete", (186, 1), .06, .5, 2.6
    LINES = [[(177, 236, 21), (160, 355, 21), (139, 472, 22), (125, 548, 23)], [(185, 245, 14), (240, 222, 21), (295, 198, 27), (283, 250, 24), (253, 400, 21), (230, 510, 21)], [(180, 350, 18), (250, 314, 18)], [(158, 453, 19), (232, 412, 19)], [(68, 628, 36), (110, 598, 36), (190, 548, 32), (255, 505, 26), (312, 443, 4)],
             [(322, 326, 35), (380, 290, 32), (440, 262, 33), (505, 228, 37), (528, 224, 34), (482, 350, 29), (455, 450, 29), (435, 540, 34), (405, 600, 44), (378, 640, 33), (365, 590, 25), (337, 527, 5)], [(447, 118, 34), (428, 200, 31), (400, 300, 26), (366, 400, 26), (323, 500, 24), (276, 595, 22), (210, 695, 18), (137, 792, 3)],
             [(655, 150, 36), (641, 200, 31), (608, 300, 28), (583, 400, 27), (572, 500, 32), (572, 560, 38), (598, 535, 26), (616, 495, 20), (637, 440, 12), (669, 347, 3)], [(698, 282, 42), (760, 246, 37), (850, 208, 35), (920, 172, 37), (942, 165, 35)], [(872, 50, 50), (855, 100, 41), (836, 200, 32), (815, 300, 31), (794, 400, 33), (768, 498, 34), (728, 565, 31), (680, 637, 22), (600, 740, 9), (580, 764, 3)],
             [(925, 300, 68), (1000, 252, 66), (1100, 200, 60), (1200, 155, 54), (1300, 127, 52), (1400, 105, 54), (1500, 88, 54), (1600, 75, 54), (1700, 66, 52), (1800, 56, 42)],
             [(1700, 92, 20), (1600, 118, 44), (1500, 142, 52), (1400, 162, 58), (1310, 205, 56), (1230, 262, 56), (1125, 365, 56), (1045, 455, 62), (975, 560, 84), (950, 655, 116), (1003, 748, 172), (1175, 838, 150), (1324, 860, 122), (1497, 863, 104), (1675, 822, 88), (1767, 753, 70), (1818, 675, 54), (1845, 610, 30), (1852, 540, 8)]]
    TIMES = [(-.05, .05), (0, .05), (.03, .04), (.05, .04), (.08, .05), (.11, .08), (.17, .07), (.235, .08), (.31, .05), (.36, .09), (.48, .11), (.60, .20)]
    def show(s, b):
        ink = s.own("ink", lambda: np.clip(luma(pic(s.name, 0)) * 6 - .6, 0, 1)); when = s.own("when", lambda: brush(s.LINES, s.TIMES, shade=((44, 62), (0, 140), 1040)))
        if b > .82: return pic(s.name, 0)
        m = painted(when, b); low = s.own("floor", lambda: under([(0, 840), (838, 842), (900, 908), (1000, 950), (1100, 968), (1250, 978), (1400, 974), (1600, 942), (1700, 904), (1800, 842), (1920, 840)], 6))
        floor = cv2.GaussianBlur((m * ink * (1 - low)).max(0)[None].repeat(3, 0), (0, 0), 20 * N.K)[1][None]; m = (m * (1 - low) + floor * low).astype(F); return mix(pic(s.name, 1), pic(s.name, 0), m[..., None] ** F([2.2, 1.7, .8]))  # thin light is blue before it is white
    def look(s, b): return s.lit(s.show(b) * (1 + .5 * hit(b, last(b, 0, .25, .5, .75), .2)), b)
    def ball(s, b):
        x, y, r = s.place(); e = s.entry()
        if b < .80: h = part(b, .60, .20); p = reach(s.LINES[11], h); k = out(part(b, 0, .12), 2); return mixf(e[0], p[0], k), mixf(e[1], p[1], k), mixf(e[2], 30, k)
        t = part(b, .80, .1); p = s.LINES[11][-1]; return mixf(p[0], x, t), mixf(p[1], y, t) - 150 * t * (1 - t) * 4 * .5, mixf(30, r, t)
    def halo(s, b): return float(b > .9)
    def cam(s, b): h = last(b, 0, .25, .5, .75); k = hit(b, h, .26); x, y = quake(b, h, {0: 10, .25: 14, .5: 18, .75: 24}[h], 94); cx, cy = {0: (420, 420), .25: (720, 400), .5: (1400, 300), .75: (1400, 700)}[h]; return Cam(1.012 + .06 * k, x, y, 0, cx, cy)


class Tomaranai(Shot):
    """It won't stop, in Japanese. The dot jumps from sign to sign and lights them, and the last stroke shoots out of the picture."""
    name, at, bloom, glow, near, flat = "tomaranai", (187, 1), .08, .5, 1.5, True
    SIGNS = [[(60, 900), (120, 500), (300, 760), (420, 120), (330, 560), (560, 440), (40, 980), (560, 760)], [(700, 400), (880, 320), (640, 530), (900, 420), (820, 260), (800, 560), (700, 740), (920, 640)], [(1040, 260), (980, 420), (950, 520), (1120, 410), (1180, 500), (1040, 640), (880, 720)], [(1170, 280), (1290, 220), (1250, 170), (1190, 390), (1340, 240), (1320, 300), (1260, 440), (1370, 390)], [(1400, 140), (1430, 380), (1490, 240)], [(1530, 160), (1550, 270), (1600, 225), (1920, 65)]]
    HITS = 0, .25, .5, .625, .75, .8
    def show(s, b):
        who, far = s.own("signs", lambda: strokes(s.SIGNS)); d = s.own("light", lambda: np.maximum(pic(s.name, 0) - pic(s.name, 1), 0)); k = F([(b >= h - .02) * (1 + 1.1 * hit(b, h, .25)) for h in s.HITS])[who]; k = np.where(who == 5, k * (far < part(b, .80, .10)), k)
        return dusk(pic(s.name, 1) + d * blur(k.astype(F), 9)[..., None], (1., .0, .45), .34)
    def look(s, b): return s.show(b)
    def ball(s, b):
        e = s.entry(); P = (0, *e), (.05, 470, -20, 40), (.14, 660, 40, 40), (.25, 815, 190, 40), (.38, 930, 60, 40), (.5, 1040, 190, 40), (.625, 1240, 120, 40), (.75, 1400, 90, 40), (.80, 1560, 180, 44); x, y, r = s.place()
        if b < .8: return along(b, *P)
        t = out(part(b, .80, .12), 2); return mixf(1560, x, t), mixf(180, y, t), mixf(44, r, t)
    def halo(s, b): return 0.
    def after(s, b, im):  # the stroke runs in front of the dot
        if b < .8: return im
        f = warp(pic(s.name, 0) * s.own("front", lambda: ramp(1500 - grid()[0], 4)[..., None]), s.cam(b).m(), cv2.BORDER_CONSTANT); return mix(im, f, np.clip(luma(f) * 5, 0, 1) * part(b, .84, .06))
    def cam(s, b): h = last(b, *s.HITS[:5]); k = hit(b, h, .24); x, y = quake(b, h, 16 if h == .75 else 9, 95); cx, cy = {0: (300, 560), .25: (790, 480), .5: (1030, 460), .625: (1260, 320), .75: (1600, 220)}[h]; return Cam(1.012 + .055 * k, x, y, 0, cx, cy)


class Kietakunai(Shot):
    """I don't want to disappear, in Japanese. It lights up sign by sign; then the dot hops back through it, faster and faster, and where it lands a sign goes out."""
    name, at, bloom, glow, near = "kietakunai", (188, 2), .08, .8, 3.
    SIGNS = [[(200, 260), (100, 420), (180, 560), (120, 760), (400, 360), (480, 200), (620, 310), (350, 620), (560, 560), (560, 760), (240, 780)], [(820, 380), (730, 550), (890, 510), (690, 750), (850, 650), (880, 760), (990, 690)], [(1030, 530), (1110, 420), (1160, 490), (1060, 640), (1030, 760), (1160, 570), (1240, 560), (1160, 690), (1260, 710)], [(1400, 440), (1320, 600), (1390, 740)], [(1450, 540), (1540, 480), (1470, 690), (1610, 540), (1560, 620), (1520, 700), (1610, 700)], [(1670, 560), (1700, 710), (1770, 560), (1800, 650)]]
    ON, OFF, ENDS = (0, .125, .25, .375, .5, .5), (1.875, 1.75, 1.625, 1.5, 1.25, 1.), [655, 1000, 1275, 1430, 1630]
    def show(s, b):
        who, _ = s.own("signs", lambda: strokes(s.SIGNS)); x, y = grid(); who = s.own("who", lambda: np.where(y > 800, np.digitize(x, s.ENDS), who)); d = s.own("light", lambda: np.maximum(pic(s.name, 0) - pic(s.name, 1), 0)); f = 1
        k = F([0. if b < a - .02 else (1 + 1.1 * hit(b, a, .25)) * f if b < z else .9 * hit(b, z, .12) for a, z in zip(s.ON, s.OFF)]); k = k * F([1, 1.1, 1.3, 2., 2.6, 3.4]) * (1 + .7 * hit(b, last(b, *sorted(s.OFF)), .2) * (b >= 1)); return pic(s.name, 1) + d * ember(blur(k[who].astype(F), 8), 1, 2.2, 1.3)
    def look(s, b): return s.lit(s.show(b), b)
    def ball(s, b):
        x, y, r = s.place()
        if b < .8: return s.travel(b, (x, y, r), 0, .5)
        way = [(.80, x, 0), (1., 1735, 130), (1.25, 1535, 120), (1.5, 1385, 105), (1.625, 1150, 80), (1.75, 830, 80), (1.875, 380, 70), (2., 60, 70)]
        for (a, u, _), (c, v, up) in zip(way, way[1:]):
            if b < c: t = (b - a) / (c - a); return mixf(u, v, t), y + 62 * part(b, .8, .2) - up * 4 * t * (1 - t), r * (1 + .5 * part(b, .8, 1.1))
        return 60, y + 62, r * 1.5
    def halo(s, b): return both(part(b, .4, .1)) * (1 - part(b, .8, .06))
    def cam(s, b): h = last(b, 0, .25, .5, *sorted(s.OFF)); k = hit(b, h, .24); x, y = quake(b, h, 8 if h < 1 else 26 if h == 1 else 14, 96); cx = {0: 400, .25: 1150, .5: 1600}.get(h, 1000); return Cam(1.014 + (.04 if h < 1 else .08 if h == 1 else .035) * k + .05 * part(b, 1, 1), x, y, 0, cx, 600)


class Owari(Shot):
    """The end, in Japanese, on the moon. The dot writes it, stroke by stroke, and is the last one itself: it comes down with the last drum of the song and knocks the light out."""
    name, at, bloom, glow, near = "owari", (190, 2.5), .07, .2, 2.
    LINES = [[(668, 36, 7), (700, 42, 14), (745, 62, 42), (775, 120, 72), (700, 212, 68), (610, 300, 68), (558, 372, 64), (575, 410, 60), (630, 395, 44), (690, 345, 33), (735, 305, 25), (765, 285, 12)], [(690, 318, 12), (760, 285, 32), (845, 272, 62), (815, 320, 55), (766, 384, 40), (700, 462, 34), (640, 536, 42), (560, 590, 54), (542, 638, 58), (580, 655, 46), (640, 620, 40), (690, 585, 34)],
             [(690, 530, 16), (750, 508, 36), (812, 474, 56), (858, 495, 56), (845, 545, 38), (800, 582, 10)], [(732, 560, 42), (732, 640, 40), (737, 700, 43), (732, 820, 53), (721, 917, 71)], [(635, 668, 12), (600, 700, 32), (550, 760, 64), (545, 830, 72), (575, 868, 58), (640, 770, 42), (692, 705, 22)], [(775, 655, 24), (830, 672, 46), (860, 715, 57), (845, 775, 38), (800, 820, 13)],
             [(935, 66, 9), (985, 62, 26), (1055, 60, 60), (1085, 90, 68), (1060, 150, 64), (1014, 212, 47), (978, 285, 35), (930, 350, 27), (855, 408, 7)], [(1030, 272, 16), (1065, 245, 29), (1120, 210, 46), (1195, 190, 70), (1265, 205, 92), (1225, 265, 70), (1163, 305, 58), (1088, 400, 47), (1010, 487, 38), (938, 562, 25), (835, 616, 6)],
             [(990, 300, 16), (1040, 345, 38), (1095, 405, 50), (1170, 475, 62), (1250, 545, 80), (1330, 575, 82), (1400, 592, 70), (1470, 620, 50), (1518, 668, 27), (1545, 728, 7)], [(1030, 551, 9), (1075, 568, 31), (1105, 600, 49), (1065, 645, 43), (1065, 690, 14)]]
    TIMES = [(0, .12), (.125, .12), (.25, .08), (.36, .09), (.46, .06), (.54, .06), (.66, .12), (.82, .13), (1., .17), (2., .01)]; LAND = 2.; BLOWS = 0, .25, .5, .75, 1., 1.5, 2.  # the last stroke is there with the last drum: the dot strikes it
    def show(s, b):
        if b >= s.on(s.LAND) - .03: return pic(s.name, 0)
        when = s.own("when", lambda: brush(s.LINES, s.TIMES, rough=.45)); m = painted(when, b, .7); y = grid()[1]; low = s.own("low", lambda: np.minimum(2 * 912 * N.K - np.arange(N.H), N.H - 1).clip(0).astype(int)); m = np.where(y < 912, m, blur(m[low], 14)).astype(F); return mix(pic(s.name, 1), pic(s.name, 0), m)
    def look(s, b):
        h = last(b, *s.BLOWS); im = s.show(b) * (1 + (1.1 if h == s.LAND else .25) * hit(b, h, .2)); return s.lit(im, b) if h < s.LAND else s.lit(im * (1 - part(b, h + .05, .40)) ** F([1.35, 6.5, 7.]), b)  # the moon dies down to an ember
    def ball(s, b):
        x, y, r = s.place(); e = s.entry(); R = 34; pts = [(0., *e)]
        for (a, l), line in zip(s.TIMES[:-1], s.LINES): pts += [(a + .02 + (l - .02) * j / 6, *reach(line, j / 6), R) for j in range(7)]
        if b < 1.5: return along(b, *pts)
        L = s.on(s.LAND); p = pts[-1]; top = 70; t = part(b, 1.5, L - 1.5 - .16); u = part(b, L - .16, .16)  # up over the sign, and down
        if b < L: return mixf(p[1], x, both(t)), mixf(mixf(p[2], top, out(t, 2)), y, u ** 1.8), mixf(R, r, both(t))
        return x, y, r * (1 + .22 * hit(b, L, .2))
    def halo(s, b): return float(b > s.LAND - .01) * (1 - both(part(b, s.LAND + .18, .24)))
    def lit(s, im, b): return mix(im, super().lit(im, b), ramp(910 - grid()[1], 4))  # only on the floor: the moon is brighter than the dot
    def cam(s, b): h = last(b, *s.BLOWS); k = hit(b, h, .26 if h < s.LAND else .4); x, y = quake(b, h, {1.: 22, s.LAND: 38}.get(h, 10), 97); return Cam(1.014 + {0: .07, 1.: .08, s.LAND: .16}.get(h, .03) * k, x, y, 0, *((1066, 800) if h == s.LAND else (950, 480)))


LIST_E = [TooLoud, GameOver, NotMe, Upside, Gone, Loop, LightsOut, Scream, Fall, Sink, Burnt, WhoAmI, HoldOn, LetGo, Lost, Echo, Stuck, Nobody, WhosThere, TooLate, Hush, Record, Storm, Void, FullStop, Konets, Museowo, Ting, Chukou, Geuman, Wan, Kkeut, Jiuming, Tasukete, Tomaranai, Kietakunai, Owari]
