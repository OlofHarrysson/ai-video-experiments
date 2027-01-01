# /// script
# requires-python = ">=3.11"
# dependencies = ["opencv-python-headless", "numpy"]
# ///
"""Take the chosen drawings of cards.json apart, so that clip.py can play them.

    uv run --script prepare.py [name ...]     names like no-1; all when none are given

For each drawing, in output-cards/: NAME.png is the drawing without its full stop, NAME.npy the signed distance to the edge of the letters in design pixels
(1280x720, below zero inside), and dots.json has the full stop as x, y, radius from the middle of the frame, and the inks the drawing was made with, its ground first.
A sheet of the silhouettes with these inks goes to output-cards/masks.jpg.
"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "output-cards"
cv2.setNumThreads(2)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def lab(x):
    return cv2.cvtColor((np.asarray(x, np.float32) / 255).reshape(-1, 1, 3) if np.ndim(x) == 1 else np.asarray(x, np.float32) / 255, cv2.COLOR_RGB2LAB)


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def find_dot(x):
    """The largest round vermilion blob: x, y, radius in pixels."""
    hsv = cv2.cvtColor(x, cv2.COLOR_RGB2HSV).astype(int)
    red = (((hsv[..., 0] <= 9) | (hsv[..., 0] >= 176)) & (hsv[..., 1] > 180) & (hsv[..., 2] > 200)).astype(np.uint8)
    red = cv2.morphologyEx(red, cv2.MORPH_OPEN, disc(7))
    n, _, stats, mid = cv2.connectedComponentsWithStats(red)
    best = None
    for i in range(1, n):
        w, h, a = stats[i][2:5]
        r = (a / np.pi) ** 0.5
        if r > 10 and 0.8 < w / h < 1.25 and a > 0.7 * w * h * np.pi / 4:
            if best is None or r > best[2]:
                best = float(mid[i][0]), float(mid[i][1]), float(max(w, h) / 2)
    return best


def silhouette(x, how, dot):
    """Letters as one solid shape. how: inks (colours that belong to letters) or ground (colours that do not), near (Lab distance), close and open (pixels)."""
    l = lab(x)
    far = lambda colours: np.min([np.linalg.norm(l - lab(rgb(c)), axis=2) for c in colours], axis=0)
    if "inks" in how:
        m = far(how["inks"]) < how.get("near", 30)
    else:
        m = far(how["ground"]) > how.get("near", 25)
    m = m.astype(np.uint8)
    if dot:
        cv2.circle(m, (round(dot[0]), round(dot[1])), round(dot[2] + 6), 0, -1)
    if how.get("thin"):  # first drop marks thinner than this
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, disc(how["thin"]))
    if how.get("close", 8):
        b = 60
        m = cv2.copyMakeBorder(m, b, b, b, b, cv2.BORDER_REPLICATE)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disc(how.get("close", 8)))[b:-b, b:-b]
    if how.get("open", 6):
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, disc(how.get("open", 6)))
    n, ids, stats, _ = cv2.connectedComponentsWithStats(m)
    small = how.get("least", 2500)
    for i in range(1, n):
        if stats[i][4] < small:
            m[ids == i] = 0
    if how.get("fill"):  # holes smaller than this are part of the letter
        n, ids, stats, _ = cv2.connectedComponentsWithStats(1 - m)
        for i in range(1, n):
            if stats[i][4] < how["fill"]:
                m[ids == i] = 1
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0) > 0.5


def inks(x, ground, n=5):
    """The n colours a drawing is made of, as #RRGGBB, the ground first, then by size."""
    small = cv2.resize(x, (480, 270), interpolation=cv2.INTER_NEAREST).reshape(-1, 3)
    l = lab(small.reshape(1, -1, 3))[0]
    _, ids, mid = cv2.kmeans(l, n, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5), 4, cv2.KMEANS_PP_CENTERS)
    ids, out = ids.ravel(), []
    for i in range(n):
        mine = l[ids == i]
        near = np.argsort(np.linalg.norm(mine - mid[i], axis=1))[: max(20, len(mine) // 4)]
        out.append((len(mine), np.median(small[ids == i][near], axis=0)))
    first = min(range(n), key=lambda i: np.linalg.norm(lab(out[i][1].astype(np.float32)) - lab(rgb(ground)))) if ground else max(range(n), key=lambda i: out[i][0])
    rest = sorted((o for i, o in enumerate(out) if i != first), key=lambda o: -o[0])
    return ["#%02X%02X%02X" % tuple(int(v) for v in c) for _, c in [out[first], *rest]]


def ground(x, how, dot, first):
    """What goes where the full stop was: a colour (hole, or the first ink), or a pattern: `patch`, a rectangle of the drawing in design pixels, mirrored on and on."""
    if "patch" not in how:
        return rgb(how.get("hole") or first)
    a, b, c, d = (round(v) + o for v, o in zip(how["patch"], (1280, 720, 1280, 720)))
    piece, full = x[b:d, a:c], np.zeros_like(x)
    block = np.vstack([np.hstack([piece, piece[:, ::-1]]), np.hstack([piece[::-1], piece[::-1, ::-1]])])
    left, top = max(0, round(dot[0] - dot[2] - 12)), max(0, round(dot[1] - dot[2] - 12))
    h, w = x.shape[0] - top, x.shape[1] - left
    full[top:, left:] = np.tile(block, (h // block.shape[0] + 1, w // block.shape[1] + 1, 1))[:h, :w]
    return full.astype(np.float32)


def work(job):
    name, how = job
    x = cv2.cvtColor(cv2.imread(str(HERE / f"output-takes/{name}.png")), cv2.COLOR_BGR2RGB)
    dot = how.get("dot") or find_dot(x)
    m = silhouette(x, how, dot)
    d = cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    np.save(OUT / f"{name}.npy", cv2.resize(d, (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float16))
    clean = x
    if dot:
        hole = np.zeros(x.shape[:2], np.uint8)
        cv2.circle(hole, (round(dot[0]), round(dot[1])), round(dot[2] + 7), 255, -1)
        small = cv2.inpaint(cv2.resize(x, (1280, 720), interpolation=cv2.INTER_AREA), cv2.resize(hole, (1280, 720)), 5, cv2.INPAINT_TELEA)
        soft = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 1.5)[..., None]
        clean = (x * (1 - soft) + cv2.resize(small, (2560, 1440), interpolation=cv2.INTER_CUBIC) * soft).clip(0, 255).astype(np.uint8)
    found = inks(clean, how.get("under") or (how["ground"][0] if "ground" in how else None), how.get("n", 5))
    if dot:  # where the full stop was there is only the ground
        clean = (clean * (1 - soft) + ground(x, how, dot, found[0]) * soft).clip(0, 255).astype(np.uint8)
    cv2.imwrite(str(OUT / f"{name}.png"), cv2.cvtColor(clean, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    view = (x * np.where(m, 1.0, 0.18)[..., None]).astype(np.uint8)
    if dot:
        cv2.circle(view, (round(dot[0]), round(dot[1])), round(dot[2]), (0, 255, 255), 8)
    view = cv2.resize(view, (640, 360), interpolation=cv2.INTER_AREA)
    cv2.putText(view, name, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 5); cv2.putText(view, name, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    for i, c in enumerate(found):
        cv2.rectangle(view, (640 - 26 * (len(found) - i), 334), (640 - 26 * (len(found) - i) + 24, 358), rgb(c).tolist(), -1)
    return name, dict(dot=[dot[0] - 1280, dot[1] - 720, dot[2]] if dot else None, inks=found), view


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    cards = json.loads((HERE / "cards.json").read_text())
    names = sys.argv[1:] or list(cards)
    store = OUT / "dots.json"
    dots = json.loads(store.read_text()) if store.exists() else {}
    views = []
    with ProcessPoolExecutor(6) as pool:
        for name, dot, view in pool.map(work, [(n, cards[n]) for n in names]):
            dots[name] = dot
            views.append(view)
    store.write_text(json.dumps(dots, indent=1))
    while len(views) % 4:
        views.append(np.zeros_like(views[0]))
    cv2.imwrite(str(OUT / "masks.jpg"), cv2.cvtColor(np.vstack([np.hstack(views[i:i + 4]) for i in range(0, len(views), 4)]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
    for n in names:
        print(n, dots[n]["dot"] and [round(v) for v in dots[n]["dot"]], *dots[n]["inks"])
