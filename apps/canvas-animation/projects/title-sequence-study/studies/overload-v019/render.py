# /// script
# requires-python = ">=3.11"
# dependencies = ["moderngl", "numpy", "opencv-python-headless", "pillow"]
# ///
"""Render the film or look at frames.

    uv run --script render.py sheet OUT.png FIRST LAST [COLUMNS]
    uv run --script render.py still OUT.png FRAME
    uv run --script render.py film OUT.mp4 [SOUND.wav]
"""
import subprocess, sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from engine import Engine
from film import FPS, FRAMES, frame_layers, glow

mode, out = sys.argv[1], sys.argv[2]
if mode == "sheet":
    first, last = int(sys.argv[3]), int(sys.argv[4])
    cols = int(sys.argv[5]) if len(sys.argv) > 5 else 6
    e, n = Engine(640, 360, 2), last - first + 1
    tw, th = 400, 225
    sheet = Image.new("RGB", (cols * (tw + 4), -(-n // cols) * (th + 4)), (70, 70, 70))
    for i in range(n):
        im = Image.fromarray(e.frame(frame_layers(first + i), seed=first + i, bloom=glow(first + i))).resize((tw, th), Image.LANCZOS)
        ImageDraw.Draw(im).text((4, 2), str(first + i), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        sheet.paste(im, (i % cols * (tw + 4), i // cols * (th + 4)))
    sheet.save(out)
elif mode == "still":
    f = int(sys.argv[3])
    Image.fromarray(Engine().frame(frame_layers(f), seed=f, bloom=glow(f))).save(out)
else:
    e = Engine()
    sound = ["-i", sys.argv[3], "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "320k"] if len(sys.argv) > 3 else []
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", *sound,
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "13",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(FRAMES):
        enc.stdin.write(e.frame(frame_layers(f), seed=f, bloom=glow(f)).tobytes())
    enc.stdin.close()
    sys.exit(enc.wait())
