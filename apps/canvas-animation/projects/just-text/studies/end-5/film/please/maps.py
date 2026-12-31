# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""The splinters of a smashed pane, into output-shapes/cells.npz.
    uv run --script maps.py"""
from pathlib import Path

import cv2
import numpy as np

OUT = Path(__file__).parent / "output-shapes"


def cells(seed=5, hit=(330, 30)):
    """Straight cracks from the point of impact, joined by crooked rings: a splinter is one field between them."""
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:1440, 0:2560].astype("f4")
    x, y = x - 1279.5 - hit[0], y - 719.5 - hit[1]
    a, rad = np.arctan2(y, x), np.hypot(x, y)
    rays = np.sort((np.arange(15) + r.uniform(-.32, .32, 15)) / 15 * 2 * np.pi - np.pi)
    sector = np.searchsorted(rays, a) % 15
    ident = np.zeros(a.shape, int)
    for s in range(15):
        m = sector == s
        lo, hi = rays[s - 1], rays[s] + (2 * np.pi if s == 0 else 0)
        share = np.where(a < lo, a + 2 * np.pi, a) - lo
        share = share / (hi - lo) - .5
        edge = np.array([150, 420, 800, 1300]) * r.uniform(.75, 1.3, 4)
        lean = r.uniform(-.7, .7, 4)
        ring = sum((rad > e * (1 + l * share)).astype(int) for e, l in zip(edge, lean))
        ident = np.where(m, s * 5 + ring, ident)
    out, k, mid = np.zeros(a.shape, "f4"), 0, []
    dist = np.zeros(a.shape, "f4")
    for i in np.unique(ident):
        m = (ident == i).astype(np.uint8)
        if m.sum() < 3600:  # crumbs stay with the splinter next to them
            continue
        k += 1
        out[m > 0] = k
        ys, xs = np.where(m > 0)
        mid.append((xs.mean() - 1279.5, ys.mean() - 719.5, *r.random(2)))
    lost = out == 0
    _, near = cv2.distanceTransformWithLabels(lost.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    look = np.zeros(near.max() + 1, "f4"); look[near[~lost]] = out[~lost]; out = look[near]
    for i in range(1, k + 1):
        m = (out == i).astype(np.uint8)
        m = np.pad(m, 1)
        dist += (cv2.distanceTransform(m, cv2.DIST_L2, 5)[1:-1, 1:-1]) * (out == i)
    mid = np.array(mid, "f4")
    order = np.argsort(np.hypot(mid[:, 0] - hit[0], mid[:, 1] - hit[1]))[::-1]   # the outer ones lie under the inner ones
    rank = np.zeros(k + 1); rank[order + 1] = np.arange(k)
    np.savez(OUT / "cells.npz", cells=np.dstack([rank[out.astype(int)], dist]).astype("f4"), mid=mid[order])
    print(k, "splinters")


cells()
