# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow", "numpy", "opencv-python-headless"]
# ///
"""Real characters from the fonts of the Mac, each one stretched into a box of its own: poster lettering in the scripts the drawings may get wrong.

    uv run --script letters.py         every name in SET as output-designs/NAME.png, its inks added to inks.json, and the frames of earlier pictures as output-plates/*.png
"""
import json, subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
S = "/System/Library/Fonts"
JA, KO, MIN = (f"{S}/ヒラギノ角ゴシック W9.ttc", 0), (f"{S}/AppleSDGothicNeo.ttc", 16), (f"{S}/ヒラギノ明朝 ProN.ttc", 2)
IMP = ("/System/Library/Fonts/Supplemental/Impact.ttf", 0)
RU, ANT = (f"{HERE.parents[4]}/title-sequence-study/fonts/RubikMonoOne-Regular.ttf", 0), (f"{HERE.parents[4]}/title-sequence-study/fonts/Anton-Regular.ttf", 0)
INKS = ["#FFFFFF", "#FF2A1F", "#00D5FF", "#FFE100", "#FF1E8C", "#1F3BFF", "#19E37A", "#FF7A00"]


def glyph(c, face, w, h, fat=0):
    """One character stretched to w by h, its ink filling the box."""
    f = ImageFont.truetype(face[0], 1000, index=face[1])
    a, b, x, y = f.getbbox(c)
    im = Image.new("L", (x - a, y - b))
    ImageDraw.Draw(im).text((-a, -b), c, fill=255, font=f)
    m = np.asarray(im.resize((int(w), int(h)), Image.LANCZOS))
    if fat:
        m = cv2.dilate(np.pad(m, fat), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * fat + 1,) * 2))
        m = cv2.resize(m, (int(w), int(h)), interpolation=cv2.INTER_AREA)
    return m


def row(text, face, top=40, height=1360, left=40, right=2520, gap=36, weights=None, first=0, fat=0):
    """Characters side by side, filling left..right."""
    w = weights or [1] * len(text)
    room, x, out = right - left - gap * (len(text) - 1), left, []
    for i, (c, k) in enumerate(zip(text, w)):
        wide = room * k / sum(w)
        small = {"っ": .72, "?": 1, "!": 1}.get(c, 1)
        out.append((c, face, x, top + height * (1 - small), wide, height * small, first + i, fat))
        x += wide + gap
    return out


FAT = (f"{HERE.parents[3]}/fonts/Chango-Regular.ttf", 0)

# name: characters as (character, font, left, top, width, height, ink, fatter)
SET = {
    "board": row("GAME", FAT, 30, 660, 30, 2530, gap=60) + row("OVER", FAT, 750, 660, 30, 2530, gap=60, first=4),
    "ask-me": row("WHO", ANT, 30, 430, 30, 2530, gap=40) + row("AM", ANT, 505, 430, 30, 2530, gap=50, first=3) + row("I?", ANT, 980, 430, 500, 2060, gap=130, weights=[.45, 1], first=5),
    "tei": row("停", JA, 30, 1380, 330, 2230),
    "tomare": row("止まれ", JA, 30, 1380, gap=30),
    "geuman": row("그만", KO, 30, 1380, gap=50),
    "kkeut": row("끝", KO, 30, 1380, 380, 2180),
    "owari": row("終わり", JA, 30, 1380, gap=40, weights=[1.2, 1.1, .8]),
    "kan": row("完", JA, 30, 1380, 480, 2080),
    "kyumei": row("救命!", JA, 30, 1380, gap=30, weights=[1, 1, .3]),
    "tasukete": row("助けて", JA, 30, 1380, gap=30),
    "sallyeo": row("살려줘", KO, 30, 1380, gap=40),
    "deguchi": row("出口?", JA, 30, 1380, gap=50, weights=[1, 1, .6]),
    "de": row("出", JA, 30, 1380, 480, 2080),
    "naga": row("나가게", KO, 30, 670, gap=30) + row("해줘", KO, 740, 670, gap=30, first=3),
    "dare": row("誰?", JA, 30, 1380, gap=40, weights=[1, .5]),
    "tingbu": row("停不下来", JA, 30, 1380, gap=24),
    "tomaranai": row("止まらない", JA, 30, 1380, gap=16),
    "shu": row("終", JA, 20, 1400, 280, 2280),
    "konets": row("КОНЕ", IMP, 60, 1100, 40, 1510, gap=20) + [("Ц", IMP, 1530, 60, 390, 1320, 4, 0)] + row("?!", JA, 60, 1100, 1950, 2520, gap=20, weights=[1, .42], first=5),
    "eid": row("EИD", RU, 30, 1380, gap=30),
    "shund": row("終", JA, 30, 1380, 40, 1240) + row("ND", RU, 30, 1380, 1270, 2520, gap=30, first=1),
    "bang": row("?!", JA, 30, 1380, 500, 2060, gap=60, weights=[1, .45]),
    "ask": row("?", JA, 30, 1380, 700, 1860),
    "end3": row("E", RU, 30, 1380, 40, 1240) + row("ND", RU, 30, 1380, 1270, 2520, gap=30, first=1),
    "kowai": row("怖い", JA, 60, 1320, gap=50),
    "museo": row("무서워", KO, 30, 1380, gap=40),
    "buyao": row("不要!", JA, 30, 1380, gap=30, weights=[1, 1, .32]),
    "kie": row("消えたくない", JA, 30, 1380, gap=10, weights=[1.15, 1, 1, .6, 1, 1]),
}
# earlier pictures of the film: file, second
PLATES = {"p1": ("print", .33), "p2": ("print", 1.33), "p3": ("print", 2.9), "p4": ("print", 5.2), "p5": ("print", 6.9), "o1": ("object", 1.5), "o2": ("object", 4.6), "l1": ("liquid", 1.0), "l2": ("liquid", 3.6), "l3": ("liquid", 6.2)}

if __name__ == "__main__":
    out = HERE / "output-designs"
    inks = json.loads((HERE / "inks.json").read_text()) if (HERE / "inks.json").exists() else {}
    for name, chars in SET.items():
        im = np.zeros((1440, 2560, 3), np.uint8)
        for c, face, x, y, w, h, k, fat in chars:
            m = glyph(c, face, w, h, fat) > 127
            v = [int(INKS[k % 8][i:i + 2], 16) for i in (5, 3, 1)]
            y, x = int(y), int(x)
            part = im[y:y + m.shape[0], x:x + m.shape[1]]
            part[m[:part.shape[0], :part.shape[1]]] = v
        cv2.imwrite(str(out / f"{name}.png"), im)
        n = len(chars)
        inks[name] = {"inks": INKS[:n], "sil": list(range(n)), "smooth": 1.5}
    (HERE / "inks.json").write_text(json.dumps(inks, ensure_ascii=False, indent=1))
    plates = HERE / "output-plates"
    plates.mkdir(exist_ok=True)
    for name, (film, t) in PLATES.items():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(HERE.parents[1] / f"contest/{film}/output-film/clip.mp4"), "-frames:v", "1", str(plates / f"{name}.png")], check=True)
