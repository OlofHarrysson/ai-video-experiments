# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "pillow"]
# ///
"""Frames of a finished film on one sheet, numbered with frame, beat and time.

    uv run --script tools/strip.py FILM.mp4 OUT.jpg FIRST_BEAT LAST_BEAT [PER_BEAT=2] [COLUMNS=8] [WIDTH=480] [FILM_STARTS_AT_FRAME=0]

PER_BEAT 0 takes every frame. A picture is taken just after its beat, when it has settled.
"""
import json, sys
from pathlib import Path

import cv2
from PIL import Image, ImageDraw

SONG = json.loads((Path(__file__).resolve().parent.parent / "studies/end-5/song.json").read_text())
START, BEAT, FPS = SONG["start"], SONG["beat"], SONG["fps"]
film, out, a, b = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
per, cols, width, offset = (list(map(float, sys.argv[5:])) + [2, 8, 480, 0][len(sys.argv) - 5:])
cols, width, offset, high = int(cols), int(width), int(offset), int(width) * 9 // 16
beats = lambda f: ((f + 1) / FPS - START) / BEAT - 1e-6
first, last = (next(f for f in range(10**6) if beats(f) >= x) for x in (a, b))
wanted = list(range(first, last)) if per == 0 else sorted({min(next(f for f in range(10**6) if beats(f) >= a + i / per) + 1, last - 1) for i in range(round((b - a) * per))})
c = cv2.VideoCapture(film)
sheet = Image.new("RGB", (cols * (width + 4), -(-len(wanted) // cols) * (high + 4)), (80, 80, 80))
c.set(cv2.CAP_PROP_POS_FRAMES, wanted[0] - offset)
now = wanted[0]
for i, f in enumerate(wanted):
    while now < f:
        c.grab(); now += 1
    ok, x = c.read(); now += 1
    if not ok:
        break
    im = Image.fromarray(cv2.cvtColor(x, cv2.COLOR_BGR2RGB)).resize((width, high), Image.LANCZOS)
    ImageDraw.Draw(im).text((5, 3), f"{f}  {beats(f):.2f}  {int((f + .5) / FPS // 60)}:{(f + .5) / FPS % 60:05.2f}", fill="white", stroke_width=2, stroke_fill="black", font_size=max(12, width // 30))
    sheet.paste(im, (i % cols * (width + 4), i // cols * (high + 4)))
sheet.save(out, quality=88)
print(out, sheet.size, len(wanted))
