# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "OpenEXR", "pillow"]
# ///
"""The film or a piece of it, from shots.py.

    uv run --script render.py film OUT.mp4 BEAT BEAT          with the song
    uv run --script render.py sheet OUT.jpg BEAT BEAT [STEP] [COLUMNS] [WIDTH]     every STEPth frame side by side, numbered with its beat
    uv run --script render.py at OUT.jpg COLUMNS WIDTH BEAT BEAT ...            only the frames at these beats
TALL=540 in front renders smaller."""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from engine import FPS, H, W, beat_at, develop, frame_at, shoot


def setup():
    global LIST
    import shots
    LIST = shots.LIST


def cuts():
    return [(s, round(frame_at(s.at[0])), round(frame_at(s.at[0] + s.at[1]))) for s in LIST]


def one(n):
    for s, a, b in cuts():
        if a <= n < b:
            if hasattr(s, "raw"):
                return s.raw(n - a, n)
            return develop(shoot(s, n), s.bloom, n)
    return np.zeros((H, W, 3), np.uint8)


if __name__ == "__main__":
    what, path, more = sys.argv[1], sys.argv[2], sys.argv[3:]
    if what == "at":
        cols, w, frames = int(more[0]), int(more[1]), [int(frame_at(float(b)) + .5) for b in more[2:]]; first = frames[0]
    else:
        first, last = round(frame_at(float(more[0]))), round(frame_at(float(more[1])))
        frames = list(range(first, last, int(more[2]) if what == "sheet" and len(more) > 2 else 1)); cols, w = int((more[3:] or [6])[0]), int((more[4:] or [320])[0])
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 7)), initializer=setup) as pool:
        got = pool.map(one, frames, chunksize=5 if what == "film" else 1)
        if what != "film":
            h = w * 9 // 16
            sheet = np.full((-(-len(frames) // cols) * (h + 4), cols * (w + 4), 3), 70, np.uint8)
            for i, (n, im) in enumerate(zip(frames, got)):
                x, y = i % cols * (w + 4), i // cols * (h + 4); t = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
                for c, k in (((0, 0, 0), 3), ((255, 255, 255), 1)):
                    cv2.putText(t, f"{beat_at(n):.2f}", (4, 12), cv2.FONT_HERSHEY_SIMPLEX, .4, c, k, cv2.LINE_AA)
                sheet[y:y + h, x:x + w] = t
            cv2.imwrite(path, sheet[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
        else:
            at, long = first / FPS, len(frames) / FPS
            song = Path(__file__).resolve().parents[2] / "end-5/song.wav"
            enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", f"{at:.5f}", "-t", f"{long:.5f}", "-i", str(song),
                                    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                                    "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
            for im in got:
                enc.stdin.write(im.tobytes())
            enc.stdin.close()
            if enc.wait():
                sys.exit(1)
    print(path, len(frames), "frames from", first, flush=True)
