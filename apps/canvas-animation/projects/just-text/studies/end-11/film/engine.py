"""Plays the pictures of version 4 to the song.

A Shot has a place in the song (beats) and answers four questions for a moment b (beats since it began):
  look(b)   the picture without the ball, linear light, W x H x 3
  cam(b)    the camera: Cam(z, x, y, turn), z = 1 shows the picture as it was drawn
  ball(b)   where the red ball is in the picture: x, y, r
  halo(b)   0..1, how much of the ball's own light, shadow and mirror image is there
All places are given in a 1920 x 1080 picture, whatever size is rendered. The ball never cuts: every shot takes it over where the last one left it."""
import json, math, os
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

cv2.setNumThreads(1)
HERE = Path(__file__).resolve().parent
END11 = HERE.parent
PLATES, BETWEEN, DEPTH = END11 / "output-plates", END11 / "output-between", END11 / "output-depth"
SONG = json.loads((END11.parent / "end-5/song.json").read_text())
BALLS = json.loads((END11 / "ball.json").read_text())
FPS = SONG["fps"]
H = int(os.environ.get("TALL", 1080)); W = H * 16 // 9; K = H / 1080
RED = np.float32([1.0, .0232, .0137])
F = np.float32


def frame_at(beat):
    return (SONG["start"] + beat * SONG["beat"]) * FPS


def beat_at(frame):
    return (frame / FPS - SONG["start"]) / SONG["beat"]


def level(part, beat):
    """How loud an instrument is, 0..1."""
    f = SONG["frames"][part]
    return f[min(len(f) - 1, max(0, int(frame_at(beat) + .5)))]


def cached(n):
    """Remembers results for the size of canvas they were made for."""
    def wrap(fn):
        inner = lru_cache(n)(lambda size, *a, **k: fn(*a, **k))
        return lambda *a, **k: inner((W, H), *a, **k)
    return wrap


class canvas:
    """with canvas(1.333): pictures and masks are made larger, for shots in which the camera goes close."""
    def __init__(s, k): s.k = k
    def __enter__(s):
        global W, H, K
        s.old = W, H, K; W, H = int(round(W * s.k)), int(round(H * s.k)); K = H / 1080
    def __exit__(s, *a):
        global W, H, K
        W, H, K = s.old


# ---- time curves ------------------------------------------------------------------------------------------------------------------------
def clip(t, a=0., b=1.):
    return a if t < a else b if t > b else t


def part(b, start, length):
    """0 before start, 1 after start + length."""
    return clip((b - start) / length)


def out(t, p=3):
    return 1 - (1 - clip(t)) ** p


def into(t, p=3):
    return clip(t) ** p


def both(t):
    t = clip(t); return t * t * (3 - 2 * t)


def over(t, s=1.7):
    """Goes a little too far and comes back."""
    t = clip(t) - 1; return 1 + (s + 1) * t ** 3 + s * t * t


def hit(b, at=0., fade=.35):
    """1 at the moment `at`, then dying away."""
    return 0. if b < at - .02 else math.exp(-max(0, b - at) / fade * 3)


def mixf(a, b, k):
    return a + (b - a) * k


def noise(seed, t, rate=1.):
    """Smooth random movement between -1 and 1."""
    x = t * rate; i = math.floor(x); f = both(x - i)
    r = lambda n: np.random.default_rng((seed * 7919 + n * 104729) & 0x7fffffff).uniform(-1, 1)
    return mixf(r(i), r(i + 1), f)


# ---- pictures ---------------------------------------------------------------------------------------------------------------------------
def light(im8):
    """Picture file to light: undoes the soft shoulder of the last step, so that white is a lamp and not paper."""
    x = im8.astype(F) / 255
    x = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
    m = x.max(2, keepdims=True); t = np.minimum(m, .985)
    y = np.where(t < .7, t, .7 - .3 * np.log(1 - (t - .7) / .3))
    return (x * y / np.maximum(m, 1e-6)).astype(F)


@lru_cache(20)
def load(path, w=None, h=None):
    w, h = w or W, h or H
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if im is None:
        raise FileNotFoundError(path)
    if im.shape[1] != w:
        im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA if im.shape[1] > w else cv2.INTER_CUBIC)
    x = light(im[..., ::-1]); x.setflags(write=False)
    return x


def pic(name, i=0):
    return load(PLATES / name / f"{i}.png", W, H)


def still(name):
    return load(PLATES / name / "still.png", W, H)


@lru_cache(64)
def between_names(name):
    return sorted((BETWEEN / name).glob("*.jpg"))


def between(name, pos):
    f = between_names(name); return load(f[int(clip(round(pos), 0, len(f) - 1))], W, H)


@cached(4)
def depth(name):
    d = cv2.imread(str(DEPTH / f"{name}.png"), cv2.IMREAD_UNCHANGED).astype(F) / 65535
    d = cv2.GaussianBlur(cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))), (0, 0), 2.5)
    return cv2.resize(d, (W, H), interpolation=cv2.INTER_LINEAR)


def mix(a, b, k):
    if np.isscalar(k):
        if k <= 0: return a
        if k >= 1: return b
    elif k.ndim == 2:
        k = k[..., None]
    return a + (b - a) * k


def luma(x):
    return x @ F([.2126, .7152, .0722])


def dusk(im, rgb, hi=.30, lo=.01, much=.7):
    """Warm light that gets weak turns brown and khaki. Here it goes over into another colour instead, like the sky after the sun: rgb, one colour or one for every pixel. What is brighter than hi stays as it is, and so does the red of the ball."""
    l = luma(im); top = np.maximum(im.max(2), 1e-4); warm = np.clip((np.minimum(im[..., 0], 1.6 * im[..., 1]) - im[..., 2]) / top * 2, 0, 1); k = np.clip((l - lo) / (hi - lo), 0, 1); w = (warm * (1 - k * k * (3 - 2 * k)))[..., None]; c = F(rgb); c = c / np.maximum(luma(c), 1e-4)[..., None] if c.ndim == 3 else c / luma(c)
    return im * (1 - w) + (much * l)[..., None] * c * w


def ember(k, *deep):
    """A lamp turned down to k (a number, or one per pixel): factors for its red, green and blue. It gets deeper in colour and not grey; deep: how much faster than its own colour (1) each of them goes."""
    k = np.maximum(F(k), 0)[..., None]; return np.where(k < 1, k ** F(deep), k).astype(F)


# ---- shapes of light and masks (one number per pixel, 0..1) ---------------------------------------------------------------------------
@cached(2)
def grid():
    y, x = np.mgrid[0:H, 0:W].astype(F); return (x + .5) / K, (y + .5) / K


def ramp(d, soft):
    """Distance to mask: 1 inside (d < 0), 0 outside, soft pixels wide."""
    return np.clip(.5 - d / max(soft, 1e-3), 0, 1).astype(F)


def line(x0, y0, x1, y1, soft=20):
    """1 on the left of the line from 0 to 1 (as seen when going along it)."""
    x, y = grid(); l = math.hypot(x1 - x0, y1 - y0); return ramp(((x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)) / l, soft)


def disc(cx, cy, r, soft=3, ry=None):
    x, y = grid(); d = np.hypot(x - cx, (y - cy) * (r / ry if ry else 1)); return ramp(d - r, soft)


def box(x0, y0, x1, y1, soft=20):
    x, y = grid(); return ramp(np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1)), soft)


def poly(points, soft=10):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.float32(points) * K * 16)], 255, cv2.LINE_AA, 4)
    return blur(m.astype(F) / 255, soft / 2) if soft else m.astype(F) / 255


def blur(x, s):
    """s in pixels of the 1920 picture."""
    s = s * K
    if s < .3: return x
    q = max(1, int(s / 4))
    if q == 1: return cv2.GaussianBlur(x, (0, 0), s)
    h, w = x.shape[:2]
    y = cv2.GaussianBlur(cv2.resize(x, (max(2, w // q), max(2, h // q)), interpolation=cv2.INTER_AREA), (0, 0), s / q)
    return cv2.resize(y, (w, h), interpolation=cv2.INTER_LINEAR)


@cached(4)
def words(name, a="still", b=0, cut=.10, near=14, grow=1):
    """The things that are in moment a and not in moment b, as one numbered map of areas: every pixel belongs to the nearest thing. Returns map, list of (x0, y0, x1, y1, area)."""
    get = lambda i: cv2.resize(cv2.imread(str(PLATES / name / f"{i}.png")), (960, 540), interpolation=cv2.INTER_AREA).astype(F) / 255
    m = (np.abs(get(a) - get(b)).max(2) > cut).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    fat = cv2.dilate(m, np.ones((3, 3), np.uint8)) if grow else m
    n, lab, st, _ = cv2.connectedComponentsWithStats(fat)
    keep = [i for i in range(1, n) if st[i, 4] > near * near]
    seed = np.ones((540, 960), np.uint8); who = np.zeros(n, np.int32)
    for k, i in enumerate(keep):
        who[i] = k + 1
    lab2 = who[lab]; seed[lab2 > 0] = 0
    _, v = cv2.distanceTransformWithLabels(seed, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    table = np.zeros(v.max() + 1, np.int32); table[v[seed == 0]] = lab2[seed == 0]
    return cv2.resize(table[v].astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST), [tuple(int(q) * 2 for q in st[i, :2]) + (int(st[i, 0] + st[i, 2]) * 2, int(st[i, 1] + st[i, 3]) * 2, int(st[i, 4]) * 4) for i in keep]


@cached(24)
def area(name, ids, a="still", b=0, cut=.10, soft=8, near=14, grow=1):
    v, _ = words(name, a, b, cut, near, grow); return blur(np.isin(v, ids).astype(F), soft)


@cached(4)
def path_map(name, i, start, cut=.35, jump=9, channel=None):
    """Light that runs along strokes: 0 where it starts, 1 at the far end. Measured inside the bright strokes of moment i, from the points `start` on; gaps are jumped."""
    im = pic(name, i) if not isinstance(name, np.ndarray) else name
    l = luma(im) if channel is None else im[..., channel]
    s = (480, 270); m = cv2.resize(l, s, interpolation=cv2.INTER_AREA); m = m > cut * np.percentile(m, 99.5)
    far = np.full(m.shape, np.inf, F); todo = np.full(m.shape, 1e9, F)
    import heapq
    q = []
    for x, y in start:
        p = (int(y / 4), int(x / 4)); todo[p] = 0; q.append((0., p))
    heapq.heapify(q); h, w = m.shape
    while q:
        d, (y, x) = heapq.heappop(q)
        if d > todo[y, x]: continue
        far[y, x] = d
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            a, b = y + dy, x + dx
            if 0 <= a < h and 0 <= b < w:
                e = d + math.hypot(dy, dx) * (1 if m[a, b] else jump)
                if e < todo[a, b]: todo[a, b] = e; heapq.heappush(q, (e, (a, b)))
    top = np.percentile(far[m], 99.8); far = np.minimum(far / top, 1.2)
    return cv2.resize(far, (W, H), interpolation=cv2.INTER_LINEAR)


# ---- moving pictures about --------------------------------------------------------------------------------------------------------------
class Cam:
    """z: how much closer; x, y: what was at the middle moves by that much; turn in degrees; (cx, cy) stays in place while zooming."""
    def __init__(s, z=1., x=0., y=0., turn=0., cx=960., cy=540.):
        s.z, s.x, s.y, s.turn, s.cx, s.cy = z, x, y, turn, cx, cy

    def m(s):
        """Picture to screen, in 1920 x 1080."""
        a = math.radians(s.turn); c, n = math.cos(a) * s.z, math.sin(a) * s.z
        return np.float64([[c, -n, s.cx + s.x - c * s.cx + n * s.cy], [n, c, s.cy + s.y - n * s.cx - c * s.cy]])

    def same(s, o):
        return np.abs(s.m() - o.m()).max() < 1e-4

    def back(s, k, x=960., y=1080.):
        """The same camera, but everything k times as large on the screen, pinned at (x, y): room around the picture."""
        return Cam(s.z * k, k * s.x + (1 - k) * (x - s.cx), k * s.y + (1 - k) * (y - s.cy), s.turn, s.cx, s.cy)


def px(m):
    """A 1920 matrix for the size that is rendered."""
    m = np.float64(m).copy(); m[:, 2] *= K; return m


def warp(im, m, edge=cv2.BORDER_REFLECT_101, size=None):
    m = px(m)
    if np.abs(m - np.float64([[1, 0, 0], [0, 1, 0]])).max() < 1e-4: return im
    return cv2.warpAffine(im, m, size or (W, H), flags=cv2.INTER_CUBIC if abs(m[0, 0]) + abs(m[0, 1]) >= .99 else cv2.INTER_AREA, borderMode=edge)


def rim(im, wide=18, soft=26):
    """The picture with a smooth edge, which can be drawn out (BORDER_REPLICATE) without stripes."""
    im = im.copy(); n, a = int(wide * K), int(6 * K)
    for q in (im, im[::-1], im.transpose(1, 0, 2), im[:, ::-1].transpose(1, 0, 2)):
        line = cv2.GaussianBlur(q[a:a + n].mean(0)[None], (0, 0), sigmaX=soft * K, sigmaY=.01, borderType=cv2.BORDER_REPLICATE); k = np.clip((np.arange(n, dtype=F) - 2) / (n - 3), 0, 1)[:, None, None]; q[:n] = line + (q[:n] - line) * k
    return im


def move(im, x=0., y=0., z=1., turn=0., cx=960., cy=540., edge=cv2.BORDER_CONSTANT):
    return warp(im, Cam(z, x, y, turn, cx, cy).m(), edge)


def burst(im, z0, z1, cx=960., cy=540., edge=cv2.BORDER_REFLECT_101):
    """Zoomed from z0 to z1 while the shutter is open: 128 copies, twice as many at every step."""
    q = (z1 / z0) ** (1 / 127); im = move(im, z=z0, cx=cx, cy=cy, edge=edge)
    for j in range(7): im = (im + move(im, z=q ** 2 ** j, cx=cx, cy=cy, edge=edge)) / 2
    return im


def spin(im, a0, a1, cx, cy):
    """The same for a turn from a0 to a1 degrees."""
    im = move(im, turn=a0, cx=cx, cy=cy, edge=cv2.BORDER_REPLICATE)
    if abs(a1 - a0) < .02: return im
    for j in range(7): im = (im + move(im, turn=(a1 - a0) / 127 * 2 ** j, cx=cx, cy=cy, edge=cv2.BORDER_REPLICATE)) / 2
    return im


def dolly(im, d, x=0., y=0., z=0., cx=960., cy=540., rest=.5):
    """The camera moves among the things: x, y in pixels for the nearest thing, z = .1 comes ten percent closer to it; what lies at depth `rest` stays."""
    gx, gy = grid(); sx, sy = gx, gy
    for _ in range(3):  # look up the depth where the ray lands
        q = cv2.remap(d, F(sx * K - .5), F(sy * K - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - rest
        g = 1 + z * (q + rest)
        sx, sy = cx + (gx - cx) / g - x * q, cy + (gy - cy) / g - y * q
    return cv2.remap(im, F(sx * K - .5), F(sy * K - .5), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)


def smear(im, dx, dy, n=32):
    """Blurred along its way, as a thing that moved that far while the shutter was open."""
    if abs(dx) + abs(dy) < 1: return im
    if dy == 0: return cv2.blur(im, (max(1, int(abs(dx) * K)), 1), borderType=cv2.BORDER_REPLICATE)
    if dx == 0: return cv2.blur(im, (1, max(1, int(abs(dy) * K))), borderType=cv2.BORDER_REPLICATE)
    s = np.zeros_like(im)
    for i in range(n):
        t = i / (n - 1) - .5; s += warp(im, np.float64([[1, 0, dx * t], [0, 1, dy * t]]), cv2.BORDER_REPLICATE)
    return s / n


def bend(p, q):
    """The smoothest bend (thin-plate spline) that puts what lies at the points q of a picture to the points p: two maps for cv2.remap."""
    p, q, n = np.float64(p) / 1000, np.float64(q), len(p); u = lambda r2: r2 * np.log(r2 + 1e-12)
    L = np.c_[np.ones(n), p]; w = np.linalg.solve(np.block([[u(((p[:, None] - p[None]) ** 2).sum(2)), L], [L.T, np.zeros((3, 3))]]), np.r_[q, np.zeros((3, 2))])
    x, y = np.meshgrid((np.arange(480) + .5) * .004, (np.arange(270) + .5) * .004); g = np.stack([x.ravel(), y.ravel()], 1)
    m = np.concatenate([u(((a[:, None] - p[None]) ** 2).sum(2)) @ w[:n] + np.c_[np.ones(len(a)), a] @ w[n:] for a in np.array_split(g, 16)]).reshape(270, 480, 2)
    return tuple(cv2.resize(F(m[..., i]), (W, H), interpolation=cv2.INTER_CUBIC) * K - .5 for i in (0, 1))


def flat(im, quad, size):
    """Cut a slanted rectangle out of a picture and lay it flat; quad: its corners, upper left, upper right, lower right, lower left."""
    w, h = size; a = np.float32(quad) * K - .5; b = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    return cv2.warpPerspective(im, cv2.getPerspectiveTransform(a, b), size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def stand(tex, quad, edge=cv2.BORDER_CONSTANT):
    """The other way: hang a flat picture into the slanted rectangle."""
    h, w = tex.shape[:2]; a = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); b = np.float32(quad) * K - .5
    return cv2.warpPerspective(tex, cv2.getPerspectiveTransform(a, b), (W, H), flags=cv2.INTER_LINEAR, borderMode=edge)


# ---- a shot -----------------------------------------------------------------------------------------------------------------------------
class Fixed:
    """Something before the first shot that leaves the ball at a place."""
    def __init__(s, *ball): s.at, s.b = (0., 0.), ball
    def seen(s, b): return s.b


class Shot:
    name = None          # folder in output-plates
    i = 99               # which frame of the shot this is, counted from its cut
    at = 0., 1.          # first beat, length
    bloom = .05
    glow = .6            # how much light the ball throws on what it flies past
    fly = .34            # beats the ball takes to its place
    bow = .22            # how round its way is
    subs = 5             # samples of the camera and the ball while the shutter is open
    shutter = .5
    most = 120           # samples of the camera in its fastest movement: with fewer the blur becomes a comb
    ride = True          # the ball moves with the camera
    flat = False         # a flat red disc instead of the drawn ball
    edge = cv2.BORDER_REFLECT_101
    big = 1.             # size of the canvas the picture is made on
    near = 3.2           # how far the ball's own light, shadow and mirror image reach, in radii
    rind = 1.012         # how far the drawn ball itself reaches: more for one with a thick edge, which would stay behind as a ring

    def __init__(s, before=None):
        s.before, s._in = before, None
        s.setup()

    def setup(s): pass
    def look(s, b): return pic(s.name)
    def cam(s, b): return Cam()
    def place(s): return BALLS[s.name][:3]

    def entry(s):
        """Where the last shot left the ball, seen in this picture."""
        if s._in is None:
            if s.before is None:
                s._in = s.place()
            else:
                x, y, r = s.before.seen(s.before.at[1])
                m = np.vstack([s.cam(0).m(), [0, 0, 1]]) if s.ride else np.eye(3)
                q = np.linalg.inv(m) @ [x, y, 1]; s._in = (q[0], q[1], r / math.hypot(m[0, 0], m[0, 1]))
        return s._in

    def travel(s, b, to, start=0., long=None, frm=None):
        """On a bow from where it was to `to`."""
        x0, y0, r0 = frm or s.entry(); x1, y1, r1 = to; t = out(part(b, start, long or s.fly), 2.4)
        l = math.hypot(x1 - x0, y1 - y0); nx, ny = (-(y1 - y0), x1 - x0); up = -1 if nx * 0 + ny < 0 else 1
        k = 4 * t * (1 - t) * s.bow * -up
        return x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k, r0 * (max(r1, .5) / max(r0, .5)) ** t

    def ball(s, b): return s.travel(b, s.place())
    def halo(s, b): return both(part(b, s.fly * .6, s.fly * .5))

    def seen(s, b):
        """The ball on the screen."""
        x, y, r = s.ball(b)
        if not s.ride: return x, y, r
        m = s.cam(b).m(); return m[0, 0] * x + m[0, 1] * y + m[0, 2], m[1, 0] * x + m[1, 1] * y + m[1, 2], r * math.hypot(m[0, 0], m[0, 1])

    def lit(s, im, b):
        """Adds what the ball does to the things around it in the drawing: light, shadow, mirror image."""
        k = s.halo(b)
        if k <= 0: return im
        x, y, r = BALLS[s.name][:3]; d = s.own("halo", lambda: (halo_pic(s) - pic(s.name)) * blur(disc(x, y + .3 * r, r * s.near, r), r * .3)[..., None])
        return np.maximum(im + d * k, 0)

    def own(s, key, make):
        """Something this shot works out once."""
        box_ = s.__dict__.setdefault("_own", {}); key = (key, W)
        if key not in box_: box_[key] = make()
        return box_[key]

    def now(s, b): return s.at[0] + b
    def on(s, h):
        """The moment b at which the picture nearest to beat h of this shot is taken. What is to be seen with a drum has to be there by then, and not one picture sooner."""
        return beat_at(round(frame_at(s.at[0] + h)) + .5) - s.at[0]
    def drum(s, b, part_="kick"): return level(part_, s.now(b))
    def dim(s, b): return 1.  # how bright the ball itself is

    def after(s, b, im): return im  # last change on the screen, before bloom and grain

    # the ball as it was drawn, cut out once
    def cut(s):
        if getattr(s, "_cut", None) is None:
            x, y, r = BALLS[s.name][:3]; n = max(8, int(round(r * 1.25 * K))); R = n / (1.25)
            a = still(s.name); m = np.float64([[R / (r * K), 0, n - x * K * R / (r * K)], [0, R / (r * K), n - y * K * R / (r * K)]])
            im = cv2.warpAffine(a, m, (2 * n, 2 * n), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            d = np.hypot(*(np.mgrid[0:2 * n, 0:2 * n] + .5 - n)) < R * .7; mean = im[d].mean(0); im = im * np.clip(RED * max(.8, min(1.2, mean[0])) / np.maximum(mean, 1e-3), .3, 1.6)
            s._cut = (im.astype(F), R)
        return s._cut


def ball_layer(places, sprite, dim=1.):
    """The ball at all the places it passes while the shutter is open (screen places): box on the screen, its light, how much it covers."""
    p = np.float64(places) * K; p[:, 2] = np.maximum(p[:, 2], .8); R = p[:, 2].max() * 1.5 + 4
    X0, Y0 = int(max(0, np.floor((p[:, 0] - R).min()))), int(max(0, np.floor((p[:, 1] - R).min()))); X1, Y1 = int(min(W, np.ceil((p[:, 0] + R).max()))), int(min(H, np.ceil((p[:, 1] + R).max())))
    if X0 >= X1 or Y0 >= Y1: return None
    gy, gx = np.mgrid[Y0:Y1, X0:X1].astype(F); col, cov = np.zeros((*gx.shape, 3), F), np.zeros(gx.shape, F); n = len(p)
    v = p[-1, :2] - p[0, :2]; v *= 1 / (n - 1) * 2 if n > 1 else 0; sp = float(np.hypot(*v)); ang = math.atan2(v[1], v[0])
    for x, y, r in p:
        st = min(.3, sp / (r * 6 + 1e-6)); q0, q1 = 1 + st, 1 / math.sqrt(1 + st); i0, i1 = [int(np.clip(t - X0, 0, gx.shape[1])) for t in (x - R, x + R + 1)]; j0, j1 = [int(np.clip(t - Y0, 0, gx.shape[0])) for t in (y - R, y + R + 1)]
        if i0 >= i1 or j0 >= j1: continue
        dx, dy = gx[j0:j1, i0:i1] + .5 - x, gy[j0:j1, i0:i1] + .5 - y; u, w = (dx * math.cos(ang) + dy * math.sin(ang)) / q0, (-dx * math.sin(ang) + dy * math.cos(ang)) / q1
        al = np.clip(r - np.hypot(u, w) + .5, 0, 1).astype(F)[..., None]
        if sprite is None: c = np.broadcast_to(RED, (*u.shape, 3))
        else:
            tex, R0 = sprite; h = tex.shape[0] / 2; q = R0 / r * .985
            c = cv2.remap(tex, F((u * math.cos(ang) - w * math.sin(ang)) * q + h - .5), F((u * math.sin(ang) + w * math.cos(ang)) * q + h - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        col[j0:j1, i0:i1] += c * al / n; cov[j0:j1, i0:i1] += al[..., 0] / n
    return (X0, Y0, X1, Y1), col * dim, cov * dim


def halo_pic(s):
    """The still with only its ball taken out: what is left is the ball's light on things."""
    x, y, r = BALLS[s.name][:3]; return mix(still(s.name), pic(s.name), disc(x, y, r * s.rind + .5, 3))


def shoot(s, frame):
    """One frame of a shot, in linear light."""
    s.i = frame - round(frame_at(s.at[0])); b0 = max(0., beat_at(frame + .5) - s.at[0]); db = beat_at(1) - beat_at(0)  # half a frame on: what happens on a drum is seen in the same picture as a cut on that drum
    with canvas(s.big):
        im = s.look(b0)
    q = F([[0, W / K, 0, W / K], [0, 0, 1080, 1080], [1, 1, 1, 1]]); M = np.array([s.cam(b0 + db * s.shutter * t / 24).m() for t in range(25)]); step = np.abs((M[1:] - M[:-1]) @ q).max((1, 2)) * K
    jump = np.where((step > 3 * K) & (step > 4 * np.median(step)))[0]; end = (jump[0] if len(jump) else 24) / 24  # a punch on a drum inside the exposure would show everything twice: close the shutter before it
    n = int(np.clip(step[:int(end * 24)].sum() * 2 / 2.2, 1, s.most)) if s.subs > 1 else 1; cams = [s.cam(b0 + db * s.shutter * end * i / max(1, n - 1)) for i in range(n)]

    def view(c):
        m = px(c.m()); m[:, :2] /= s.big
        if s.big == 1 and np.abs(m - np.float64([[1, 0, 0], [0, 1, 0]])).max() < 1e-4: return im
        return cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_AREA if math.hypot(m[0, 0], m[0, 1]) < .8 else cv2.INTER_CUBIC, borderMode=s.edge)
    if all(c.same(cams[0]) for c in cams): x = view(cams[0]).copy()
    else: x = sum(view(c) for c in cams) / len(cams)
    where = lambda n: [s.seen(b0 + db * s.shutter * end * i / (n - 1)) for i in range(n)]; balls = where(24); d = s.dim(b0); k = (1 - s.halo(b0)) * s.glow * d
    far = sum(math.hypot(q[0] - p[0], q[1] - p[1]) + abs(q[2] - p[2]) for p, q in zip(balls, balls[1:])) / clip(.16 * min(p[2] for p in balls), 1.5, 2.5)
    if far > 24 and d > 0: balls = where(int(min(far, 140)))  # a fast small ball leaves a line and not a string of beads
    if k > .01:
        bx, by, r = balls[len(balls) // 2]; gx, gy = grid(); g = (k * .5 / (1 + (np.hypot(gx - bx, gy - by) / max(r, 4.) / 1.6) ** 2))[..., None]; x += g * (.06 + .5 * np.minimum(luma(x)[..., None], 1.)) * RED
    if max(abs(p[0] - balls[0][0]) + abs(p[1] - balls[0][1]) + abs(p[2] - balls[0][2]) for p in balls) < .05: balls = balls[:1]
    if balls[0][2] > 0 and d > 0:
        got = ball_layer(balls, None if s.flat else s.cut(), d)
        if got:
            (X0, Y0, X1, Y1), col, cov = got; x[Y0:Y1, X0:X1] = x[Y0:Y1, X0:X1] * (1 - cov[..., None]) + col
    return s.after(b0, x)


# ---- the last step: glow, soft shoulder, grain ----------------------------------------------------------------------------------------
def develop(x, bloom=.05, seed=0, grain=.006):
    x = np.maximum(np.nan_to_num(x), 0); h, w = x.shape[:2]  # the camera's sharpening can go below black
    if bloom:
        g = np.zeros_like(x); c = np.minimum(x, 12.)
        for s, a in ((h / 180, .30), (h / 60, .28), (h / 22, .24), (h / 8, .18)):
            q = max(1, int(s / 3)); y = cv2.GaussianBlur(cv2.resize(c, (w // q, h // q), interpolation=cv2.INTER_AREA), (0, 0), s / q)
            g += a * cv2.resize(y, (w, h), interpolation=cv2.INTER_CUBIC)
        x = x * (1 - bloom) + g * bloom
    m = x.max(2, keepdims=True); t = np.where(m < .7, m, .7 + .3 * (1 - np.exp(-(m - .7) / .3)))
    x = x * t / np.maximum(m, 1e-6); x = x + (t - x) * (np.clip((m - 1.6) / 10, 0, 1) * .5)
    x = np.clip(x, 0, 1); x = np.where(x <= .0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - .055)
    r = np.random.default_rng(seed); g = cv2.GaussianBlur(r.standard_normal((h, w)).astype(F), (0, 0), .7 * h / 1080 + .01)
    x = x + (g * grain * 1.6)[..., None] * (1 - .6 * x)
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
