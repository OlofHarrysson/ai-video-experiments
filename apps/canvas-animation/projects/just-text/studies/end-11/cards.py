# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Cuts the dark figures out of their blue ground: uv run --script cards.py NAME=PICTURE.png ...  -> output-cards/NAME.png with transparency; hand_shut (from ../end-10/output-takes/ribbon-1.png) is the hand alone, without the ribbon and the ball between its fingers; a head is continued by a quarter of the picture to the left and upwards, an arm to the right and downwards, so that their cut edges are never seen"""
import sys
from pathlib import Path
import cv2, numpy as np
out = Path(__file__).resolve().parent / "output-cards"; out.mkdir(exist_ok=True)

def hand(im):
    """The hand that pinches the ball: everything right of the mouth that is not ground, minus the ribbon and the ball."""
    h, w = im.shape[:2]; k = w / 1920; x = im.astype(np.float32); bg = np.median(x[int(300 * k):int(640 * k), int(1680 * k):int(1900 * k)].reshape(-1, 3), 0)
    n, lab, st, _ = cv2.connectedComponentsWithStats((np.abs(x - bg).max(2) < 16).astype(np.uint8), connectivity=4); ground = np.zeros((h, w), bool)
    for c in range(1, n):
        if st[c, 4] > 900 and np.abs(x[lab == c].mean(0) - bg).max() < 12: ground |= lab == c
    al = (~ground).astype(np.uint8) * 255; yy, xx = np.mgrid[0:h, 0:w]; al[:, :int(1585 * k)] = 0; al[:int(640 * k)] = 0
    ribbon = [(1400, 700), (1560, 806), (1600, 830), (1630, 840), (1630, 858), (1616, 867), (1601, 893), (1585, 917), (1562, 948), (1400, 1080)]
    cv2.fillPoly(al, [np.int32(np.float32(ribbon) * k)], 0); al[np.hypot(xx - 1652.7 * k, yy - 846 * k) < 24.6 * k] = 0
    dark = cv2.GaussianBlur(x[..., 0], (0, 0), 1.5) < .5 * bg[0]  # below the arm there is nothing but ground
    for q in range(int(1740 * k), w): d = np.nonzero(dark[:, q])[0]; al[d.max() + 3 if len(d) else h:, q] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 0).astype(np.uint8)); al = np.where(np.isin(lab, [c for c in range(1, n) if st[c, 4] > 2000]), al, 0)  # no crumbs
    a = np.clip((cv2.GaussianBlur(al.astype(np.float32) / 255, (0, 0), 1.1) - .35) / .5, 0, 1); return np.dstack([im, (a * 255).astype(np.uint8)])


def arm(im):
    h, w = im.shape[:2]; im = cv2.copyMakeBorder(im, 0, h // 4, 0, w // 4, cv2.BORDER_REPLICATE); im[h:, :w] = 0; col = im[:, w - 4].copy(); col[h:] = 0
    for k in range(-3, w // 4): im[:, w + k] = np.vstack([np.zeros((int((k + 3) * .8), 4), np.uint8), col])[:len(col)]
    return im


for a in sys.argv[1:]:
    name, path = a.split("="); im = cv2.imread(path); h, w = im.shape[:2]; x = im.astype(np.float32)
    if name == "hand_shut": cv2.imwrite(str(out / f"{name}.png"), arm(hand(im))); continue
    bg = np.median(x[int(h * .3):int(h * .7), int(w * .45):int(w * .6)].reshape(-1, 3), 0); d = np.abs(x - bg).max(2)
    like = (d < 15).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(like, connectivity=4); ground = lab == lab[h // 2, int(w * .52)]
    for c in range(1, n):  # blue seen through a ring of fingers is ground as well
        if st[c, 4] > 1500 and np.abs(x[lab == c].mean(0) - bg).max() < 5: ground |= lab == c
    al = cv2.GaussianBlur((~ground).astype(np.float32), (0, 0), 1.1); al = np.clip((al - .35) / .5, 0, 1)
    im = np.dstack([im, (al * 255).astype(np.uint8)])
    if name.startswith("hand"): im = arm(im)
    if name.startswith(("head", "big")):
        im = cv2.copyMakeBorder(im, h // 4, 0, w // 4, 0, cv2.BORDER_REPLICATE); col = im[:, w // 4].copy()
        for k in range(1, w // 4 + 1): im[:, w // 4 - k] = np.vstack([np.repeat(col[:1], int(k * 1.05), 0), col])[:len(col)]  # the neck goes on at a slant
    cv2.imwrite(str(out / f"{name}.png"), im); print(name, round(float(al.mean()), 3), bg.tolist())
