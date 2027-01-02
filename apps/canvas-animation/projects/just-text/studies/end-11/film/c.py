"""Beats 104 to 128: I'M IN CONTROL, I'M IN, I'M LOCKED OUT / IN, WHO'S IN CONTROL?, YOU COULD STOP THIS, WHY DON'T YOU STOP IT?"""
import engine as N  # N.W, N.H, N.K: the size of the canvas that is being drawn on
from engine import *
from rooms import Room, gleam


def keys(b, *k):
    """Straight between the given (beat, value) pairs."""
    return float(np.interp(b, [t for t, _ in k], [v for _, v in k]))


class Drive(Room):
    """I'M IN CONTROL in a car without a driver: the words are lamps behind the wheel, and the wheel is the last O."""
    at, scene = (104, 8), "drive"


class ImIn(Shot):
    """A glass case comes down over the letters; the ball rides on its lid."""
    name, at, bloom, near, edge = "im_in", (112, 2), .06, 2.2, cv2.BORDER_REPLICATE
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
        if b < 1: k = hit(b, 0, .35) + .6 * hit(b, .5, .3); return Cam(1.0 + .07 * k, 0, 0, 0, 960, 940).back(.95)
        k = hit(b, 1, .3) + .5 * hit(b, 1.5, .25); return Cam(1.0 + .03 * k, 7 * k * noise(25, b, 9), 30 * hit(b, 1, .22) * math.cos((b - 1) * 26), 0, 960, 985).back(.95)


class Lock(Room):
    """A lock of three drums, a word of light on each: I'M LOCKED OUT, until the dot drops into the hole and OUT turns into IN. Then it rattles, and does not open."""
    at, scene = (114, 3), "lock"
    def grade(s, x, i): b = (i + .5) / 32 * 3; return dusk(gleam(x, 960, 500, .55 + .5 * max(hit(b, t, .25) for t in (0, 1, 1.5, 2, 2.5, 2.75)), 2.3, (0, (.16, 0, 1)), (.12, (.55, .01, .95)), (.4, (1, .08, .62)), (.9, (1, .26, .5))), (.35, .0, 1.), .26)


class Puppet(Shot):
    """The hand that pulls the strings; the dot stands behind it like a moon. At the end everything drops."""
    name, at, bloom, near = "puppet", (117, 3), .012, 1.
    POSE = [(0, 0), (.5, 1), (1., 2), (1.5, 0), (2., 1), (2.25, 2), (2.5, 3)]; PLACE = 951.5, 359., 382.
    DRAWN = (951.5, 359., 382.), (941.2, 357.9, 393.5), (951.2, 372.8, 396.6), (947., 369.4, 414.8)  # where each drawing has its disc
    def place(s): return s.PLACE
    def setup(s): s.fly, s.bow = .2, .0
    def cards(s, i):
        """Pose i without its disc, and what of it stands in front of the disc. Along the drawn rim the red fades to black, which looks like the black of the hand: there it is taken from a little further in."""
        def make():
            p = pic(f"puppet_disc{i}") if i else still(s.name); x, y, r = s.DRAWN[i]; gx, gy = grid(); d = np.hypot(gx - x, gy - y); k = np.minimum(1, (r - 7) / np.maximum(d, 1))
            red = np.clip((p[..., 0] - 1.7 * np.maximum(p[..., 1], p[..., 2]) - .008) / .05, 0, 1); thing = np.clip(p[..., 1:].max(2) * 8 - .1, 0, 1) * (1 - red); rim = (d > r - 7) & (d < r + 15)
            behind = cv2.remap(red, F((x + (gx - x) * k) * N.K - .5), F((y + (gy - y) * k) * N.K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            return p * np.where(rim, thing, 1 - red)[..., None], np.where(d < r - 7, 1 - red, np.maximum((1 - behind) * ramp(d - r - 26, 2), thing))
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


class Sign(Room):
    """YOU COULD STOP THIS / WHY DON'T YOU STOP IT? A word for every breath of the voice and dark in between; four of them make the sign for pause, four the one for play, and the dot runs on along the line of the player, at the place where this film is just then."""
    at, scene = (120, 8), "sign"


LIST_C = [Drive, ImIn, Lock, Puppet, Sign]
