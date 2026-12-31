# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Set both lines of a two-line drawing to the same exact boxes, so that I GAVE YOU and THE ANSWER can share one block: lines.py TAKE.png OUT.png"""
import sys

import cv2
import numpy as np

x = cv2.imread(sys.argv[1], 0)
rows = np.convolve((x > 127).sum(1), np.ones(3), "same") > 0
edges = np.flatnonzero(np.diff(np.concatenate([[0], rows.astype(int), [0]])))
spans = sorted(zip(edges[::2], edges[1::2]), key=lambda s: s[0] - s[1])[:2]
out = np.zeros((1440, 2560), np.uint8)
for (a, b), top in zip(sorted(spans), (52, 742)):
    line = x[a:b]
    c = np.flatnonzero((line > 127).any(0))
    out[top:top + 646, 80:2480] = cv2.resize(line[:, c[0]:c[-1] + 1], (2400, 646), interpolation=cv2.INTER_CUBIC)
cv2.imwrite(sys.argv[2], np.dstack([out] * 3))
