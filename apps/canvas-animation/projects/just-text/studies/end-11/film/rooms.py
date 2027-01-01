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
    """The red lamp in a rendered frame: x, y, r in 1920 x 1080, or None."""
    h, w = x.shape[:2]; r, o = x[..., 0], np.maximum(x[..., 1], x[..., 2]); m = ((r > .45) & (o < .17 * r)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return None
    i = 1 + int(np.argmax(st[1:, 4])); a, b, c, d, s = st[i]
    if s < 6: return None
    k = 1920 / w; return [round((a + c / 2) * k, 1), round((b + d / 2) * k, 1), round(max(c, d) / 2 * k if s > .6 * c * d else np.sqrt(s / np.pi) * k, 1)]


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
        i = int(round((b - (s.at[1] if b >= s.at[1] else 0)) * 0)) if False else int(np.floor(frame_at(s.at[0] + b) - round(frame_at(s.at[0])) - (1e-6 if b >= s.at[1] else 0)))
        t = s.take(max(0, min(i, round(frame_at(s.at[0] + s.at[1])) - round(frame_at(s.at[0])) - 1))); t = t[-1] if isinstance(t, (list, tuple)) else t
        book = json.loads(BOOK.read_text())[s.scene]; q = book[str(int(round(t)))] if str(int(round(t))) in book else None
        if q is None:  # out of sight: where it was seen last
            k = sorted(int(j) for j, v in book.items() if v); k = [j for j in k if j <= t] or k; q = book[str(k[-1])]
        return tuple(q)
    def place(s): return s.seen(s.at[1])


if __name__ == "__main__":  # python rooms.py SCENE ... : look for the ball in every rendered frame
    book = json.loads(BOOK.read_text()) if BOOK.exists() else {}
    for scene in sys.argv[1:]:
        files = sorted((ROOMS / scene).glob("*.exr"))
        with ThreadPoolExecutor(6) as p: got = list(p.map(lambda f: find(read(str(f))), files))
        book[scene] = {str(int(f.stem)): g for f, g in zip(files, got)}
        print(scene, len(files), "frames;", got[0], got[len(got) // 2], got[-1])
    BOOK.write_text(json.dumps(book).replace("}, ", "},\n "))
