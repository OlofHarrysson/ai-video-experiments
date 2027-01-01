# /// script
# requires-python = ">=3.11"
# dependencies = ["opencv-python-headless", "numpy", "OpenEXR"]
# ///
"""The rendered scenes as one film with the song. film.py OUT.mp4 FOLDER: FOLDER/plug/00000.exr ...; picture 0 of a scene is the first one on its beat.

SCENES: scene and the picture it begins with (PULL THE PLUG was rendered for a place a fraction of a picture later)."""
import json, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from post import LOOK, develop, read

HERE = Path(__file__).resolve().parent
SONG = HERE.parents[1] / "end-5"
FIRST, SCENES, BEATS, TAIL = 160, [("plug", 1), ("halt", 0), ("who", 0), ("me", 0), ("stop", 0), ("void", 0)], 4, 10
song = json.loads((SONG / "song.json").read_text())


def frame_at(beat):
    return (song["start"] + beat * song["beat"]) * song["fps"]


def one(job):
    src, seed = job
    return develop(read(src), seed=seed, **LOOK.get(Path(src).parent.name, {})).tobytes()


if __name__ == "__main__":
    out, folder = sys.argv[1], Path(sys.argv[2])
    cuts = [round(frame_at(FIRST + i * BEATS)) for i in range(len(SCENES) + 1)]
    jobs = [str(folder / s / f"{k + n:05d}.exr") for (s, n), a, b in zip(SCENES, cuts, cuts[1:]) for k in range(b - a)]
    jobs += jobs[-1:] * TAIL
    h, w = read(jobs[0]).shape[:2]
    at, long = cuts[0] / song["fps"], len(jobs) / song["fps"]
    print("cuts", cuts, "song from", round(at, 3), "frames", len(jobs), (w, h))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(song["fps"]), "-i", "-", "-ss", f"{at:.5f}", "-t", f"{long:.5f}", "-i", str(SONG / "song.wav"),
                            "-af", f"afade=t=in:d=0.01,afade=t=out:st={long - .4:.3f}:d=0.4", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(6) as pool:
        for raw in pool.map(one, [(j, i) for i, j in enumerate(jobs)], chunksize=2):
            enc.stdin.write(raw)
    enc.stdin.close()
    sys.exit(enc.wait())
