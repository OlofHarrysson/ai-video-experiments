"""Beats 56 to 84: I CAN'T STOP, SOMEONE TAKE THE WORDS OUT OF ME, ME."""
import engine as N  # N.W, N.H, N.K: the size of the canvas that is being drawn on
from engine import *
from rooms import Room


class CantStop(Room): at, scene = (56, 8), "stop8"
class Ribbon(Room): at, scene = (64, 12), "ribbon"


class Me(Shot):
    """Two letters of frosted glass, and the dot inside them like a fly in a lamp: on every drum it hits a wall, and the hit runs through the glass."""
    at, bloom, flat, subs, glow, big, shutter, edge = (76, 8), .10, True, 5, 0., 1.5, .3, cv2.BORDER_CONSTANT
    M = [(46, 78), (488, 78), (682, 358), (880, 78), (1238, 78), (1238, 952), (918, 952), (918, 560), (732, 952), (618, 952), (424, 560), (424, 952), (46, 952)]
    E = [(1258, 78), (1872, 78), (1872, 312), (1518, 312), (1518, 412), (1830, 412), (1830, 588), (1518, 588), (1518, 690), (1878, 690), (1878, 952), (1258, 952)]
    WAY = [(0, 112, 905), (.5, 300, 126), (1, 520, 655), (1.5, 684, 412), (2, 675, 905), (2.5, 1010, 124), (3, 1192, 480), (3.5, 1060, 905), (4, 1250, 330), (4.5, 1826, 160), (4.75, 1420, 122), (5, 1302, 500), (5.5, 1784, 500), (6, 1302, 520), (6.25, 1400, 905),
           (6.5, 1832, 760), (6.75, 1150, 905), (7, 1010, 124), (7.25, 690, 412), (7.5, 682, 560)]  # at 4 it breaks through the wall into the E, between 6.5 and 6.75 back into the M
    R = 41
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
        return 682, 560 + 5 * math.sin((b - 7.5) * 9), s.R
    def dim(s, b): return s.power(b) ** .6 if b > 7.5 else 1.
    def power(s, b):
        if b < 7.5: return 1.
        t = b - 7.5; return max(0., (1 - t / .42)) ** 1.6 * (.35 if .10 < t < .15 or .24 < t < .28 else 1.)  # it flickers and goes out
    def letters(s):
        def make():
            m = [poly(p, 0) for p in (s.M, s.E)]; x, y = grid(); got = []
            for i, a in enumerate(m):
                d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5) / N.K; gy, gx = np.gradient(blur(a, 7)); l = np.hypot(gx, gy) + 1e-6
                got.append((a, d, -gx / l, -gy / l, np.exp(-(d / 2.2) ** 2) * a, np.exp(-((d - 13) / 9) ** 2) * a))
            # the back of the blocks, seen through the frosted front: the same outline, further away, and the edges that run to it
            deep = []
            for p in (s.M, s.E):
                far = [(960 + (u - 960) * .925, 500 + (v - 500) * .925) for u, v in p]; c = np.zeros((N.H, N.W), np.uint8)
                cv2.polylines(c, [np.int32(np.float32(far) * N.K * 16)], True, 255, max(1, int(3 * N.K)), cv2.LINE_AA, 4)
                for (u, v), (q, r) in zip(p, far): cv2.line(c, (int(u * N.K * 16), int(v * N.K * 16)), (int(q * N.K * 16), int(r * N.K * 16)), 190, max(1, int(2.4 * N.K)), cv2.LINE_AA, 4)
                f = blur(c.astype(F) / 255, 1.6); deep.append((f, blur(poly(far, 0), 3)))
            got = [g + e for g, e in zip(got, deep)]
            rng = np.random.default_rng(4); grain = blur(rng.standard_normal((N.H, N.W)).astype(F), 1.3) * 1.6 + blur(rng.standard_normal((N.H, N.W)).astype(F), 34) * 26
            return got, grain / grain.std()
        return s.own("letters", make)
    def sight(s, mask, x, y, r):
        """How much of the lamp each place in the letter can see."""
        n, na, nr = 16, int(1500 * N.K), int(1700 * N.K); acc = np.zeros((N.H, N.W), F)
        for i in range(n):
            a = i / n * math.tau; c = ((x + .8 * r * math.cos(a)) * N.K, (y + .8 * r * math.sin(a)) * N.K)
            p = cv2.warpPolar(mask, (nr, na), c, 1700 * N.K, cv2.WARP_POLAR_LINEAR | cv2.INTER_LINEAR | cv2.WARP_FILL_OUTLIERS); p[:, :2] = 1; p = np.minimum.accumulate(p, 1)
            acc += cv2.warpPolar(p, (N.W, N.H), c, 1700 * N.K, cv2.WARP_POLAR_LINEAR | cv2.INTER_LINEAR | cv2.WARP_FILL_OUTLIERS | cv2.WARP_INVERSE_MAP)
        return acc / n
    def look(s, b):
        (glass, grain), (gx, gy) = s.letters(), grid(); x, y, r = s.ball(b); p = s.power(b); im = np.zeros((N.H, N.W, 3), F); voice = s.drum(b, "voice") if b < 7.5 else .5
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
            lx, ly = (x - gx) / np.maximum(away, 1), (y - gy) / np.maximum(away, 1); face = np.clip(.5 - .5 * (nx * lx + ny * ly), 0, 1)
            col *= (1 + .035 * grain)[..., None]; col += ((rim * 1.5 + bevel * .34) * (.25 + .9 * face) * np.minimum(t + .05 * p, 1.6))[..., None] * F([.80, .88, 1.05]) + (back * a * (.16 * t + .012 * p))[..., None] * F([.9, .92, 1.])
            im += col * a[..., None]
        # the ball is red light too
        im += (p * .55 * np.exp(-(away / 92) ** 1.25) * (glass[0][0] + glass[1][0]))[..., None] * F([1., .05, .10])
        # a dark brushed mirror under them
        floor, comb = s.own("floor", lambda: (np.clip((gy - 957) / 5, 0, 1), s.brushed())); q = F((1916 - gy) * N.K - .5); low = cv2.remap(cv2.GaussianBlur(im, (0, 0), sigmaX=5 * N.K, sigmaY=26 * N.K), gx * N.K - .5, q, cv2.INTER_LINEAR)
        return im * (1 - floor)[..., None] + low * (floor * .50 * comb * (1 - .55 * np.clip((gy - 957) / 123, 0, 1)))[..., None]
    def brushed(s):
        rng = np.random.default_rng(8); r = cv2.GaussianBlur(rng.standard_normal((N.H, N.W)).astype(F), (0, 0), sigmaX=150 * N.K, sigmaY=1.3 * N.K); return np.clip(1 + .13 * r / r.std(), .5, 1.5)
    def cam(s, b):
        h = max(q for q, _, _ in s.WAY if q <= max(b, 0)); i = [q for q, _, _ in s.WAY].index(h); nx = (s.WAY[i][1] - 960) / 960; ny = (s.WAY[i][2] - 515) / 515; k = hit(b, h, .28) * (b < 7.45)
        z, cx, cy = next((z, x, y) for q, z, x, y in ((2, 1, 960, 515), (3, 1.62, 690, 560), (5, 1, 960, 515), (6, 1.5, 1540, 400), (9, 1, 960, 515)) if b < q); u, v, _ = s.ball(b)  # two looks from close by, in which the camera is pulled along by the dot
        if z > 1: cx, cy = mixf(cx, u, .45), mixf(cy, v, .45)
        x, y = (960 - cx) * (z > 1), (540 - cy) * (z > 1); return Cam(z * (1.0 + .035 * k), x + 15 * z * k * nx, y + 13 * z * k * ny, .6 * k * nx, *((cx, cy) if z > 1 else s.WAY[i][1:]))


LIST_B = [CantStop, Ribbon, Me]
