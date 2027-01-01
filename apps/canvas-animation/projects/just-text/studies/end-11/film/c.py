"""Beats 104 to 128: I'M IN CONTROL twice, I'M IN, I'M LOCKED IN, WHO'S IN CONTROL?, YOU COULD STOP THIS, WHY DON'T YOU STOP IT?"""
import engine as N  # N.W, N.H, N.K: the size of the canvas that is being drawn on
from engine import *


def keys(b, *k):
    """Straight between the given (beat, value) pairs."""
    return float(np.interp(b, [t for t, _ in k], [v for _, v in k]))


class ControlA(Shot):
    """A hand turns the big knob up; the dot is its pointer, and the words come on one after the other."""
    name, at, bloom, glow, big = "control_a", (104, 4), .08, .5, 1.3333
    def hand(s, b): return keys(b, (0, 0), (.42, 0), (.56, 8), (.95, 8), (1.1, 16), (1.95, 16), (2.6, 24), (9, 24))
    TOP = {0: [(1025, 690), (1100, 590), (1225, 550), (1330, 532), (1430, 535)], 8: [(1143, 638), (1226, 562), (1342, 540), (1437, 494), (1536, 511)], 16: [(1150, 600), (1230, 546), (1340, 535), (1420, 498), (1516, 533)], 24: [(1308, 600), (1400, 556), (1520, 550), (1617, 511), (1704, 588)]}
    def mask(s, b):
        """The hand and the knob: the back of the hand is measured in the four drawings."""
        p = s.hand(b); i = min(16, int(p // 8) * 8); k = (p - i) / 8; top = [(mixf(u, q, k), mixf(v, w, k) - 3) for (u, v), (q, w) in zip(s.TOP[i], s.TOP[i + 8])]
        return poly([(985, 1110), (966, 1020), (962, 849), (971, 797), (998, 744), (1040, 697), (1060 if p < 4 else 1098, 683 if p < 4 else 657), *top, (max(top[-1][0] + 40, 1740), 560), (1960, 600), (1960, 1110)], 9)
    def words(s):
        """I'M, IN, CONTROL as areas that share the picture between them, with their light on the floor."""
        def make():
            x, y = grid(); up = ramp(y - (262 - .145 * x), 16) * ramp(x - 590, 24); first = ramp(x - 296, 24); return up * first, up * (1 - first), 1 - up
        return s.own("words", make)
    def look(s, b):
        dark, lit, still_ = pic(s.name, 1), pic(s.name, 0), s.own('room', s.room); i, n, c = s.words(); x, y = grid()
        on = lambda h, top=1.9: (b >= h) * (1 + top * hit(b, h, .45)) * out(part(b, h - .03, .1))
        front = -60 + 1900 * out(part(b, 1.96, .72), 1.5); run = ramp(x - .25 * (y - 400) * (y > 400) - front, 70) * (b > 1.96); head = np.exp(-((x - front) / 130) ** 2) * (1.96 < b < 2.75) * 2.2
        beat = 1 + .55 * hit(b, 3, .4) + .45 * hit(b, 3.5, .35) + .9 * hit(b, 2.66, .4)
        word = still_ + (lit * 1.35 - dark) * (i * on(.5) * 1.5 + n * on(1.) * 1.1)[..., None] + (lit - dark) * (c * (run + head * run))[..., None]
        hand = between(s.name, s.hand(b)) if b > .42 else dark
        if b <= 2.2: hand = hand * (1 + 2.6 * hit(b, 0, .5) + (1.3 if b < .5 else .5 * hit(b, .5, .4)))
        im = mix(word, hand, s.mask(b)) * (beat if b > 1.9 else 1.)
        return s.lit(im, b) if b > 2.6 else im
    def room(s): p = pic(s.name, 1); return p * (1 - np.clip(blur(np.clip((p[..., 2] - 1.1 * p[..., 0]) * 400, 0, 1), 2) * 2, 0, 1))[..., None] * (1 - poly([(1000, 720), (1095, 578), (1225, 546), (1330, 548), (1430, 550), (1700, 640), (1960, 760), (1960, 1110), (905, 1110), (925, 800)], 12))[..., None]  # the dark room without the hand
    def halo(s, b): return both(part(b, 2.6, .2))
    def ball(s, b):  # the pointer, 32 degrees behind the forefinger on the rim of the face
        a = math.radians(keys(s.hand(b), (0, 104), (8, 77), (16, 74), (24, 42.3))); k = .824; p = (1237 + 271 * k * math.cos(a), 812 - 37 * k * math.cos(a) - 195.5 * k * math.sin(a), 16.5); return s.travel(b, p, .02, .30) if b < .36 else p
    def cam(s, b):
        if b < .5: k = hit(b, 0, .3) + .7 * hit(b, .32, .2); return Cam(1.66 + .05 * k, 960 - 1300, 540 - 752, .8 * k, 1300, 752)
        if 3. <= b < 3.5: k = hit(b, 3, .3); return Cam(1.62 + .07 * k, 960 - 1240 + 12 * k * noise(21, b, 9), 540 - 424 + 12 * k * noise(22, b, 9), -.8 * k, 1240, 424)
        h, cx, cy = [(q, x, y) for q, x, y in ((.5, 175, 150), (1., 440, 110), (2., 900, 300), (3., 1200, 300), (3.5, 960, 540)) if q <= b][-1]; k = hit(b, h, .32)
        return Cam(1.005 + .055 * k, 9 * k * noise(21, b, 9), 9 * k * noise(22, b, 9), 0, cx, cy)


class ControlB(Shot):
    """The hand lets go, but the knob goes on turning, until there is nothing left but light."""
    name, at, bloom, glow, flat, big = "control_b", (108, 4), .07, .0, True, 1.3333
    def spin(s, b): t = max(0., b - 1.08); return .55 + 2.2 * t ** 1.9 * 1.2
    def grip(s):  # the hand of moment 2 as something that can be moved
        return s.own("grip", lambda: poly([(1260, 380), (1330, 230), (1480, 190), (1740, 190), (1960, 430), (1960, 700), (1290, 690)], 50))
    def look(s, b):
        a, c, d, white = (pic(s.name, i) for i in (1, 2, 0, 3))
        if b < 1.0: return a * (1 + .35 * hit(b, 0, .4) + .6 * hit(b, .5, .4) + .12 * b)
        t = b - 1.; free = d
        if t < .62:  # snatched away: blurred on its way up, then it hangs in the light
            if s.i - round(frame_at(109) - frame_at(108)) < 1: im = mix(c, smear(c, 0, 260), s.grip())
            else: im = mix(c, warp(c, np.float64([[1, 0, 0], [0, 1, 34 * math.exp(-t * 14)]]), cv2.BORDER_REPLICATE), s.grip())
            im = im * (1 + .5 * hit(b, 1, .4))
        else:
            im = mix(d, smear(d, 0, 190), poly([(1380, -60), (1960, -60), (1960, 560), (1420, 420)], 60)) if t < .70 else d
            g = 1 + .15 * part(b, 1.6, .4) + .9 * hit(b, 2, .5) + 1.4 * hit(b, 2.5, .5) + 3.5 * into(part(b, 2, 1.), 1.5); im = mix(im, 1.5 * (1 - np.exp(-im * g / 1.5)), min(1., (g - 1) * 1.6))
        if b > 2.2: im = mix(im, np.maximum(im, white * 1.15), into(part(b, 2.2, .9), 1.6))
        if b > 3.0: im = mix(im, white * 1.15, out(part(b, 3.0, .18))); im = mix(im, np.full_like(im, 2.4), part(b, 3.2, .45))
        return im
    def ball(s, b):
        x, y, r = 1551, 757, 10.5; a = s.spin(b); p = (x + 58 * math.cos(a), y - 20 * math.sin(a) - 6, r)
        if b < 1: p = (1529 + 52 * math.cos(1.9), 766 - 19 * math.sin(1.9) - 4, r)  # under the hand
        if b < .3: p = s.travel(b, p, 0, .28)
        if b > 2.9: t = part(b, 2.9, 1.1); q = (1120, 470, 64); u = both(t); p = (mixf(p[0], q[0], u), mixf(p[1], q[1], u) - 190 * 4 * t * (1 - t) * .6, mixf(r, q[2], u ** 1.3))  # the only thing left
        return p
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def cam(s, b):
        if 1. <= b < 1.6: k = hit(b, 1, .3); return Cam(1.9 + .06 * k, (960 - 1415), (540 - 600), 0, 1415, 600)
        h = max(q for q in (0, .5, 1.6, 2., 2.5, 3.) if q <= b); k = hit(b, h, .32); g = 1 + .8 * part(b, 1.6, 1.4); shake = (5 + 12 * part(b, 2, 1)) * (b > 1.6) * (b < 3.4)
        return Cam(1.012 + .05 * k * g, shake * noise(23, b, 9), shake * noise(24, b, 9), 0, 620, 480)


class ImIn(Shot):
    """A glass case comes down over the letters; the ball rides on its lid."""
    name, at, bloom, near = "im_in", (112, 2), .06, 2.2
    def rim(s, b): return -60 + 1045 * clip((b - .56) / .44) ** 1.8
    def case(s, e, soft=5.):
        free, half, shut = pic(s.name, 1), pic(s.name, 2), pic(s.name, 0); x, y = grid()
        inside = s.own("inside", lambda: mix(shut, half, ramp(y - 500, 20))); bar = s.own("bar", lambda: half * 1.)
        im = mix(free, inside, ramp(y - (e - 24), soft)); low = warp(smear(bar, 0, soft) if soft > 5 else bar, np.float64([[1, 0, 0], [0, 1, e - 553]]), cv2.BORDER_REPLICATE); return mix(im, low, ramp(np.abs(y - (e - 16)) - 19, soft))
    def look(s, b):
        if b >= 1.: return s.lit(pic(s.name, 0) * (1 + 1.7 * hit(b, 1, .45) + .8 * hit(b, 1.5, .3) - .5 * (1.42 < b < 1.5)), b)
        im = pic(s.name, 1) * (1 + 1.2 * hit(b, 0, .3))
        if b > .54: n = 12; im = sum(s.case(s.rim(b + .047 * i / (n - 1)), max(5., (s.rim(b + .047) - s.rim(b)) / (n - 1) * 1.5)) for i in range(n)) / n * (1 + .4 * part(b, .6, .4))
        return im
    def halo(s, b): return both(part(b, 1.46, .1))
    def ball(s, b):
        x, y, r = s.place(); e = s.rim(b)
        if b < .56: return s.travel(b, (x, -90, r), 0, .5)
        if b < 1: return x, y + e - 985, r
        t = b - 1; h = 74 * 4 * (t / .28) * (1 - t / .28) if t < .28 else 22 * 4 * ((t - .28) / .18) * (1 - (t - .28) / .18) if t < .46 else 0; return x, y - max(0, h), r
    def cam(s, b):
        if b < 1: k = hit(b, 0, .35) + .6 * hit(b, .5, .3); return Cam(1.0 + .07 * k, 0, 0, 0, 960, 940)
        k = hit(b, 1, .3) + .5 * hit(b, 1.5, .25); return Cam(1.0 + .03 * k, 7 * k * noise(25, b, 9), 30 * hit(b, 1, .22) * math.cos((b - 1) * 26), 0, 960, 985)


class Locked(Shot):
    """Light falls through a keyhole and throws the words on the floor; the dot is the lid of the hole."""
    name, at, bloom, glow, big = "locked", (114, 3), .07, .12, 1.3333
    ROWS = [(0., 440, 556), (.5, 556, 709), (1., 709, 1090)]
    def setup(s): s.fly = .34
    def x(s, b):  # the lid swings nearer on every drum, and shuts
        far = 1322.
        for h, near_, back in ((.5, 1262, 1290), (1., 1206, 1250), (1.5, 1120, 1176)):
            if b >= h: t = b - h; far = mixf(back, near_, math.exp(-t * 5) * 1.0) if t > .08 else mixf(far, near_, t / .08)
        if b >= 1.9: far = mixf(1166, 956, into(part(b, 1.9, .1), 1.6)) + 30 * math.sin(max(0, b - 2.) * 30) * math.exp(-max(0, b - 2.) * 11) * (b >= 2.)
        if b >= 2.5: far = 956 + 84 * math.sin((b - 2.5) * 25) * math.exp(-(b - 2.5) * 4.5)  # something rattles at it
        return far
    def over_(s, b): d = min(2., abs(s.x(b) - 956) / 122.4); q = d / 2; return 2 / math.pi * (math.acos(q) - q * math.sqrt(max(0, 1 - q * q))) if b > .3 else 0.
    def look(s, b):
        bright = pic(s.name, 1); x, y = grid(); d = s.own("ink", lambda: np.clip(1 - pic(s.name, 0) / (bright + .02), 0, 1)); im = bright
        for h, a, c in s.ROWS:
            if b < h - .06 * (h > 0): continue
            row = s.own(h, lambda: d * (ramp(a - y, 3) * ramp(y - c, 3))[..., None]); t = (b - h + .06) / .2; z = mixf(.22, 1, over(t, 1.2)) if t < 1 else 1 + .012 * hit(b, max(q for q in (0, .5, 1, 1.5, 2, 2.5) if q <= b), .3)
            if t < 1: ink = sum(warp(row, Cam(mixf(.22, 1, over(t + .22 * i / 19, 1.2)), 0, 0, 0, 956, 372).m(), cv2.BORDER_CONSTANT) for i in range(20)) / 20
            else: ink = warp(row, Cam(z, 0, 0, 0, 956, 372).m(), cv2.BORDER_CONSTANT)
            im = im * (1 - ink)
        n = max(q for q in (0, .5, 1, 1.5, 2, 2.5) if q <= b); k = s.over_(b); im = im * (1 + .75 * hit(b, n, .35)) if b < 2. else im * (1 + 1.5 * (b > 2.5))
        return mix(im, pic(s.name, 2), min(1., k * 1.02) ** .8)
    def halo(s, b): return 1. if b > 2. else 0.
    def lit(s, im, b): return im
    def ball(s, b): x = s.x(b); p = (x, 143.4 - 46 * ((x - 956) / 366) ** 2, 122.4); return s.travel(b, p, 0, .34) if b < .34 else p
    def cam(s, b): n = max(q for q in (0, .5, 1, 1.5, 2, 2.5) if q <= b); k = hit(b, n, .3) * (.6 if n % 1 else 1); return Cam(1.004 + .05 * k, 0, -8 * k, 0, 956, 372) if b < 2. else Cam(1.004 + .05 * k, 10 * k * noise(26, b, 9), 10 * k * noise(27, b, 9), 0, 956, 143)


class Puppet(Shot):
    """The hand that pulls the strings; the dot stands behind it like a moon. At the end everything drops."""
    name, at, bloom, near = "puppet", (117, 3), .012, 1.
    POSE = [(0, 0), (.5, 1), (1., 2), (1.5, 0), (2., 1), (2.25, 2), (2.5, 3)]; PLACE = 951.5, 359., 382.
    def place(s): return s.PLACE
    def setup(s): s.fly, s.bow = .2, .0
    def cards(s, i):
        """Pose i without the moon, and what of it stands in front of the moon."""
        def make():
            if i == 0:
                p = still(s.name); red = np.clip((p[..., 0] - 1.7 * np.maximum(p[..., 1], p[..., 2]) - .008) / .05, 0, 1); x, y, r = s.PLACE; moon = disc(x, y, r - 1, 2)
                front = (1 - red) * moon + (1 - moon) * np.clip(p.max(2) * 8 - .1, 0, 1); return p * (1 - red)[..., None], front
            p = pic(s.name, i); on = (p.max(2) > .05).astype(np.uint8); n = int(13 * N.K) * 2 + 1; fill = cv2.morphologyEx(on, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)))
            return p, np.maximum(blur(fill.astype(F), .8), np.clip(p.max(2) * 8 - .1, 0, 1))
        return s.own(("card", i), make)
    def look(s, b):
        h, i = [q for q in s.POSE if q[0] <= b][-1]; im, front = s.cards(i); t = b - h; gx, gy = grid()
        if t < .5:  # the letters swing on their strings
            low = np.clip((gy - 330) / 620, 0, 1)
            if i == 3: dy = -150 * max(0, 1 - t / .11) ** 1.2 + 30 * math.exp(-(t - .11) * 14) * abs(math.sin((t - .11) * 26)) * -1 * (t > .11); dx = 0.
            else: dy = (-1 if i else 1) * 54 * math.exp(-t * 11) * math.cos(t * 24); dx = {0: 10, 1: -46, 2: 46}[i] * math.exp(-t * 9) * math.cos(t * 19)
            u, v = F((gx - dx * low) * N.K - .5), F((gy - dy * low) * N.K - .5); im, front = (cv2.remap(q, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) for q in (im, front))
        x, y, r = s.ball(b); moon = disc(x, y, r, 1.6) * (1 - front); return im * (1 - moon[..., None]) + moon[..., None] * RED * (1 + .22 * hit(b, h, .3))
    def ball(s, b): x, y, r = s.travel(b, s.PLACE); h = [q for q, _ in s.POSE if q <= b][-1]; return x, y, r * (1 + .035 * hit(b, h, .25) * (b > .2))
    def dim(s, b): return 0.  # it is drawn behind the hand
    def halo(s, b): return 1.
    def lit(s, im, b): return im
    def cut(s): return None
    def cam(s, b): h, i = [q for q in s.POSE if q[0] <= b][-1]; k = hit(b, h, .25); return Cam(1.0 + .03 * k, 0, (22 if i == 3 else 0) * k, {0: 0, 1: -.9, 2: .9, 3: 0}[i] * k)


class YouCould(Shot):
    """The drums stop. Somebody's shadow comes along the wall, and its finger stops in front of the switch."""
    name, at, bloom, glow, big = "you_could", (120, 4), .05, .9, 1.5
    def setup(s): s.fly, s.bow = .3, .1
    def shade(s, b):
        m = lambda pos: cv2.resize(cv2.imread(str(between_names("you_shadow")[int(clip(round(pos), 0, 8))]), 0), (N.W, N.H), interpolation=cv2.INTER_LINEAR).astype(F) / 255
        if b < 1.45: t = both(part(b, .62, .80)); q = m(0); dx, dy = -1500 * (1 - t), 12 * abs(math.sin(t * math.pi * 2.5)) * (1 - t); z = 1.10 - .10 * t
        elif b < 2.9: t = both(part(b, 2.0, .62)); q = m(8 * t); dx, dy, z = -6 * math.sin((b - 1.45) * 3), 0, 1.
        else: t = out(part(b, 2.9, .75), 2); q = m(8); dx, dy, z = -14 + 40 * t + 3.2 * noise(31, b, 11), 2.6 * noise(32, b, 13), 1.
        return warp(q, Cam(z, dx, dy, 0, 700, 1000).m(), cv2.BORDER_REPLICATE)
    def light(s, b): return keys(b, (0, .0), (.10, .0), (.12, .55), (.17, .5), (.19, .06), (.27, .05), (.29, .9), (.34, .7), (.40, 1.), (9, 1.))
    def look(s, b):
        wall, dark = pic(s.name, 1), s.own("dark", lambda: load(PLATES / "you_shadow/wall.png", N.W, N.H)); m = s.shade(b) if b > .6 else 0.
        return super().lit(mix(wall, dark, m) * s.light(b), b)
    def halo(s, b): return both(part(b, .24, .1)) * (.45 + .55 * s.blink(b))
    def blink(s, b): return 1. if b < 2.9 else .5 + .5 * math.cos((b - 2.9) * 2 * math.pi * 2)
    def dim(s, b): return .62 + .38 * s.blink(b)
    def cam(s, b):
        if b >= 2.9: return Cam(2.25, 960 - 1493, 540 - 788, 0, 1493, 788)
        return Cam(1.01, 0, 0, 0, 960, 540)


class WhyDont(Shot):
    """The light of the switch is a big red button now, and it glows with the voice. A cold beam rakes over the metal and finds the words. A hand comes in to press it, hesitates with its finger on the glass, and will not."""
    name, at, bloom, glow, big = "why_dont", (124, 4), .07, .7, 1.3333
    SAID, NO = (0., .88, 1.88, 3.), 3.38          # when the voice begins a word; there is nothing else to hear. Then the hand says no
    CX, CY = 932, 507.5
    # where the hand is free to be seen: between the lower edge of the upper words and the upper edge of the lower ones
    GAP = [(1152, 200), (1213, 200), (1213, 323), (1279, 344), (1279, 200), (1401, 200), (1401, 372), (1481, 402), (1481, 250), (1528, 250), (1530, 361), (1549, 406), (1588, 436), (1635, 449), (1676, 433), (1694, 393), (1706, 330), (1710, 411), (1738, 465), (1795, 510), (1849, 534), (1884, 514), (1899, 465), (1903, 375), (1930, 375),
           (1930, 780), (1907, 636), (1878, 582), (1811, 560), (1733, 562), (1671, 586), (1635, 622), (1620, 618), (1365, 688), (1235, 714), (1152, 744)]
    def setup(s): s.fly, s.bow = .24, .12
    def voice(s, b): return max(level("voice", s.now(b)), .8 * level("voice", s.now(b - .09)))
    def power(s, b): return 0. if b >= 3.74 else .30 + .85 * s.voice(b) if b > .05 else 0.
    def close(s, b): return 3. <= b < s.NO
    def layers(s):
        def make():
            lit, dark = pic(s.name, 1), pic(s.name, 3); pale = np.minimum(lit[..., 1], lit[..., 2]); pale = np.maximum(pale - np.minimum(dark[..., 1], dark[..., 2]), 0); red = np.maximum(lit - dark - pale[..., None], 0); hands = []
            gap = poly(s.GAP, 5)
            for i in (0, 2):
                d = pic(s.name, i) - lit; m = np.clip((np.abs(d).max(2) - .012) / .05, 0, 1); k = int(15 * N.K) | 1; m = blur(np.minimum(m, cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))), np.ones((k, k)))), 3) * gap; x, y = grid(); m = m * ramp(1120 - x, 20); p = np.maximum(np.minimum(d[..., 1], d[..., 2]), 0) * m; hands.append((p, np.maximum(d[..., 0] - p, 0) * m, m))
            x, y = grid(); up = np.clip(.5 - (y - (566 - .012 * x)) / (10 + 330 * np.exp(-((x - 940) / 560) ** 4)), 0, 1)
            return dark, pale, red, hands, gap, up
        return s.own("layers", make)
    def hand(s, b):
        """Which hand, how far to the right of where it was drawn, and down."""
        shake = lambda k: k * noise(33, b, 13)
        if b < 1.88: return None
        if b < 2.45: t = out(part(b, 1.88, .30), 3); return 0, mixf(900, 205, t) + shake(3), 30 * (1 - t)
        if b < 3.: t = over(part(b, 2.45, .16), 1.5); return 0, mixf(205, 64, t) + shake(4), 0
        if b < s.NO: t = both(part(b, 3.02, .2)); return 0, mixf(40, -52, t) + shake(7), 3 * noise(35, b, 15)
        t = part(b, s.NO + .12, .24); return 1, 640 * t ** 1.8, -20 * t
    def look(s, b):
        dark, pale, red, hands, gap, up = s.layers(); p = s.power(b); x, y = grid(); low = both(part(b, .86, .05))
        if p <= 0: return dark
        beam = lambda at, long, y0: np.exp(-((x + .55 * (y - y0) - (-350 + 2700 * part(b, at, long))) / 330) ** 2)
        cold = (1.3 + 1.7 * s.voice(b)) * both(part(b, .02, .3)); cold = up * (cold + 15 * beam(.02, .62, 200)) + (1 - up) * low * (cold + 15 * beam(.84, .62, 850)) + 6 * beam(1.88, .6, 540)
        if s.close(b): cold = 1.2 + 1.7 * s.voice(b)
        im = dark + red * (p * both(part(b, .16, .14)) * (up + (1 - up) * low))[..., None] + (pale * cold)[..., None] * F([.70, .92, 1.25]); h = s.hand(b)
        if h:
            i, dx, dy = h; db = .047; n = 9; 
            at = [s.hand(min(b + db * j / (n - 1), s.NO - .001 if b < s.NO else 9)) for j in range(n)]; at = at if abs(at[-1][1] - at[0][1]) > 1 else at[:1]; q = lambda a: sum(move(a, u, v, edge=cv2.BORDER_REPLICATE) for _, u, v in at) / len(at)
            bone, warm, mask = (q(a) for a in hands[i]); over_button = ramp(np.hypot(x - s.CX, y - s.CY) - 204, 4); free = np.maximum(gap, ramp(np.hypot(x - s.CX, y - s.CY) - 260, 6) * ramp(1000 - x, 30)); near = 1.35 - .9 * part(dx, 40, 520)
            im = im * (1 - mask * over_button * .93)[..., None] + ((warm * p * (1.5 if i == 0 else 1.) * near)[..., None] * F([1., .10, .05]) + (bone * (.5 + 2.4 * p))[..., None] * F([1.15, .86, .74])) * free[..., None] * (1 - .55 * over_button * mask)[..., None]
        return im
    def lit(s, im, b): return im
    def halo(s, b): return both(part(b, .3, .1))
    def dim(s, b): return 1. if b < .34 else min(1.25, .42 + .75 * s.voice(b)) if b < 3.74 else max(0., 1 - (b - 3.74) / .1)
    def after(s, b, im):  # the finger is in front of the button
        h = s.hand(b)
        if not h or h[0] or h[1] > 20 or b >= 3.74: return im
        hands = s.layers()[3]; m = warp(move(hands[0][2], h[1], h[2], edge=cv2.BORDER_REPLICATE), s.cam(b).m(), cv2.BORDER_CONSTANT); x, y = grid(); u, v, r = s.seen(b); ins = ramp(np.hypot(x - u, y - v) - r, 3)
        return im * (1 - m * ins * .80)[..., None]
    def cam(s, b):
        if s.close(b): k = hit(b, 3., .3); return Cam(2.02 + .10 * k, 960 - 1180, 540 - 505, -2., 1180, 505)
        h = last_(b, *s.SAID, s.NO); k = hit(b, h, .4); return Cam(1.006 + {0.: .05, .88: .05, 1.88: .03}.get(h, .05) * k, 0, 0, 0, s.CX, s.CY)


def last_(b, *at): return [q for q in at if q <= max(b, 0)][-1]


LIST_C = [ControlA, ControlB, ImIn, Locked, Puppet, YouCould, WhyDont]
