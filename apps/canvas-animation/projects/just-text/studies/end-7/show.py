# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""A test that is easy to judge: four beats of the song before it, the test, one beat to let it ring; all of that twice; and then every picture of it slowly, without sound.

    uv run --script show.py both        output-film/both.mp4 -> output-film/both-show.mp4
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
SONG, FPS, W, H = HERE.parent / "end-5/song.wav", 24, 1920, 1080
beat = lambda b: round((.413 + b * 60 / 135) * FPS)
FIRST, LAST, BEFORE, AFTER, SLOW, GAP = beat(22), beat(28), beat(18), beat(29), 4, 14

name = sys.argv[1]
film, clip = cv2.VideoCapture(str(HERE / f"output-film/{name}.mp4")), []
while (got := film.read())[0]:
    clip.append(got[1])
assert len(clip) == LAST - FIRST, len(clip)
black = np.zeros((H, W, 3), np.uint8)


def waiting(f):
    """Nothing yet but the cursor, which blinks with the beat."""
    im = black.copy()
    if (f - BEFORE) * 135 / 60 / FPS % 1 < .55:
        im[992:1041, 621:646] = 235
    return im


once = [waiting(f) for f in range(BEFORE, FIRST)] + clip + [(clip[-1] * (1 - (k + 1) / (AFTER - LAST))).astype(np.uint8) for k in range(AFTER - LAST)]
pictures = once * 2 + [black] * GAP + [x for x in clip for _ in range(SLOW)]
sound = f"[1:a]atrim={BEFORE / FPS}:{AFTER / FPS},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={(LAST - BEFORE) / FPS}:d={(AFTER - LAST) / FPS},apad=whole_dur={len(once) / FPS},asplit[a][b];[a][b]concat=n=2:v=0:a=1,apad=whole_dur={len(pictures) / FPS}[s]"
out = HERE / f"output-film/{name}-show.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(SONG), "-filter_complex", sound, "-map", "0:v", "-map", "[s]",
                        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-c:a", "aac", "-b:a", "256k", "-t", str(len(pictures) / FPS), "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
for x in pictures:
    enc.stdin.write(x.tobytes())
enc.stdin.close()
if enc.wait():
    raise SystemExit("ffmpeg failed")
print(out, len(pictures) / FPS, "s, the test begins at", (FIRST - BEFORE) / FPS, "and", (len(once) + FIRST - BEFORE) / FPS)
