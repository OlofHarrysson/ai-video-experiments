# /// script
# requires-python = ">=3.11"
# dependencies = ["moderngl", "numpy", "opencv-python-headless", "pillow"]
# ///
"""Look at frames or render the film with the song.

    uv run --script tools/render.py studies/NAME sheet OUT.jpg EVERY [FIRST LAST COLUMNS]
    uv run --script tools/render.py studies/NAME film OUT.mp4 [HEIGHT FIRST LAST]     four processes; HEIGHT 1080 or 720
"""
import subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

STUDY = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(STUDY), str(Path(__file__).resolve().parent)]
from cut import FPS, FRAMES, frame_layers, glow
from shapes import Engine


def pictures(frames, width):
    e = Engine(width, width * 9 // 16, 2)
    return [(f, e.frame(frame_layers(f), seed=f, bloom=glow(f)).copy()) for f in frames]


def part(job):
    path, first, last, height = job
    e, width = Engine(height * 16 // 9, height, 2), height * 16 // 9
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(FPS), "-i", "-",
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-threads", "2",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", path], stdin=subprocess.PIPE)
    for f in range(first, last):
        enc.stdin.write(e.frame(frame_layers(f), seed=f, bloom=glow(f)).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("ffmpeg failed")
    return path


if __name__ == "__main__":
    mode, out, *rest = sys.argv[2:]
    rest = [int(x) for x in rest]
    if mode == "sheet":
        every, first, last, cols = (rest + [0, FRAMES, 10][len(rest) - 1:])[:4]
        frames = list(range(first, last, every))
        with ProcessPoolExecutor(4) as pool:
            size = -(-len(frames) // 4)
            done = [x for chunk in pool.map(pictures, [frames[i:i + size] for i in range(0, len(frames), size)], [480] * 4) for x in chunk]
        sheet = Image.new("RGB", (cols * 324, -(-len(done) // cols) * 184), (80, 80, 80))
        for i, (f, x) in enumerate(done):
            im = Image.fromarray(x).resize((320, 180), Image.LANCZOS)
            ImageDraw.Draw(im).text((4, 2), f"{f} {int(f / FPS // 60)}:{f / FPS % 60:04.1f}", fill="white", stroke_width=2, stroke_fill="black")
            sheet.paste(im, (i % cols * 324, i // cols * 184))
        sheet.save(out, quality=88)
    else:
        height, first, last = (rest + [1080, 0, FRAMES][len(rest):])[:3]
        size = 60  # short pieces keep the four processes equally busy
        jobs = [(f"{out}.{i:03d}.mp4", a, min(a + size, last), height) for i, a in enumerate(range(first, last, size))]
        with ProcessPoolExecutor(4) as pool:
            parts = list(pool.map(part, jobs))
        Path(f"{out}.txt").write_text("".join(f"file '{Path(p).name}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}.txt", "-ss", str(first / FPS), "-t", str((last - first) / FPS), "-i", str(STUDY / "song.wav"),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"apad=whole_dur={(last - first) / FPS}", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
        for p in [*parts, f"{out}.txt"]:
            Path(p).unlink()
