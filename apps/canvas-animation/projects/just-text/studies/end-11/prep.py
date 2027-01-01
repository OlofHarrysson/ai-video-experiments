# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Lay the moments of a picture exactly over it and find its ball: uv run --script prep.py [name ...]

output-moments/NAME-a0.png ... -> output-plates/NAME/still.png (with the ball), 0.png (without it), 1.png ... in the order of moments.py; ball.json holds x, y, r in a 1920x1080 picture.
ORDER says which drawing is which moment (the drawings come back in any order). A name that is missing there is sorted by likeness: number 0 is the drawing that changes least."""
import fcntl, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ORDER = json.loads((HERE / "order.json").read_text()) if (HERE / "order.json").exists() else {}
MOMENTS = json.loads((HERE / "moments.json").read_text())
W, H = 2560, 1440


def read(p):
    im = cv2.imread(str(p)).astype(np.float32) / 255
    return im if im.shape[:2] == (H, W) else cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)


def over(im, ref):
    """Shift, turn and scale im by the little it is off, measured on the blocks that have not changed."""
    a, b = (cv2.cvtColor(cv2.resize(x, (1280, 720), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for x in (ref, im))
    src, dst, win = [], [], cv2.createHanningWindow((96, 96), cv2.CV_32F)
    for y in range(0, 720 - 95, 48):
        for x in range(0, 1280 - 95, 48):
            p, q = a[y:y + 96, x:x + 96], b[y:y + 96, x:x + 96]
            if p.std() < .02 or q.std() < .02:
                continue
            (dx, dy), sure = cv2.phaseCorrelate(p, q, win)
            if sure > .35 and abs(dx) < 12 and abs(dy) < 12:
                src.append((x + 48 + dx, y + 48 + dy)); dst.append((x + 48, y + 48))
    if len(src) < 8:
        return im, None, len(src)
    m, ok = cv2.estimateAffinePartial2D(np.float32(src), np.float32(dst), method=cv2.RANSAC, ransacReprojThreshold=.6)
    if m is None or ok.sum() < 8:
        return im, None, len(src)
    if ok.sum() < 60:  # too little to tell a turn from a shift
        m = np.float64([[1, 0, 0], [0, 1, 0]]); m[:, 2] = np.median((np.float32(dst) - np.float32(src))[ok.ravel() > 0], axis=0)
    m2 = m.copy(); m2[:, 2] *= 2
    corner = np.abs(m2 @ np.float32([[0, W, 0, W], [0, 0, H, H], [1, 1, 1, 1]]) - np.float32([[0, W, 0, W], [0, 0, H, H]])).max()
    if corner > 40:
        return im, None, len(src)
    return (cv2.warpAffine(im, m2, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1) if corner > .4 else im), round(float(corner), 1), int(ok.sum())


def red(im):
    b, g, r = cv2.split(im)
    return ((r > .62) & (g < .42) & (b < .36) & (r - g > .38)).astype(np.uint8)


def circle(pts, size):
    """The circle that most of an outline lies on, even if a shadow or a mirror image hangs on to it."""
    rng, best, p = np.random.default_rng(1), (0, None), pts.astype(np.float64)
    for _ in range(1500):
        a, b, c = p[rng.choice(len(p), 3, replace=False)]
        d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
        if abs(d) < 1e-6:
            continue
        x = ((a @ a) * (b[1] - c[1]) + (b @ b) * (c[1] - a[1]) + (c @ c) * (a[1] - b[1])) / d
        y = ((a @ a) * (c[0] - b[0]) + (b @ b) * (a[0] - c[0]) + (c @ c) * (b[0] - a[0])) / d
        r = np.hypot(a[0] - x, a[1] - y)
        if not .25 * size < r < .75 * size:
            continue
        n = (np.abs(np.hypot(p[:, 0] - x, p[:, 1] - y) - r) < max(1., r * .02)).sum()
        if n / (2 * np.pi * r) > best[0]:
            best = (n / (2 * np.pi * r), (x, y, r))
    return best


def ball(still, plate):
    """The biggest round red spot that is not in the plate."""
    s, p = (cv2.resize(x, (1920, 1080), interpolation=cv2.INTER_AREA) for x in (still, plate))
    m = red(s) & (np.abs(s - p).max(2) > .12).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    best = None
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 12:
            continue
        c, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(c, key=cv2.contourArea)[:, 0]
        if len(c) < 24:
            got, q = a / (np.pi * max(w, h) ** 2 / 4), (x + w / 2 - .5, y + h / 2 - .5, (w + h) / 4)
        else:
            got, q = circle(c, max(w, h))
        if q is None:
            continue
        score = got ** 2 * q[2] ** 1.5
        if best is None or score > best[0]:
            best = (score, round(float(q[0]) + .5, 1), round(float(q[1]) + .5, 1), round(float(q[2]) + .5, 1), round(float(got), 2))
    return best[1:] if best else None


def by_hand():
    return json.loads((HERE / "ball_by_hand.json").read_text()) if (HERE / "ball_by_hand.json").exists() else {}


def one(name):
    d, out = MOMENTS[name], HERE / "output-plates" / name
    out.mkdir(parents=True, exist_ok=True)
    take, order = ORDER.get(name, ["a", None])
    still, files = read(HERE / d["from"]), sorted((HERE / "output-moments").glob(f"{name}-{take}?.png"))
    ims = [read(f) for f in files]
    far = [float(np.abs(cv2.resize(x, (320, 180), interpolation=cv2.INTER_AREA) - cv2.resize(still, (320, 180), interpolation=cv2.INTER_AREA)).mean()) for x in ims]
    if order is None:
        order = sorted(range(len(ims)), key=lambda i: far[i])
    cv2.imwrite(str(out / "still.png"), (still * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    told, plate = [], None
    for k, i in enumerate(order):
        im, off, n = over(ims[i], still)
        plate = im if k == 0 else plate
        cv2.imwrite(str(out / f"{k}.png"), (im * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        told.append(f"{i}:{far[i]:.3f}/{off}/{n}")
    return name, by_hand().get(name) or ball(still, plate), told


def again(name):
    """Only the ball, from the plates that are there."""
    out = HERE / "output-plates" / name
    return name, by_hand().get(name) or ball(read(out / "still.png"), read(out / "0.png")), []


if __name__ == "__main__":
    only = sys.argv[1:2] == ["balls"]
    names = sys.argv[2 if only else 1:] or [n for n in MOMENTS if (HERE / "output-moments" / f"{n}-a.jpg").exists()]
    balls = {}
    with ProcessPoolExecutor(6) as pool:
        for name, b, told in pool.map(again if only else one, names):
            if b:
                balls[name] = list(b)
            print(f"{name:12} ball {b}  {'  '.join(told)}", flush=True)
    with open(HERE / "ball.json", "a+") as f:  # several runs may end at the same time
        fcntl.flock(f, fcntl.LOCK_EX); f.seek(0); old = f.read(); f.seek(0); f.truncate()
        f.write(json.dumps(dict(sorted({**(json.loads(old) if old else {}), **balls}.items()))).replace("], ", "],\n "))
