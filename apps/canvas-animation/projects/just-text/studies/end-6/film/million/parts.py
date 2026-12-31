# /// script
# requires-python = ">=3.11"
# dependencies = ["moderngl", "numpy", "opencv-python-headless", "pillow"]
# ///
"""What the pictures of 148 to 157 are made of, taken from the film itself: uv run --script parts.py [wall] [stops] [last]

wall    output-wall/wall.png: every picture of the film so far, 640x360 each, ten in a row, the warmest first; wall.json says how many of them light up
stops   output-wall/stop-0.png and on: every STOP that has been said so far, 2560x1440
last    output-plates/last-ids.png: which of the falling T's each place belongs to (16 times its number); last-bare.png: the drawing without them

Run it again when a picture before beat 148 has changed."""
import importlib.util, json, sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
FILM = HERE.parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))
import shapes  # noqa: E402
from stage import Stage, frame_at as F  # noqa: E402

WALL = HERE / "output-wall"
WALL.mkdir(exist_ok=True)


def frames(section, wanted, size):
    """The given frames of a section, without grain and glow."""
    folder = FILM / section
    sys.path.insert(1, str(folder))
    spec = importlib.util.spec_from_file_location(section, folder / "clip.py")
    clip = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(clip)
    s, found = Stage(*size, 2, here=folder), []
    for f in wanted:
        s.forget()
        for g in range(max(c for c in (clip.FIRST, *clip.CUTS) if c <= f), f + 1):
            s.begin(g)
            p = clip.draw(s, g)
            if g == f:
                found.append(cv2.cvtColor(s.show(p, bloom=0.0, grain=0.0).copy(), cv2.COLOR_RGB2BGR))
            s.end()
    sys.path.remove(str(folder))
    return found


def wall():
    exits = [37, 38, 39, 40, 41, 42, 43, 43.5, 44, 44.5, 45, 45.5, 46.5, 47]
    please = [128, 129, 130, 131, 132, 132.5, 133, 133.5, 134.76, 136, 137, 138, 139, 139.5, 140, 141, 141.75, 142.24, 142.78, 144, 145, 146, 147, 147.5]
    rows = {"verse": [F(b + .6) for b in [*range(16, 30), 33, 34, 35, 36]], "exits": [F(b + .35) for b in exits], "singing": [F(56 + i + .36) for i in range(28)],
            "control": [F(104 + i + .4) for i in range(16)] + [F(b + .3) for b in (120, 121, 122, 123, 124, 125, 126, 127)], "please": [F(b + .22) for b in please]}
    tiles = [t for name, wanted in rows.items() for t in frames(name, wanted, (640, 360))]

    def warm(t):  # lemon, orange, pink and white pictures shine; blue, violet and black ones make the night round them
        b, g, r = (t.astype("f4") / 255).reshape(-1, 3).mean(0)
        return 1.4 * r + g - 1.1 * b
    tiles = sorted((t for t in tiles if t.std() > 12), key=warm, reverse=True)
    big = np.zeros((-(-len(tiles) // 10) * 360, 6400, 3), np.uint8)
    for i, t in enumerate(tiles):
        big[i // 10 * 360:(i // 10 + 1) * 360, i % 10 * 640:(i % 10 + 1) * 640] = t
    cv2.imwrite(str(WALL / "wall.png"), big)
    (WALL / "wall.json").write_text(json.dumps({"count": len(tiles), "light": 48, "rows": big.shape[0] // 360}))
    print(len(tiles), "pictures")


def stops():
    said = frames("exits", [516], (2560, 1440)) + frames("singing", [653, 667, 672, 685], (2560, 1440)) + frames("control", [1312, 1368], (2560, 1440))
    for i, t in enumerate(said):
        cv2.imwrite(str(WALL / f"stop-{i}.png"), t)


def last():
    x = cv2.imread(str(HERE / "output-plates/last-domino.png")).astype(int)
    b, g, r = x[..., 0], x[..., 1], x[..., 2]
    white, blue, red = (x.min(-1) > 127), (b > 127) & (g < 127) & (r < 127), (r > 127) & (g < 127) & (b < 127)
    n, lab, stat, centre = cv2.connectedComponentsWithStats(white.astype(np.uint8))
    ts = sorted((i for i in range(1, n) if stat[i][4] > 9000 and stat[i][0] > 1280 - 120), key=lambda i: stat[i][0])
    assert len(ts) == 6, len(ts)
    ids = np.zeros(white.shape, np.uint8)
    for k, i in enumerate(ts):
        ids[lab == i] = k + 1
    # a side belongs to the T on its right
    side = blue.copy()
    side[:, :1280 - 175] = False
    nearest = np.zeros(white.shape, np.uint8)
    run = np.zeros(white.shape[0], np.uint8)
    for c in range(white.shape[1] - 1, -1, -1):
        run = np.where(ids[:, c] > 0, ids[:, c], run)
        nearest[:, c] = run
    ids[side] = nearest[side]
    # soft edges go with what they touch
    grown = cv2.dilate(ids, np.ones((3, 3), np.uint8))
    ids = np.where(ids > 0, ids, np.where((grown > 0) & ~((g > 200) & (r < 60) & (b < 60)) & ~(x.max(-1) < 40), grown, 0))
    bare = x.astype(np.uint8).copy()
    gone = cv2.dilate(((ids > 0) | red).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    gone[:, :1280 - 460] = False
    rows = np.arange(1440)[:, None].repeat(2560, 1)
    bare[gone & (rows < 720 + 82)] = (0, 255, 0)
    bare[gone & (rows >= 720 + 82)] = (0, 0, 0)
    cv2.imwrite(str(HERE / "output-plates/last-ids.png"), np.dstack([ids * 16] * 3))
    cv2.imwrite(str(HERE / "output-plates/last-bare.png"), bare)


for job in sys.argv[1:] or ["wall", "stops", "last"]:
    {"wall": wall, "stops": stops, "last": last}[job]()
