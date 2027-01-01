# /// script
# requires-python = ">=3.11"
# dependencies = ["moderngl", "numpy", "opencv-python-headless", "pillow"]
# ///
"""Two copies of the finished film that are easy to judge, from output-film/style-board-1080p.mp4:

    uv run --script show.py film     output-film/style-board.mp4         the same with sound, in a file small enough to play anywhere
    uv run --script show.py slow     output-film/style-board-slow.mp4    a third of the speed, silent, with the number each drawing has on the board
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2] / "tools"), str(HERE)]
MASTER, SLOW = HERE / "output-film/style-board-1080p.mp4", 3
CODE = ["-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "24M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"]


def numbers():
    """Which drawing is on the screen in every frame, by its number on the board."""
    import clip
    from stage import Stage
    s, known, out = Stage(320, 180, 1, here=HERE), {v: k for k, v in json.loads((HERE / "numbers.json").read_text()).items()}, []
    for f in range(clip.FIRST, clip.LAST):
        i = max(k for k, a in enumerate(clip.STARTS) if a <= f)
        if f in clip.STARTS:
            s.forget()
            now = clip.SCENES[i][2].split()[0]
        s.begin(f)
        dot = clip.play(s, i, f)[1]
        s.end()
        now = dot.name if isinstance(dot, clip.Card) else dot[0][3] if dot and len(dot[0]) > 3 else now
        out.append(known[now])
    return out


def slow():
    marks, film = numbers(), cv2.VideoCapture(str(MASTER))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", *CODE, str(HERE / "output-film/style-board-slow.mp4")], stdin=subprocess.PIPE)
    for mark in marks:
        ok, x = film.read()
        assert ok
        (w, h), _ = cv2.getTextSize(mark, cv2.FONT_HERSHEY_DUPLEX, 1.5, 3)
        x = np.ascontiguousarray(x)
        cv2.rectangle(x, (24, 24), (24 + w + 32, 24 + h + 32), (0, 0, 0), -1)
        cv2.putText(x, mark, (40, 24 + h + 15), cv2.FONT_HERSHEY_DUPLEX, 1.5, (255, 255, 255), 3, cv2.LINE_AA)
        for _ in range(SLOW):
            enc.stdin.write(x.tobytes())
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("ffmpeg failed")


if sys.argv[1] == "slow":
    slow()
else:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(MASTER), *CODE, "-c:a", "copy", str(HERE / "output-film/style-board.mp4")], check=True)
