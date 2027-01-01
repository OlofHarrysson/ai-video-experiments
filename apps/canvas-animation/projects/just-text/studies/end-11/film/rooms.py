"""The scenes that are real rooms (rendered in Blender) as shots: their frames are developed like in studies/end-10/room/post.py, the ball is found in them."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

import engine as E
from engine import END11, FPS, Shot, beat_at, frame_at

sys.path.insert(0, str(END11.parent / "end-10/room"))
from post import LOOK, develop, read  # noqa: E402

ROOMS = END11 / "output-rooms"  # a link to the folder with the rendered frames
BOOK = END11 / "ball-rooms.json"


def find(x):
    """What in a rendered frame could be the red lamp: [x, y, r] in 1920 x 1080 and how little it looks like it (smaller is better)."""
    h, w = x.shape[:2]; r, o = x[..., 0], np.maximum(x[..., 1], x[..., 2]); m = ((r > .45) & (o < .17 * r)).astype(np.uint8); _, _, st, _ = cv2.connectedComponentsWithStats(m); k = 1920 / w; out = []
    for a, b, c, d, s in st[1:].tolist():
        if s >= 6: out.append(([round(float(q), 1) for q in ((a + c / 2) * k, (b + d / 2) * k, max(c, d) / 2 * k if s > .6 * c * d else np.sqrt(s / np.pi) * k)], 1.5 * (1 - min(c, d) / max(c, d)) + 4 * abs(s / (c * d) - .785) - np.log10(s)))
    return sorted(out, key=lambda q: q[1])[:12]


def follow(frames):
    """The lamp through all frames of a scene: of all ways from candidate to candidate the one that is large, round and without leaps, for flames, letters and mirrors can be as red."""
    ways = [((), 0., None)]  # the places so far, their cost, the last place
    for c in frames:
        new = []
        for p, cost in c + [(None, -.6)]:
            go = lambda w: w[1] + cost + (0 if p is None or w[2] is None else min(2., np.hypot(p[0] - w[2][0], p[1] - w[2][1]) / 400)); w = min(ways, key=go); new.append((w[0] + (p,), go(w), p or w[2]))
        ways = new
    return list(min(ways, key=lambda w: w[1])[0])


class Room(Shot):
    """scene: folder in output-rooms; take(i): which rendered frame is shown in frame i of the shot, a list is laid over each other."""
    scene, subs = None, 1
    def take(s, i): return i
    def files(s, i):
        t = s.take(i); return [ROOMS / s.scene / f"{max(0, int(round(q)))}".rjust(5, "0") for q in (t if isinstance(t, (list, tuple)) else [t])]
    def raw(s, i, n):
        x = sum(read(str(f) + ".exr") for f in s.files(i)) / len(s.files(i))
        if x.shape[1] != E.W: x = cv2.resize(x, (E.W, E.H), interpolation=cv2.INTER_AREA if x.shape[1] > E.W else cv2.INTER_CUBIC)
        return develop(s.grade(x, i), seed=n, **LOOK.get(s.scene.rstrip('1'), {}))
    def grade(s, x, i): return x
    def seen(s, b):
        i = int(np.floor(frame_at(s.at[0] + b) - round(frame_at(s.at[0])) - (1e-6 if b >= s.at[1] else 0)))
        t = s.take(max(0, min(i, round(frame_at(s.at[0] + s.at[1])) - round(frame_at(s.at[0])) - 1))); t = t[-1] if isinstance(t, (list, tuple)) else t
        book = json.loads(BOOK.read_text())[s.scene]; q = book[str(int(round(t)))] if str(int(round(t))) in book else None
        if q is None:  # out of sight: where it was seen last
            k = sorted(int(j) for j, v in book.items() if v); k = [j for j in k if j <= t] or k; q = book[str(k[-1])]
        return tuple(q)
    def place(s): return s.seen(s.at[1])


def fan(im, cx, cy, reach, fade, n=8):
    """Light drawn out away from (cx, cy) in 2 ** n steps, fine enough for bright slits."""
    h, w = E.H // 2, E.W // 2; x = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); k = E.K / 2; z = reach ** (1 / 2 ** n); f = fade ** (32 / 2 ** n / 8)
    for _ in range(n):
        x = (x + f * cv2.warpAffine(x, np.float64([[z, 0, cx * k * (1 - z)], [0, z, cy * k * (1 - z)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)) / (1 + f); z, f = z * z, f * f
    return cv2.resize(x, (E.W, E.H), interpolation=cv2.INTER_LINEAR)


def gleam(x, cx, cy, k, reach, *steps):
    """Light in the haze that shoots out of the brightest places, away from (cx, cy); steps: (strength, colour) from where it gets lost to where it is strongest. The dot, the lamps and the gaps between them stay as they are."""
    r, o = x[..., 0], np.maximum(x[..., 1], x[..., 2]); dot = np.clip(1.5 * E.blur(((r > .45) & (o < .17 * r)).astype(np.float32), 1.3), 0, 1); y = np.clip(E.luma(x) - .35, 0, 2.5) * (1 - dot); t = k * fan(y, cx, cy, reach, .80)
    n = int(75 * E.K) | 1; lamp = (cv2.resize(y, (E.W // 2, E.H // 2), interpolation=cv2.INTER_AREA) > .05).astype(np.uint8)
    for size in ((3, n), (n // 2, 3)): lamp = cv2.morphologyEx(lamp, cv2.MORPH_CLOSE, np.ones(size, np.uint8), borderType=cv2.BORDER_REPLICATE)
    lamp = E.blur(cv2.resize(lamp.astype(np.float32), (E.W, E.H), interpolation=cv2.INTER_LINEAR), 16); c = np.stack([np.interp(t, [q for q, _ in steps], [v[i] for _, v in steps]) for i in range(3)], -1).astype(np.float32); return x + c * (t * (1 - dot) * (1 - np.clip(1.25 * lamp, 0, 1)))[..., None]


if __name__ == "__main__":  # python rooms.py SCENE ... : look for the ball in every rendered frame
    book = json.loads(BOOK.read_text()) if BOOK.exists() else {}
    for scene in sys.argv[1:]:
        files = sorted((ROOMS / scene).glob("*.exr"))
        with ThreadPoolExecutor(6) as p: got = follow(list(p.map(lambda f: find(read(str(f))), files)))
        book[scene] = {str(int(f.stem)): g for f, g in zip(files, got)}
        print(scene, len(files), "frames;", got[0], got[len(got) // 2], got[-1])
    BOOK.write_text(json.dumps(book).replace("}, ", "},\n "))
