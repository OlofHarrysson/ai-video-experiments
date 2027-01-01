"""Beats 128 to 170: full speed. Something happens on every half beat, and the dot is thrown from picture to picture."""
import engine as N  # N.W, N.H, N.K: the size of the canvas that is being drawn on
from engine import *
from c import keys
from rooms import Room


def last(b, *beats):
    """The beat of the list that came last."""
    return [q for q in beats if q <= b + 1e-6][-1]


def burst(im, z0, z1, cx=960., cy=540., n=14):
    """Zoomed from z0 to z1 while the shutter is open."""
    return sum(move(im, z=z0 * (z1 / z0) ** (i / (n - 1)), cx=cx, cy=cy, edge=cv2.BORDER_REFLECT_101) for i in range(n)) / n


def rays(im, cx, cy, reach=1.6, fade=.86):
    """Light thrown outward from a point, as through haze: the picture drawn out away from (cx, cy). Made small, it is soft anyway."""
    h, w = N.H // 2, N.W // 2; x = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); k = N.K / 2; z = reach ** (1 / 32); f = fade ** (1 / 8)
    for i in range(5):  # doubles the number of copies each time
        m = np.float64([[z, 0, cx * k * (1 - z)], [0, z, cy * k * (1 - z)]]); x = (x + f * cv2.warpAffine(x, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)) / (1 + f); z, f = z * z, f * f
    return cv2.resize(x, (N.W, N.H), interpolation=cv2.INTER_LINEAR)


def quake(b, at, size, seed, fade=.3):
    """Shaking after a blow: x, y."""
    k = hit(b, at, fade) * size; return k * noise(seed, b, 11), k * noise(seed + 50, b, 11)


class Please(Shot):
    """Two hands come in from the sides with the word on their sleeves, clap, and squeeze the red button out at the top."""
    name, at, bloom, glow = "please", (128, 1), .02, .0
    def open(s, b):
        if b < .5: return 1.32 * (1 - into(part(b, 0, .5), 2.2))
        t = b - .5; return .085 * abs(math.sin(t * 13)) * math.exp(-t * 6)  # they spring apart a little
    def hands(s, g):
        if g < .004: return pic(s.name, 0)
        x, y = grid(); two, back = pic(s.name, 2), s.own("yellow", lambda: cv2.resize(pic(s.name, 1)[:, int(750 * N.K):int(1180 * N.K)], (N.W, N.H), interpolation=cv2.INTER_LINEAR))
        l, r = (x + 143 * g) / (1 - .176 * g), (x - 455.6 * g) / (1 - .1579 * g); left = l < 962; src = np.where(left, l, r); on = ramp(l - 962, 1.5) + ramp(963.5 - r, 1.5)
        return mix(back, cv2.remap(two, F(src * N.K - .5), F(y * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), np.clip(on, 0, 1))
    def look(s, b):
        d = .0234  # half a frame in half beats
        g = [s.open(b + .047 * i / 9) for i in range(10)] if .12 < b < .5 else [s.open(b)]
        im = sum(s.hands(q) for q in g) / len(g); return im * (1 + .5 * hit(b, 0, .25) + .9 * hit(b, .5, .3))
    def ball(s, b):
        x, y, r = s.place(); x0, y0, r0 = s.entry()
        if b < .5:
            room = 308 * s.open(b) + 5; q = min(r0, room); k = (r0 - q) / (r0 - r + 1e-6); return mixf(x0, 962, part(b, 0, .25)), mixf(y0, y + 14, clip(k) ** 1.4), max(q, r)
        t = (b - .5) / .36; return x, y - (64 * 4 * t * (1 - t) if t < 1 else 0), r
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def cam(s, b):
        if b < .5: return Cam(1.02 + .05 * hit(b, 0, .25) + .03 * into(part(b, .1, .4)), 0, 0, 0, 960, 560)
        k = hit(b, .5, .3); x, y = quake(b, .5, 12, 41); return Cam(1.005 + .075 * k, x, y, .5 * k * noise(43, b, 9), 960, 620)


class Help(Shot):
    """HELP trodden into the snow; at every drum the camera is torn further up, until the word is a speck in an empty country."""
    name, at, bloom, ride, near = "help_snow", (129, 1.5), .03, False, 9.
    VIEW = [(0, 1.80, 1372, 430), (.5, 1.045, 960, 545), (1., .27, 930, 590)]; WIDE = .27
    def place(s): return BALLS[s.name][:3]
    def view(s, b):
        """How close, and what is at the middle of the screen."""
        i = sum(h <= b + 1e-6 for h, *_ in s.VIEW) - 1; h, z, x, y = s.VIEW[i]; z0, x0, y0 = (3.1, 1640, 395) if i == 0 else s.VIEW[i - 1][1:]; t = out(part(b, h - .01, .34), 3.2); w = (z0 ** -1 - (z0 * (z / z0) ** t) ** -1) / (z0 ** -1 - z ** -1)
        return z0 * (z / z0) ** t * (1 - .035 * part(b, h + .2, .5)), mixf(x0, x, w), mixf(y0, y, w)
    def sheet(s):
        """The snow with its letters, parted into the colour of the light on it and everything finer."""
        def make():
            p = halo_pic(s); ink = np.clip((.24 - p[..., 1]) * 14, 0, 1); ink = np.clip(blur(ink, 6) * 1.6, 0, 1)[..., None]; w = blur(1 - ink[..., 0], 90)[..., None] + 1e-3; low = blur(p * (1 - ink), 90) / w; return low, p / np.maximum(low, .02)
        return s.own("sheet", make)
    def look(s, b):
        z = min(s.view(b)[0], s.view(b + .047)[0]); _, cx, cy = s.view(b + .047); s.ref = z, cx, cy; low, fine = s.sheet(); gx, gy = grid(); X, Y = cx + (gx - 960) / z, cy + (gy - 540) / z
        sky = load(END11 / "output-takes/snow_sky-1.png", N.W, N.H); far = cv2.remap(sky, F((960 + (X - 960) * s.WIDE) * N.K - .5), F((520 + (Y - 540) * s.WIDE) * N.K - .5), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        if z >= 1.0: im = cv2.remap(low * fine, F(X * N.K - .5), F(Y * N.K - .5), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        else:
            k = clip((z - .45) / .55); d = np.minimum(np.minimum(X, 1920 - X), np.minimum(Y, 1080 - Y)); inside = np.clip((d + 200 * k) / (30 + 170 * (1 - k)), 0, 1)[..., None]; inside = inside * inside * (3 - 2 * inside)
            small = s.own("small", lambda: cv2.GaussianBlur(fine, (0, 0), max(.3, .42 / s.WIDE * 1.)));  f = mix(small, fine, clip((z - .3) / .5))
            f = cv2.remap(f, F(X * N.K - .5), F(Y * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); own = cv2.remap(low, F(X * N.K - .5), F(Y * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            im = mix(far, mix(far, own, k) * f, inside)
        return im * (1 + .55 * hit(b, last(b, 0, .5, 1.), .3))
    def cam(s, b): z, x, y = s.view(b); r, cx, cy = getattr(s, "ref", (z, x, y)); return Cam(z / r, (cx - x) * z, (cy - y) * z)
    def ball(s, b):
        z, cx, cy = s.view(b); x, y, r = s.place(); p = 960 + z * (x - cx), 540 + z * (y - cy), max(r * z, 6.5); return s.travel(b, p) if b < s.fly else p
    def halo(s, b): return 1.
    def lit(s, im, b): return im


class Plug(Room):
    """PULL, THE, PLUG as rooms of light, and then the plug is torn out. The dot hops along with the words until it is the lamp in the plug."""
    at, scene, subs = (130.5, 1.5), "plug", 1
    SPOT = [(0, 1786, 676, 27), (.25, 1842, 744, 29), (.5, 1856, 872, 31)]
    def take(s, i): return [0, 1, 2, 11, 12, 13, 22, 23, 24, 25, 26, 36, 38, 39, 40, 41, 42][min(i, 16)]
    def dot(s, b):
        x0, y0, r0 = s.before.seen(s.before.at[1])
        if b >= .98: t = out(part(b, .98, .2)); q = s.seen(1.18); return mixf(1856, q[0], t), mixf(872, q[1], t), mixf(31, q[2], t)
        for h, x, y, r in s.SPOT:
            if b >= h: t = part(b, h, .19); p = (mixf(x0, x, out(t, 2)), mixf(y0, y, t) - 130 * 4 * t * (1 - t), mixf(r0, r, out(t, 2))); x0, y0, r0 = x, y, r
        return p
    def grade(s, x, i):
        b = beat_at(round(frame_at(s.at[0])) + i + .5) - s.at[0]; x = x * (1 + 1.1 * hit(b, last(b, 0, .25, .5, 1.), .22))
        if b < 1.13:
            pl = [s.dot(b + .047 * j / 23 * .5) for j in range(24)]; bx, by, r = pl[12]; gx, gy = grid(); x = x + (.16 / (1 + (np.hypot(gx - bx, gy - by) / (1.5 * r)) ** 2))[..., None] * RED; got = ball_layer(pl, None, 1.05)
            if got: (X0, Y0, X1, Y1), col, cov = got; x[Y0:Y1, X0:X1] = x[Y0:Y1, X0:X1] * (1 - cov[..., None]) + col
        return x


class PullOut(Shot):
    """Outlines in the dark; then the letters are yanked out of the wall, once, and once more."""
    name, at, bloom, glow, edge = "pull_out", (132, 1), .09, .7, cv2.BORDER_CONSTANT
    def look(s, b):
        if b < .17: return np.maximum(pic(s.name, 1) - .004, 0) * (16 - 60 * b)
        if b < .5:
            a = pic(s.name, 0); g = 1 + 2.2 * hit(b, .18, .3); return (mix(a, burst(a, .93, 1.05, 955, 975), .85) if b < .24 else a) * g
        a = pic(s.name, 2); g = 1 + 1.6 * hit(b, .5, .4) + .25 * level("hat", s.now(b)) * (b > .7); f = 1.5 * (1 - np.exp(-a * g / 1.5)); return (burst(f, .84, 1.06, 955, 975) if b < .56 else f) + .35 * hit(b, .5, .5) * rays(np.maximum(a - .25, 0), 955, 560, 1.5)
    def halo(s, b): return both(part(b, .5, .06))
    def ball(s, b):
        if b < .5: x, y, r = BALLS[s.name][:3]; return s.travel(b, (400, 738, 21), 0, .4)
        return mixf(400, 395, both(part(b, .5, .2))), mixf(738, 756, both(part(b, .5, .2))), mixf(21, 12, both(part(b, .5, .3)))
    def cam(s, b):
        if b < .17: return Cam(.845 + .02 * b, 0, 0, 0, 955, 975)
        h = last(b, .17, .5); k = hit(b, h, .35); x, y = quake(b, h, 9 if h < .5 else 16, 44); return Cam(1.01 + (.09 if h < .5 else .11) * k + .03 * part(b, .5, .5), x, y, 0, 955, 975 if h < .5 else 700)


class Cut(Shot):
    """The dot runs along a slanting line and cuts the light in two; what lies below it goes dark and slips."""
    name, at, bloom, glow, fly = "cut", (133, 1.75), .09, .8, .42
    A, B = (70., 1028.), (1866., 133.)
    def front(s, b): return part(b, .5, .20)
    def along(s):
        def make(): x, y = grid(); (x0, y0), (x1, y1) = s.A, s.B; l = math.hypot(x1 - x0, y1 - y0); return ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / l / l, ((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / l  # 0..1 along the cut, pixels above it
        return s.own("along", make)
    def look(s, b):
        half, lit, dark = pic(s.name, 0), pic(s.name, 1), pic(s.name, 2); u, d = s.along(); f = s.front(b); up = ramp(-d, 2.) if False else ramp(-d, 2.)
        if b < .5: return lit * (1 + .9 * hit(b, 0, .35))
        q = np.clip((1.45 * f - u) / .45, 0, 1); gone = q * q * (3 - 2 * q); low = half; n = (-.4460, -.8950)
        if b > .74: low = mix(half, lit, .85) if .80 < b < .86 else half * (1 + 1.2 * (1.13 < b < 1.18))
        top = half * (1 + .7 * hit(b, .7, .3) + .5 * hit(b, 1., .3))
        if b > 1.45: top = top if 1.55 < b < 1.60 else dark  # and then the rest as well
        open_ = 13 * out(part(b, 1., .12)) + 5 * hit(b, 1., .25) * math.cos((b - 1) * 40) if b >= 1. else 0.
        if open_ > .2:
            a = warp(top, np.float64([[1, 0, n[0] * open_ * .5], [0, 1, n[1] * open_ * .5]]), cv2.BORDER_REPLICATE); c = warp(low, np.float64([[1, 0, -n[0] * open_], [0, 1, -n[1] * open_]]), cv2.BORDER_REPLICATE); im = a * ramp(open_ * .5 - d, 2)[..., None] + c * ramp(d + open_, 2)[..., None]
        else: im = mix(low, top, up)
        if f < 1: im = mix(lit, im, np.maximum(gone, up * (u < f)))
        edge = np.exp(-(d / (3.5 + 16 * hit(b, .5, .5))) ** 2) * (u < f) * hit(b, .55 + 0 * f, .55) * 5.; return im + edge[..., None] * np.float32([.75, 1., 1.])
    def halo(s, b): return both(part(b, .96, .04))
    def ball(s, b):
        x, y, r = s.place(); (x0, y0), (x1, y1) = s.A, s.B
        if b < .5: return s.travel(b, (x0 - 40, y0 + 22, 30), 0, .46)
        f = (b - .5) / .20
        if f < 1: return mixf(x0 - 40, x1 + 30, f), mixf(y0 + 22, y1 - 15, f), 30
        t = part(b, .70, .30)
        if t < 1: return mixf(x1 + 30, x, t), mixf(y1 - 15, y, t * t), mixf(30, r, t)
        t = b - 1.; h = 62 * 4 * (t / .3) * (1 - t / .3) if t < .3 else 15 * 4 * ((t - .3) / .15) * (1 - (t - .3) / .15) if t < .45 else 0; return x, y - h, r
    def cam(s, b):
        h = last(b, 0, .5, 1., 1.5); k = hit(b, h, .3); x, y = quake(b, h, {0: 4, .5: 8, 1.: 17, 1.5: 3}[h], 45); return Cam(1.008 + .045 * k, x, y, (-.5 if h == 1. else 0) * k)


class Burn(Shot):
    """The words burn themselves through blue paper, one line on every drum."""
    name, at, bloom, near = "burn", (134.75, 2.25), .07, 3.
    def line_(s, b, start, long): t = part(b, start, long); return 4 + 20 * t ** .8
    def look(s, b):
        x, y = grid(); pos = [s.line_(b, .0, .9), s.line_(b, .25, .9), s.line_(b, .75, 1.)]; hard, wide = [], []
        for soft, w in ((26, hard), (330, wide)): a, c = ramp(y - 346, soft), ramp(y - 662, soft); w += [a, (1 - a) * c, (1 - a) * (1 - c)]
        im = 0.
        for p, h, w in zip(pos, hard, wide):  # every line has its own time; the light around them flows together
            p = min(p, 23.999); q = mix(between(s.name, math.floor(p)), between(s.name, math.floor(p) + 1), p - math.floor(p)) if p < 23.9 else pic(s.name, 0); low = blur(q, 48); im = im + low * w[..., None] + (q - low) * h[..., None]
        fire = np.clip((im[..., 0] - 1.15 * im[..., 2] - .12) * 3, 0, 1)[..., None]; hot = im * fire; n = .5 + .5 * noise(46, b, 13); g = .1 + .3 * n + .55 * hit(b, last(b, 0, .25, .75, 1.25, 1.75), .4) + 1.2 * into(part(b, 1.7, .6))
        flick = s.own("flick", lambda: [blur(np.random.default_rng(q).random((N.H, N.W)).astype(F), 40) for q in (1, 2, 3)]); w = [max(0., math.sin(b * 21 + q * 2.1)) for q in range(3)]; f = sum(a * k for a, k in zip(flick, w)) / sum(w); f = np.clip((f - .5) * 26 + .5, 0, 1)[..., None]
        im = im * (1 - .25 * fire * (1 - f)) + hot * (g + .5 * f) * F([.35, 1.15, .2]); ray = rays(hot * F([1., .9, .2]), 960, -260, 1.5 + .4 * part(b, 1.7, .5), .8); return im * (1 - .35 * np.minimum(ray[..., :1], 1)) + (.34 + .3 * n + .6 * into(part(b, 1.7, .6))) * ray + s.sparks(b)
    def sparks(s, b):
        """Burning flakes that rise out of the lines."""
        lay = np.zeros((N.H, N.W, 3), F); r = np.random.default_rng(7)
        for i in range(190):
            t0, row = r.uniform(.1, 2.1), r.integers(0, 3); x0 = r.uniform(*((360, 1560), (500, 1380), (80, 1780))[row]); y0 = (230, 560, 900)[row] + r.uniform(-90, 90); vx, vy, sw, ph, size, life = r.uniform(-130, 130), r.uniform(-950, -380), r.uniform(10, 46), r.uniform(0, 6), r.uniform(1.2, 3.6), r.uniform(.3, .8)
            t = b - t0 - (0, .2, .7)[row]
            if not 0 < t < life: continue
            p = lambda q: (x0 + vx * q + sw * math.sin(ph + q * 9), y0 + vy * q * (1 - .25 * q)); a, c = p(t), p(t + .045); k = (1 - t / life) ** .6 * 3.2
            cv2.line(lay, tuple(int(v * N.K * 16) for v in a), tuple(int(v * N.K * 16) for v in c), (k, k * .42, k * .05), max(1, int(size * N.K)), cv2.LINE_AA, 4)
        return blur(lay, 1.) + .5 * blur(lay, 7)
    def halo(s, b): return both(part(b, .2, .2))
    def cam(s, b):
        h = last(b, 0, .25, .75, 1.25, 1.75); k = hit(b, h, .35); cy = {0: 180, .25: 500, .75: 820}.get(h, 540); x, y = quake(b, h, 6, 47); return Cam(1.01 + .05 * k + .03 * into(part(b, 1.25, 1.)), x, y, 0, 960, cy)


class Screen(Shot):
    """The dot flies into the glass, the glass cracks and breaks, and the dot comes through the hole towards us."""
    name, at, bloom, glow, near = "screen", (137, 1), .07, .5, 2.4
    def look(s, b):
        if b < .25: return pic(s.name, 1) * (1 + .7 * hit(b, 0, .25))
        if b < .5: return pic(s.name, 2) * (1 + 1.1 * hit(b, .25, .3))
        if b < .6: return pic(s.name, 0) * (1 + .9 * hit(b, .5, .3))
        return pic(s.name, 3) * (1 + .5 * hit(b, .6, .3))
    def halo(s, b): return 1. if .5 <= b < .6 else 0.
    def ball(s, b):
        x, y, r = s.place(); x0, y0, r0 = s.entry()
        if b < .25: t = (b / .25) ** 1.25; return mixf(x0, x, t), mixf(y0, y, t) - 170 * 4 * t * (1 - t), mixf(r0 * 1.5, r, t)
        if b < .55: return x, y, r
        t = (b - .55) / .45; return mixf(x, 905, both(t)), mixf(y, 575, both(t)), r * (268 / r) ** (t ** 1.15)
    def cam(s, b):
        if b < .25: return Cam(1.01 + .04 * hit(b, 0, .25))
        if b < .6: h = last(b, .25, .5); k = hit(b, h, .3); x, y = quake(b, h, 20, 51); return Cam(1.012 + .05 * k, x, y, 0, 940, 545)
        t = (b - .6) / .4; return Cam(.90 + .42 * t ** .8 + .12 * t ** 3, 0, 0, 2.6 * t, 915, 555)


class Tape(Shot):
    """A ribbon across the track. The dot rolls into it, stretches it, and it tears."""
    name, at, bloom, glow, bow = "tape", (138, 1), .025, .0, .0
    PLACE = 473., 690., 291.
    def place(s): return s.PLACE
    def cut(s):
        """The ball without the ribbon over it: its clean right half, twice."""
        def make():
            x, y, r = s.PLACE; n = int(r * 1.25 * N.K); a = still(s.name); k = r * 1.25 / n; gy, gx = np.mgrid[0:2 * n, 0:2 * n].astype(F) + .5; u, v = (gx - n) * k, (gy - n) * k; u = np.abs(u); d = np.hypot(u, v); q = np.minimum(1, .965 * r / np.maximum(d, 1)); v = np.minimum(v * q, 205 + .2 * u); u = u * q
            return cv2.remap(a, F((x + u) * N.K - .5), F((y + v) * N.K - .5), cv2.INTER_LINEAR), float(r * N.K) / 1.
        return s.own("ballcut", make)
    def shade(s):
        """Its shadow on the track, as a factor for each colour: where the ball hides it, it goes on."""
        def make():
            q = np.clip(still(s.name) / (pic(s.name, 0) + .002), 0, 1); m = poly([(700, 960), (790, 860), (800, 830), (1030, 870), (1040, 950), (900, 1040), (700, 1040)], 24); own = 1 - (1 - q) * m[..., None]
            x, y = grid(); a = math.radians(-7); u, v = (x - 760) * math.cos(a) + (y - 925) * math.sin(a), -(x - 760) * math.sin(a) + (y - 925) * math.cos(a); e = ramp((np.hypot(u / 262, v / 76) - 1) * 76, 10) * ramp(x - 800, 60); dark = np.median(q[int(915 * N.K):int(935 * N.K), int(860 * N.K):int(950 * N.K)].reshape(-1, 3), 0); return np.minimum(own, 1 - e[..., None] * (1 - dark))
        return s.own("shade", make)
    def look(s, b):
        if b < .30: im = pic(s.name, 1) * (1 + .35 * hit(b, 0, .25))
        elif b < .40: im = between("tape", 1 if b < .35 else 2)
        elif b < .74: return still(s.name) * (1 + .25 * hit(b, .5, .3))
        else: im = pic(s.name, 2) * (1 + .3 * hit(b, .74, .3))
        x, y, r = s.ball(b); x0, y0, r0 = s.PLACE; z = r / r0; return im * warp(s.shade(), np.float64([[z, 0, x - z * x0], [0, z, y - z * y0]]), cv2.BORDER_REPLICATE)
    def dim(s, b): return 0. if .40 <= b < .74 else 1.
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def ball(s, b):
        x, y, r = s.PLACE; x0, y0, r0 = s.entry()
        if b < .40: t = part(b, 0, .40) ** .9; return mixf(x0, x, t), mixf(y0, y, t), mixf(r0, r, t)
        if b < .74: return x, y, r
        t = (b - .74) / .26; return x - 330 * t, y + 120 * t, r * (1 + .12 * t)
    def cam(s, b):
        h = last(b, 0, .36, .5, .74); k = hit(b, h, .28); x, y = quake(b, h, {0: 0, .36: 10, .5: 12, .74: 20}[h], 52); pull = part(b, .36, .38); return Cam(1.012 + .05 * k + .035 * pull, x + 8 * pull, y, (-1.1 if h == .74 else 0) * k, 473, 690)


class Answer(Shot):
    """A small case opens, and the light in it throws the words against the wall."""
    name, at, bloom, glow, near = "answer", (139, 1), .10, .5, 2.
    def power(s, b):  # 0 shut, 1 a hand's width, 2 open
        for h, v in ((.94, 0), (.57, 2), (.47, 1), (.16, 2), (.06, 1), (-1, 0)):
            if b >= h: return v
    def look(s, b):
        v = s.power(b); g = 1 + 1.1 * hit(b, last(b, .0, .16, .57), .4) * (v == 2)
        if v == 0: return pic(s.name, 1) * 2.2
        im = pic(s.name, 2 if v == 1 else 0); ray = s.own(("ray", v), lambda: rays(np.maximum(im - .12, 0) * ramp(grid()[1] - 840, 90)[..., None], 955, 872, 1.9, .9))
        air = s.own(("air", v), lambda: (.16 + .84 * np.clip(blur(luma(im), 3) * 3.2, 0, 1))[..., None])  # before the letters there is only a little haze
        if v == 1: return im * (1.5 if b < .2 else 1.) + .35 * ray * air
        return im * F([1, g ** .25, 1]) * g ** .5 + ray * air * (.22 + .75 * hit(b, last(b, .16, .57), .55))
    def halo(s, b): return 0.
    def dim(s, b): return .8 + .6 * hit(b, last(b, 0, .5), .3)
    def ball(s, b): x, y, r = s.place(); return s.travel(b, (x, y, 12), 0, .16)
    def cam(s, b):
        h = last(b, 0, .16, .57); k = hit(b, h, .35); x, y = quake(b, h, 0 if h == 0 else 11, 53); return Cam(1.006 + .055 * k, x, y, 0, 955, 760)


class Smear(Shot):
    """A thumb rubs a face out: three strokes, one on every half beat."""
    name, at, bloom, glow, flat = "smear", (140, 2), .015, .0, True
    LONG = .21
    EYE = [(0, 515), (100, 448), (200, 399), (325, 328), (480, 251), (650, 198), (800, 165), (950, 152), (1100, 165), (1240, 195), (1355, 232), (1515, 315), (1615, 375), (1750, 440), (1920, 515), (1920, 620), (1800, 690), (1700, 745), (1590, 795), (1470, 850), (1380, 885), (1280, 908), (1130, 935), (960, 946), (760, 930), (560, 890), (385, 832), (255, 775), (165, 725), (80, 670), (0, 608)]
    THUMB = {2: [(966, 575), (972, 530), (1000, 508), (1060, 497), (1230, 495), (1350, 480), (1500, 455), (1700, 405), (2000, 360), (2000, 640), (1800, 686), (1700, 690), (1500, 735), (1320, 758), (1200, 755), (1080, 715), (1000, 662), (975, 620)],
             3: [(78, 560), (88, 520), (110, 500), (160, 487), (400, 490), (500, 482), (620, 488), (900, 498), (1300, 505), (1920, 515), (1920, 610), (1500, 640), (1100, 640), (830, 645), (640, 680), (470, 720), (350, 735), (250, 725), (150, 690), (92, 622)]}
    def stroke(s, old, new, t):
        """The moment when the stroke has got as far as t: new is behind the thumb, old is before it."""
        if (old, new) == (2, 0): tip, src, dx, edge = 968 + 212 * t, 2, 212 * t, 1190 - 1290 * t
        else: a, c = ((1755, 968), (1180, 80))[new == 3]; tip = a + (c - a) * t; src, dx, edge = new, tip - c, tip + 40
        x, y = grid(); im = mix(pic(s.name, old), pic(s.name, new), ramp(edge - x, 90)); layer, m = s.own(("thumb", src), lambda: (pic(s.name, src), poly(s.THUMB[src], 4)))
        move_ = np.float64([[1, 0, dx], [0, 1, 0]]); k = warp(m, move_, cv2.BORDER_CONSTANT) * s.own("eye", lambda: poly(s.EYE, 2)); return mix(im, warp(layer, move_, cv2.BORDER_REPLICATE), k)
    def look(s, b):
        h, old, new = [q for q in ((-1, 1, 1), (.5, 1, 2), (1., 2, 0), (1.5, 0, 3)) if q[0] <= b + 1e-6][-1]; t = (b - h) / s.LONG; f = lambda q: 1 - (1 - clip(q)) ** 1.5
        im = pic(s.name, new) if t >= 1 or h < 0 else sum(s.stroke(old, new, f(t + .047 / s.LONG * i / 9)) for i in range(10)) / 10
        return im * (1 + .35 * hit(b, last(b, 0, .5, 1., 1.5), .25))
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def ball(s, b):
        x, y, r = s.place(); a, c = (640, 548, r), (-92, 590, r)
        if b < .5: return s.travel(b, (x, y, r), 0, .30)
        if b < 1.: return s.travel(b, a, .5, .22, (x, y, r))
        if b < 1.5: return s.travel(b, (x, y, r), 1., .22, a)
        t = part(b, 1.5, .25); return mixf(x, c[0], t), mixf(y, c[1], both(t)), r
    def cam(s, b):
        h = last(b, 0, .5, 1., 1.5); k = hit(b, h, .3); d = {0: 0, .5: -1, 1.: 1, 1.5: -1}[h]; j = part(b, .1, .3); return Cam(1.016 + .035 * k, 26 * d * k + 2.5 * noise(54, b, 11) * j, 2 * noise(55, b, 11) * j, -.8 * d * k)


class Enough(Shot):
    """Glass letters fill up to the brim with every drum, run over, and flood the floor. The dot floats on top until it is washed away."""
    name, at, bloom, glow, near = "enough", (142, 2), .10, .55, 3.
    TOP = [(40, 192), (250, 196), (420, 218), (620, 242), (890, 268), (1180, 292), (1440, 316), (1760, 326), (1920, 340)]; LOW = [(0, 372), (90, 398), (220, 452), (420, 512), (580, 602), (860, 716), (1070, 824), (1330, 912), (1600, 992), (1920, 1060)]
    def full(s, b):
        f = 0.
        for h, v in ((.02, .45), (.5, .82), (.90, 1.03)):
            if b >= h: t = b - h; f = f + (v - f) * (1 - math.exp(-t * 11) * math.cos(t * 15))
        return f
    def edges(s):
        def make(): x, y = grid(); q = x[0]; return F(np.interp(q, *zip(*s.TOP)))[None], F(np.interp(q, *zip(*s.LOW)))[None]
        return s.own("edges", make)
    def level(s, b):
        top, low = s.edges(); x = grid()[0][0][None]; sl = sum(math.exp(-(b - h) * 4) for h in (.02, .5, .90) if b >= h); return low + s.full(b) * (top - low) + sl * 7 * np.sin(x * .021 + b * 23) + 2 * np.sin(x * .05 - b * 17)
    def look(s, b):
        if b < 1.04:
            empty, brim = pic(s.name, 1), pic(s.name, 3); x, y = grid(); top, low = s.edges(); lv = s.level(b); glass = s.own("glass", lambda: np.clip((brim - empty).max(2) * 5, 0, 1)); f = clip(s.full(b))
            wet = ramp(lv - y, 3) * (y < low + 12) + f * np.clip((y - low - 12) / 40, 0, 1); im = mix(empty, brim, wet.astype(F)); line_ = np.exp(-((y - lv) / 4.) ** 2) * glass * (y < low); im = im + (line_ * (f < .99) * 1.6)[..., None] * F([.75, 1., .15])
            return (im + s.bubbles(b, lv[0], low[0]) * (glass * (y < low) * (y > lv))[..., None]) * (1 + .5 * hit(b, last(b, 0, .5, 1.), .3))
        p = keys(b, (1.04, 0), (1.5, 8), (1.84, 16), (3, 16)); i = math.floor(p); im = mix(between(s.name, i), between(s.name, i + 1), p - i) if p > 0 else pic(s.name, 3)
        if b > 1.5:  # waves run over the floor
            x, y = grid(); _, low = s.edges(); d = np.clip((y - low - 20) / 120, 0, 1) * part(b, 1.5, .2); u, v = 9 * d * np.sin(y * .05 + x * .012 - b * 26), 7 * d * np.sin(x * .016 + y * .03 + b * 31); im = cv2.remap(im, F((x + u) * N.K - .5), F((y + v) * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return im * (1 + .55 * hit(b, last(b, 1., 1.5), .35))
    def bubbles(s, b, lv, low):
        lay, r = np.zeros((N.H, N.W, 3), F), np.random.default_rng(9)
        for i in range(150):
            x = r.uniform(40, 1800); q = int(clip(x * N.K, 0, N.W - 1)); top, bot = lv[q], low[q]; t = (r.uniform(0, 1) + b * r.uniform(.7, 1.6)) % 1; y = bot + (top - bot) * t; cv2.circle(lay, (int(x * N.K * 16 + 40 * math.sin(t * 20 + i)), int(y * N.K * 16)), int(r.uniform(2.2, 6.5) * (.5 + x / 1900) * N.K * 16), (.35, .6, .05), max(1, int(1.6 * N.K)), cv2.LINE_AA, 4)
        return lay
    def halo(s, b): return 0.
    def ball(s, b):
        x, r = 1338, 23; lv = lambda q: float(s.level(q)[0, int(x * N.K)]) if q < 1.04 else 322.
        if b < 1.04: p = (x + 5 * math.sin(b * 9), min(892., lv(b) + 6), r); return s.travel(b, p, 0, .34) if b < .34 else p
        if b < 1.40: t = b - 1.04; return x + 5 * math.sin(b * 9), 326 + 4 * math.sin(t * 20) - 10 * t, r
        t = part(b, 1.40, .34); q = mixf(x, 1180, t), 322 + (905 - 322) * t * t - 60 * 4 * t * (1 - t) * .5, mixf(r, 30, t)
        return q if t < 1 else (1180 - 90 * (b - 1.74), 905 + 9 * math.sin((b - 1.74) * 19), 30)
    def cam(s, b):
        h = last(b, 0, .5, 1., 1.5); k = hit(b, h, .35); x, y = quake(b, h, 5 if h < 1. else 10, 56); return Cam(1.01 + .045 * k, x, y, 0, 1180, 600)


class Sleep(Shot):
    """Two fingers pull a tired eye open. The dot is its iris, and we fall into it."""
    name, at, bloom, flat = "sleep", (144, 2), .02, True
    LID = {0: None, 1: None, 3: (566, 672), 4: (551, 690), 5: (512, 706), 8: (302, 787)}
    def state(s, b):
        for h, i in ((1.09, 8), (1., 5), (.59, 4), (.5, 3), (.3, 0), (.2, 1), (-1, 0)):
            if b >= h: return i
    def iris(s, b):
        """x, y, r of the iris and the size of its pupil."""
        x, y, r = BALLS[s.name][:3]; gx = keys(b, (0, 0), (.58, 0), (.64, 105), (.84, 105), (.90, -95), (1.04, -95), (1.10, 0), (9, 0)); p = 62 if b < 1.05 else 30 + 24 * (1 - math.exp(-(b - 1.05) * 6)) + 6 * math.sin(b * 60) * hit(b, 1.05, .6); return x + gx, y + (52 if b < 1. else 0), r, p
    def look(s, b):
        i = s.state(b); im = pic(s.name, {0: 1, 4: 2, 8: 3}[i]) if i in (0, 4, 8) else between(s.name, i); x, y, r, p = s.iris(b); gx, gy = grid(); d = np.hypot(gx - x, gy - y)
        if s.LID[i] is None:  # it glows through the closed lid
            skin = poly([(150, 640), (420, 420), (700, 330), (960, 310), (1240, 345), (1560, 470), (1740, 640), (1300, 700), (940, 712), (500, 690)], 60); k = np.exp(-(d / (.80 * r)) ** 4) * skin * (.5 + .5 * hit(b, last(b, 0, .25), .5)) * both(part(b, .10, .2)); im = im * (1 - np.minimum(1, 1.9 * k))[..., None] + (luma(im) ** 1.25 * k)[..., None] * RED * 4.2
        else:
            a, c = s.LID[i]; q = ((gx - 940) / 235) ** 2; bow = (4, 8) if i < 8 else (36, 18); inside = ramp(a - 16 * (i < 8) + bow[0] * q - gy, 5) * ramp(gy - (c + 6 - bow[1] * q), 5); on = ramp(d - r, 1.6) * inside; veil = np.clip((luma(im) - .09) / .27, 0, 1.05); im = im * (1 - on[..., None]) + (on * veil)[..., None] * RED; im = im * (1 - (ramp(d - p, 1.6) * inside)[..., None])
        return im * (1 + .30 * hit(b, last(b, 0, .5, 1.), .3))
    def ball(s, b): x, y, r, _ = s.iris(b); return x, y, r
    def dim(s, b): return 0.
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def cam(s, b):
        h = last(b, 0, .25, .5, 1.); k = hit(b, h, .3); x, y = quake(b, h, {0: 5, .25: 5, .5: 12, 1.: 20}[h], 57); z = 1.01 + .05 * k
        if b > 1.5: z = z * math.exp(5.2 * ((b - 1.5) / .5) ** 1.9)
        bx, by, _, _ = s.iris(b); return Cam(z, x, y, 9 * max(0, b - 1.5) ** 2 * 4, bx, by)
    def seen(s, b): return (1242, -60, 15) if b >= 1.99 else super().seen(b)


LIST_D = [Please, Help, Plug, PullOut, Cut, Burn, Screen, Tape, Answer, Smear, Enough, Sleep]
