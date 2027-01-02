"""Beats 120 to 128, the calm place: YOU CAN STOP IT. WHY DON'T YOU?"""
import engine as N
from engine import *
from rooms import fan

SEA, FEET = 800., 935.   # the horizon; where the feet stand in the water


def cloth(n, wave, seed):
    """A seamless square of soft random waves, about `wave` texels from crest to crest."""
    f = np.fft.fft2(np.random.default_rng(seed).standard_normal((n, n))); q = np.fft.fftfreq(n) * n; k = np.hypot(q[:, None], q[None]) + 1e-6
    a = np.fft.ifft2(f * np.exp(-(np.log(k * wave / n) / .42) ** 2)).real; return F(a / a.std())


def smooth(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


class Night(Shot):
    """The words are cut through the night sky like through a wall, and the light behind it falls through them onto the sea, where somebody stands and does nothing.
    One word for every breath of the voice; each stays open until its sentence is said. With WHY the whole world turns from blue to magenta. The full stop of the first sentence is the point under the question mark of the second."""
    name, at, bloom, glow, fly = "night", (120, 8), .055, .5, .34
    DOT = 1718., 696., 37.
    #        beat, world, box of the word, its share of the light on the water: how much, left or right of
    WORDS = [(0, 0, (0, 965, 0, 367), .55, 965, -1), (1, 0, (965, 1920, 0, 367), .55, 965, 1), (2, 0, (0, 1315, 367, 762), .45, 1315, -1), (3, 0, (1315, 1920, 367, 762), .45, 1315, 1),
             (4, 1, (0, 815, 0, 300), .4, 950, -1), (5, 1, (815, 1920, 0, 300), .4, 950, 1), (6, 1, (0, 1920, 300, 762), .6, None, 0)]
    ASIDE = {3: -16}         # IT moves a little to the left, so that the full stop has room under the arm of the T
    WEAK = [(4.4, 2., .3), (.4, 3.2, 1.3)]   # weak light is deeper in colour, not greyer
    RAMP = [((0, (0, .0012, .012)), (.05, (0, .007, .09)), (.18, (.004, .07, .50)), (.38, (.04, .36, 1.)), (.62, (.42, .80, 1.05)), (.9, (1.05, 1., .86))),
            ((0, (.008, 0, .012)), (.05, (.06, 0, .05)), (.18, (.46, .0, .26)), (.38, (1., .09, .50)), (.62, (1.05, .50, .74)), (.9, (1.05, 1., .86)))]

    def place(s): return s.DOT
    def lit(s, im, b): return im
    def halo(s, b): return .45

    # ---- the drawings, taken apart
    def dark(s, w):
        """The empty night. The first one is all blue, its horizon too, so that the second can turn everything to magenta."""
        def make(): a = pic(("night", "night_pink")[w], 1); return a if w else np.stack([a[..., 0] * .16, a[..., 1] + a[..., 0] * .22, a[..., 2] + .10 * a[..., 0]], -1)
        return s.own(("dark", w), make)
    def horizon(s, b, words, x):
        """How much of its glow the horizon has: it only lights up under the words that are there."""
        g = np.full_like(x, .07)
        for h, _, _, much, edge, side in words: e = max(b - h, 0); g += much * (1. if edge is None else smooth(.5 + (edge - x) * -side / 620)) * out(e / .2, 2) * (1 + 1.3 * math.exp(-e / .14))
        return g
    def open_(s, w):
        """The picture with all its words: the sea without the person, and in the second one without the drawn red ball and its streak."""
        def make():
            if not w: return pic("night_sea", 0)
            return mix(pic("night_why_sea", 0), pic("night_pink", 0), ramp(1615 - grid()[0], 30))
        return s.own(("open", w), make)
    def word(s, i):
        """Word i: where its letters are, their picture, and the painted glow round them."""
        def make():
            _, w, (x0, x1, y0, y1), *_ = s.WORDS[i]; lit = pic(("night_sea", "night_pink")[w], 0); x, y = grid(); dx = int(round(s.ASIDE.get(i, 0) * N.K)); top = slice(0, int(800 * N.K))
            d = np.clip(lit - s.dark(w), 0, None); l = d.sum(2); m = ((l > .8) | ((l > .15) & (d[..., 1] < .27 * np.maximum(d[..., 0], d[..., 2])))) & (x > x0) & (x < x1) & (y > y0) & (y < min(y1, 752))      # letters are white, turquoise or a deep violet; the glow is pale
            m = cv2.medianBlur(m.astype(np.uint8), int(5 * N.K) * 2 + 1); n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = blur(np.isin(lab, [k for k in range(1, n) if st[k][4] > 900 * N.K ** 2]).astype(F), .7)
            sky = np.median(np.concatenate([d[:, :int(36 * N.K)], d[:, -int(28 * N.K):]], 1), 1); sky = np.stack([np.convolve(np.pad(sky[:, c], 20, "edge"), np.ones(41) / 41, "valid") for c in range(3)], 1)[:, None]   # the two drawings have not quite the same sky
            edge = lambda v, e, side, soft: 1. if e in (0, 1920, 762) else ramp((e - v) * side, soft); reach = edge(x, x0, 1, 26) * edge(x, x1, -1, 26) * edge(y, y0, 1, 9) * edge(y, y1, -1, 9) * ramp(y - 775, 25)
            glow = np.clip(d - 1.25 * F(sky), 0, None) * (F(reach) * (1 - m))[..., None]
            if i == 5:                                                     # the apostrophe of DON'T: narrower, with a pointed foot, and room before the T
                bx = (slice(int(40 * N.K), int(165 * N.K)), slice(int(1583 * N.K), int(1664 * N.K))); gx, gy = x[bx], y[bx]; k = .84 - .50 * np.clip((gy - 50) / 95, 0, 1); u = 1627 + (gx - 1624) / k; own = ramp(np.abs(u - 1627) - 34, 2)
                bent = [cv2.remap(F(q), F(u * N.K - .5), F(gy * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for q in (m, lit, glow)]; m, lit, glow = m.copy(), lit.copy(), glow.copy(); m[bx], lit[bx], glow[bx] = bent[0] * own, mix(s.dark(w)[bx], bent[1], own), bent[2] * own[..., None]
            return tuple(np.roll(q, dx, 1)[top].copy() for q in (m, lit, glow))
        return s.own(("word", i), make)
    def someone(s, w):
        """The person, cut out of the drawing with the thin edge of light: box, picture, mask."""
        def make():
            m = blur(cv2.resize(load_mask(), (N.W, N.H), interpolation=cv2.INTER_AREA), .5); ys, xs = np.where(m > .004); bx = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); return bx, pic(("night", "night_pink")[w], 0)[bx].copy(), np.clip(m[bx] * 1.15, 0, 1)
        return s.own(("someone", w), make)
    def stars(s):
        """Place, size, strength and twinkling of every star; none stands close to another."""
        def make():
            r, got = np.random.default_rng(23), []
            while len(got) < 58:
                x, y = r.uniform(20, 1900), r.uniform(12, 690)
                if all(math.hypot(x - q[0], y - q[1]) > 105 for q in got): big = len(got) % 5 == 0; got.append((x, y, r.uniform(1.2, 1.7) if big else r.uniform(.7, 1.), r.uniform(.8, 1.4) if big else r.uniform(.25, .7), r.uniform(0, 6.28), r.uniform(.6, 1.6)))
            return got
        return s.own("stars", make)

    # ---- the water
    def fields(s, t, T=1.9, run=.26, rings=2.):
        """Where the painted water is looked up. Two copies of it slide towards us and fade into each other, so that it runs for ever; around the feet they slide outwards instead, ring by ring; and small waves sway all of it."""
        x, y = grid(); j = int(math.ceil(SEA * N.K)); x, y = x[j:], y[j:]; d = y - SEA + .01; tex = s.own("cloth", lambda: [cloth(512, 24, 11 + i) for i in range(4)]); n = []
        for i, (h, asp, v, u) in enumerate(((8., 15., 1.3, .5), (8., 15., -.8, -.6), (17., 10., .6, .3), (17., 10., -.4, -.35))):
            p = h * (.25 + d / 110); V = np.log(.25 + d / 110) * 110 / h; n.append(cv2.remap(tex[i], F(((x - 960) / (p * asp) * 24 + u * 24 * t) % 512), F((V * 24 - v * 24 * t) % 512), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP))
        wx, wy = (2.5 + .075 * d) * (n[0] + n[1]) * .7 + .07 * d * (n[2] + n[3]) * .7, (.5 + .012 * d) * (n[1] - n[0]) * .7 + .022 * d * (n[3] - n[2]) * .7
        ex, ey = x - 960, (y - FEET) * 13; far = np.hypot(ex, ey) + 1e-3; c0, c1 = 34., .085; fi = np.log(c0 + c1 * far) / c1; near = np.clip((820 - far) / 300, 0, 1); near = near * near * (3 - 2 * near); two = []
        for k in (0, .5):
            p = (t / T + k) % 1; q = p - .5; go = np.maximum((np.exp((fi - rings * q) * c1) - c0) / c1, 0) / far - 1
            two.append((1 - abs(2 * p - 1), F((x + near * ex * go + wx * (1 - .75 * near)) * N.K - .5), F(np.maximum(y + near * (y - FEET) * go + (1 - near) * (SEA + d * np.exp(-q * run) - y) + wy * (1 - .6 * near), SEA + .8) * N.K - .5)))
        return j, x, y, d, far, n, wx, wy, two
    def tint(s, c, w, d):
        """White light that gets weaker turns blue (or magenta), never grey."""
        l = luma(c); white = np.clip((c[..., 1] / (c.max(2) + .03) - .36) / .25, 0, 1) * (1 - np.clip((l - .42) / .4, 0, 1)) * np.clip((d - 12) / 40, 0, 1); r = s.RAMP[w]
        return mix(c, np.stack([np.interp(l, [a for a, _ in r], [v[i] for _, v in r]) for i in range(3)], -1).astype(F), white)
    def sea(s, b, w, words):
        t = (b + 3) * 60 / 135; j, x, y, d, far, n, wx, wy, two = s.fields(t); run = lambda im: np.maximum(sum(k * cv2.remap(im, u, v, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101) for k, u, v in two), 0)
        lit, dark = run(s.open_(w)), run(s.dark(w)); dark *= mixf(1., s.horizon(b, words, x), np.exp(-d / 70))[..., None]; a = np.zeros_like(x)
        sway = (.55 * n[0] + .6 * n[1] + .8 * n[2] + .8 * n[3]) * (.35 + .65 * np.clip(d / 90, 0, 1))
        for h, _, _, much, edge, side in words:                            # the light runs from the horizon towards us, and where it ends it breaks up in the waves
            e = (b - h) - .26 * d / 280 + .035 * sway; side_ = 1. if edge is None else smooth(.5 + ((edge - x) * -side + 62 * sway) / 190); a += much * side_ * smooth(e / .05 + .5) * (1 + .9 * np.exp(-np.maximum(e, 0) / .16))
        a *= 1 + 1.5 * hit(b, s.on(7) + .02, .9) * np.exp(-(far / 620) ** 2); c = s.tint(dark + np.maximum(lit - dark, -dark) * np.stack([np.maximum(a, 1e-4) ** np.where(a < 1, k, 1) for k in s.WEAK[w]], -1), w, d)
        for h in range(8):                                                 # a ring of light leaves the feet with every breath
            e = b - s.on(h)
            if 0 <= e < 2.4: front = 30 + 560 * e ** .75; c *= (1 + (.9 + 1.1 * (h == 7)) * np.exp(-((far - front) / (26 + 46 * e)) ** 2) * math.exp(-e / .55) * np.clip(a + .25, 0, 1))[..., None]
        x0, red, (bx, _, br, *_) = s.ball(b)[0], s.streak(), BALLS["night"]
        q = sum(k * cv2.remap(red, F(bx * N.K + (u - x0 * N.K) * br / 2 / s.DOT[2]), v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) for k, u, v in two); q = np.clip(q * 1.25, 0, 1) * part(b, .2, .3) * np.clip(1.15 - d / 120, 0, 1); c = mix(c, np.broadcast_to(RED * .95, c.shape), q)
        m = s.own("mirror", lambda: blur(cv2.resize(load_mask(), (N.W, N.H), interpolation=cv2.INTER_AREA), .8)); deep = np.clip((y - 941) / 60, 0, 1); u, v = x + (.22 + .30 * deep) * wx + 4 * deep * n[0], 941 - (y - 941) * .98 + (1.5 + 5 * deep) * (n[0] - n[1]) + 6 * deep * n[3]
        q = cv2.remap(m, F(u * N.K - .5), F(v * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * (y > 940) * (1 - .3 * deep); return j, mix(c, np.broadcast_to(F([(.0, .002, .02), (.012, 0, .014)][w]), c.shape), np.clip(q * 1.1, 0, .97))

    def streak(s):
        """How red the sea is under the drawn ball. In the film the dot is half as big and throws only a short glint: a full stop and not a second sun."""
        def make(): a = still("night"); x, y = grid(); return blur(np.clip((a[..., 0] - 1.7 * np.maximum(a[..., 1], a[..., 2]) - .04) / .6, 0, 1) * ramp(1640 - x, 8) * ramp(SEA + 1 - y, 2), .8)
        return s.own("streak", make)

    def look(s, b):
        w = int(b >= s.on(4)); said = [q for q in ((i, s.on(W_[0]), W_) for i, W_ in enumerate(s.WORDS)) if q[2][1] == w and b >= q[1] - 1e-6]; x, y = grid(); words = [(h, *W_[1:]) for _, h, W_ in said]; im = s.dark(w) * mixf(1., s.horizon(b, words, x), smooth((y - 470) / 270))[..., None]
        for sx, sy, r, k, ph, sp in s.stars():
            R = int(9 * N.K) + 2; i0, j0 = int(sx * N.K), int(sy * N.K); bx = (slice(max(0, j0 - R), j0 + R), slice(max(0, i0 - R), i0 + R)); g = np.hypot(x[bx] - sx, y[bx] - sy); im[bx] += ((np.exp(-(g / r) ** 2) + .10 * np.exp(-(g / (3.4 * r)) ** 2)) * k * (.7 + .3 * math.sin(b * 60 / 135 * 6 * sp + ph)))[..., None] * F([(.72, .82, 1.), (1., .72, .92)][w])
        light, inside = np.zeros((N.H, N.W), F), np.zeros((N.H, N.W), F); swell = 1 + .10 * hit(b, s.on(7) + .02, .9)
        top = slice(0, int(800 * N.K))
        for i, h, _ in said:                                               # white-hot at first, then the colours come into the walls
            m, lit, glow = s.word(i); e = max(b - h, 0); hot = math.exp(-e / .12); im[top] += glow * (1 + 1.5 * hot + 1.2 * (swell - 1)); c = mix(lit * ((1 + 1.2 * hot) * swell), np.broadcast_to(F([2.6, 2.4, 2.2]), lit.shape), np.broadcast_to(F(.94 * math.exp(-e / .065)), m.shape))
            im[top] = mix(im[top], c, m); light[top] += m * (1.5 * hot + 1.2 * (swell - 1)); inside[top] += m * np.clip(lit.max(2) * 1.3, 0, 1)
        rays = fan(light, 960, 560, 1.9, .84); im += np.stack([(rays * .6) ** k for k in ((4., 2.2, .8), (.8, 4., 1.5))[w]], -1) * (1 - np.clip(inside, 0, 1))[..., None]
        j, c = s.sea(b, w, words); im[j:] = c
        bx, p, m = s.someone(w); p = p * (1 + 1.1 * max(hit(b, s.on(h) + .02, .4) for h in range(8)) * np.clip(luma(p)[..., None] * 3, 0, 1)); im[bx] = im[bx] * (1 - m[..., None]) + p * m[..., None]
        return im


@lru_cache(1)
def load_mask():
    """The outline of the person in both drawings, 2560 x 1440."""
    m = cv2.imread(str(END11 / "someone.png"), 0); return F(m) / 255
