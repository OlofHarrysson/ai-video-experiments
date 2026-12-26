# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Separate each flat design into ink layers stored as signed distances.

    uv run --script prepare.py output-designs output-shapes [name ...]

Writes NAME.npz with, in pixels of the 2560x1440 design (negative inside):
  sil  float32 (H, W)     distance to the word's silhouette
  ink  float16 (H, W, N)  distance to each ink colour, or coverage for "fine" designs
  cell uint8 (H, W)       which letter is nearest, numbered in reading order from 0
"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

cv2.setNumThreads(1)
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
CONFIG = json.loads((Path(__file__).parent / "inks.json").read_text())


def bgr(h):
    return np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32)


def signed(mask):
    """Signed distance of a double-size mask, averaged down to design pixels."""
    m = mask.astype(np.uint8)
    far = cv2.distanceTransform(1 - m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    near = cv2.distanceTransform(m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    d = np.where(mask, 0.5 - near, far - 0.5) / 2
    return cv2.resize(d, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def letters(word, rows, pieces):
    """Number the separate pieces of a word in reading order; small pieces join the nearest letter.

    pieces lists [x, y, letter] for pieces that belong to another letter than the nearest one."""
    n, lab, stat, centre = cv2.connectedComponentsWithStats(word.astype(np.uint8))
    big = [k for k in range(1, n) if stat[k, 4] > 0.004 * word.size * max(word.mean(), 0.02) * 4]
    big = big or list(range(1, min(n, 2)))
    top = min(centre[k][1] for k in big)
    row = {k: round((centre[k][1] - top) / (word.shape[0] * 0.3)) if rows else 0 for k in big}
    order = sorted(big, key=lambda k: (row[k], centre[k][0]))
    seeds = np.isin(lab, order)
    far, near = cv2.distanceTransformWithLabels((~seeds).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    rank = np.zeros(n, np.uint8)
    rank[order] = np.arange(len(order)) % 250
    lookup = np.zeros(near.max() + 1, np.uint8)
    lookup[near[seeds]] = rank[lab[seeds]]
    cell = lookup[near]
    for k in set(range(1, n)) - set(order):  # a small piece goes to one letter as a whole
        x, y, w, h = stat[k, :4]
        piece = lab[y:y + h, x:x + w] == k
        closest = np.where(piece, far[y:y + h, x:x + w], np.inf).argmin()
        cell[y:y + h, x:x + w][piece] = cell[y:y + h, x:x + w].flat[closest]
    for x, y, k in pieces:
        cell[lab == lab[y, x]] = k
    return cell, len(order)


def prepare(name):
    c = CONFIG[name]
    img = cv2.imread(str(SRC / f"{c.get('source', name)}.png"))
    if part := c.get("rows_of_source"):  # one line of a two-line sheet, moved to the middle of its own frame
        img[: part[0]] = 0
        img[part[1]:] = 0
        y, x = np.where(img.max(-1) > 127)
        img = np.roll(img, (720 - (y.min() + y.max()) // 2, 1280 - (x.min() + x.max()) // 2), (0, 1))
    if edge := c.get("border"):  # letters that run off the picture end in a straight edge just inside it
        img[:edge] = img[-edge:] = 0
        img[:, :edge] = img[:, -edge:] = 0
    big = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC).astype(np.float32)
    palette = np.stack([np.zeros(3, np.float32)] + [bgr(h) for h in c["inks"]])
    dist = np.stack([((big - p) ** 2).sum(-1) for p in palette])
    label = dist.argmin(0)
    if len(palette) > 2 and c.get("open", 1):  # drop slivers of a third colour along shared edges
        kept = [cv2.morphologyEx((label == k).astype(np.uint8), cv2.MORPH_OPEN, disc(2)) for k in range(len(palette))]
        away = np.stack([cv2.distanceTransform(1 - k, cv2.DIST_L2, 3) for k in kept])
        label = np.where(np.max(kept, 0) > 0, label, away.argmin(0))
    if c.get("fine"):  # line engraving: keep the soft line coverage of each colour
        a = np.linalg.lstsq(palette[1:].T, img.reshape(-1, 3).T.astype(np.float32), rcond=None)[0]
        ink = np.clip(a.T.reshape(*img.shape[:2], -1), 0, 1)
    else:
        ink = np.stack([signed(label == k + 1) for k in range(len(c["inks"]))], -1)
    word = np.isin(label, [k + 1 for k in c["sil"]])
    if r := c.get("close"):
        word = cv2.morphologyEx(word.astype(np.uint8), cv2.MORPH_CLOSE, disc(2 * r)) > 0
    # the outlines of thresholded pixels wobble by about one pixel, and contour rings repeat that wobble many times
    sil = signed(cv2.GaussianBlur(word.astype(np.float32), (0, 0), c.get("smooth", 3)) > 0.5)
    sil = cv2.GaussianBlur(sil, (0, 0), 1.2)
    cell, count = letters(word[::2, ::2], c.get("rows", False), c.get("pieces", []))
    y, x = np.where(sil < 0)
    np.savez(OUT / f"{name}.npz", sil=sil.astype(np.float32), ink=ink.astype(np.float16), cell=cell)
    (OUT / f"{name}.box").write_text(json.dumps([int(v) for v in (x.min() - 1280, y.min() - 720, x.max() - 1279, y.max() - 719)]))
    return f"{name}: {count} letters, word covers {word.mean():.0%}, inks " + " ".join(f"{(label == k + 1).mean():.0%}" for k in range(len(c["inks"])))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    names = sys.argv[3:] or list(CONFIG)
    with ProcessPoolExecutor(8) as pool:
        for line in pool.map(prepare, names):
            print(line, flush=True)
