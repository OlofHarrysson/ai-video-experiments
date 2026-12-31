# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Have the key drawings of an action drawn through the ChatGPT subscription; no API key is used.

    uv run --script tools/acts.py FOLDER name ...

FOLDER/acts.json: {"look": "...", "acts": {"scream": {"from": "output-designs/scream.png", "keys": ["the mouth is half open", "wide open"], "takes": 2}}}
With "from", every key drawing is an edit of that picture, full size: FOLDER/output-takes/scream-b1.png is the first key drawing of take b.
With "scene" instead, a new drawing is made: one sheet of two by two panels, or three by two for six keys, cut up into the same names; its first key is the first panel.
Take letters go on where they stopped, so nothing is ever overwritten. A sheet of each take is saved as scream-b.jpg."""
import fcntl, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

SKILL = Path.home() / ".claude/skills/codex-image-generation/scripts/generate.py"
folder, names = Path(sys.argv[1]), sys.argv[2:]
spec, takes = json.loads((folder / "acts.json").read_text()), folder / "output-takes"
takes.mkdir(exist_ok=True)
env = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "CODEX_API_KEY")}

EDIT = """The attached picture is key drawing 1 of a hand-drawn animation. Make {n} separate images, one image_gen call each: key drawings 2 to {last} of the same shot. Make each of them by editing the picture before it, the first by editing the attached one.
They are shown one after the other, twelve in a second. So the camera, the framing, the letterforms, the colours and everything the description does not mention stay exactly where they are and as large as they are; what the description does mention changes A LOT from one drawing to the next: the extreme poses of a great animator, never a timid in-between. The words must stay readable. Landscape 16:9, as large as possible.

{keys}

{look}"""
SHEET = """Make one image: the key drawings of a hand-drawn animation as a sheet of {n} equal landscape panels, {grid}, that meet edge to edge without gaps, lines, frames, numbers or captions. The image is landscape 16:9 and as large as possible. All panels show the same shot from the same camera, with the same things at the same size, drawn by the same hand; only the action moves on, and it moves A LOT: the extreme poses of a great animator, never a timid in-between. Nothing important touches the edge of its panel.

The shot: {scene}

{keys}

{look}"""


def slot():
    while True:
        for i in range(12):  # drawings under way at once on this computer, for everyone together
            f = open(f"/tmp/the-end-drawing-{i}.lock", "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return f
            except BlockingIOError:
                f.close()
        time.sleep(1)


def make(job):
    name, take = job
    d, look = spec["acts"][name], spec["look"]
    keys = d["keys"]
    if "from" in d:
        brief = EDIT.format(n=len(keys), last=len(keys) + 1, keys="\n".join(f"Key drawing {i + 2}: {k}" for i, k in enumerate(keys)), look=look)
    else:
        rows, cols = 2, len(keys) // 2
        where = [f"{r} {c}".strip() for r in ("top", "bottom") for c in (("left", "right") if cols == 2 else ("left", "middle", "right"))]
        brief = SHEET.format(n=len(keys), grid=f"{cols} side by side in {rows} rows", scene=d["scene"], keys="\n".join(f"Panel {i + 1} ({where[i]}): {k}" for i, k in enumerate(keys)), look=look)
    with slot(), tempfile.TemporaryDirectory() as tmp:
        cmd = [sys.executable, str(SKILL), "--out", tmp, "--name", name]
        for r in [d["from"]] if "from" in d else d.get("refs", []):
            cmd += ["--ref", str(folder / r)]
        r = subprocess.run([*cmd, brief], capture_output=True, text=True, env=env)
        found = sorted(Path(tmp).glob("*.png"))
        if not found:
            return f"{name}-{take}: FAILED {r.stdout[-600:]} {r.stderr[-300:]}"
        images = [Image.open(p).convert("RGB") for p in found]
        if "scene" in d:
            w, h = images[0].width / cols, images[0].height / rows
            images[0].save(takes / f"{name}-{take}-sheet.png")
            images = [images[0].crop((round(c * w), round(r * h), round((c + 1) * w), round((r + 1) * h))) for r in range(rows) for c in range(cols)]
    first = [Image.open(folder / d["from"]).convert("RGB")] if "from" in d else []
    strip = Image.new("RGB", (len(first + images) * 644, 360), (90, 90, 90))
    for i, im in enumerate(first + images):
        strip.paste(im.resize((640, 360), Image.LANCZOS), (i * 644, 0))
    for i, im in enumerate(images):
        im.resize((2560, 1440), Image.LANCZOS).save(takes / f"{name}-{take}{i + 1}.png")
    strip.save(takes / f"{name}-{take}.jpg", quality=88)
    return f"{name}-{take}: {len(images)} drawings"


jobs = []
for name in names:
    used = sum((takes / f"{name}-{c}.jpg").exists() for c in "abcdefghijkl")
    jobs += [(name, "abcdefghijkl"[used + i]) for i in range(spec["acts"][name].get("takes", 2))]
with ThreadPoolExecutor(10) as pool:
    for line in pool.map(make, jobs):
        print(line, flush=True)
