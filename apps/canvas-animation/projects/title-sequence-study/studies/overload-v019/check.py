# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""Measure how much each frame changes and how much the picture flashes.

    uv run --script check.py LABEL=VIDEO[@START+SECONDS] ...

Flashes follow the WCAG / ITU-R BT.1702 idea: a pair of opposite luminance changes of at least 10% of full
white, darker side below 80%, on more than a quarter of the picture. "Whole picture" counts only changes in the
picture's average light; "by area" also counts frames where different quarters of the picture swap light and dark.
The published limit is three flashes in any second. This is an estimate, not a certified test.
"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.ndimage import gaussian_filter

W, H = 192, 108


def frames(path, start, length):
    cut = ["-ss", str(start), "-t", str(length)] if length else []
    raw = subprocess.run(["ffmpeg", "-v", "error", *cut, "-i", path, "-vf", f"scale={W}:{H}:flags=area", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path],
                          capture_output=True, text=True).stdout.strip().split("/")
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3), float(rate[0]) / float(rate[1])


def transitions(y, valid):
    """+1 / -1 where a pixel completes a rise or fall of 0.1 against its last extreme, else 0."""
    low, high, way = y[0].copy(), y[0].copy(), np.zeros(y[0].shape)
    out = np.zeros(y.shape)
    for t in range(1, len(y)):
        low, high = np.minimum(low, y[t]), np.maximum(high, y[t])
        up = (y[t] - low >= 0.1) & (low < 0.8) & (way <= 0) & valid[t]
        down = (high - y[t] >= 0.1) & (y[t] < 0.8) & (way >= 0) & valid[t]
        out[t][up], out[t][down & ~up] = 1, -1
        way[up], way[down & ~up] = 1, -1
        low[up | down] = high[up | down] = y[t][up | down]
        # keep the running extreme on the far side of the last change
        low = np.where(way < 0, np.minimum(low, y[t]), low)
        high = np.where(way > 0, np.maximum(high, y[t]), high)
    return out


def worst_second(up, down, rate):
    """Largest number of flashes (up/down pairs) in any one-second window."""
    seq = [(t, 1) for t in np.where(up)[0]] + [(t, -1) for t in np.where(down)[0]]
    turns, last = [], 0
    for t, s in sorted(seq):
        if s != last:
            turns.append(t)
            last = s
    turns = np.array(turns)
    return max((((turns >= t) & (turns < t + rate)).sum() // 2 for t in turns), default=0)


def shape(x):
    s = gaussian_filter(x.max(2).astype(np.float32), 0.9)
    return (s - s.mean()) / (s.std() + 1e-6)


def report(spec):
    label, src = spec.split("=", 1)
    path, _, cut = src.partition("@")
    start, length = map(float, cut.split("+")) if cut else (0, 0)
    f, rate = frames(path, start, length)
    v = f / 255
    lin = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    y = lin @ [0.2126, 0.7152, 0.0722]
    code = f.mean((1, 2, 3))
    sh = [shape(x) for x in f]
    same = np.array([(p * q).mean() > 0.75 for p, q in zip(sh, sh[1:])])
    step = np.abs(np.diff(code)) / (np.maximum(code[1:], code[:-1]) + 1e-6)
    whole = transitions(y.mean((1, 2))[:, None], np.ones((len(y), 1), bool))[:, 0]
    area = transitions(y, np.ones(y.shape, bool))
    red = lin[..., 0] / (lin.sum(-1) + 1e-6) >= 0.8
    r = np.clip(lin[..., 0] - lin[..., 1] - lin[..., 2], 0, None)
    redarea = transitions(r * 1.6, np.ones(y.shape, bool)) * (red | np.roll(red, 1, 0))
    n = len(f) / rate
    return (f"{label:16s} {n:5.1f}s | layout replaced {(~same).sum() / n:4.1f}/s | nearly still {(same & (step < .03)).mean():4.0%} | average light {y.mean():.2f} | "
            f"worst second: whole-picture flashes {worst_second(whole > 0, whole < 0, rate)}, by area {worst_second((area > 0).mean((1, 2)) > .25, (area < 0).mean((1, 2)) > .25, rate)}, "
            f"red by area {worst_second((redarea > 0).mean((1, 2)) > .25, (redarea < 0).mean((1, 2)) > .25, rate)}")


if __name__ == "__main__":
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(report, sys.argv[1:]):
            print(line)
