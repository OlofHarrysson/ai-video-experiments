# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Measure a rendered clip: do the pictures hit the drums, does anything stand still, how much does it flash?

    uv run --script tools/check.py FILM.mp4 [FIRST]     FIRST is the film frame the file starts with, 0 for the whole film
"""
import json, sys
from pathlib import Path

import cv2
import numpy as np

SONG = json.loads((Path(__file__).resolve().parent.parent / "studies/end-5/song.json").read_text())
path, first = sys.argv[1], int((sys.argv[2:] or [0])[0])
c, frames = cv2.VideoCapture(path), []
while (got := c.read())[0]:
    frames.append(cv2.resize(got[1], (160, 90), interpolation=cv2.INTER_AREA).astype(np.float32))
frames = np.array(frames)
change = np.abs(np.diff(frames, axis=0)).mean((1, 2, 3)) / 255
beat = ((np.arange(first + 1, first + len(frames)) + 1) / 24 - SONG["start"]) / SONG["beat"]
light = (frames @ np.float32([0.114, 0.587, 0.299]) / 255) ** 2.2


def flashes(w):
    """Pairs of opposite changes of 10% light, reached or passed by a quarter of the picture."""
    count, last, sign = np.zeros(w.shape[1:]), w[0].copy(), np.zeros(w.shape[1:])
    for x in w[1:]:
        big, now = np.abs(x - last) > 0.1, np.sign(x - last)
        count += big & (now != sign)
        last = np.where(big | (now == sign), x, last)
        sign = np.where(big, now, sign)
    return np.percentile(count / 2, 75)


drums = [b for b in range(int(np.ceil(beat[0])), int(beat[-1]) + 1) if any(abs(h[0] - b) < 0.15 for h in SONG["hits"]["snare" if not 120 <= b < 128 else "voice"] if h[1] > 0.4)]
hit, late = {}, []
for b in drums:  # the strongest change near the drum: how strong it is, and how many milliseconds after the drum it is seen
    f = (SONG["start"] + b * SONG["beat"]) * 24; near = [n for n in range(round(f) - 1, round(f) + 2) if 0 <= n - first - 1 < len(change)]
    if near:
        n = max(near, key=lambda n: change[n - first - 1]); hit[b] = change[n - first - 1]
        if hit[b] > 2 * np.median(change): late.append((n - f) / 24 * 1000)
if hit:
    typical = np.median(change)
    print(f"change on a drum {np.mean(list(hit.values())):.2f}, normally {typical:.2f}: {np.mean(list(hit.values())) / max(typical, 1e-3):.1f} times (aim for 2)")
    if late: print(f"seen after the drum: median {np.median(late):+.0f} ms, nine of ten between {np.percentile(late, 5):+.0f} and {np.percentile(late, 95):+.0f} ms (good: -60 to +30)")
    print("drums that do not show:", [b for b, v in hit.items() if v < 1.2 * typical])
print("almost still from frame:", [first + 1 + int(i) for i in np.where(change < 0.004)[0]][:40])
per = [(round(float(beat[min(i, len(beat) - 1)]), 1), float(flashes(light[i:i + 25]))) for i in range(0, max(1, len(light) - 24), 6)]
print(f"flashes a second: usually {np.median([v for _, v in per]):.1f}, worst {max(v for _, v in per):.1f}; above 3 from beats", [b for b, v in per if v > 3])
