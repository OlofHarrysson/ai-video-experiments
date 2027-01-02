# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""What is different between two versions of a film? Picture by picture, and the sound sample by sample.

    uv run --script tools/same.py OLD.mp4 NEW.mp4

Run it before a version is handed over as "only this changed": everything outside the scenes that were meant to change must be the same, and the sound identical."""
import json, subprocess, sys
from pathlib import Path

import numpy as np

SONG = json.loads((Path(__file__).resolve().parent.parent / "studies/end-5/song.json").read_text())
W, H, FPS = 480, 270, 24
SEEN, GAP = .25, 12     # mean difference of a picture that counts, of 255; runs closer than this many pictures are one
beat = lambda frame: (frame / FPS - SONG["start"]) / SONG["beat"]


def pictures(film):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", film, "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3:
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16)


def sound(film):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", film, "-vn", "-f", "s16le", "-ac", "2", "-ar", "48000", "-"], stdout=subprocess.PIPE, check=True).stdout, np.int16)


old, new = sys.argv[1:3]
d = np.array([np.abs(a - b).mean() for a, b in zip(pictures(old), pictures(new), strict=True)])
runs = []
for i in np.flatnonzero(d > SEEN):
    if runs and i - runs[-1][1] < GAP:
        runs[-1][1] = i
    else:
        runs.append([i, i])
rest = np.ones(len(d), bool)
print(len(d), "pictures compared")
for a, b in runs:
    rest[a:b + 1] = False
    print(f"  different: {a / FPS:.2f}-{(b + 1) / FPS:.2f} s, beat {beat(a):.1f}-{beat(b + 1):.1f}, mean {d[a:b + 1].mean():.1f} of 255")
print(f"everywhere else: mean {d[rest].mean():.4f}, most {d[rest].max():.2f} of 255" if rest.any() else "nothing is the same")
a, b = sound(old), sound(new)
print("sound:", "identical" if a.shape == b.shape and (a == b).all() else f"different ({len(a)} and {len(b)} samples)")
