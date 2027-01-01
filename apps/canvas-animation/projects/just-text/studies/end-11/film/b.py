"""Beats 56 to 84: I CAN'T STOP, SOMEONE TAKE THE WORDS OUT OF ME, ME."""
import engine as N  # N.W, N.H, N.K: the size of the canvas that is being drawn on
from engine import *
from rooms import Room


class CantStop(Room): at, scene = (56, 8), "stop8"
class Ribbon(Room): at, scene = (64, 12), "ribbon"


class Me(Shot):
    """Two letters of frosted glass, and the dot inside them like a fly in a lamp: on every drum it hits a wall, and the hit runs through the glass. From the third on the glass splits where it is hit, and the splinters catch the light each in its own way; with the last one both letters burst, and the dot is off.
    One piece can be followed: it comes loose in the right wall of the M, the dot knocks it through into the E, where it sticks and splits the glass, and the M keeps the hole."""
    at, bloom, flat, subs, glow, big, shutter, edge = (76, 8), .10, True, 5, 0., 1.5, .3, cv2.BORDER_CONSTANT
    M = [(46, 78), (488, 78), (682, 358), (880, 78), (1238, 78), (1238, 952), (918, 952), (918, 560), (732, 952), (618, 952), (424, 560), (424, 952), (46, 952)]
    E = [(1258, 78), (1872, 78), (1872, 312), (1518, 312), (1518, 412), (1830, 412), (1830, 588), (1518, 588), (1518, 690), (1878, 690), (1878, 952), (1258, 952)]
    WAY = [(0, 112, 905), (.5, 300, 126), (1, 520, 655), (1.5, 684, 412), (2, 675, 905), (2.5, 1010, 124), (3, 1192, 480), (3.5, 1060, 905), (4, 1250, 330), (4.5, 1826, 160), (4.75, 1420, 122), (5, 1302, 500), (5.5, 1784, 500), (6, 1302, 520), (6.25, 1400, 905),
           (6.5, 1832, 760), (6.75, 1150, 905), (7, 1010, 124), (7.25, 690, 412), (7.5, 682, 560)]  # at 4 it breaks through the wall into the E, between 6.5 and 6.75 back into the M
    R = 41
    CHIP, STUCK, LOOSE, OUT = [(1239, 250), (1239, 426), (1122, 346)], (1326, 354, 196), 3., 4.          # the piece; its middle and turn in the E; when it comes loose and when it goes
    BLOWS = [(2., 675, 915, 210), (3., 1215, 480, 90), (4., 1168, 346, 60), (6.75, 1150, 925, 0), (7., 1010, 100, 0), (7.25, 690, 395, 0)], [(4.1, 1398, 350, 60), (4.5, 1840, 140, 0), (5., 1290, 500, 90), (6.5, 1850, 760, 120)]  # when and where the glass splits, and how much of it
    def pieces(s):
        """The splinters: a map of their numbers; when each place comes loose; how each of them is tilted; the cracks between them, when they are there, and the dark beside them."""
        def make():
            x, y = grid(); rng = np.random.default_rng(21); wob = blur(rng.standard_normal((N.H, N.W)).astype(F), 42); wob /= wob.std(); who, when = np.zeros((N.H, N.W), np.int32), np.full((N.H, N.W), 99., F); base = 1
            for outline, blows in zip((s.M, s.E), s.BLOWS):
                inside = poly(outline, 0) > .5; d = np.stack([np.hypot(x - u, y - v) for _, u, v, _ in blows]); mine = (d - F([w for *_, w in blows])[:, None, None]).argmin(0)
                for j, (t, u, v, _) in enumerate(blows):
                    n = 10; cut = np.sort((np.arange(n) + .5 + rng.uniform(-.42, .42, n)) * math.tau / n); dx, dy = x - u + 5 * wob, y - v - 5 * wob; sec = np.searchsorted(cut, np.arctan2(dy, dx) % math.tau) % n; ring = 0
                    for lo, hi in ((50, 130), (190, 430)):  # a web: straight from one long crack to the next
                        R = rng.uniform(lo, hi, n); ax, ay = R * np.cos(cut), R * np.sin(cut); k = (sec - 1) % n; a0, a1, b0, b1 = ax[k], ay[k], ax[sec], ay[sec]; ring = ring + ((b0 - a0) * (dy - a1) - (b1 - a1) * (dx - a0) < 0).astype(int)
                    m = (mine == j) & inside; who[m] = (base + sec * 3 + ring)[m]; when[m] = np.where(ring < 2, t + d[j] / 3200, 7.5)[m]; base += 3 * n
            m = poly(s.CHIP, 0) > .5; who[m] = base; when[m] = s.LOOSE; base += 1
            tilt = rng.uniform(.45, 1., base)[:, None] * np.stack([np.cos(a := rng.uniform(0, math.tau, base)), np.sin(a)], 1); tilt[-1] = 1.5, -.7; e = np.zeros(who.shape, np.uint8); e[:, 1:] |= (who[:, 1:] != who[:, :-1]) & (who[:, 1:] * who[:, :-1] > 0); e[1:] |= (who[1:] != who[:-1]) & (who[1:] * who[:-1] > 0)
            far = cv2.distanceTransform(1 - e, cv2.DIST_L2, 5) / N.K; k = int(7 * N.K) | 1; return who, when, tilt.astype(F), np.exp(-(far / 1.05) ** 2) * (.3 + 1.5 * rng.random(base).astype(F)[who] ** 2), cv2.erode(when, np.ones((k, k), np.uint8)), np.exp(-((far - 3.2) / 2.) ** 2)
        return s.own("pieces", make)
    def broken(s, col, d, b, x, y):
        """The light in the glass, seen through its splinters."""
        who, when, tilt, crack, start, shade = s.pieces(); gx, gy = grid(); on = np.clip((b - when) / .05, 0, 1) * np.minimum(d / 48, 1); go = np.clip((b - start) / .05, 0, 1); tx, ty = tilt[who, 0] * on, tilt[who, 1] * on; away = np.hypot(gx - x, gy - y) + 1
        im = cv2.remap(col, F((gx + 44 * tx) * N.K - .5), F((gy + 44 * ty) * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * np.clip(1 + .78 * (tx * (x - gx) + ty * (y - gy)) / away, .15, 2)[..., None]
        soft = blur(col, 9); return im * (1 - .5 * shade * go)[..., None] + (crack * go)[..., None] * (2.2 * soft + .9 * luma(soft)[..., None] + .02)
    def flying(s, b):
        """The letters as they fly apart: every splinter turns over, some come past the camera, and there is a cloud of small ones between them."""
        C = F([682, 560]); VP = F([960, 540])
        def make():
            whole = s.glass(7.499); who = s.pieces()[0]; rng = np.random.default_rng(5); big, small = [], []
            for n in range(1, who.max()):  # without the piece that is in the E now
                m = (who == n).astype(np.uint8); x, y, w, h = cv2.boundingRect(m)
                if w * h == 0 or m[y:y + h, x:x + w].sum() < 160 * N.K ** 2: continue
                q = int(3 * N.K); x0, y0, x1, y1 = max(x - q, 0), max(y - q, 0), min(x + w + q, N.W), min(y + h + q, N.H); al = cv2.GaussianBlur(m[y0:y1, x0:x1].astype(F), (0, 0), .8 * N.K); mo = cv2.moments(m, True); c = F([mo["m10"] / mo["m00"], mo["m01"] / mo["m00"]]) / N.K
                rim = np.clip(al * (1 - cv2.GaussianBlur(al, (0, 0), 3 * N.K)) * 3, 0, 1)[..., None]; im = whole[y0:y1, x0:x1]; im = im + rim * (im.mean((0, 1)) * 1.6 + .03); d = c - C; l = float(np.hypot(*d)) + 1; size = math.sqrt(mo["m00"]) / N.K
                big.append(dict(im=np.dstack([im * al[..., None], al]).astype(F), at=F([x0, y0]) / N.K, c=c, go=d / l * rng.uniform(.6, 1.3) * (240 + 52000 / (l + 90)) + rng.normal(0, 70, 2), z=rng.uniform(-.5, .95) if size > 60 else rng.uniform(0, 1.3), spin=rng.normal(0, 2.2), axis=rng.uniform(0, math.pi), roll=rng.choice((-1, 1)) * rng.uniform(1.5, 6.)))
            al, im = s.shard(7.49, .8); ys, xs = np.nonzero(al > .01); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; c = F(s.STUCK[:2]); big.append(dict(im=np.dstack([im, al])[y0:y1, x0:x1].astype(F), at=F([x0, y0]) / N.K, c=c, go=F([-420, 130]), z=1.02, spin=2.6, axis=.5, roll=3.4))
            v, u = np.nonzero(who[::4, ::4])
            for i in rng.choice(len(u), 330, replace=False):
                c = F([u[i], v[i]]) * 4 / N.K; d = c - C; l = float(np.hypot(*d)) + 1; a = np.sort(rng.uniform(0, math.tau, rng.integers(3, 5))); r_ = rng.uniform(.5, 1.2, len(a)) * rng.choice((6, 10, 17, 27), p=(.4, .32, .2, .08))
                small.append(dict(p=np.stack([np.cos(a) * r_, np.sin(a) * r_]), c=c, rgb=whole[v[i] * 4, u[i] * 4] * rng.uniform(.9, 1.9) + .02, go=d / l * rng.uniform(.25, 1.6) * (260 + 60000 / (l + 90)) + rng.normal(0, 150, 2), z=rng.uniform(-.8, 1.5), spin=rng.normal(0, 7), axis=rng.uniform(0, math.pi), roll=rng.normal(0, 13)))
            return sorted(big, key=lambda g: g["z"]), small
        big, small = s.own("flying", make); u0 = b - 7.5; im = np.zeros((N.H, N.W, 3), F)
        def pose(g, u):
            """Its turning, and where its middle is."""
            k = 1 / max(.2, 1 - 1.45 * g["z"] * u); p = VP + (g["c"] + g["go"] * (1 - math.exp(-u / .24)) + F([0, 260 * u * u]) - VP) * k; th = g["roll"] * u; ct = math.cos(th); ct = ct if abs(ct) > .02 else .02; ca, sa = math.cos(g["axis"]), math.sin(g["axis"]); q = g["spin"] * u
            return np.float64([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]]) @ np.float64([[ca, -sa], [sa, ca]]) @ np.diag([ct, 1.]) @ np.float64([[ca, sa], [-sa, ca]]) * k, p, k, (.5 + 1.5 * abs(math.sin(th * 1.3 + g["axis"])) ** 4) * (1.3 * math.exp(-u / .05) + 1.15 * math.exp(-u / .36))
        for g in big + small:  # each of them blurred along its own way
            glass = "im" in g; h, w = g["im"].shape[:2] if glass else (0, 0); corner = (np.float64([[0, w, 0, w], [0, 0, h, h]]) / N.K).T + g["at"] - g["c"] if glass else g["p"].T
            at = lambda u: (lambda A, p, k, l: ((A @ corner.T).T + p, A, p, k, l))(*pose(g, max(0, u))); q0, q1 = at(u0)[0], at(u0 + .047)[0]; n = int(clip(np.abs(q1 - q0).max() * N.K / 2.2, 3, 110)); way = [at(u0 + .047 * j / (n - 1)) for j in range(n)]
            every = np.vstack([q[0] for q in way]); lo = np.maximum(np.floor(every.min(0) * N.K).astype(int) - 14, 0); hi = np.minimum(np.ceil(every.max(0) * N.K).astype(int) + 14, (N.W, N.H)); size = tuple(int(v) for v in hi - lo)
            if min(size) < 2: continue
            acc = np.zeros((size[1], size[0], 4), F)
            for pts, A, p, k, glow in way:
                if glass:
                    o = -(p - VP) / (np.hypot(*(p - VP)) + 1) * 7 * k; M = lambda p: np.column_stack([A, (A @ (g["at"] - g["c"]) + p) * N.K - lo]); back, face = (cv2.warpAffine(g["im"], M(q), size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) for q in (p + o, p)); back *= F([.3 * glow] * 3 + [1]); face *= F([glow] * 3 + [1]); acc += back * (1 - face[..., 3:]) + face
                else: one = np.zeros_like(acc); cv2.fillConvexPoly(one, np.int32((pts * N.K - lo) * 16), (*(float(v) for v in g["rgb"] * glow * 1.3), 1.), cv2.LINE_8, 4); acc += one
            acc /= n; box_ = im[lo[1]:hi[1], lo[0]:hi[0]]; box_ *= 1 - acc[..., 3:]; box_ += acc[..., :3]
        gx, gy = grid(); return im + (3. * math.exp(-u0 / .05) / (1 + (np.hypot(gx - C[0], gy - C[1]) / 130) ** 2.2))[..., None] * F([.30, .48, 1.2])
    def place(s): return 682, 560, s.R
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def cut(s): return None
    def ball(s, b):
        w = s.WAY
        for (a, x, y), (c, u, v) in zip(w, w[1:]):
            if b < c:
                k = (b - a) / (c - a); r = mixf(59, s.R, out(part(b, 0, .3)))
                return mixf(x, u, k), mixf(y, v, k), r
        t = part(b, 7.63, .30); return 682 + 1560 * t ** 1.5, 560 - 60 * math.sin(math.pi * min(1, t * 2)) - 330 * t ** 1.6, s.R * (1 + .25 * t)  # the way is free
    def power(s, b): return 1. + .35 * part(b, 2.5, 5)
    def shard(s, b, light_):
        """The loose piece in the wall, on its way or where it sticks, as cut glass: how much it covers, its light."""
        t, j = out(part(b, s.OUT, .15), 2), out(part(b, s.LOOSE, .14), 3); P = np.float64(s.CHIP); c = P.mean(0); a = math.radians(mixf(-13 * j, s.STUCK[2], t)); q = (P - c) * (1 - .07 * j * (1 - t)) @ np.float64([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + c + mixf(np.float64([13, -4]) * j, np.float64(s.STUCK[:2]) - c, t); al = poly(q, 1.2); d = cv2.distanceTransform((al > .5).astype(np.uint8), cv2.DIST_L2, 5) / N.K; mid = q.mean(0)
        face = sum(poly([q[i], q[i - 1], mid], 0) * (.16 + 1.15 * abs(math.cos(a * 1.3 + 1.15 * i + .5)) ** 2) for i in range(3)); u, v, _ = s.ball(b); near = s.power(b) * (1.5 / (1 + (math.hypot(u - mid[0], v - mid[1]) / 300) ** 2) + .16 + .25 * light_); return al, (al * near)[..., None] * (face[..., None] * F([.34, .62, 1.15]) + (np.exp(-(d / 2.4) ** 2) * 1.5 + np.exp(-((d - 12) / 6) ** 2) * .22)[..., None] * F([.9, 1., 1.2]))
    def letters(s, bitten=False):
        def make():
            M = s.M if not bitten else s.M[:5] + [s.CHIP[0], s.CHIP[2], s.CHIP[1]] + s.M[5:]; m = [poly(p, 0) for p in (M, s.E)]; x, y = grid(); got = []
            for i, a in enumerate(m):
                d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5) / N.K; gy, gx = np.gradient(blur(a, 7)); l = np.hypot(gx, gy) + 1e-6
                got.append((a, d, -gx / l, -gy / l, np.exp(-(d / 2.2) ** 2) * a, np.exp(-((d - 13) / 9) ** 2) * a))
            # the back of the blocks, seen through the frosted front: the same outline, further away, and the edges that run to it
            deep = []
            for p in (M, s.E):
                far = [(960 + (u - 960) * .925, 500 + (v - 500) * .925) for u, v in p]; c = np.zeros((N.H, N.W), np.uint8)
                cv2.polylines(c, [np.int32(np.float32(far) * N.K * 16)], True, 255, max(1, int(3 * N.K)), cv2.LINE_AA, 4)
                for (u, v), (q, r) in zip(p, far): cv2.line(c, (int(u * N.K * 16), int(v * N.K * 16)), (int(q * N.K * 16), int(r * N.K * 16)), 190, max(1, int(2.4 * N.K)), cv2.LINE_AA, 4)
                f = blur(c.astype(F) / 255, 1.6); deep.append((f, blur(poly(far, 0), 3)))
            got = [g + e for g, e in zip(got, deep)]
            rng = np.random.default_rng(4); grain = blur(rng.standard_normal((N.H, N.W)).astype(F), 1.3) * 1.6 + blur(rng.standard_normal((N.H, N.W)).astype(F), 34) * 26
            return got, grain / grain.std()
        return s.own(("letters", bitten), make)
    def sight(s, mask, x, y, r):
        """How much of the lamp each place in the letter can see."""
        n, na, nr = 16, int(1500 * N.K), int(1700 * N.K); acc = np.zeros((N.H, N.W), F)
        for i in range(n):
            a = i / n * math.tau; c = ((x + .8 * r * math.cos(a)) * N.K, (y + .8 * r * math.sin(a)) * N.K)
            p = cv2.warpPolar(mask, (nr, na), c, 1700 * N.K, cv2.WARP_POLAR_LINEAR | cv2.INTER_LINEAR | cv2.WARP_FILL_OUTLIERS); p[:, :2] = 1; p = np.minimum.accumulate(p, 1)
            acc += cv2.warpPolar(p, (N.W, N.H), c, 1700 * N.K, cv2.WARP_POLAR_LINEAR | cv2.INTER_LINEAR | cv2.WARP_FILL_OUTLIERS | cv2.WARP_INVERSE_MAP)
        return acc / n
    def glass(s, b):
        """Both letters with the lamp in them."""
        (glass, grain), (gx, gy) = s.letters(b >= s.LOOSE), grid(); x, y, r = s.ball(b); p = s.power(b); im = np.zeros((N.H, N.W, 3), F); voice = s.drum(b, "voice") if b < 7.45 else .8
        hits = [(h, u, v) for h, u, v in s.WAY if h <= b]; away = np.hypot(gx - x, gy - y)
        for i, (a, d, nx, ny, rim, bevel, back, plate) in enumerate(glass):
            home = (x < 1248) == (i == 0); g = cv2.erode(a, np.ones((3, 3), np.uint8))
            if home:
                see = s.sight((a > .5).astype(F), x, y, r); direct = see * (1.25 / (1 + (away / 175) ** 2) + .10)
            else:  # a little comes through the two walls
                direct = .075 / (1 + (away / 420) ** 2) * np.ones((N.H, N.W), F)
            direct = direct * a; soft = np.zeros((N.H, N.W), F)
            for q, k in ((60, .30), (170, .42), (420, .5)): soft += k * blur(direct, q) / np.maximum(blur(a, q), .12)
            wave = 0.
            for h, u, v in hits[-3:]:  # the hit runs through the glass
                e = b - h
                if e < .9 and ((u < 1248) == (i == 0)): wave = wave + a * .62 * np.exp(-((np.hypot(gx - u, gy - v) - 1500 * e) / (70 + 240 * e)) ** 2) * math.exp(-e * 3.4)
            lift = a * (.74 + .24 * voice) * p * (.80 + .20 * plate); near, far = np.clip((direct + wave) * lift, 0, 3), np.clip(soft * .58 * lift, 0, 2); t = near + far  # the side walls are a little darker than the back
            # two lights: what comes straight from the lamp is sky blue to white, what the glass hands on is violet; the E is pink, with violet shadows
            hot = [(0, (0, 0, 0)), (.12, (.02, .06, .22)), (.3, (.05, .20, .62)), (.6, (.16, .50, .95)), (.95, (.62, .90, 1.10)), (1.4, (1.05, 1.15, 1.25)), (3, (1.6, 1.7, 1.8))] if i == 0 else [(0, (0, 0, 0)), (.12, (.17, .015, .09)), (.3, (.50, .045, .28)), (.6, (.92, .20, .52)), (.95, (1.08, .66, .82)), (1.4, (1.2, 1.02, 1.08)), (3, (1.7, 1.6, 1.7))]
            cool = [(0, (0, 0, 0)), (.10, (.034, .010, .12)), (.35, (.21, .045, .56)), (.7, (.50, .17, 1.0)), (2, (.95, .55, 1.3))] if i == 0 else [(0, (0, 0, 0)), (.10, (.045, .008, .13)), (.35, (.24, .03, .50)), (.7, (.62, .09, .82)), (2, (1.1, .4, 1.1))]
            col = sum(np.stack([np.interp(l, [q for q, _ in st], [c[j] for _, c in st]) for j in range(3)], -1).astype(F) for l, st in ((near, hot), (far, cool)))
            if b > 1.98: col = s.broken(col, d, b, x, y)
            lx, ly = (x - gx) / np.maximum(away, 1), (y - gy) / np.maximum(away, 1); face = np.clip(.5 - .5 * (nx * lx + ny * ly), 0, 1)
            col *= (1 + .035 * grain)[..., None]; col += ((rim * 1.5 + bevel * .34) * (.25 + .9 * face) * np.minimum(t + .05 * p, 1.6))[..., None] * F([.80, .88, 1.05]) + (back * a * (.16 * t + .012 * p))[..., None] * F([.9, .92, 1.])
            im += col * a[..., None]
        if b >= s.LOOSE:  # the piece
            k = int(clip((s.OUT + .15 - b) * 300, 1, 45)) if s.OUT - .05 < b < s.OUT + .15 else 9 if b < s.LOOSE + .14 else 1; got = [s.shard(b + .047 * (i + .5) / k, voice) for i in range(k)]; al = sum(g[0] for g in got) / k; im = im * (1 - .8 * al)[..., None] + sum(g[1] for g in got) / k
        # the ball is red light too
        im += (p * .55 * np.exp(-(away / 92) ** 1.25) * (glass[0][0] + glass[1][0]))[..., None] * F([1., .05, .10])
        h = max([t for l in s.BLOWS for t, *_ in l if t <= b], default=None)
        if h is not None and b - h < .3: im = im + (1.5 * math.exp(-(b - h) / .07) / (1 + (away / 46) ** 2.4) * (glass[0][0] + glass[1][0]))[..., None]  # a blow that splits the glass
        return im
    def look(s, b):
        im = s.glass(b) if b < 7.5 else s.flying(b); gx, gy = grid()
        # a dark brushed mirror under them
        floor, comb = s.own("floor", lambda: (np.clip((gy - 957) / 5, 0, 1), s.brushed())); q = F((1916 - gy) * N.K - .5); low = cv2.remap(cv2.GaussianBlur(im, (0, 0), sigmaX=5 * N.K, sigmaY=26 * N.K), gx * N.K - .5, q, cv2.INTER_LINEAR)
        return im * (1 - floor)[..., None] + low * (floor * .50 * comb * (1 - .55 * np.clip((gy - 957) / 123, 0, 1)))[..., None]
    def brushed(s):
        rng = np.random.default_rng(8); r = cv2.GaussianBlur(rng.standard_normal((N.H, N.W)).astype(F), (0, 0), sigmaX=150 * N.K, sigmaY=1.3 * N.K); return np.clip(1 + .13 * r / r.std(), .5, 1.5)
    def cam(s, b):
        h = max(q for q, _, _ in s.WAY if q <= max(b, 0)); i = [q for q, _, _ in s.WAY].index(h); nx = (s.WAY[i][1] - 960) / 960; ny = (s.WAY[i][2] - 515) / 515; k = hit(b, h, .28)
        z, cx, cy, go = next(q[1:] for q in ((2, 1, 960, 515, 0), (3, 1.62, 690, 560, .45), (4.48, 1.72, 1235, 395, .16), (5, 1, 960, 515, 0), (6, 1.5, 1540, 400, .45), (9, 1, 960, 515, 0)) if b < q[0]); u, v, _ = s.ball(b)  # three looks from close by, in which the camera is pulled along by the dot
        if z > 1: cx, cy = mixf(cx, u, go), mixf(cy, v, go)
        x, y = (960 - cx) * (z > 1), (540 - cy) * (z > 1); g = 1 + 1.5 * part(b, 1.5, 6); return Cam(z * (1.0 + .035 * k * g), x + 15 * z * k * nx * g + (26 * k * noise(91, b, 14) if b > 7.45 else 0), y + 13 * z * k * ny * g + (26 * k * noise(92, b, 14) if b > 7.45 else 0), .6 * k * nx * g, *((cx, cy) if z > 1 else s.WAY[i][1:]))


LIST_B = [CantStop, Ribbon, Me]
