# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "pillow"]
# ///
"""Does a film move with its song? For every beat: how much happens in the picture on the drum, compared with what happens between the drums.

    uv run --script tools/sync.py FILM.mp4 OUT.png [FIRST]     FIRST is the film frame the file starts with, 0 for the whole film

A cut on a drum always counts as much. What the eye takes for "in time" is something else: one picture that stays, in which something happens on the drum and little between the drums. So cuts are marked, and the beats inside a scene are judged on their own."""
import json, sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SONG = json.loads((ROOT / "studies/end-5/song.json").read_text())
film, path, first = sys.argv[1], sys.argv[2], int((sys.argv[3:] or [0])[0])
at = lambda b: (SONG["start"] + b * SONG["beat"]) * 24
c, small = cv2.VideoCapture(film), []
while (got := c.read())[0]: small.append(cv2.GaussianBlur(cv2.resize(got[1], (192, 108), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), 1.2))
e = np.r_[0, [np.abs(b - a).mean() for a, b in zip(small, small[1:])]]                                  # how much picture n differs from the one before
hist = [cv2.calcHist([np.uint8(x * 255)], [0, 1, 2], None, [6, 6, 6], [0, 256] * 3).ravel() / (192 * 108) for x in small]
cut = np.r_[False, [np.abs(a - b).sum() > .9 and e[i + 1] > .09 for i, (a, b) in enumerate(zip(hist, hist[1:]))]]
b0, b1 = int(np.ceil((first / 24 - SONG["start"]) / SONG["beat"])), int((first + len(e)) / 24 / SONG["beat"] - SONG["start"] / SONG["beat"])
loud = lambda part, b, w=.13: max([h[1] for h in SONG["hits"][part] if abs(h[0] - b) < w] or [0])
rows = []
for h in range(b0 * 2, b1 * 2 + 1):
    b = h / 2; n = int(at(b) + .5) - first; near = [i for i in (n - 1, n, n + 1) if 0 < i < len(e)]
    if not near: continue
    rest = [i for i in range(n - 5, n + 6) if 0 < i < len(e) and abs(i - n) > 1 and abs(i + first + .5 - at(round(b) if h % 2 else b)) > 1.6 and not cut[i]]
    rows.append((b, max(loud("kick", b), loud("snare", b)), loud("voice", b), max(e[i] for i in near), float(np.median([e[i] for i in rest])) if rest else 0., any(cut[i] for i in near), max(near, key=lambda i: e[i]) - n))
weak = [(b, round(k, 2), round(e1 * 100, 1), round(e0 * 100, 1)) for b, k, v, e1, e0, c_, off in rows if b == int(b) and max(k, v) > .3 and not c_ and (e1 < .012 or e1 < 1.6 * e0)]
print(f"{len([r for r in rows if r[0] == int(r[0]) and max(r[1], r[2]) > .3])} beats with a drum or the voice; in {len([r for r in rows if r[0] == int(r[0]) and r[5]])} of them a cut; weak inside a scene: {len(weak)}")
for w in weak: print("  beat %g: drum %.2f, change on it %.1f, between %.1f" % w)

# the picture: one line of 16 beats, above how much changes from picture to picture, below the drums
W, L = 1900, 112; lines = range(b0 // 16 * 16, b1 + 1, 16); im = Image.new("RGB", (W, L * len(lines) + 10), (18, 18, 22)); d = ImageDraw.Draw(im); font = ImageFont.load_default(13)
for k, s in enumerate(lines):
    y = k * L + 84; x = lambda b: 40 + (b - s) / 16 * (W - 60)
    for b in range(s, s + 17): d.line([(x(b), y - 72), (x(b), y + 18)], fill=(70, 70, 82)); d.text((x(b) + 3, y + 8), str(b), fill=(150, 150, 165), font=font)
    for i, v in enumerate(e):
        b = ((i + first + .5) / 24 - SONG["start"]) / SONG["beat"]
        if s <= b < s + 16: d.rectangle([x(b) - 4, y - min(70, v * 420), x(b) + 4, y], fill=(255, 196, 60) if cut[i] else (90, 170, 255))
    for part, col, dy in (("kick", (255, 90, 80), 0), ("snare", (255, 255, 255), 3), ("voice", (190, 130, 255), 6)):
        for h in SONG["hits"][part]:
            if s <= h[0] < s + 16 and h[1] > .25: d.rectangle([x(h[0]) - 2, y + 2 + dy, x(h[0]) + 2 + 12 * h[1], y + 4 + dy], fill=col)
    for w in weak:
        if s <= w[0] < s + 16: d.ellipse([x(w[0]) - 6, y - 84, x(w[0]) + 6, y - 72], fill=(255, 60, 60))
im.save(path); print(path)
