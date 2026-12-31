# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Maps the shaders need besides the drawings, into output-shapes: how far along its cable every point of `plug` is, and the splinters of a smashed pane.
    uv run --script maps.py"""
from pathlib import Path

import cv2
import numpy as np

OUT = Path(__file__).parent / "output-shapes"


def way():
    """The middle of the cable in the order it is written, traced by eye in 1280x720; True marks the stretches that only lead from letter to letter."""
    strokes = [
        ([(-10, 140), (100, 140)], True), ([(100, 140), (137, 140), (137, 215)], False), ([(137, 140), (137, 90), (175, 42), (300, 42), (352, 92), (300, 143), (180, 143)], False),
        ([(428, 42), (428, 150), (490, 210), (570, 210), (635, 150), (635, 42)], False), ([(726, 42), (726, 150), (780, 210), (905, 210)], False),
        ([(983, 42), (983, 150), (1030, 210), (1110, 210)], False), ([(1110, 210), (1195, 210), (1235, 250), (1195, 285), (1110, 285)], True),
        ([(200, 430), (110, 430), (40, 360), (110, 288), (185, 288)], True), ([(185, 288), (283, 288), (375, 288)], False), ([(283, 288), (283, 430)], False), ([(375, 288), (440, 288)], True),
        ([(440, 288), (470, 290), (492, 330), (492, 430)], False), ([(492, 360), (740, 360)], False), ([(740, 290), (740, 430)], False),
        ([(1110, 285), (860, 285), (825, 310), (825, 410), (860, 435), (1110, 435)], False), ([(825, 360), (1070, 360)], False), ([(1110, 435), (1195, 435), (1235, 468), (1195, 500), (1110, 500)], True),
        ([(48, 680), (48, 545), (90, 504), (200, 504), (246, 555), (200, 602), (90, 602)], False), ([(320, 504), (320, 620), (360, 672), (450, 672)], False),
        ([(512, 504), (512, 620), (560, 672), (630, 672), (672, 620), (672, 504)], False), ([(1110, 500), (780, 505), (748, 560), (748, 630), (790, 674), (900, 674), (945, 630), (930, 590), (850, 590)], False),
        ([(945, 625), (1100, 625)], True)]
    y, x = np.mgrid[0:720, 0:1280].astype("f4")
    best, u, flag, total = np.full(x.shape, 1e9, "f4"), np.zeros(x.shape, "f4"), np.zeros(x.shape, "f4"), 0.0
    for points, link in strokes:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            l = np.hypot(bx - ax, by - ay)
            t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l ** 2, 0, 1)
            d = np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))
            m = d < best - 1e-3
            best, u, flag = np.where(m, d, best), np.where(m, total + t * l, u), np.where(m, float(link), flag)
            total += l
    np.save(OUT / "way.npy", np.dstack([u / total, flag]).astype("f4"))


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


way()
cells()
