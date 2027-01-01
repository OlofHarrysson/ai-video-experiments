"""Beats 128 to 170: full speed. Something happens on every half beat, and the dot is thrown from picture to picture."""
import engine as N  # N.W, N.H, N.K: the size of the canvas that is being drawn on
from engine import *
from c import keys
from rooms import Room


def last(b, *beats):
    """The beat of the list that came last."""
    return ([beats[0]] + [q for q in beats if q <= b + 1e-6])[-1]


def rays(im, cx, cy, reach=1.6, fade=.86):
    """Light thrown outward from a point, as through haze: the picture drawn out away from (cx, cy). Made small, it is soft anyway."""
    h, w = N.H // 2, N.W // 2; x = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); k = N.K / 2; z = reach ** (1 / 32); f = fade ** (1 / 8)
    for i in range(5):  # doubles the number of copies each time
        m = np.float64([[z, 0, cx * k * (1 - z)], [0, z, cy * k * (1 - z)]]); x = (x + f * cv2.warpAffine(x, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)) / (1 + f); z, f = z * z, f * f
    return cv2.resize(x, (N.W, N.H), interpolation=cv2.INTER_LINEAR)


def quake(b, at, size, seed, fade=.3):
    """Shaking after a blow: x, y."""
    k = hit(b, at, fade) * size; return k * noise(seed, b, 11), k * noise(seed + 50, b, 11)


def under(points, soft=10):
    """Mask of everything below a line through these points (from left to right)."""
    x, y = grid(); return ramp(F(np.interp(x[0], *zip(*points)))[None] - y, soft)


def envelope(a, low=.90, deg=4):
    """The light of a wall or a lit glass without the dark things in front of it: a smooth surface through its brightest places."""
    k = max(1, int(8 * N.K)); q = np.maximum(a[::k, ::k], 1e-4); h, w = q.shape[:2]; v, u = np.mgrid[0:h, 0:w]; u, v = u / (w - 1) * 2 - 1, v / (h - 1) * 2 - 1; base = lambda u, v: np.stack([u ** i * v ** j for i in range(deg + 1) for j in range(deg + 1 - i)], -1); B = base(u, v); out_ = []
    for c in range(3):
        l, keep = np.log(q[..., c]), np.ones((h, w), bool)
        for _ in range(14): f = np.linalg.lstsq(B[keep], l[keep], rcond=None)[0]; keep = l > B @ f + math.log(low)
        out_.append(B @ f)
    return np.exp(np.minimum(cv2.resize(np.stack(out_, 2).astype(F), (N.W, N.H), interpolation=cv2.INTER_CUBIC), 1.5))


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
        n = int(clip(abs(s.open(b + .047) - s.open(b)) * 308 / 2, 1, 48)) if b < .5 else 1; g = [s.open(b + .047 * i / max(1, n - 1)) for i in range(n)]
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
    """PULL THE PLUG. The words burn and the plug is in the wall; it is torn out, and the lamp in it is the only light there is; and there are the words again, and the plug lies on the floor. The dot is that lamp."""
    at, scene = (130.5, 1.5), "plug2"
    def grade(s, x, i):
        if i > 1: return x
        e = s.before.seen(s.before.at[1]); b = beat_at(round(frame_at(s.at[0])) + i + .5) - s.at[0]; lamp = json.loads((END11 / "ball-rooms.json").read_text())[s.scene]["2"]
        def fly(b): t = part(b, 0, .19); return mixf(e[0], lamp[0], t), mixf(e[1], lamp[1], t) - 420 * t * (1 - t), mixf(e[2], lamp[2], out(t, 2))
        pl = [fly(b + .047 * j / 95) for j in range(96)]; bx, by, r = pl[48]; gx, gy = grid(); x = x + (.16 / (1 + (np.hypot(gx - bx, gy - by) / (1.5 * r)) ** 2))[..., None] * RED; got = ball_layer(pl, None, 1.05)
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
    """The dot runs along a slanting line and cuts the letters in two. For a moment nothing moves, only what lies below goes dark; then the upper part slides down along the cut and the lower one sags."""
    name, at, bloom, glow, fly = "cut", (133, 1.75), .09, .8, .42
    A, B = (70., 1028.), (1866., 133.)
    def front(s, b): return part(b, .5, .20)
    def along(s):
        def make(): x, y = grid(); (x0, y0), (x1, y1) = s.A, s.B; l = math.hypot(x1 - x0, y1 - y0); return ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / l / l, ((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / l  # 0..1 along the cut, pixels above it
        return s.own("along", make)
    def slip(s, b):
        """How far the upper part has slid, and how many degrees the lower one hangs down."""
        t = b - 1.
        if t <= 0: return 0., 0.
        d = 118 * (t / .36) ** 2 if t < .36 else 118 - 9 * abs(math.sin((t - .36) * 30)) * math.exp(-(t - .36) * 14); return d, 1.55 * out(t / .16) + .22 * math.cos(t * 38) * math.exp(-t * 9)
    def halves(s, b, top, low):
        """Both parts where they are at that instant, and the cut itself: lit glass above, dark glass below."""
        d, turn = s.slip(b); u, h = s.along(); (x0, y0), (x1, y1) = s.A, s.B; l = math.hypot(x1 - x0, y1 - y0); a = warp(top, np.float64([[1, 0, -(x1 - x0) / l * d], [0, 1, -(y1 - y0) / l * d]]), cv2.BORDER_REPLICATE); M = Cam(1, 0, 0, turn, x0, y0).m(); c = warp(low, M, cv2.BORDER_REPLICATE)
        c = c * ramp(h + math.radians(turn) * np.maximum(u, 0) * l, 2)[..., None]; up = ramp(-h, 2)[..., None]; lit = np.exp(-((h - 4) / 3.) ** 2)[..., None] * blur(a, 6) * 1.6; return (a + lit) * up + c * (1 - up)
    def look(s, b):
        half, lit, dark = pic(s.name, 0), pic(s.name, 1), pic(s.name, 2); u, d = s.along(); f = s.front(b); up = ramp(-d, 2.)
        if b < .5: return lit * (1 + .9 * hit(b, 0, .35))
        q = np.clip((1.45 * f - u) / .45, 0, 1); gone = q * q * (3 - 2 * q); low = half; n = (-.4460, -.8950)
        if b > .74: low = mix(half, lit, .85) if .80 < b < .86 else half
        top = half * (1 + .7 * hit(b, .7, .3) + .5 * hit(b, 1., .3))
        if b > 1.5: top = top if 1.58 < b < 1.63 else dark  # and then the rest as well
        if b > .95:
            way = abs(s.slip(b + .047)[0] - s.slip(b)[0]) + 1800 * math.radians(abs(s.slip(b + .047)[1] - s.slip(b)[1])); k = int(clip(way / 2.5, 1, 40)); return sum(s.halves(b + .047 * (i + .5) / k, top, low) for i in range(k)) / k
        im = mix(low, top, up)
        if f < 1: im = im + (lit - im) * ember(1 - np.maximum(gone, up * (u < f)), 4., 1.6, 1.)
        edge = np.exp(-(d / (3.5 + 16 * hit(b, .5, .5))) ** 2) * (u < f) * hit(b, .55, .55) * 5.; return im + edge[..., None] * np.float32([.75, 1., 1.])
    def halo(s, b): return both(part(b, .96, .04)) * (b < 1.)
    def ball(s, b):
        x, y, r = s.place(); (x0, y0), (x1, y1) = s.A, s.B
        if b < .5: return s.travel(b, (x0 - 40, y0 + 22, 30), 0, .46)
        f = (b - .5) / .20
        if f < 1: return mixf(x0 - 40, x1 + 30, f), mixf(y0 + 22, y1 - 15, f), 30
        t = part(b, .70, .30)
        if t < 1: return mixf(x1 + 30, x, t), mixf(y1 - 15, y, t * t), mixf(30, r, t)
        t = b - 1.; h = 62 * 4 * (t / .3) * (1 - t / .3) if t < .3 else 15 * 4 * ((t - .3) / .15) * (1 - (t - .3) / .15) if t < .45 else 0; a = math.radians(s.slip(b)[1]); return x, y - h + math.sin(a) * (x - x0), r
    def cam(s, b):
        h = last(b, 0, .5, 1., 1.36); k = hit(b, h, .3); x, y = quake(b, h, {0: 4, .5: 8, 1.: 9, 1.36: 20}[h], 45); return Cam(1.008 + .045 * k * (h != 1.), x, y, (-.5 if h == 1.36 else 0) * k)


class Burn(Shot):
    """The words burn themselves through blue paper, one line on every drum."""
    name, at, bloom, near = "burn", (134.75, 2.25), .07, 3.
    edge = cv2.BORDER_REPLICATE
    def line_(s, b, start, long): t = part(b, start, long); return 4 + 20 * t ** .8
    def look(s, b):
        x, y = grid(); pos = [s.line_(b, .0, .9), s.line_(b, .25, .9), s.line_(b, .75, 1.)]; hard, wide = [], []
        low_ = 662 - 50 * np.clip((np.abs(x - 940) - 455) / 40, 0, 1)  # the S and the last R reach higher up than the letters between them
        for soft, w in ((26, hard), (330, wide)): a, c = ramp(y - 346, soft), ramp(y - low_, soft); w += [a, (1 - a) * c, (1 - a) * (1 - c)]
        im = 0.
        for p, h, w in zip(pos, hard, wide):  # every line has its own time; the light around them flows together
            p = min(p, 23.999); q = s.scorch((p - 3.2) / 4.8) if p < 8 else mix(between(s.name, math.floor(p)), between(s.name, math.floor(p) + 1), p - math.floor(p)) if p < 23.9 else pic(s.name, 0); low = blur(q, 48); im = im + low * w[..., None] + (q - low) * h[..., None]
        fire = np.clip((im[..., 0] - 1.15 * im[..., 2] - .12) * 3, 0, 1)[..., None]; hot = im * fire; n = .5 + .5 * noise(46, b, 13); g = .1 + .3 * n + .55 * hit(b, last(b, 0, .25, .75, 1.25, 1.75), .4) + 1.2 * into(part(b, 1.7, .6))
        flick = s.own("flick", lambda: [blur(np.random.default_rng(q).random((N.H, N.W)).astype(F), 40) for q in (1, 2, 3)]); w = [max(0., math.sin(b * 21 + q * 2.1)) for q in range(3)]; f = sum(a * k for a, k in zip(flick, w)) / sum(w); f = np.clip((f - .5) * 26 + .5, 0, 1)[..., None]
        im = im * (1 - .25 * fire * (1 - f)) + hot * (g + .5 * f) * F([.35, 1.15, .2]); ray = rays(hot * F([1., .9, .2]), 960, -260, 1.5 + .4 * part(b, 1.7, .5), .8); return rim(im * (1 - .35 * np.minimum(ray[..., :1], 1)) + (.34 + .3 * n + .6 * into(part(b, 1.7, .6))) * ray) + s.sparks(b)
    SEEDS = (419, 112), (775, 304), (1494, 154), (534, 401), (1270, 517), (168, 817), (1051, 876)
    def scorch(s, t):
        """The paper turns brown along the letters, outward from the seven places where it will catch fire."""
        def make():
            x, y = grid(); d = np.min([np.hypot(x - u, (y - v) * 1.6) for u, v in s.SEEDS], 0); r = np.random.default_rng(3); n = sum(blur(r.standard_normal((N.H, N.W)).astype(F), q) * q for q in (5, 14, 40)); return np.clip(d / 560, 0, 1) * .8 + .16 * n / n.std() * .5 + .1
        return mix(between(s.name, 0), between(s.name, 8), np.clip((t * 1.45 - s.own("order", make)) / .38, 0, 1) * both(min(1, t * 1.6)))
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
        h = last(b, 0, .25, .75, 1.25, 1.75); k = hit(b, h, .35); cy = {0: 180, .25: 500, .75: 820}.get(h, 540); x, y = quake(b, h, 6, 47); return Cam(1.01 + .05 * k + .03 * into(part(b, 1.25, 1.)), x, y, 0, 960, cy).back(.97)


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
    name, at, bloom, glow, bow, big = "tape", (138, 1), .025, .0, .0, 1.25
    PLACE = 473., 690., 291.
    def place(s): return s.PLACE
    def cut(s):
        """The ball without the ribbon over it: its clean right half, twice."""
        def make():
            x, y, r = s.PLACE; n = int(r * 1.25 * N.K); a = still(s.name); k = r * 1.25 / n; gy, gx = np.mgrid[0:2 * n, 0:2 * n].astype(F) + .5; u, v = (gx - n) * k, (gy - n) * k; u = np.abs(u); d = np.hypot(u, v); q = np.minimum(1, .965 * r / np.maximum(d, 1)); v = np.minimum(v * q, 205 + .2 * u); u = u * q
            return cv2.remap(a, F((x + u) * N.K - .5), F((y + v) * N.K - .5), cv2.INTER_LINEAR), float(r * N.K) / 1.
        return s.own("ballcut", make)
    def shade(s):
        """Its shadow on the track, as a factor for each colour: the drawn one as a whole ellipse, also where the ball hides it."""
        def make():
            q = np.clip(still(s.name) / (pic(s.name, 0) + .002), 0, 1); dark = np.median(q[int(915 * N.K):int(935 * N.K), int(860 * N.K):int(950 * N.K)].reshape(-1, 3), 0)
            x, y = grid(); a = math.radians(-7.76); x, y = x - 777.6, y - 950.; u, v = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a); return 1 - ramp((np.hypot(u / 229.4, v / 79.3) - 1) * 79.3, 3)[..., None] * (1 - dark)
        return s.own("shade", make)
    SMALL = .96
    def wide(s, im):
        """The D stood against the edge: the whole picture a little smaller, and what is at the right and upper edge runs on."""
        def make():
            x, y = grid(); x, y = x / s.SMALL, 1080 + (y - 1080) / s.SMALL; d = np.maximum(x - 1915, 0); m = lambda v: np.interp(v, (-60, 1, 98, 152, 265, 1080), (-.11, -.12, -.287, -.333, -.27, -.25)); y0 = y  # how steep the lines are where they leave the picture
            for _ in range(8): y0 = y - m(y0) * d
            e = np.where((y0 > -6) & (y0 < 112), np.minimum(d, 8), d); x, y = np.where(d > 0, 1915 - e, x), np.where(d > 0, y0 - m(y0) * e, y)  # mirrored along the lines; the ribbon goes on without its letters
            return F((x - 2 * np.maximum(-y, 0) / .175) * N.K - .5), F(np.abs(y) * N.K - .5)
        return cv2.remap(im, *s.own("wide", make), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    def seen_(s, p): x, y, r = p; return x * s.SMALL, 1080 + (y - 1080) * s.SMALL, r * s.SMALL
    def drawn(s, p): x, y, r = p; return x / s.SMALL, 1080 + (y - 1080) / s.SMALL, r / s.SMALL
    def look(s, b):
        if b < .30: im = pic(s.name, 1) * (1 + .35 * hit(b, 0, .25))
        elif b < .40: im = between("tape", 1 if b < .35 else 2)
        elif b < .74: return s.wide(still(s.name) * (1 + .25 * hit(b, .5, .3)))
        else: im = pic(s.name, 2) * (1 + .3 * hit(b, .74, .3))
        x, y, r = s.drawn(s.ball(b)); x0, y0, r0 = s.PLACE; z = r / r0; return s.wide(im * warp(s.shade(), np.float64([[z, 0, x - z * x0], [0, z, y - z * y0]]), cv2.BORDER_REPLICATE))
    def dim(s, b): return 0. if .40 <= b < .74 else 1.
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def ball(s, b):
        x, y, r = s.seen_(s.PLACE); x0, y0, r0 = s.entry()
        if b < .40: t = part(b, 0, .40) ** .9; return mixf(x0, x, t), mixf(y0, y, t), mixf(r0, r, t)
        if b < .74: return x, y, r
        t = (b - .74) / .26; return x - 330 * t, y + 120 * t, r * (1 + .12 * t)
    def cam(s, b):
        h = last(b, 0, .36, .5, .74); k = hit(b, h, .28); x, y = quake(b, h, {0: 0, .36: 10, .5: 12, .74: 20}[h], 52); pull = part(b, .36, .38); return Cam(1.012 + .05 * k + .02 * pull, x + 8 * pull, y, (-1.1 if h == .74 else 0) * k, 454, 706)


class Answer(Shot):
    """Light leaks out of a small case; it opens, and its light throws the words against the wall. Then the lid falls shut, and THE ANSWER goes on burning without it."""
    name, at, bloom, glow, near = "answer", (139, 1), .10, .5, 2.
    edge = cv2.BORDER_REPLICATE
    def power(s, b): return next(v for h, v in ((.47, 3), (.22, 2), (-1, 1)) if b >= h)  # 1 a hand's width open, 2 open, 3 shut, and the words burn
    def look(s, b):
        v = s.power(b)
        if v == 3: return s.own("words", s.words) * (.86 + 1.1 * hit(b, .5, .3) + .08 * noise(54, b, 14))
        im = pic(s.name, 2 if v == 1 else 0); ray = s.own(("ray", v), lambda: rays(np.maximum(im - .12, 0) * ramp(grid()[1] - 840, 90)[..., None], 955, 872, 1.9, .9))
        air = s.own(("air", v), lambda: (.16 + .84 * np.clip(blur(luma(im), 3) * 3.2, 0, 1))[..., None])  # before the letters there is only a little haze
        if v == 1: return im * (.55 + 1.3 * part(b, 0, .2)) + .35 * ray * air
        g = 1 + 1.1 * hit(b, .25, .4); return im * F([1, g ** .25, 1]) * g ** .5 + ray * air * (.22 + .75 * hit(b, .25, .55))
    def words(s):
        """The letters as an open furnace: gold at their edges, white-hot inside."""
        a = pic("answer_words", 0); m = ramp(.40 - a.min(2), .5); d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) / N.K; core = blur(np.clip(d / 52, 0, 1) ** .7, 5); return mix(np.minimum(a, 1.) * F([1.1, .80, .40]), mix(F([1.25, .60, .06]), F([2.0, 1.66, .98]), core), m)
    def halo(s, b): return 0.
    def dim(s, b): return .8 + .6 * hit(b, last(b, 0, .5), .3)
    def ball(s, b): x, y, r = s.place(); return s.travel(b, (x, y - 5 * (b >= .47), 12), 0, .16)
    def cam(s, b):
        h = last(b, 0, .22, .47); k = hit(b, h, .35); x, y = quake(b, h, {0: 0, .22: 8, .47: 20}[h], 53); return Cam(1.006 + .055 * k * (h > 0), x, y, 0, 955, 760).back(.96)


class Smear(Shot):
    """A thumb rubs a face out: three strokes, one on every half beat."""
    name, at, bloom, glow, flat = "smear", (140, 2), .015, .0, True
    LONG = .21
    EYE = [(0, 515), (100, 448), (200, 399), (325, 328), (480, 251), (650, 198), (800, 165), (950, 152), (1100, 165), (1240, 195), (1355, 232), (1515, 315), (1615, 375), (1750, 440), (1920, 515), (1920, 620), (1800, 690), (1700, 745), (1590, 795), (1470, 850), (1380, 885), (1280, 908), (1130, 935), (960, 946), (760, 930), (560, 890), (385, 832), (255, 775), (165, 725), (80, 670), (0, 608)]
    THUMB = {2: [(966, 575), (972, 530), (1000, 508), (1060, 497), (1230, 495), (1350, 480), (1500, 455), (1700, 405), (2000, 360), (2000, 640), (1800, 686), (1700, 690), (1500, 735), (1320, 758), (1200, 755), (1080, 715), (1000, 662), (975, 620)],
             3: [(78, 560), (88, 520), (110, 500), (160, 487), (400, 490), (500, 482), (620, 488), (900, 498), (1300, 505), (1920, 515), (1920, 610), (1500, 640), (1100, 640), (830, 645), (640, 680), (470, 720), (350, 735), (250, 725), (150, 690), (92, 622)]}
    def stroke(s, old, new, t, step):
        """The moment when the stroke has got as far as t: new is behind the thumb, old is before it. The thumb is drawn out over the step to the next moment."""
        def way(t):
            if (old, new) == (2, 0): return 968 + 212 * t, 2, 212 * t, 1190 - 1290 * t
            a, c = ((1755, 968), (1180, 80))[new == 3]; tip = a + (c - a) * t; return tip, new, tip - c, tip + 40
        tip, src, dx, edge = way(t); wide = max(1, int(round(abs(way(t + step)[2] - dx) * N.K))) | 1
        x, y = grid(); im = mix(pic(s.name, old), pic(s.name, new), ramp(edge - x, 90)); layer, m = s.own(("thumb", src), lambda: (lambda m: (pic(s.name, src) * m[..., None], m))(poly(s.THUMB[src], 4)))
        move_ = np.float64([[1, 0, dx], [0, 1, 0]]); layer, m = (cv2.blur(warp(q, move_, cv2.BORDER_CONSTANT), (wide, 1), borderType=cv2.BORDER_REPLICATE) for q in (layer, m)); eye = s.own("eye", lambda: poly(s.EYE, 2))[..., None]; return im * (1 - m[..., None] * eye) + layer * eye
    def look(s, b):
        h, old, new = [q for q in ((-1, 1, 1), (.5, 1, 2), (1., 2, 0), (1.5, 0, 3)) if q[0] <= b + 1e-6][-1]; t = (b - h) / s.LONG; f = lambda q: 1 - (1 - clip(q)) ** 1.5; u = [f(t + .047 / s.LONG * i / 16) for i in range(17)]
        im = pic(s.name, new) if t >= 1 or h < 0 else sum(s.stroke(old, new, p, q - p) for p, q in zip(u, u[1:])) / 16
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
        im = s.pour(pic(s.name, 3), pic(s.name, 0), "first", part(b, 1.02, .46)) if b < 1.5 else s.pour(pic(s.name, 0), pic(s.name, 4), "all", part(b, 1.46, .38))
        if b > 1.5:  # waves run over the floor
            x, y = grid(); _, low = s.edges(); d = np.clip((y - low - 20) / 120, 0, 1) * part(b, 1.5, .2); u, v = 9 * d * np.sin(y * .05 + x * .012 - b * 26), 7 * d * np.sin(x * .016 + y * .03 + b * 31); im = cv2.remap(im, F((x + u) * N.K - .5), F((y + v) * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return im * (1 + .55 * hit(b, last(b, 1., 1.5), .35))
    def pour(s, dry, wet, which, t):
        """From one picture to the next along the way of the liquid: down the letters, and from their feet out over the floor."""
        def make():
            x, y = grid(); top, low = s.edges(); r = np.random.default_rng(4); n = sum(blur(r.standard_normal((N.H, N.W)).astype(F), q) * q ** 1.3 for q in (22, 55)); n = n / n.std()
            if which == "all": down, out_, feet = (y - top) / (low - top), (y - low) / 430, low
            else: feet = np.interp(x, (0, 640, 700, 900, 1010, 1100, 1920), (715, 744, 744, 860, 864, 864, 900)); down, out_ = (y - 300) / (feet - 300), np.minimum(np.hypot(x - 650, y - 744), np.hypot(x - 1010, y - 880)) / 720
            return np.where(y < feet, .34 * np.clip(down, 0, 1), .34 + .66 * np.clip(out_ + .07 * n, 0, 1)).astype(F), ramp(feet - y, 12)
        if t <= 0: return dry
        way, floor = s.own(("way", which), make); m = np.clip((t * 1.16 - way) / .16, 0, 1); m = m * m * (3 - 2 * m); return mix(dry, wet, m) * (1 + 1.6 * (m * (1 - m) * floor)[..., None])
    def bubbles(s, b, lv, low):
        lay, r = np.zeros((N.H, N.W, 3), F), np.random.default_rng(9)
        for i in range(150):
            x = r.uniform(40, 1800); q = int(clip(x * N.K, 0, N.W - 1)); top, bot = lv[q], low[q]; t = (r.uniform(0, 1) + b * r.uniform(.7, 1.6)) % 1; y = bot + (top - bot) * t; cv2.circle(lay, (int(x * N.K * 16 + 40 * math.sin(t * 20 + i)), int(y * N.K * 16)), int(r.uniform(2.2, 6.5) * (.5 + x / 1900) * N.K * 16), (.35, .6, .05), max(1, int(1.6 * N.K)), cv2.LINE_AA, 4)
        return lay
    def halo(s, b): return 0.
    def ball(s, b):
        x, r = 1338, 23; lv = lambda q: float(s.level(q)[0, int(x * N.K)]) if q < 1.04 else 322.
        if b < 1.04: p = (x + 5 * math.sin(b * 9), min(892., lv(b) + 6), r); return s.travel(b, p, 0, .34) if b < .34 else p
        if b < 1.40: t = b - 1.04; return x + 5 * math.sin(b * 9), 326 + (lv(1.0399) + 6 - 326) * math.exp(-t * 9) * math.cos(t * 16) + 4 * math.sin(t * 20) - 10 * t, r
        t = part(b, 1.40, .34); q = mixf(x, 1180, t), 322 + (905 - 322) * t * t - 60 * 4 * t * (1 - t) * .5, mixf(r, 30, t)
        return q if t < 1 else (1180 - 90 * (b - 1.74), 905 + 9 * math.sin((b - 1.74) * 19), 30)
    def cam(s, b):
        h = last(b, 0, .5, 1., 1.5); k = hit(b, h, .35); x, y = quake(b, h, 5 if h < 1. else 10, 56); return Cam(1.01 + .045 * k, x, y, 0, 1180, 600)


class Sleep(Shot):
    """Two fingers pull a tired eye open. The dot is its iris, and we fall into it."""
    name, at, bloom, flat = "sleep", (144, 2), .02, True
    # the edges of the two lids in the picture with the narrow eye and in the one with the wide eye, and the edge of the upper words
    UP2 = [(140, 628), (245, 604), (400, 569), (600, 547), (800, 537), (960, 534), (1100, 537), (1300, 549), (1500, 574), (1640, 604), (1700, 620)]; LOW2 = [(140, 629), (245, 610), (400, 647), (600, 670), (800, 680), (960, 682), (1100, 678), (1300, 660), (1500, 635), (1640, 610), (1700, 621)]
    UP3 = [(140, 628), (150, 620), (300, 515), (400, 440), (500, 385), (600, 345), (700, 320), (800, 307), (900, 302), (1000, 302), (1100, 310), (1200, 330), (1300, 360), (1400, 415), (1500, 490), (1540, 550), (1640, 604), (1700, 620)]; LOW3 = [(140, 629), (330, 635), (400, 660), (500, 698), (600, 730), (700, 750), (800, 758), (960, 762), (1100, 757), (1200, 747), (1300, 722), (1400, 685), (1480, 640), (1640, 610), (1700, 621)]
    WORDS_ = [(0, 540), (120, 522), (385, 362), (605, 300), (780, 282), (960, 275), (1140, 308), (1400, 352), (1530, 396), (1790, 536), (1920, 600)]
    FINGER = [(808, -40), (806, 250), (818, 350), (835, 410), (850, 450), (875, 480), (920, 505), (960, 513), (1010, 505), (1055, 480), (1090, 440), (1108, 400), (1125, 350), (1135, 300), (1140, 230), (1143, 150), (1143, -40)]
    def lids(s, t):
        """The narrow eye with its lids further apart (t up to 1, the wide eye) or nearer together (t down to -1, shut), over the eyeball of the wide eye; and where the eye is open."""
        x, y = grid(); f = lambda p: F(np.interp(x[0], *zip(*p)))[None]; u2, d2, u3, d3, top = (f(p) for p in (s.UP2, s.LOW2, s.UP3, s.LOW3, s.WORDS_)); u = u2 + (t * (u3 - u2) if t > 0 else -t * (d2 - u2)); d = d2 + max(t, 0.) * (d3 - d2); e, g = u2 - u, d - d2
        a = u2 - np.minimum(95, .6 * (u2 - top)); skin = np.where(y > a - e, y + e, np.where(y < top, y, top + (y - top) * (a - top) / np.maximum(a - e - top, 1)))  # the lashes go with the edge, the skin above them gives way
        c = d2 + 160; low = np.where(y < d + 45, y - g, np.where(y > c, y, c - (c - y) * 115 / (115 - g))); e0 = float(e[0, int(960 * N.K)]); tip = y + e0 if e0 > 0 else np.where(y > 300 - e0, y + e0, y * 300 / (300 - e0))
        im = pic(s.name, 2); at = lambda q: cv2.remap(im, F(x * N.K - .5), F(q * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); skin = mix(at(np.where(y < (u + d) / 2, skin, low)), at(tip), cv2.remap(s.own("finger", lambda: poly(s.FINGER, 3)), F(x * N.K - .5), F(tip * N.K - .5), cv2.INTER_LINEAR))
        open_ = ramp(u - y, 4) * ramp(y - d, 4); return mix(skin, pic(s.name, 3) * (1 - .75 * np.exp(-np.maximum(y - u, 0) / 26) - .3 * np.exp(-np.maximum(d - y, 0) / 14))[..., None], open_), open_
    def iris(s, b):
        """x, y, r of the iris and the size of its pupil."""
        x, y, r = BALLS[s.name][:3]; gx = keys(b, (0, 0), (.20, 0), (.27, 70), (.42, 70), (.50, 0), (.58, 0), (.64, 105), (.84, 105), (.90, -95), (1.04, -95), (1.10, 0), (9, 0)); p = 62 if b < 1.05 else 30 + 24 * (1 - math.exp(-(b - 1.05) * 6)) + 6 * math.sin(b * 60) * hit(b, 1.05, .6); return x + gx, y + (52 if b < 1. else 0), r, p
    def eye(s, b):
        """The eye at this moment: shut, narrow, wide, and the two jerks between them."""
        x, y, r, p = s.iris(b); gx, gy = grid(); d = np.hypot(gx - x, gy - y)
        if b < .48:  # it glows through the closed lid, and the lid moves with it
            q = np.exp(-((gx - x) / 250) ** 2 - ((gy - 560) / 120) ** 2); im = cv2.remap(pic(s.name, 1), F((gx - (x - 942) * .35 * q) * N.K - .5), F(gy * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            skin = poly([(150, 640), (420, 420), (700, 330), (960, 310), (1240, 345), (1560, 470), (1740, 640), (1300, 700), (940, 712), (500, 690)], 60); k = np.exp(-(d / (.80 * r)) ** 4) * skin * (.5 + .5 * hit(b, last(b, 0, .25), .5)) * both(part(b, .10, .2)); return im * (1 - np.minimum(1, 1.9 * k))[..., None] + (luma(im) ** 1.25 * k)[..., None] * RED * 4.2
        if b < .58 or 1.04 <= b < 1.16: im, inside = s.lids(-1 + both(part(b, .46, .14)) if b < .58 else both(part(b, 1.04, .13)))
        else:
            wide = b > 1.1; im = pic(s.name, 3 if wide else 2); a, c = (302, 787) if wide else (535, 690); q = ((gx - 940) / 235) ** 2; bow = (36, 18) if wide else (4, 8); inside = ramp(a + bow[0] * q - gy, 5) * ramp(gy - (c + 6 - bow[1] * q), 5)
        on = ramp(d - r, 1.6) * inside; veil = np.clip((luma(im) - .09) / .27, 0, 1.05); im = im * (1 - on[..., None]) + (on * veil)[..., None] * RED; return im * (1 - (ramp(d - p, 1.6) * inside)[..., None])
    def look(s, b):
        im = sum(s.eye(b + .047 * i / 23) for i in range(24)) / 24 if .48 <= b < .58 or 1.04 <= b < 1.16 else s.eye(b); return im * (1 + .30 * hit(b, last(b, 0, .5, 1.), .3))
    def ball(s, b): x, y, r, _ = s.iris(b); return x, y, r
    def dim(s, b): return 0.
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def cam(s, b):
        h = last(b, 0, .25, .5, 1.); k = hit(b, h, .3); x, y = quake(b, h, {0: 5, .25: 5, .5: 12, 1.: 20}[h], 57); z = 1.01 + .05 * k
        if b > 1.5: z = z * math.exp(5.2 * ((b - 1.5) / .5) ** 1.9)
        bx, by, _, _ = s.iris(b); return Cam(z, x, y, 9 * max(0, b - 1.5) ** 2 * 4, bx, by)
    def seen(s, b): return (1242, -60, 15) if b >= 1.99 else super().seen(b)


class NoBig(Shot):
    """NO as two towers that shoot up from behind the hill, one on the drum, one on the half beat."""
    name, at, bloom, glow, near = "no_big", (146, 1), .03, .35, 3.
    TOWERS = [([(-9, -9), (405, -9), (405, 0), (627, 272), (624.6, 134), (669, 22), (763.6, 91), (1103, 866), (1114.5, 880), (1060, 960), (-9, 1090)], [(272.8, 472), (569.4, 968), (560, 1040), (345, 1040), (340.3, 1003)]),
              ([(1533.4, 209.7), (1692.3, 239.3), (1808, 368), (1888, 663.4), (1854.2, 755.3), (1830, 830), (1500, 870), (1483, 818.8), (1378, 688.3), (1390.4, 363.9)], [(1505.5, 356.7), (1618.8, 371), (1675.7, 430.3), (1710.7, 706), (1623.5, 712), (1540.5, 621.3)])]
    def parts(s):
        """The sky, the hill and where it is, the towers N and O."""
        def make():
            a = pic(s.name); x, y = grid(); hill = ramp((1061.5 - .1645 * x) - y, 1.4); n_, o_ = [poly(p, 0) * (1 - poly(q, 0)) for p, q in s.TOWERS]; n = max(3, int(23 * N.K)); gone = blur(cv2.dilate(np.maximum(n_, o_), np.ones((n, n), np.uint8)), 5)
            u, v = (x / 960 - 1).astype(np.float64), (y / 540 - 1).astype(np.float64); base = lambda u, v: np.stack([u ** i * np.cos(j * np.arccos(np.clip(v, -1, 1))) for i in range(4) for j in range(9 - i)], -1); k = max(1, int(6 * N.K)); see = ((gone < .001) & (y < 1040 - .1645 * x))[::k, ::k]  # the sky that can be seen, carried on behind the towers
            fit = np.linalg.lstsq(base(u[::k, ::k][see], v[::k, ::k][see]), np.maximum(a[::k, ::k][see], 0) ** .5, rcond=None)[0]; sky = np.maximum(base(np.maximum(u, -.5), np.minimum(v, 1.)) @ fit, 0).astype(F) ** 2
            ridge = 1061.5 - .1645 * x; a = cv2.remap(a, F(x * N.K - .5), F(np.where(y < ridge + 7, ridge + 7, y) * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return sky, a, hill, n_, o_  # the ridge without the dark seams where the towers stood
        return s.own("parts", make)
    def low(s, b, at):
        """How far a tower is still down in the ground."""
        t = (b - at) / .17
        if t < 1: return 820 * (1 - clip(t) ** 1.5)
        t = b - at - .17; return 20 * math.exp(-t * 13) * abs(math.sin(t * 30))
    def look(s, b):
        sky, ground, hill, n_, o_ = s.parts(); a = pic(s.name); im = sky * (1 + .5 * hit(b, .15, .3) + .35 * hit(b, .5, .3))
        for m, at in ((n_, -.02), (o_, .33)):
            if b < at: continue
            d = [s.low(b + .047 * i / 12, at) for i in range(13)]; cut = s.own(("tower", at), lambda: np.dstack([a * m[..., None], m])); lay = 0.
            for p, q in zip(d, d[1:]): lay = lay + cv2.blur(warp(cut, np.float64([[1, 0, 0], [0, 1, (p + q) / 2]]), cv2.BORDER_CONSTANT), (1, max(1, int(round(abs(q - p) * N.K))) | 1), borderType=cv2.BORDER_REPLICATE) / 12  # each step drawn out to the next
            im = im * (1 - lay[..., 3:]) + lay[..., :3]
        return mix(im, ground, hill) * (1 + .35 * hit(b, .15, .3) + .35 * hit(b, .5, .3))
    def ball(s, b):
        x, y, r = s.place(); x0, y0, r0 = s.entry()
        if b < .22: t = b / .22; return mixf(x0, x, t), mixf(y0, y, t * t), mixf(r0, r, t)
        for a, c, h in ((.22, .5, 46), (.5, .96, 250)):
            if b < c: t = (b - a) / (c - a); return x + (34 * t if h > 99 else 0), y - h * 4 * t * (1 - t) - (6 * t if h > 99 else 0), r
        return x + 34, y - 6, r
    def halo(s, b): return .0
    def cam(s, b):
        h = last(b, 0, .15, .5); k = hit(b, h, .35); x, y = quake(b, h, {0: 0, .15: 22, .5: 22}[h], 61); return Cam(1.03 + (.05 * k if h else 0) + .03 * b, x, y + (14 * k if h else 0), 0, 960, 760)


class OneMore(Shot):
    """EVERY TIME I SAY STOP THAT'S ONE MORE WORD. A word lights up on every quarter beat, and the counter goes up with each of them, until it turns over to nine million."""
    name, at, bloom, glow, big, near = "one_more", (147, 3), .09, .8, 1.25, 4.
    WHEN = [(0, 0, 0, 932), (.25, 0, 932, 1305), (.5, 0, 1305, 1371), (.75, 0, 1371, 1568), (1., 0, 1568, 1920), (1.5, 1, 0, 932), (1.75, 1, 932, 1243), (2., 1, 1243, 1574), (2.25, 1, 1574, 1920)]
    TUBES, DOMES = [0, 475, 800, 1070, 1285, 1490, 1652, 1920], [(222, 524), (632, 586), (922, 612), (1190, 634)]
    DIGIT = {1: [[(.28, .17), (.56, 0), (.56, 1)]], 2: [[(.04, .27), (.12, .09), (.34, 0), (.66, 0), (.9, .1), (.97, .27), (.86, .47), (.04, 1)], [(.04, 1), (.99, 1)]], 3: [[(.08, 0), (.92, 0), (.42, .40)], [(.42, .40), (.74, .44), (.95, .6), (.95, .78), (.74, .96), (.4, 1), (.1, .93), (0, .82)]], 4: [[(.74, 1), (.74, 0), (.02, .69), (1, .69)]],
             5: [[(.92, 0), (.2, 0), (.12, .44)], [(.12, .44), (.4, .37), (.74, .41), (.95, .57), (.95, .78), (.74, .96), (.4, 1), (.1, .93), (0, .84)]], 6: [[(.68, 0), (.3, .3), (.06, .62), (.05, .78), (.22, .95), (.5, 1), (.8, .95), (.96, .78), (.94, .6), (.76, .46), (.5, .43), (.24, .48), (.06, .66)]], 7: [[(.02, 0), (.98, 0), (.36, 1)]], 8: [[(.5, .44), (.2, .38), (.1, .22), (.2, .06), (.5, 0), (.8, .06), (.9, .22), (.8, .38), (.5, .44), (.18, .52), (.02, .72), (.16, .93), (.5, 1), (.84, .93), (.98, .72), (.82, .52), (.5, .44)]]}
    def areas(s):
        """One mask for every word, the field of the tubes, the seven tubes."""
        def make():
            x, y = grid(); a, c = 252 + (x - 90) * .1207, 556 + (x - 130) * .0635; rows = [ramp(y - a, 10), ramp(a - y, 10) * ramp(y - c, 10)]; col = lambda u, v: ramp(u - x, 8) * ramp(x - v, 8); words = [rows[r] * col(u if u else -50, v if v < 1920 else 1990) for _, r, u, v in s.WHEN]; field = ramp(c - y, 10)
            return words, field, ramp(y - c - 105, 90), [field * col(u if u else -50, v if v < 1920 else 1990) for u, v in zip(s.TUBES, s.TUBES[1:])]
        return s.own("areas", make)
    def digit(s, n):
        """The last tube with a 1 to 8 in it, drawn with the light of the 9 that is in the picture."""
        def empty():
            a = pic(s.name, 0); x0, y0, x1, y1 = [int(q * N.K) for q in (1640, 745, 1765, 945)]; c = a[y0:y1, x0:x1]; m = cv2.dilate((c[..., 1] > .09).astype(np.uint8), np.ones((int(7 * N.K),) * 2, np.uint8)); e = cv2.inpaint((np.clip(c, 0, 1) ** .5 * 255).astype(np.uint8), m, 4, cv2.INPAINT_TELEA); im = a.copy(); im[y0:y1, x0:x1] = (e.astype(F) / 255) ** 2; return im
        def profile():  # across the straight foot of the 9
            a = pic(s.name, 0); d = np.arange(0, 15, .5); p, q = np.array([1719, 866.]), np.array([1703, 916.]); u = (q - p) / np.hypot(*(q - p)); v = np.array([-u[1], u[0]]); got = [np.median([[a[int((p + (q - p) * t + v * e * w)[1] * N.K), int((p + (q - p) * t + v * e * w)[0] * N.K)] for t in np.linspace(0, 1, 15)] for w in (-1, 1)], (0, 1)) for e in d]; return d, np.array(got)
        def make():
            base = s.own("empty", empty); d, col = s.own("profile", profile); m = np.ones((N.H, N.W), np.uint8)
            for line_ in s.DIGIT[n]:
                q = np.array(line_, float)
                if len(q) > 4 and n != 4:  # round strokes
                    k = np.linspace(0, len(q) - 1, 60); i = np.clip(k.astype(int), 0, len(q) - 2); f = (k - i)[:, None]; g = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); a, b_, c, e = g[i], g[i + 1], g[i + 2], g[i + 3]; q = .5 * (2 * b_ + (c - a) * f + (2 * a - 5 * b_ + 4 * c - e) * f ** 2 + (3 * b_ - a - 3 * c + e) * f ** 3)
                X = (1663 + 6 * q[:, 1]) + q[:, 0] * (66 + 4 * q[:, 1]); Y = 768 + 156 * q[:, 1]; cv2.polylines(m, [np.int32(np.stack([X, Y], 1) * N.K * 16)], False, 0, 1, cv2.LINE_8, 4)
            e = cv2.distanceTransform(m, cv2.DIST_L2, 5) / N.K; near_ = np.stack([np.interp(e, d, col[:, c]) for c in range(3)], 2).astype(F); return np.maximum(base, near_ * ramp(e - 11, 6)[..., None])
        return s.own(("digit", n), make)
    def look(s, b):
        lit, dark, nine = pic(s.name, 0), pic(s.name, 1), pic(s.name, 2); words, field, low, tubes = s.areas(); n = sum(b >= w[0] for w in s.WHEN); stop = 1. <= b < 1.5; im = dark.copy()
        for i, ((t, *_), m) in enumerate(zip(s.WHEN, words)):
            if b < t: continue
            g = .9 + 1.0 * hit(b, t, .28); g = g * (.16 if stop and i != 4 else .62 if b >= 1.5 and i < 5 and i != 4 else 1.) * (1.5 if stop and i == 4 else 1.)
            if b >= 2.5: g = .45 + .35 * (math.sin(b * 60 + i * 2) > 0) + .7 * hit(b, 2.67, .5)
            im = im + (lit - dark) * (m * g)[..., None]
        c = s.digit(n) if n < 9 else lit; share = n / 9 * (.3 if stop else 1.); tick = 1 + .9 * hit(b, last(b, 0, *[w[0] for w in s.WHEN]), .25) * ramp(1652 - grid()[0], 20)[..., None]
        im = im + (c - dark) * (field * (share + (1 - share) * (1 - low)))[..., None] * tick
        if b >= 2.5:
            for i, m in enumerate(tubes):
                t = 2.5 + (6 - i) * .024
                if b >= t: im = mix(im, nine * (.85 + 1.3 * hit(b, t, .22) + .9 * hit(b, 2.67, .4)), m)
        return im
    def halo(s, b): return both(part(b, 1.72, .05))
    def ball(s, b):
        x, y, r = s.place(); x0, y0, r0 = s.entry(); way = [(-.001, x0, y0, r0)] + [(.06 + .25 * i, u, v - 2, 17) for i, (u, v) in enumerate(s.DOMES)] + [(1., 1808, 446, 14), (1.5, 1808, 446, 14), (1.76, x, y, r)]
        for (t0, a, c, q), (t1, u, v, w) in zip(way, way[1:]):
            if b < t1: t = clip((b - t0) / (t1 - t0)); up = 0 if (a, c) == (u, v) else (52 if t1 < 1 else 120 if t1 == 1 else 30 if t1 > 1.5 else 0); return mixf(a, u, t), mixf(c, v, t * t if t1 > 1.5 or t1 < .1 else t) - up * 4 * t * (1 - t), mixf(q, w, t)
        for a in (1.76, 2., 2.25):
            e = {1.76: 2., 2.: 2.25, 2.25: 2.5}[a]
            if b < e: t = (b - a) / (e - a); return x, y - 34 * 4 * t * (1 - t), r
        return x, y, r
    def cam(s, b):
        h = last(b, *[w[0] for w in s.WHEN], 2.5, 2.67); k = hit(b, h, .3)
        if 1. <= b < 1.5: x, y = quake(b, 1., 16, 62); return Cam(1.6 + .12 * k + .05 * (b - 1), 960 - 1320 + x, 540 - 590 + y, 0, 1320, 590)
        x, y = quake(b, h, {2.67: 15}.get(h, 4), 63); cx, cy = ((500, 560), (1000, 560), (1300, 560), (1450, 560), 0, (500, 620), (1000, 620), (1300, 620), (1600, 640))[[w[0] for w in s.WHEN].index(h)] if h < 2.5 else (960, 900); return Cam(1.012 + (.045 if h < 2.6 else .09) * k, x, y, 0, cx, cy)


class Million(Shot):
    """NINE MILLION WORDS. We fly over a city of lights; on every half beat the lights go out in the shape of a word. Then the whole city goes dark, and only the red light is left and leaps at us."""
    name, at, bloom, glow, big, flat = "million", (150, 2.5), .07, .8, 1.25, True
    HORIZON, WORDS, SPEED = 176., ((0, 0, 303), (.5, 303, 520), (1., 520, 1080)), 4.2e-4
    TO = (1045., 219., 64.)  # where the next shot takes the dot
    def along(s, b):
        """How far we have flown."""
        return s.SPEED * (b + .55 * max(0, b - 1.2) ** 2.2) - s.SPEED * .9
    def ground(s, v):
        """The places of the picture from which a flight of length v takes its points."""
        x, y = grid(); d = np.maximum(y - s.HORIZON, .01); q = 1 / (1 / d + v); q = np.where(y < s.HORIZON + 1, d, q); Y = np.where(y > s.HORIZON + 1, s.HORIZON + q, y); X = 960 + (x - 960) * q / d; on = Y > 985; return np.mod(np.where(on, X + 337, X), 1919.), np.where(on, 1970 - Y, Y)  # past its edges the city goes on
    def city(s, b):
        """The lights, without the flight: which of them are out."""
        lit, im = pic(s.name, 1), pic(s.name, 1); x, y = grid(); rnd = s.own("rnd", lambda: cv2.resize(np.random.default_rng(3).random((N.H // max(1, int(5 * N.K)), N.W // max(1, int(5 * N.K)))).astype(F), (N.W, N.H), interpolation=cv2.INTER_NEAREST)); im = lit
        for h, a, c in s.WORDS:
            if b < h - .02: break
            im = mix(im, pic(s.name, 0), ramp(a - y, 3) * ramp(y - c, 3) * (rnd < part(b, h - .02, .15)))
        return im * (1 + .45 * hit(b, last(b, 0, .5, 1., 1.5), .3))
    def look(s, b):
        v0, v1 = s.along(b), s.along(b + .047); n = int(clip((v1 - v0) * 9e4, 1, 14)); im = s.city(b); out_ = 0.
        for i in range(n): X, Y = s.ground(v0 + (v1 - v0) * i / n); out_ = out_ + cv2.remap(im, F(X * N.K - .5), F(Y * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) / n
        if b > 1.96:  # the city goes dark from the horizon towards us
            x, y = grid(); q = part(b, 1.97, .26); out_ = out_ * ramp(s.HORIZON - 40 + 1100 * q ** 1.5 - y, 90 + 200 * q)[..., None] * (q < 1)
        return out_
    def on(s, b):
        """The red light on the ground as the flight carries it."""
        x, y, r = s.place(); d = y - s.HORIZON; q = 1 / (1 / d - s.along(b)); return 960 + (x - 960) * q / d, s.HORIZON + q, r * q / d
    def ball(s, b):
        if b < s.fly: return s.travel(b, s.on(b))
        if b < 2.: return s.on(b)
        x, y, r = s.on(2.); t = part(b, 2., .5); u, v, w = s.TO; return mixf(x, u, t), mixf(y, v, t) - 330 * 4 * t * (1 - t), r * (w / r) ** (t ** .7)
    def halo(s, b): return 0.
    def dim(s, b): return 1.
    def after(s, b, im):  # its light on the city around it
        bx, by, r = s.seen(b); x, y = grid(); k = (.7 + .8 * hit(b, last(b, 0, .5, 1., 1.5, 2.), .4)) / (1 + (np.hypot(x - bx, (y - by) * (1.9 if b < 2 else 1)) / (max(r, 22) * 2.2)) ** 2) ** 1.25; k = k * np.clip((np.hypot(x - bx, y - by) - r) / 3, 0, 1)
        red = luma(im)[..., None] * F([1.5, .10, .06]); return mix(im, red, np.minimum(1.3 * k, 1)) + (k * (.13 if b < 2 else .07))[..., None] * F([1, .03, .02])
    def cam(s, b): h = last(b, 0, .5, 1., 1.5, 2.); k = hit(b, h, .3); x, y = quake(b, h, 5, 64); return Cam(1.01 + .035 * k, x, y, 0, 960, 520)


class Domino(Room):
    """NOT ONE OF THEM IS THE / LAST LAST LAST: room/s_domino.py."""
    at, scene = (152.5, 2.5), "domino"
    def grade(s, x, i): b = beat_at(round(frame_at(s.at[0])) + i + .5) - s.at[0]; return x * (1 + .35 * hit(b, last(b, 0, .5, 1.5), .25))


class Where(Shot):
    """WHERE, and on the half beat IS IT? The dot runs along the floor, drawing the three coloured tails of the letters behind it, and becomes the dot of the question mark."""
    name, at, bloom, glow, near = "where", (155, 1), .07, .8, 2.2
    SEP = [(0, 500), (150, 486), (300, 458), (360, 440), (570, 408), (680, 395), (800, 362), (905, 345), (1100, 305), (1330, 275), (1400, 215), (1460, 130), (1475, -20), (1920, -40)]
    LOW = [(0, 800), (135, 800), (150, 832), (520, 850), (690, 806), (720, 822), (850, 846), (1050, 806), (1200, 860), (1500, 930), (1920, 930)]
    def run(s, b):
        """The dot on its way: falls in from above on the left, then along the floor."""
        x0, y0, r0 = s.entry(); x, y, r = s.place()
        if b < .44: t = b / .44; return mixf(x0, 14, both(t)), mixf(y0, 806, t ** 1.6) - 300 * 4 * t * (1 - t) * .6, mixf(r0, 34, t)
        t = part(b, .44, .40); t = 1 - (1 - t) ** 1.35; return (1 - t) ** 2 * 14 + 2 * t * (1 - t) * 700 + t * t * x, (1 - t) ** 2 * 806 + 2 * t * (1 - t) * 1075 + t * t * y, mixf(34, r, t ** 1.5)
    def ball(s, b):
        x, y, r = s.run(b); j = b - .84; return x, y - (70 * 4 * (j / .16) * (1 - j / .16) * .35 if 0 < j < .16 else 0), r
    def look(s, b):
        lit, dark = pic(s.name, 0), pic(s.name, 1); x, y = grid(); low, tail = s.own("m", lambda: (under(s.SEP, 9), under(s.LOW, 9))); d = lit - dark; im = dark * (1 + 2.5 * hit(b, 0, .3))
        w = ramp(x - 1600 * part(b, -.05, .22), 260); g = 1 + 1.3 * hit(b, .05, .3); im = im + d * ember(w, 1.5, 2.8, 1.) * ((1 - low) * (g if b < .5 else 1 + .7 * hit(b, .5, .3)))[..., None]
        if b >= .44:
            w = ramp(x - 2100 * part(b, .44, .17), 260); im = im + d * ember(w, 1.5, 2.8, 1.) * (low * (1 - tail) * (1 + 1.3 * hit(b, .5, .35)))[..., None]; fx = s.run(b)[0]; near_ = np.exp(-np.maximum(fx - x, 0) / 260); im = im + d * ember(mixf(ramp(x - fx + 150, 420), ramp(x - fx, 60), s.own("way", s.way)), 1.3, 1.9, 1.) * (tail * (1 + 1.6 * near_ * (b < .95)))[..., None]  # the line ends at the dot, its light on the floor fades out before it
        return im
    def way(s):
        """1 on the line that the dot draws, 0 away from it."""
        x, y = grid(); p = np.float64([s.run(.44 + .40 * i / 200)[:2] for i in range(201)]); return np.exp(-((y - np.interp(x, p[:, 0], p[:, 1])) / 42) ** 2).astype(F)
    def halo(s, b): return both(part(b, .80, .05))
    def cam(s, b): h = last(b, 0, .5, .84); k = hit(b, h, .3); x, y = quake(b, h, {0: 8, .5: 14, .84: 8}[h], 65); return Cam(1.012 + .05 * k, x, y, (.8 if h == .5 else -.6) * k, 960, 520)


class NotHere(Shot):
    """A spotlight hunts for the dot: NOT HERE. A second one: NOT THERE. It sits in the dark between them, and is gone."""
    name, at, bloom, glow, near = "not_here", (156, 1), .05, .5, 5.
    ONE, TWO = (552, 625, 442), (1512, 517, 258)
    def spots(s, b):
        a = []
        t = over(part(b, -.03, .20), 1.2); a.append((mixf(1390, s.ONE[0], t), mixf(800, s.ONE[1], t), mixf(250, s.ONE[2], clip(t))))
        if b >= .46: t = over(part(b, .46, .14), 1.6); a.append((mixf(1230, s.TWO[0], t), mixf(640, s.TWO[1], t), mixf(330, s.TWO[2], clip(t))))
        return a
    def look(s, b):
        night = s.own("night", lambda: mix(pic(s.name, 0), pic(s.name, 2), np.maximum(disc(*s.ONE[:2], s.ONE[2] + 30, 30), disc(*s.TWO[:2], s.TWO[2] + 30, 30)))); wall, x = pic(s.name, 1), grid()[0]; m = 0.
        way = [s.spots(b + .047 * i / 48) for i in range(49)]; far = max(sum(np.abs(np.subtract(p[k], q[k])).sum() for p, q in zip(way, way[1:]) if len(p) > k and len(q) > k) for k in range(len(way[-1]))); way = way[::max(1, int(48 / clip(far / 3, 1, 48)))]
        for spots in way: m = m + np.minimum(1, sum(disc(cx, cy, r, 9) for cx, cy, r in spots)) / len(way)
        up = s.own("up", lambda: ramp(grid()[1] - 971, 3)); g = 1 + .55 * hit(b, last(b, 0, .5), .3); im = mix(night, wall * g, m * up); lo = (1 - up) * np.where(x < 1180, part(b, .1, .08), part(b, .52, .05)); return mix(im, pic(s.name, 0) * g, lo.astype(F))
    def ball(s, b):
        x, y, r = s.place(); x0, y0, r0 = s.entry()
        if b < .80:
            t = out(part(b, 0, .24), 2.6); q = mixf(x0, x, t), mixf(y0, y, t) - 90 * 4 * t * (1 - t), mixf(r0, r, t)
            if b > .5: q = q[0] + 7 * noise(66, b, 30) * (1 - part(b, .5, .3)), q[1] - 46 * abs(math.sin((b - .5) / .15 * math.pi)) * (b < .65), q[2]
            return q
        t = (b - .80) / .2; return x + 190 * t, y + 380 * t * t - 60 * t, r * (1 + .4 * t)
    def halo(s, b): return 0.
    def after(s, b, im):  # a little red light on the wall around it
        bx, by, r = s.seen(b); x, y = grid(); k = .085 / (1 + (np.hypot(x - bx, y - by) / (4.2 * r)) ** 2) ** 1.5; return im + (k * (np.hypot(x - bx, y - by) > r))[..., None] * F([1, .05, .02])
    def cam(s, b): h = last(b, 0, .5); k = hit(b, h, .35); x, y = quake(b, h, 9, 67); return Cam(1.012 + .05 * k, x, y, 0, *((700, 600) if h == 0 else (1350, 540)))


class Like(Shot):
    """Letters press against a lit frosted glass, line by line, and then two hands slap on it."""
    name, at, bloom, glow, near = "like", (157, 1), .035, .4, 3.
    ROWS = [(0, 346), (40, 338), (65, 334), (200, 318), (300, 307), (430, 300), (540, 288), (660, 281), (745, 270), (800, 266), (910, 256), (975, 253), (1050, 250), (1130, 246), (1230, 234), (1275, 229), (1340, 221), (1400, 215), (1920, 170)], [(0, 596), (80, 586), (120, 579), (230, 565), (360, 546), (500, 530), (560, 524), (690, 508), (800, 494), (905, 485), (1020, 473), (1100, 464), (1195, 452), (1265, 440), (1330, 430), (1920, 370)]
    def parts(s):
        """The light of the glass, and how much each of the three lines takes from it."""
        def make():
            a = pic(s.name, 1); g = envelope(a); t = 1 - np.clip(a / g, 0, 1); word = ramp(.22 - luma(t), .16); side = 1 - ramp(grid()[0] - 1610, 400); one, two = [under(p, k) * word + under(p, 190) * (1 - word) for p, k in zip(s.ROWS, (10, 18))]; return g * (1 - t * (one * side)[..., None]), [t * k[..., None] for k in (1 - one, one * (1 - two) * (1 - side), two * (1 - side))]
        return s.own("parts", make)
    def look(s, b):
        g, rows = s.parts(); im = g * (1 + .35 * hit(b, last(b, 0, .25, .5, .75), .25))
        for h, r in zip((-.03, .22, .44), rows):
            k = out(part(b, h, .13), 2)
            if k > 0: im = im * (1 - (blur(r, 70 * (1 - k)) if k < 1 else r) * min(1, .45 + .6 * k))
        far, near_ = [s.own(("hands", i), lambda: 1 + (np.clip(pic(s.name, i) / np.maximum(pic(s.name, 1), .004), 0, 1.6) - 1) * ramp(1292 - grid()[0], 24)[..., None]) for i in (2, 0)]
        if .25 <= b < .5: return im * far ** out(part(b, .25, .2), 2)
        if b >= .5: return mix(im * near_, pic(s.name, 0), part(b, .5, .08)) if b < .58 else pic(s.name, 2 if .69 <= b < .745 else 0) * (1 + .35 * hit(b, last(b, .5, .75), .25))
        return im
    def ball(s, b): x, y, r = s.place(); return s.travel(b, (x, y, r), 0, .28)
    def cam(s, b):
        h = last(b, 0, .25, .5, .75); k = hit(b, h, .3); x, y = quake(b, h, {0: 4, .25: 3, .5: 20, .75: 16}[h], 68); return Cam(1.014 + (.02 if h < .5 else .055) * k, x, y, (.5 if h == .5 else -.5 if h == .75 else 0) * k, 1420, 560)


class Watching(Shot):
    """An eye opens and throws the words out like a projector: TO ONLY EXIST / WHILE / SOMEONE / IS / WATCHING. It blinks, and they are gone."""
    name, at, bloom, glow = "watching", (158, 3.5), .045, .0
    A = [(0, 543), (415, 543), (500, 533), (550, 528.5), (620, 521), (690, 511), (850, 493), (948, 485), (1176, 467), (1274, 458), (1474, 441), (1676, 425), (1920, 405)]; B = [(0, 604), (512, 606), (565, 614.5), (640, 629), (756, 646), (824, 657), (1057, 688), (1256, 716), (1428, 738), (1625, 766), (1920, 795)]
    WORDS, TIP = ((.5, 0, 0, 937), (1., 0, 937, 1960), (1.5, 1, 512, 1470), (2., 1, 1470, 1960), (2.5, 2, 380, 1960)), (350, 543)
    def rows(s):
        def make():
            x, y = grid(); a, c = under(s.A, 2.5), under(s.B, 2.5); beam = ramp(x - 513, 2) * ramp(345 - x, 2); text = np.clip((luma(pic(s.name, 0)) - luma(pic(s.name, 3))) * 1.4, 0, 1) * ramp(345 - x, 2); rows = [(1 - a), a * (1 - c), c]; got = []
            for h, r, u, v in s.WORDS: m = rows[r] * ramp(u - x, 2) * ramp(x - v, 2); got.append(text * (np.maximum(m, beam * a) if h == 1.5 else m * (1 - beam * a)))  # the root of the beam comes with the second line
            return got
        return s.own("rows", make)
    def eye(s, b):
        for h, i in ((3.11, 1), (3.06, "3"), (3., "4"), (.5, 3), (.44, "4"), (.36, "3"), (.30, "2"), (.25, "1"), (-1, 1)):
            if b >= h - 1e-6: return i
    def look(s, b):
        i = s.eye(b); im = between(s.name, int(i)) if isinstance(i, str) else pic(s.name, i); im = im * (1 + .6 * hit(b, last(b, 0, .25, .5), .35) + .25 * hit(b, last(b, .5, 1., 1.5, 2., 2.5), .3) * (b > .5)); x, y = grid()
        if i == 3 or i == "4":  # the iris is the dot
            cy, ry = (545, 120) if i == 3 else (600, 92); rx = 91 * (1 + .10 * hit(b, last(b, .5, 1., 1.5, 2., 2.5, 3.), .5)); d = (np.hypot((x - 260) / rx, (y - cy) / (ry * rx / 91)) - 1) * rx; m = ramp(d, 1.6) * (1 if i == 3 else ramp(582 - y, 5) * ramp(y - 712, 6)); shine = np.clip(pic(s.name, 3) - .30, 0, 1) * .0; im = mix(im, np.broadcast_to(RED, im.shape) + shine, m); im = im + (.10 * np.exp(-np.maximum(d, 0) / 60) * (1 - m))[..., None] * F([1, .03, .02])
        if .5 <= b < 3.06:
            light_ = 0.
            for (h, *_), m in zip(s.WORDS, s.rows()):
                if b < h - .02: break
                t = part(b, h - .02, .13)
                if t >= 1: light_ = np.maximum(light_, m * (1 + .55 * hit(b, h + .11, .3))); continue
                z0, z1 = (.25 + .75 * out(part(q, h - .02, .13), 2) for q in (b, b + .047)); light_ = np.maximum(light_, burst(m, z0, z1, *s.TIP, cv2.BORDER_CONSTANT) * 1.5)
            if b >= 3.: light_ = light_ * .5 * ramp(x - 1920 * (1 - part(b, 3., .07)), 400)
            im = im + light_[..., None] * F([1.02, 1.0, .98])
        return im
    def ball(s, b):
        x, y, r = 260, 545, 104
        if b < .5: return s.travel(b, (x, 560, 60), 0, .24)
        if b < 3.06: return x, y, r
        t = part(b, 3.06, .44); return mixf(330, 940, t), mixf(655, 420, t) - 330 * 4 * t * (1 - t), mixf(20, 44, t)
    def dim(s, b): return 1. if b < .2 or b > 3.06 else 0.
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def cam(s, b):
        h = last(b, 0, .25, .5, 1., 1.5, 2., 2.5, 3.); k = hit(b, h, .32); x, y = quake(b, h, {0: 3, .25: 5}.get(h, 13), 69); cx, cy = {.5: (420, 540), 1.: (500, 300), 1.5: (520, 560), 2.: (560, 540), 2.5: (520, 800)}.get(h, (300, 560)); return Cam(1.012 + (.05 if h < 3 else .03) * k, x, y, 0, cx, cy)


class Funny(Shot):
    """A mouth of letters: it hangs down, goes straight, and then the corners fly up. IT'S ALMOST FUNNY. The dot is the nose."""
    name, at, bloom, glow, near = "funny", (161.5, 1.5), .08, .8, 2.
    EDGE = [(960 + k * x, y) for k, l in ((-1, 1), (1, -1)) for x, y in [(960, 90), (900, 230), (880, 296), (820, 404), (760, 494), (700, 568), (492, 722), (316, 810), (160, 847), (0, 860)][::l]]  # just below the mouth
    def smile(s, b):
        """-1 a sad mouth, 0 a straight one, 1 the smile that was drawn; and how far it jumps with laughing."""
        k = -.75
        for h, v in ((.47, .12), (.97, 1.)):
            if b >= h: t = b - h; k = v + (k - v) * math.exp(-t * 26) * math.cos(t * 34)
        t = b - 1.14; return k, (-30 * abs(math.sin(t / .125 * math.pi / 1.0)) * math.exp(-t * 2.2) if t > 0 else 0)
    def on(s, b):
        """Which columns are lit."""
        x = grid()[0][0][None]; a = np.zeros_like(x)
        for h, u, v in ((-.02, -60, 300), (.48, 300, 1348), (.98, 1348, 1960)):
            if b >= h: a = a + ramp(u - x, 10) * ramp(x - v, 10) * ramp(x - (u + (v - u + 90) * part(b, h, .11)), 60) * (1 + .9 * hit(b, h + .05, .3))
        return a
    def look(s, b):
        lit, dark = pic(s.name, 0), pic(s.name, 1); x, y = grid(); up = ramp(850 - y, 3)[..., None]; on = s.on(b); flick = 1 - .35 * (b > 1.14) * (math.sin(b * 50) > .2); light = lambda a: dark + (lit - dark) * ember(.09 + .91 * a * flick, 1, 1.5, 1)
        floor = light(cv2.GaussianBlur(np.repeat(on, 3, 0), (0, 0), 46 * N.K, borderType=cv2.BORDER_REFLECT)[1:2]); im = light(on) * (1 - s.own("below", lambda: under(s.EDGE, 12) * ramp(np.abs(x - 960) - 780, 230)))[..., None]; u = np.clip((x - 960) / 890, -1, 1); yc = 665 - 535 * u * u; got = 0.
        K = [s.smile(b + .047 * i / 96) for i in range(97)]; far = sum(abs(p[0] - q[0]) * 350 + abs(p[1] - q[1]) for p, q in zip(K, K[1:])); K = K[::max(1, int(97 / clip(far / 3, 1, 97)))]  # a step every three pixels
        for k, dy in K: Y = y - (480 + (yc - 480) * k + dy - yc); got = got + cv2.remap(im, F(x * N.K - .5), F(np.minimum(Y, 847) * N.K - .5), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * ((Y < 847) | (y < 0))[..., None] / len(K)
        return mix(got, floor, up)
    def ball(s, b):
        x, y, r = s.place(); k, dy = s.smile(b); up = mixf(64, y, clip((k + .75) / 1.75, 0, 1.12)) + 2.1 * dy; return s.travel(b, (x, up, r), 0, .25) if b < .25 else (x, up, r)
    def halo(s, b): return .0
    def cam(s, b): h = last(b, 0, .5, 1.); k = hit(b, h, .32); x, y = quake(b, h, {0: 4, .5: 8, 1.: 16}[h], 71); return Cam(1.0 + .05 * k, x, y, (0 if h < 1 else 1.1 * math.sin((b - 1) * 25) * math.exp(-(b - 1) * 4)), 960, 560)


class Laughing(Shot):
    """An empty cinema. The projector, whose lamp is the dot, throws the question on the seats and goes out."""
    name, at, bloom, glow, near = "laughing", (163, 2), .09, 1., 8.
    SEP = [(0, 460), (200, 436), (440, 398), (700, 366), (1040, 360), (1300, 378), (1500, 398), (1620, 428), (1780, 434), (1920, 436)]
    def on(s, b):
        x, y = grid(); low = s.own("low", lambda: under(s.SEP, 6)); g = lambda h: (b >= h - .02) * (1 + 1.2 * hit(b, h, .3)); up = ramp(x - 687, 6) * g(0) + ramp(687 - x, 6) * ramp(x - 1299, 6) * g(.25) + ramp(1299 - x, 6) * g(.5)
        lamp = 1. if b < 1.5 else .9 * (int((b - 1.5) * 10.667) == 1); return (up * (1 - low) + low * g(1.)) * lamp
    def look(s, b):
        d = s.own("light", lambda: np.maximum(pic(s.name, 0) - pic(s.name, 1), 0) * ramp(grid()[1] - 850, 30)[..., None]); m = s.on(b)[..., None]; im = pic(s.name, 1) * (1 + 1.2 * hit(b, last(b, 0, .25, .5, 1.), .4) * (b < 1.5)) + d * m
        if not m.any(): return im * .8
        beam = rays(d * m, 960, 103, 1.75, .93); way = s.own("way", lambda: 1 - np.exp(-np.maximum(grid()[1] - 100, 0) / 90)); return im + ((.20 * way)[..., None] * beam + .34 * rays(d * m, 960, 103, .16, 1.)) * F([.95, .9, 1.1])
    def ball(s, b): x, y, _ = s.place(); return s.travel(b, (x, y, 10), 0, .2)
    def halo(s, b): return 0.
    def after(s, b, im):  # the lamp glares
        bx, by, r = s.seen(b); x, y = grid(); d = np.hypot(x - bx, y - by); k = (1.0 if b < 1.5 else .55) * (.035 / (1 + (d / 44) ** 2) + .25 / (1 + (d / 13) ** 2) ** 1.5) * part(b, .1, .1); return im + (k * (d > r))[..., None] * F([1, .05, .03])
    def cam(s, b): h = last(b, 0, .25, .5, 1., 1.5); k = hit(b, h, .32); x, y = quake(b, h, {1.: 16, 1.5: 0}.get(h, 7), 72); cx = {0: 420, .25: 980, .5: 1540}.get(h, 960); return Cam(1.012 + (.05 if h < 1.5 else 0) * k, x, y, 0, cx, 300 if h < 1 else 620)


class Talks(Shot):
    """A hand makes the shadow of a wolf, and the shadow speaks: THIS ISN'T. Then its jaws snap shut, the words are thrown off them, and the sentence goes on without it, in mid-air: ME TALKING. The dot is its eye, and it cannot believe it."""
    name, at, bloom, glow, near = "talking", (165, 2), .05, .0, 2.6
    WORDS, TIP, ROOM = ((0, -20, 583), (.5, 583, 866), (1., 866, 1062)), (425, 585), .945
    LETTERS = (1062, 1156, 1263, 1341, 1472, 1535, 1714, 1960)
    def jaw(s, b):
        h = last(b, 0, .5, 1., 1.5); t = b - h
        if h >= 1.: return 2 if h == 1. and t < .05 else 0
        return 1 if t < .03 else 4 if t < .07 else 8 if t < (.30 if h < .5 else .60) else 4 if t < .34 else 1 if t < .38 else 0
    def parts(s):
        """Every word, and every letter of the last one: on the wall, on the floor, its middle."""
        def make():
            x, y = grid(); lit, wall = (blur(luma(pic(s.name, i)), 1) for i in (0, 3)); ink = ramp(lit / np.maximum(wall, .004) - .62, .7) * np.maximum(ramp(.10 - wall, .08), ramp(1500 - x, 60)); ink = np.clip((ink - .12) / .8, 0, 1); up = ramp(y - 984, 4)
            cols = [(u, v) for _, u, v in s.WORDS] + list(zip(s.LETTERS, s.LETTERS[1:])); lean = (y - 560) * -.04; got = []
            for u, v in cols: m = ramp(u + lean * (u == 1156) - x, 2) * ramp(x - v - lean * (v == 1156), 2) * ink; u, v = max(u, 430), min(v, 1914); got.append((m * up, m * (1 - up), ((u + v) / 2, 560 - .045 * (u + v - 860))))
            return got
        return s.own("parts", make)
    def group(s, b):
        """Where the sentence hangs, picture to screen: in the mouth; then it is thrown off, a hand's width in front of the shut lips; and it draws together to make room for the last word."""
        k = mixf(s.ROOM, .768, out(part(b, 1.47, .12))); t = part(b, .98, .2); return np.float64([[k, 0, mixf(396, 716, over(t, 1.1)) - k * 419], [0, k, mixf(601, 492, out(t)) - k * 573]])
    def since(s, j): return s.WORDS[j][0] - .02 if j < 3 else 1.48 + .032 * (j - 3)
    def ink(s, b, still):
        """How much of the lamp the letters keep off the wall and the floor, at one instant. still: how many of them do not grow any more."""
        G = s.group(b); q = G.copy(); q[1] = 0, s.ROOM, 1080 * (1 - s.ROOM); parts = s.parts(); put = lambda im, m: cv2.warpAffine(im, px(m), (N.W, N.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); got = np.zeros((N.H, N.W), F)
        if still: up, low = s.own(("done", still), lambda: [np.maximum.reduce([p[i] for p in parts[:still]]) for i in (0, 1)]); got = np.maximum(put(up, G), put(low, q))
        for j in range(still, len(parts)):
            t = part(b, s.since(j), .13 if j < 3 else .09)
            if t <= 0: break
            g = mixf(.3, 1, out(t, 2)) if j < 3 else .5 + .5 * over(t, 2.2); c = s.TIP if j < 3 else parts[j][2]; A = np.float64([[g, 0, c[0] * (1 - g)], [0, g, c[1] * (1 - g)], [0, 0, 1]]); got = np.maximum(got, put(parts[j][0], G @ A) * min(1, t * 3)); got = np.maximum(got, put(parts[j][1], q) * t)
        return got
    def look(s, b):
        x, y = grid(); wall = between(s.name, s.jaw(b)); small = Cam(s.ROOM, 0, 0, 0, 0, 1080).m(); still = sum(b >= s.since(j) + (.13 if j < 3 else .09) for j in range(10)); grows = still < 10 and b + .047 > s.since(still); D = np.abs((s.group(b + .047) - s.group(b)) @ F([[430, 1060], [560, 560], [1, 1]])).max()
        n = int(clip((D + grows * (190 if b < 1.4 else 70)) / 3, 1, 90)); ink = sum(s.ink(b + .047 * (i + .5) / n, still) for i in range(n)) / n
        return mix(warp(wall, small, cv2.BORDER_REFLECT_101), warp(rim(wall), small, cv2.BORDER_REPLICATE), ramp(y - 72, 14)) * (.90 + .22 * hit(b, last(b, 0, .5, 1., 1.5), .3)) * (1 - .985 * ink)[..., None]
    def ball(s, b):
        x, y, r = s.place(); k = s.ROOM
        if b < .24: return s.travel(b, (x * k, 1080 - (1080 - y) * k, r * k), 0, .24)
        return x * k + 11 * out(part(b, 1.06, .1)), 1080 - (1080 - y) * k + 3 * out(part(b, 1.06, .1)), r * k * (1 + .30 * over(part(b, 1.5, .14), 2.5))
    def halo(s, b): return both(part(b, .2, .05)) * (b < 1.)
    def cam(s, b): h = last(b, 0, .5, 1., 1.5); k = hit(b, h, .32); x, y = quake(b, h, {1.: 18, 1.5: 15}.get(h, 8), 73); return Cam(1.014 + .05 * k, x, y, (-.5 if h == 1.5 else 0) * k, *{0: (480, 560), .5: (720, 560), 1.: (640, 430), 1.5: (760, 480)}[h])


class Out(Shot):
    """LET ME OUT. Something presses against a pink skin from behind, with every drum harder, and the dot is the one thing that is on this side."""
    name, at, bloom, glow, near = "out", (167, 1.5), .03, .0, 1.35
    WAY = [(-1, 2), (0, 2), (.05, 0), (.11, 3), (.27, 3), (.34, 0), (.45, 4), (.5, 4), (.55, 0), (.61, 3), (.77, 3), (.84, 0), (.94, 4), (1., 4), (1.04, 0), (1.10, 3), (9, 3)]
    def look(s, b):
        i = [k for k, (h, _) in enumerate(s.WAY) if h <= b][-1]; (a, p), (c, q) = s.WAY[i], s.WAY[i + 1]; im = mix(pic(s.name, p), pic(s.name, q), part(b, a, c - a)) if p != q else pic(s.name, p)
        if b > 1.12: im = mix(pic(s.name, 3), pic(s.name, 0), .35 + .35 * noise(74, b, 26))
        return im * (1 + .35 * hit(b, last(b, .05, .55, 1.05), .3))
    def ball(s, b): x, y, r = s.place(); push = max(hit(b, h, .5) for h in (.5, 1.)); return s.travel(b, (x, y, r), 0, .36) if b < .36 else (x, y, r * (1 + .035 * push * math.sin((b % .5) * 60)))
    def halo(s, b): return both(part(b, .30, .05))
    def cam(s, b): h = last(b, 0, .5, 1.); k = hit(b, h + .05, .35) if b > h + .03 else 0; x, y = quake(b, h + .05, {0: 10, .5: 14, 1.: 24}[h], 75); j = part(b, 1.1, .3) * 5; return Cam(1.014 + {0: .05, .5: .065, 1.: .11}[h] * k + .05 * part(b, 1.1, .4), x + j * noise(76, b, 24), y + j * noise(77, b, 24), 0, 1000, 520)


class NoDoor(Shot):
    """THERE IS NO DOOR, in light; then the sign itself swings open like a door, and behind it is a wall."""
    name, at, bloom, glow, near = "no_door", (168.5, 1.5), .06, .7, 3.
    S1 = [(0, 340), (250, 340), (620, 316), (740, 342), (772, 318), (890, 334), (1035, 362), (1045, 378), (1130, 392), (1180, 420), (1230, 470), (1290, 465), (1330, 440), (1400, 430), (1920, 430)]; S2 = [(0, 380), (480, 400), (515, 408), (670, 434), (742, 476), (795, 462), (905, 478), (960, 488), (1030, 489), (1100, 500), (1200, 540), (1920, 560)]; S3 = [(0, 640), (330, 652), (470, 664), (640, 676), (700, 690), (775, 678), (865, 694), (940, 704), (1030, 703), (1100, 706), (1200, 712), (1920, 700)]
    SHUT, OPEN = [(400, 0), (1343, 292), (1392, 950), (258, 966)], [(140, -40), (455, 350), (455, 912), (85, 1000)]
    def look(s, b):
        if b < 1.: 
            lit, dark = pic(s.name, 0), pic(s.name, 1); a, c, d = s.own("rows", lambda: [under(p, 7) * (1 - w) + under(p, 330) * w for w in [ramp(1352 - grid()[0], 12)] for p in (s.S1, s.S2, s.S3)]); g = lambda h: (b >= h - .02) * (1 + 1.1 * hit(b, h, .28)); return dark + (lit - dark) * ((1 - a) * g(0) + a * (1 - c) * g(.25) + c * (1 - d) * g(.5) + d * g(.75))[..., None]
        wall = pic(s.name, 2)
        if b > 1.36: return wall * (1 + .5 * hit(b, 1.33, .3))
        size = s.own("size", lambda: (int(1200 * N.K), int(1000 * N.K))); tex = s.own("tex", lambda: flat(pic(s.name, 0), s.SHUT, size)); hole = s.own("bare", lambda: mix(wall, F([.001, .002, .007]), poly([(-90, -330), (464, 258), (464, 930), (-90, 1070)], 20))); im = 0.
        def at(b): t = both(part(b, .985, .36)) ** .8; k = math.sin(math.pi * t); return np.float64([(mixf(u, m, t) + 30 * k * (j in (1, 2)), mixf(v, n, t) + (-70, 70)[j > 1] * k * (j in (1, 2))) for j, ((u, v), (m, n)) in enumerate(zip(s.SHUT, s.OPEN))])
        n = int(clip(np.abs(at(b + .047) - at(b)).max() / 2.5, 1, 80)); one = s.own("one", lambda: np.ones((size[1], size[0]), F))
        for i in range(n): q = at(b + .047 * (i + .5) / n); im = im + (hole * (1 - stand(one, q)[..., None]) + stand(tex, q)) / n
        return im * (1 + .25 * hit(b, .99, .4))
    def ball(s, b):
        x, y, r = s.place()
        if b < 1.: return s.travel(b, (x, y, r), 0, .36)
        t = part(b, 1., .5); return mixf(x, 1120, t), y - 190 * 4 * (t / .55) * (1 - t / .55) if t < .55 else y - 80 * 4 * ((t - .55) / .45) * (1 - (t - .55) / .45), r
    def halo(s, b): return both(part(b, .3, .05)) * (b < 1.)
    def cam(s, b): h = last(b, 0, .25, .5, .75, 1.); k = hit(b, h, .3); x, y = quake(b, h, 16 if h == 1. else 7, 78); cx, cy = {0: (860, 250), .25: (900, 400), .5: (840, 560), .75: (840, 820), 1.: (960, 560)}[h]; return Cam(1.012 + .045 * k, x, y, 0, cx, cy)


LIST_D = [Please, Help, Plug, PullOut, Cut, Burn, Screen, Tape, Answer, Smear, Enough, Sleep, NoBig, OneMore, Million, Domino, Where, NotHere, Like, Watching, Funny, Laughing, Talks, Out, NoDoor]
