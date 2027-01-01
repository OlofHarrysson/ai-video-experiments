"""Beats 170 to 192: the fit. Two and then four pictures in every beat. Each of them has one hard move, and the dot is thrown from one to the next."""
import engine as N  # N.W, N.H, N.K: the size of the canvas that is being drawn on
from engine import *
from c import keys
from d import burst, last, quake, rays, under
from rooms import Room

OPEN = .047  # how long the shutter is open, in beats


def along(b, *points):
    """Straight from place to place: (beat, x, y, r)."""
    return tuple(keys(b, *[(p[0], p[i]) for p in points]) for i in (1, 2, 3))


def spread(b, n, make):
    """The mean of n pictures while the shutter is open: make(beat)."""
    return sum(make(b + OPEN * i / (n - 1)) for i in range(n)) / n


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


def reach(line, t):
    """The point at t (0..1) of a stroke."""
    p = np.float64(line); u = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; return float(np.interp(t * u[-1], u, p[:, 0])), float(np.interp(t * u[-1], u, p[:, 1]))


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
        return burst(pic(s.name, 1), .95, 1.06, 956, 543, 12) if t < .09 else burst(pic(s.name, 0), 1.05, 1., 956, 543, 10) if t < .18 else pic(s.name, 0)
    def ball(s, b): x, y, r = s.travel(b, s.place()); k = math.exp(-(b - last(b, 0, .25)) / .07); return x, y, r * (1 + 3.2 * k * (b > .01))


class GameOver(Quick):
    """Letters of glass bricks. The dot goes through the R like a ball through a wall."""
    name, at, hits, to, punch, shake = "game_over", (170.5, .5), (0, .25), (1300, 560), .05, 22
    def show(s, b):
        if b < .13: return pic(s.name, 1)
        if b < .23: return mix(pic(s.name, 0), burst(pic(s.name, 0), 1., 1.03, 1400, 560, 8), s.own("right", lambda: ramp(1180 - grid()[0], 160)))
        z = 1 + 1.1 * (b - .25) ** .8; return mix(pic(s.name, 2), burst(pic(s.name, 2), z, z * 1.045, 930, 660, 14), s.own("more", lambda: ramp(960 - grid()[0], 120)))
    def ball(s, b): e = s.entry(); x, y, r = s.place(); return along(b, (0, *e), (.10, 1420, 470, 36), (.17, 1660, 560, 40), (.27, x, y, r), (.37, x + 50, y - 60, r), (.5, x + 90, y, r))
    def halo(s, b): return 0.


class NotMe(Quick):
    """ME is small. What it throws on the wall is not."""
    name, at, hits, to, punch, shake, near = "me_shadow", (171, .5), (0, .25), (1500, 800), .05, 20, 2.6
    FROM = 1837, 613
    def parts(s):
        def make():
            a = pic(s.name, 1); x, y = grid(); wall = ramp(y - (925 - .19 * x), 4) * (1 - poly([(1080, 690), (1290, 660), (1920, 660), (1920, 1080), (1080, 1080)], 10)); hole = poly([(1060, 770), (1130, 395), (1330, 400), (1890, 510), (1890, 650), (1420, 700), (1290, 690), (1200, 740)], 24); clean = fill(a, hole, wall); dark = 1 - np.clip(pic(s.name, 0) / np.maximum(clean, .003), 0, 1)
            return clean, dark, poly([(1272, 1000), (1352, 690), (1790, 692), (1748, 990)], 3)[..., None]
        return s.own("parts", make)
    def size(s, b): return keys(b, (0, .40), (.07, .46), (.16, .72), (.25, 1.08), (.33, .98), (.4, 1.))
    def show(s, b):
        if b > .40: return pic(s.name, 0)
        clean, dark, me = s.parts(); return mix(clean * (1 - spread(b, 22, lambda t: move(dark, z=s.size(t), cx=s.FROM[0], cy=s.FROM[1]))), pic(s.name, 1), me[..., 0])


class Upside(Quick):
    """UPSIDE over DOWN, and the whole picture turns over. The dot is the hinge."""
    name, at, hits, to, punch, shake, near = "upside", (171.5, .5), (0, .27), (960, 570), .05, 16, 2.
    def turned(s, a):
        """The picture turned by a degrees round the line y = 570."""
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); q = lambda x, y: (960 + (x - 960) / (1 + (y - 570) * n / 1900), 570 + (y - 570) * c / (1 + (y - 570) * n / 1900)); return stand(pic(s.name, 0), [q(0, 0), q(1920, 0), q(1920, 1080), q(0, 1080)])
    def show(s, b): a = lambda t: keys(t, (0, 0), (.07, 0), (.26, 166), (.33, 193), (.43, 180)); return s.turned(a(b)) if a(b) == a(b + OPEN) else spread(b, 16, lambda t: s.turned(a(t)))


class Gone(Quick):
    """Letters of sand, and a wind."""
    name, at, hits, to, punch, shake = "gone", (172, .5), (0, .25), (700, 560), .05, 8
    def show(s, b): p = keys(b, (0, 0), (.09, 2), (.18, 6), (.27, 10.5), (.37, 13), (.46, 16)); return mix(between(s.name, math.floor(p)), between(s.name, math.floor(p) + 1), p % 1)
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
    """Letters that go up and down like the lamps of a loudness meter."""
    name, at, hits, to, punch, shake = "scream", (173.5, .5), (0, .25), (960, 900), .05, 20
    LETTERS = (0, 360), (360, 616), (616, 889), (889, 1138), (1138, 1488), (1488, 1920)
    def tall(s, i, b): u = part(b, .025 * i - .02, .15); return mixf(.10, 1, over(u, 4.2)) + (.34, -.3, .22, .8, -.22, .3)[i] * hit(b, .25, .26) * (1 if b > .24 else 0)
    def show(s, b):
        x, y = grid(); who = s.own("who", lambda: np.digitize(x[0], [q for _, q in s.LETTERS[:-1]]))
        def one(t): k = F([max(.05, s.tall(i, t)) for i in range(6)])[who][None]; return cv2.remap(pic(s.name, 0), F(x * N.K - .5), F((921 + (y - 921) / k) * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        return spread(b, 48 if b < .1 else 12, one)
    def ball(s, b): x, y, r = s.place(); top = 921 - 814 * max(.05, s.tall(2, b)) - 40; q = s.travel(b, (x, min(top, 880), r), 0, .1); return q[0], q[1] - 120 * math.sin(math.pi * part(b, .25, .24)), q[2]
    def halo(s, b): return 0.


class Fall(Quick):
    """Down a shaft, letter after letter, into the dot."""
    name, at, near = "fall", (174, .5), 2.
    def show(s, b): return pic(s.name, 0) * (1 + .5 * hit(b, 0, .15))
    def cam(s, b): t = part(b, 0, .5) ** 1.5; k = both(part(b, 0, .42)); x, y = quake(b, 0, 10, 91); return Cam(math.exp(2.3 * t), -441 * k + x, -151 * k + y, -38 * t, 1401, 691)


class Sink(Quick):
    """Letters of glass go down in the sea."""
    name, at, hits, shake, near = "sink", (174.5, .5), (0, .25), 6, 2.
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
        return pic(s.name, 2) if s.deep(b) >= 1 else spread(b, 8, one)
    def cam(s, b): k = both(part(b, .05, .45)); q = hit(b, last(b, 0, .25), .26); x, y = quake(b, last(b, 0, .25), 8, 92); return Cam(1.012 + .22 * k + .03 * q, x, y - 118 * k, 1.5 * math.sin(b * 12), 960, 540)
    def ball(s, b): x, y, r = s.place(); return s.travel(b, (x, y, r), 0, .3)


class Burnt(Quick):
    """A bulb whose wire is the writing. Too much current: bright, brighter, out."""
    name, at, hits, to, punch, shake, flash, bloom = "burnt", (175, .5), (0, .25), (1150, 560), .05, 14, 0., .10
    def show(s, b):
        d = s.own("light", lambda: np.maximum(pic(s.name, 0) - pic(s.name, 1), 0)); k = 1.5 if b < .13 else .45 if b < .23 else 4.5 if b < .33 else .16 if b < .42 else .05
        im = pic(s.name, 1) + d * k * (F([1, .55, .3]) if k < .3 else 1); return im + rays(d, 1150, 560, 1.7, .9) * 1.4 if k > 4 else im
    def halo(s, b): return both(part(b, .1, .05))


class WhoAmI(Quick):
    """The question is there, the dot of the question mark falls into its place, and for one blow somebody stands in front of it."""
    name, at, hits, to, punch, shake, near = "who_am_i", (175.5, .5), (0, .25), (1340, 620), .07, 12, 2.4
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
    def show(s, b): return pic(s.name, 1) if b < .09 else burst(pic(s.name, 0), .93, 1., 1758, 315, 14) if b < .2 else pic(s.name, 0)


class Stuck(Quick):
    """Two walls slam together on a word."""
    name, at, punch, shake, to, flash = "stuck", (177, .25), .05, 30, (955, 540), .15
    def show(s, b):
        if b > .10: return pic(s.name, 0)
        x = grid()[0]; a = pic(s.name, 1)
        def one(t): d = 175 * part(t, 0, .11); l, r = ramp(x - 604 - d, 5)[..., None], ramp(1318 - d - x, 5)[..., None]; return a * (1 - l - r) + move(a, x=d, edge=cv2.BORDER_REPLICATE) * l + move(a, x=-d, edge=cv2.BORDER_REPLICATE) * r
        return spread(b, 24, one)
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
        disc_, arm = s.own("disc", lambda: (disc(736, 527, 694, 6)[..., None], poly([(-10, 80), (330, 158), (352, 196), (300, 212), (-10, 128)], 3)[..., None])); a = lambda t: keys(t, (0, 0), (.09, 0), (.165, 15), (.26, 95)); x = spread(b, 20, lambda t: move(pic(s.name, 0), turn=a(t), cx=736, cy=527, edge=cv2.BORDER_REPLICATE))
        return mix(pic(s.name, 0), x, disc_ * (1 - arm))


class Storm(Shot):
    """The whole film once more, one picture to a frame, in the order of the rainbow, and all of it goes down the drain around the dot. The dot is the only thing that stands still. In the end the drain is as big as the picture, and that is the O of VOID."""
    at = 178.5, 1.5
    FILM = ("Talks", 9), ("Talks", 9), ("ControlA", 34), ("ControlA", 34), ("Off", 8), ("Answer", 7), ("Break", 3), ("Enough", 15), ("Loop", 4), ("Cut", 6), ("Esc", 7), ("Screen", 7), ("Ctrl", 4), ("Talking", 36), ("Where", 10), ("Out", 11)
    DRUMS, ASIDE = (0, 5, 11), {"Talks": (150, 60, 1), "Talking": (-60, 60, 1)}  # which place of a picture lies under the dot, and how much closer it is
    def old(s, name, k):
        """Frame k of a shot without its dot, in linear light."""
        import shots
        c = next(q for q in shots.LIST if type(q).__name__ == name); f = round(frame_at(c.at[0])) + k; im = c.raw(k, f) if hasattr(c, "raw") else develop(shoot(c, f), c.bloom, grain=0)
        x, y, r = c.seen(beat_at(f + .5) - c.at[0]); m = (disc(x, y, r * 1.35 + 5, 1) > .01).astype(np.uint8); return light(cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA) if m.any() else im)
    def seen(s, b):
        x0, y0, r0 = s.before.seen(s.before.at[1]); t = out(part(b, 0, .34), 2); return mixf(x0, 839, t), mixf(y0, 540, t), mixf(mixf(r0, 58, t), 46, part(b, .9, .6))
    def hole(s, i): return (1.55 + .09 * i) * 52 if i < 12 else (190, 330, 590, 1010)[i - 12]
    def raw(s, i, n):
        x, y, r = s.seen(s.at[1] * (i + .5) / 16); im = s.old(*s.FILM[i]); u, v, near = s.ASIDE.get(s.FILM[i][0], (0, 0, 1)); gx, gy = grid(); dx, dy = gx - x, gy - y; d = np.hypot(dx, dy) + 1e-3; fall = np.exp(-d / 430)
        twist = lambda q: .55 + 5.2 * (q / 15) ** 1.6; h = s.hole(i); hit_ = math.exp(-min(i - q for q in s.DRUMS if q <= i) / 1.1); many = 12 + 2 * i
        def turned(t, rad):
            a = twist(i + .62 * t) * fall + .05 + .012 * i; z = near * (1.16 + .10 * hit_ + (.035 + .006 * i) * t); c, q, k = np.cos(a), np.sin(a), rad / d / z
            return cv2.remap(im, F((x + u + (c * dx + q * dy) * k) * N.K - .5), F((y + v + (c * dy - q * dx) * k) * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        a = sum(turned(t, d) for t in np.linspace(0, 1, many)) / many; ball = ramp(d - h, 3 + .02 * h)[..., None]; seen = luma(a)[d > h]; a = a * clip(.17 * (1 + .7 * hit_) / max(float(seen.mean()) if seen.size else 1., 1e-3), .4, 2.6)
        rim = np.clip(d / h, 0, 1); shine = turned(.5, np.minimum(h * h / d, 2600)) * (.55 * rim ** 9)[..., None]  # the drain is a black ball, and the storm is mirrored in its edge
        a = a * (1 - ball) + shine * ball; red = 1 / (1 + (d / (r * 1.5)) ** 2); a = a + (red * .10)[..., None] * RED; k = ramp(d - r, 1.5)[..., None]; return develop(a * (1 - k) + RED * k, .07, n)


class Void(Room):
    """VOID: the O falls shut, there is the word, and nothing moves; then the O swallows it, until only the dot is left."""
    at, scene = (180, 2), "void2"


class FullStop(Shot):
    """The dot that was left is a sun on the next drum, and the words stand in front of it. That was a stop once more, so the counter on top of them adds one; then the sun is everything there is."""
    name, at, bloom = "full_stop", (182, 2), .07
    STEPS = (0, 560), (.25, 841), (1., 880), (1.5, 1180), (1.75, 2400)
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
    def cam(s, b): h = last(b, *[q for q, _ in s.STEPS]); k = hit(b, h, .25); x, y = quake(b, h, {0: 24, .25: 10, 1.: 16}.get(h, 20), 93); return Cam(1.012 + (.06 if h in (0, 1.) else .03) * k + .03 * b, x, y, 0, 956, 500)


class Konets(Quick):
    """The end, in Russian, with the light behind it."""
    name, at, punch, shake, to, flash = "konets", (184, .25), .09, 20, (960, 700), .5
    def show(s, b): return burst(pic(s.name, 0), 1., 1.10, 960, 700, 12) * 1.3 if b < .13 else pic(s.name, 0)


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
    TAIL = [(640, 560), (600, 720), (740, 830), (960, 870), (1200, 800), (1450, 690), (1690, 490), (1878, 268)]
    def show(s, b):
        who, far = s.own("lines", lambda: strokes([[(480, 40), (560, 90)], [(150, 200), (80, 420)], [(220, 240), (700, 170), (800, 260), (720, 340)], [(300, 420), (600, 360)], [(80, 560), (420, 510), (780, 470)], [(400, 570), (250, 830), (60, 960)], s.TAIL])); h = part(b + OPEN * .7, .06, .13); return mix(pic(s.name, 1), pic(s.name, 0), blur(((who < 6) | (far < h)).astype(F), 10))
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
        return pic(s.name, 1) + np.maximum(pic(s.name, 0) - pic(s.name, 1), 0) * (blur((who < n).astype(F), 8)[..., None] if n < 3 else 1)
    def halo(s, b): return float(b > .09)


class Tasukete(Shot):
    """Help me, in Japanese: a brush of light, faster and faster, and the dot drops into the last stroke."""
    name, at, bloom, glow, near = "tasukete", (186, 1), .06, .5, 2.6
    LINES = [[(175, 235), (120, 560)], [(185, 240), (305, 190), (235, 510)], [(185, 335), (250, 305)], [(170, 455), (235, 425)], [(80, 640), (290, 480)], [(310, 340), (530, 230), (470, 560), (360, 650), (345, 560)], [(450, 110), (400, 350), (290, 600), (150, 780)], [(650, 150), (580, 350), (555, 570), (655, 380)], [(690, 290), (950, 160)], [(870, 40), (810, 430), (720, 620), (590, 750)], [(915, 320), (1180, 190), (1450, 100), (1800, 60)], [(1640, 130), (1330, 200), (1090, 400), (930, 640), (960, 800), (1200, 880), (1520, 860), (1740, 740), (1850, 560)]]
    TIMES = [(-.05, .05), (0, .05), (.03, .04), (.05, .04), (.08, .05), (.11, .08), (.17, .07), (.235, .08), (.31, .05), (.36, .09), (.48, .11), (.60, .20)]
    def on(s, b): return F([part(b, a, l) for a, l in s.TIMES])
    def show(s, b):
        who, far = s.own("lines", lambda: strokes(s.LINES)); y = grid()[1]
        if b > .82: return pic(s.name, 0)
        m = blur((far <= s.on(b + OPEN * .6)[who] * 1.02 - (s.on(b + OPEN * .6)[who] <= 0)).astype(F), 7); low = s.own("floor", lambda: under([(0, 840), (838, 842), (900, 908), (1000, 950), (1100, 968), (1250, 978), (1400, 974), (1600, 942), (1700, 904), (1800, 842), (1920, 840)], 6))
        ink = s.own("ink", lambda: np.clip(luma(pic(s.name, 0)) * 6 - .6, 0, 1)); floor = cv2.GaussianBlur((m * ink * (1 - low)).max(0)[None].repeat(3, 0), (0, 0), 20 * N.K)[1][None]; return mix(pic(s.name, 1), pic(s.name, 0), (m * (1 - low) + floor * low).astype(F))
    def look(s, b): return s.lit(s.show(b) * (1 + .5 * hit(b, last(b, 0, .25, .5, .75), .2)), b)
    def ball(s, b):
        x, y, r = s.place(); e = s.entry()
        if b < .80: h = part(b, .60, .20); p = reach(s.LINES[11], h); q = (1640, 130) if b < .6 else p; k = out(part(b, 0, .12), 2); return mixf(e[0], q[0], k), mixf(e[1], q[1], k), mixf(e[2], 30, k)
        t = part(b, .80, .1); p = s.LINES[11][-1]; return mixf(p[0], x, t), mixf(p[1], y, t) - 150 * t * (1 - t) * 4 * .5, mixf(30, r, t)
    def halo(s, b): return float(b > .9)
    def cam(s, b): h = last(b, 0, .25, .5, .75); k = hit(b, h, .26); x, y = quake(b, h, {0: 10, .25: 14, .5: 18, .75: 24}[h], 94); cx, cy = {0: (420, 420), .25: (720, 400), .5: (1400, 300), .75: (1400, 700)}[h]; return Cam(1.012 + .06 * k, x, y, 0, cx, cy)


class Tomaranai(Shot):
    """It won't stop, in Japanese. The dot jumps from sign to sign and lights them, and the last stroke shoots out of the picture."""
    name, at, bloom, glow, near = "tomaranai", (187, 1), .08, .5, 1.5
    SIGNS = [[(60, 900), (120, 500), (300, 760), (420, 120), (330, 560), (560, 440), (40, 980), (560, 760)], [(700, 400), (880, 320), (640, 530), (900, 420), (820, 260), (800, 560), (700, 740), (920, 640)], [(1040, 260), (980, 420), (950, 520), (1120, 410), (1180, 500), (1040, 640), (880, 720)], [(1170, 280), (1290, 220), (1250, 170), (1190, 390), (1340, 240), (1320, 300), (1260, 440), (1370, 390)], [(1400, 140), (1430, 380), (1490, 240)], [(1530, 160), (1550, 270), (1600, 225), (1920, 65)]]
    HITS = 0, .25, .5, .625, .75, .8
    def show(s, b):
        who, far = s.own("signs", lambda: strokes(s.SIGNS)); d = s.own("light", lambda: np.maximum(pic(s.name, 0) - pic(s.name, 1), 0)); k = F([(b >= h - .02) * (1 + 1.1 * hit(b, h, .25)) for h in s.HITS])[who]; k = np.where(who == 5, k * (far < part(b, .80, .10)), k)
        return pic(s.name, 1) + d * blur(k.astype(F), 9)[..., None]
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
    """I don't want to disappear, in Japanese. It lights up sign by sign; then the dot rolls back through it, and every sign it passes goes out."""
    name, at, bloom, glow, near = "kietakunai", (188, 2), .08, .8, 3.
    SIGNS = [[(200, 260), (100, 420), (180, 560), (120, 760), (400, 360), (480, 200), (620, 310), (350, 620), (560, 560), (560, 760), (240, 780)], [(820, 380), (730, 550), (890, 510), (690, 750), (850, 650), (880, 760), (990, 690)], [(1030, 530), (1110, 420), (1160, 490), (1060, 640), (1030, 760), (1160, 570), (1240, 560), (1160, 690), (1260, 710)], [(1400, 440), (1320, 600), (1390, 740)], [(1450, 540), (1540, 480), (1470, 690), (1610, 540), (1560, 620), (1520, 700), (1610, 700)], [(1670, 560), (1700, 710), (1770, 560), (1800, 650)]]
    ON, OFF, ENDS = (0, .125, .25, .375, .5, .5), (1.72, 1.52, 1.36, 1.24, 1.12, 1.02), [655, 1000, 1275, 1430, 1630]
    def show(s, b):
        who, _ = s.own("signs", lambda: strokes(s.SIGNS)); x, y = grid(); who = s.own("who", lambda: np.where(y > 800, np.digitize(x, s.ENDS), who)); d = s.own("light", lambda: np.maximum(pic(s.name, 0) - pic(s.name, 1), 0)); f = 1 if b < .7 or b > 1 else .35 if int((b - .7) * 10.7) % 2 == 0 and b < .9 else 1
        k = F([0. if b < a - .02 else (1 + 1.1 * hit(b, a, .25)) * f if b < z else .9 * hit(b, z, .12) for a, z in zip(s.ON, s.OFF)]); k = k * F([1, 1.1, 1.3, 2., 2.6, 3.4]); return pic(s.name, 1) + d * blur(k[who].astype(F), 8)[..., None]
    def look(s, b): return s.lit(s.show(b), b)
    def ball(s, b):
        x, y, r = s.place()
        if b < 1.: return s.travel(b, (x, y, r), 0, .5)
        t = part(b, 1., .86); return mixf(x, 90, t ** 1.15), y + 62 * out(part(b, 1., .2), 2), r * (1 + .5 * t)
    def halo(s, b): return both(part(b, .4, .1)) * (1 - part(b, 1., .06))
    def cam(s, b): h = last(b, 0, .25, .5, 1., 1.12, 1.24, 1.36, 1.52, 1.72); k = hit(b, h, .24); x, y = quake(b, h, 8 if h < 1 else 14, 96); cx = {0: 400, .25: 1150, .5: 1600}.get(h, 1000); return Cam(1.014 + (.04 if h < 1 else .03) * k + .05 * part(b, 1, 1), x - 0 * b, y, 0, cx, 600)


class Owari(Shot):
    """The end, in Japanese, on the moon. The dot writes it, stroke by stroke, and is the last one itself."""
    name, at, bloom, glow, near = "owari", (190, 2), .07, .2, 2.
    LINES = [[(690, 45), (830, 130), (700, 230), (540, 350), (560, 440), (640, 450)], [(770, 330), (880, 250), (760, 400), (580, 560), (520, 640), (590, 690)], [(790, 430), (890, 500), (760, 590)], [(735, 590), (715, 900)], [(600, 720), (510, 830), (580, 910)], [(790, 650), (880, 720), (800, 830)], [(980, 70), (1110, 90), (1020, 250), (870, 410)], [(1080, 220), (1280, 190), (1270, 260), (1080, 430), (850, 600)], [(1020, 310), (1120, 430), (1300, 560), (1530, 710)], [(1050, 560), (1120, 610), (1080, 690)]]
    TIMES = [(0, .12), (.125, .12), (.25, .08), (.36, .09), (.46, .06), (.54, .06), (.66, .12), (.82, .13), (1., .17), (1.25, .09)]; LAND = 1.5
    def show(s, b):
        if b > 1.36: return pic(s.name, 0)
        who, far = s.own("lines", lambda: strokes(s.LINES)); h = F([part(b + OPEN * .6, a, l) for a, l in s.TIMES])[who]; m = blur((far <= h * 1.03 - (h <= 0)).astype(F), 7); y = grid()[1]; low = s.own("low", lambda: np.minimum(2 * 912 * N.K - np.arange(N.H), N.H - 1).clip(0).astype(int)); m = np.where(y < 912, m, blur(m[low], 14)).astype(F); return mix(pic(s.name, 1), pic(s.name, 0), m)
    def look(s, b): return s.lit(s.show(b) * (1 + .25 * hit(b, last(b, 0, .25, .5, .75, 1., 1.25, 1.5), .2)), b)
    def ball(s, b):
        x, y, r = s.place(); e = s.entry(); R = 34; pts = [(0., *e)]
        for (a, l), line in zip(s.TIMES, s.LINES): pts += [(a + .02 + (l - .02) * j / 6, *reach(line, j / 6), R) for j in range(7)]
        if b < 1.34: return along(b, *pts)
        t = part(b, 1.36, .14); p = reach(s.LINES[-1], 1); sq = hit(b, s.LAND, .2) if b >= s.LAND else 0; return mixf(p[0], x, t), mixf(p[1], y, t ** 2) - 420 * t * (1 - t), mixf(R, r, t) * (1 + .22 * sq)
    def halo(s, b): return float(b > s.LAND - .01)
    def cam(s, b): h = last(b, 0, .25, .5, .75, 1., 1.25, 1.5); k = hit(b, h, .26 if h < 1.5 else .4); x, y = quake(b, h, 34 if h == 1.5 else 10, 97); return Cam(1.014 + (.14 if h == 1.5 else .035) * k, x, y, 0, *((1066, 800) if h == 1.5 else (950, 480)))


LIST_E = [TooLoud, GameOver, NotMe, Upside, Gone, Loop, LightsOut, Scream, Fall, Sink, Burnt, WhoAmI, HoldOn, LetGo, Lost, Echo, Stuck, Nobody, WhosThere, TooLate, Hush, Record, Storm, Void, FullStop, Konets, Museowo, Ting, Chukou, Geuman, Wan, Kkeut, Jiuming, Tasukete, Tomaranai, Kietakunai, Owari]
