"""Fire that flows: a flat fluid, pushed up by its own heat and drawn out into long tongues, saved as film frames for the picture planes of s_server.py.
uv run --no-project --with opencv-python-headless --with numpy --with scipy --with OpenEXR python fire.py [words|wall]  ->  ../output-rooms/fire/NAME-00.exr … (light only, black = nothing)
words: BURN THE burns. wall: the fire that gets up behind the towers."""
import json, sys
from pathlib import Path

import cv2
import numpy as np
import OpenEXR
from scipy import fft

HERE = Path(__file__).resolve().parent; OUT = HERE.parent / "output-rooms/fire"; F = np.float32; BEATS = 134.75
frame = lambda b: (.413 + b * 60 / 135) * 24; FIRST = round(frame(BEATS)); beat = lambda f: ((FIRST + f) / 24 - .413) * 135 / 60 - BEATS


class Flow:
    """Periodic box; x to the right, y down; heat drives it upwards."""
    def __init__(s, w, h, seed=1):
        s.w, s.h = w, h; s.u = np.zeros((h, w), F); s.v = np.zeros((h, w), F); s.t = np.zeros((h, w), F); s.d = np.zeros((h, w), F); s.X, s.Y = np.meshgrid(np.arange(w, dtype=F), np.arange(h, dtype=F)); s.rnd = np.random.default_rng(seed)
        kx = fft.rfftfreq(w).astype(F)[None] * 2 * np.pi; ky = fft.fftfreq(h).astype(F)[:, None] * 2 * np.pi; k2 = kx * kx + ky * ky; k2[0, 0] = 1; s.kx, s.ky, s.k2 = kx, ky, k2
    def noise(s, size, seed):
        """Smooth noise -1 … 1 that closes at the edges; size in cells (across, up)."""
        r = np.random.default_rng(seed); q = fft.rfft2(r.standard_normal((s.h, s.w)).astype(F), workers=6) * np.exp(-.5 * ((s.kx * size[0] / 2.5) ** 2 + (s.ky * size[1] / 2.5) ** 2)); n = fft.irfft2(q, s=(s.h, s.w), workers=6); return (n / n.std()).astype(F)
    def at(s, q, x, y, how=cv2.INTER_LINEAR): return cv2.remap(q, x, y, how, borderMode=cv2.BORDER_WRAP)
    def step(s, lift, wind, push, cool, still):
        """lift: how hard the heat pulls upwards; wind: the draught that carries everything up; push: whirls that are blown in (across, down); cool: heat lost in this step."""
        s.v -= lift * s.t; s.u = (s.u + push[0]) * still; s.v = (s.v + push[1]) * still; U, V = (fft.rfft2(q, workers=6) for q in (s.u, s.v)); p = (U * s.kx + V * s.ky) / s.k2; s.u = fft.irfft2(U - p * s.kx, s=(s.h, s.w), workers=6).astype(F); s.v = fft.irfft2(V - p * s.ky, s=(s.h, s.w), workers=6).astype(F)
        mx, my = s.X - .5 * s.u, s.Y - .5 * (s.v - wind); bu, bv = s.at(s.u, mx, my), s.at(s.v, mx, my); x, y = s.X - bu, s.Y - (bv - wind); s.u, s.v, s.t, s.d = s.at(s.u, x, y), s.at(s.v, x, y), s.at(s.t, x, y, cv2.INTER_CUBIC), s.at(s.d, x, y, cv2.INTER_CUBIC); s.t = np.clip(s.t - cool, 0, 1.2)
    def whirl(s, size, seed):
        """A divergence-free push with whirls of this size."""
        n = s.noise((size, size * 1.3), seed); u, v = np.gradient(n, axis=0), -np.gradient(n, axis=1); k = 1 / (u.std() + 1e-9); return u * k, v * k


def colours(t, d, stops):
    """Heat to light; the fine threads d make it brighter and darker within the flame."""
    q = np.clip(t * (1 + .55 * np.clip(d, -1, 1)), 0, 1.15); x = [p for p, _, _ in stops]; lin = lambda h: [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)]; return np.stack([np.interp(q, x, [lin(c)[i] * k for _, c, k in stops]) for i in range(3)], -1).astype(F)


def words(w, h):
    """The letters are the wick: hot inside their strokes, the flames lean to the right."""
    s = Flow(w, h, 3); T = json.loads((HERE / "made/type.json").read_text())["BURN THE"]; W = max(x for l in T for p in l for x, _ in p[0]); k = w * .80 / W; x0, y0 = w * .07, h * .92; big = np.zeros((h * 4, w * 4), np.uint8)
    for l in T:
        for p in l: cv2.fillPoly(big, [np.int32([[(x0 + x * k) * 64, (y0 - y * k * 1.0) * 64] for x, y in r]) for r in p], 255, cv2.LINE_AA, 4)
    m = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(F) / 255; g = w / 1600; core = np.clip(cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) / (16 * g), 0, 1); return s, m, core, g


STOPS = {"words": [(0, "#000000", 0), (.08, "#4A0060", .06), (.24, "#FF1480", .42), (.46, "#FF4A00", 1.1), (.72, "#FFA012", 2.0), (1.0, "#FFE88A", 3.2)], "wall": [(0, "#000000", 0), (.08, "#2A0078", .08), (.28, "#C800D8", .50), (.52, "#FF1496", 1.05), (.76, "#FF6A10", 1.8), (1.0, "#FFD050", 2.8)]}


def main(name, draft=False, frames=25, sub=18):
    OUT.mkdir(parents=True, exist_ok=True); dt = 4 / sub  # the numbers below are for a quarter of a film frame
    w, h = (800, 450) if draft else (1600, 900) if name == "words" else (2400, 1350)
    if name == "words": s, m, core, g = words(w, h); far = cv2.distanceTransform((m < .5).astype(np.uint8), cv2.DIST_L2, 5) / g; dark = (.16 + .84 * np.clip(far / 20, 0, 1) ** 1.5).astype(F)[..., None]; q = np.clip(far / 90, 0, 1); cover = (.92 * (1 - q * q * (3 - 2 * q))).astype(F)[..., None]
    else: s = Flow(w, h, 8); g = w / 1600; high = np.clip(1 - s.Y / h, 0, 1)  # the higher, the cooler: yellow at the foot, violet at the top
    n = 0.; threads = s.noise((5 * g, 70 * g), 11); broad = s.noise((42 * g, 150 * g), 12); big = s.whirl(170 * g, 13); small = s.whirl(60 * g, 14); W = (13 if name == "words" else 27) * g
    def roll(q, k): i = int(np.floor(k)); a = k - i; return (1 - a) * np.roll(q, -i, 0) + a * np.roll(q, -i - 1, 0)
    for f in range(frames):
        light = 0.
        for j in range(sub):
            b = beat(f + j / sub); n += dt; fine = roll(threads, n * W * .82); wide = roll(broad, n * W * .7); k = (.5 if name == "words" else 1.) * g * dt; push = [q * (.55 if name == "words" else .26) * k + r * .45 * k for q, r in zip([roll(q, n * W * .55) for q in big], [roll(q, n * W * .75) for q in small])]; new = lambda r: 1 - (1 - r) ** dt
            if name == "words":
                on = np.clip((b - .22) / .05, 0, 1); a = m * np.clip(.80 + .22 * wide, .30, 1.05); s.t = np.maximum(s.t, a * on); s.d = s.d + m * new(.55) * (fine - s.d); push[0] = push[0] + .30 * k * s.t; s.step(.45 * g * dt, W * dt, push, (.036 + .026 * (1 - s.t)) * dt, .93 ** dt)
            else:
                on = np.clip((b - .25) / .5, 0, 1); y = np.clip((s.Y - h * .955) / (20 * g), 0, 1); s.t = np.maximum(s.t, y * np.clip(.80 + .34 * wide, .0, 1.15) * on); s.d = s.d + y * new(.7) * (fine - s.d); s.step(.34 * g * dt, W * dt, push, (.0155 + .016 * (1 - on) + .010 * (1 - s.t)) * dt, .90 ** dt); top = np.clip(s.Y / (70 * g), 0, 1); s.t *= top ** dt; s.u *= (.6 + .4 * top) ** dt; s.v *= (.6 + .4 * top) ** dt
            c = colours(s.t if name == "words" else s.t * (1 - .62 * high ** .8), s.d * .55, STOPS[name])
            if name == "words": hot = (np.interp(core, [0, .25, 1], [0, .8, 1.]) * on).astype(F)[..., None]; c = np.maximum(c * (dark * (1 - m[..., None]) + m[..., None]), hot * F([1., .56, .11]) * (3. * np.exp(.38 * np.clip(s.d, -1.6, 1.6)))[..., None])
            light = light + cv2.GaussianBlur(c, (0, 0), (1.2 if name == "words" else 1.9) * g) / sub
        full = np.dstack([light, (m[..., None] + (1 - m[..., None]) * cover) * np.clip((beat(f + .5) - .22) / .05, 0, 1)]) if name == "words" else light  # the letters cover what is behind them
        OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGBA" if name == "words" else "RGB": np.ascontiguousarray(full.astype(np.float16))}).write(str(OUT / f"{name}-{f:02d}.exr"))


if __name__ == "__main__": main(sys.argv[1], "draft" in sys.argv[2:])
