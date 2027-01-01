# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Have other moments of a finished picture drawn through the ChatGPT subscription, so that it can move; no API key is used.

    uv run --script tools/moments.py FOLDER name ...

FOLDER/moments.json: {"burn": {"from": "../end-10/output-takes/burn_paper-3.png", "moments": ["the sheet is still whole", "small holes"], "takes": 1}}
Moment 0 is always the picture itself without its red ball. FOLDER/output-moments/burn-a0.png, burn-a1.png ... are the moments of take a, 2560x1440; burn-a.jpg shows them beside the original.
{"from": ..., "refs": [...], "edit": "what is changed", "versions": 2} instead of moments: that one change to the picture, drawn so many times.
Takes go on where they stopped (a, b, c), so nothing is ever overwritten."""
import fcntl, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

SKILL = Path.home() / ".claude/skills/codex-image-generation/scripts/generate.py"
folder, names = Path(sys.argv[1]), sys.argv[2:]
spec, out = json.loads((folder / "moments.json").read_text()), folder / "output-moments"
out.mkdir(exist_ok=True)
env = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "CODEX_API_KEY")}

BRIEF = """Image 1 is one frame of a film shot from a camera that does not move. Make {n} separate images, one image_gen call each, every one of them by editing image 1: {n} other moments of the same shot.
The frames are laid over each other and blended, so the camera, the framing, the perspective, every letter's shape, size and place, the materials, the light, the colours and the background stay exactly as they are in image 1, down to the pixel, wherever a moment does not say otherwise. No new objects, no new text, no other style, no cleaner or dirtier version.
In NONE of the images there is a red ball, red dot or red lamp{but}: take it away together with its glow, its shadow and its mirror image; where it was, the picture simply goes on. (It is filmed separately.)
What a moment does describe changes clearly and physically right, like a real thing caught by a fast camera at that instant. Landscape 16:9, as large as possible.

Moment 1: image 1 exactly as it is, only without the red ball.
{moments}"""

EDIT = """Image 1 is one frame of a film. Make {n} separate images, one image_gen call each, every one of them by making this same edit to image 1:

{edit}

Everything the edit does not name stays exactly as it is in image 1, down to the pixel: the framing, every shape, its size and its place, the colours, the style. No new objects, no new text. Landscape 16:9, as large as possible."""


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
    d = spec[name]
    want = d.get("versions", 2) if "edit" in d else len(d["moments"]) + 1
    brief = EDIT.format(n=want, edit=d["edit"]) if "edit" in d else BRIEF.format(n=want, but=d.get("but", ""), moments="\n".join(f"Moment {i + 2}: {m}" for i, m in enumerate(d["moments"])))
    with slot(), tempfile.TemporaryDirectory() as tmp:
        cmd = [sys.executable, str(SKILL), "--out", tmp, "--name", name]
        for r in [d["from"], *d.get("refs", [])]:
            cmd += ["--ref", str(folder / r)]
        r = subprocess.run([*cmd, brief], capture_output=True, text=True, env=env)
        found = sorted(Path(tmp).glob("*.png"))
        if not found:
            return f"{name}-{take}: FAILED {r.stdout[-600:]} {r.stderr[-300:]}"
        images = [Image.open(p).convert("RGB").resize((2560, 1440), Image.LANCZOS) for p in found]
    first = Image.open(folder / d["from"]).convert("RGB")
    strip = Image.new("RGB", ((len(images) + 1) * 644, 360), (90, 90, 90))
    for i, im in enumerate([first, *images]):
        strip.paste(im.resize((640, 360), Image.LANCZOS), (i * 644, 0))
        if i:
            im.save(out / f"{name}-{take}{i - 1}.png")
    strip.save(out / f"{name}-{take}.jpg", quality=88)
    return f"{name}-{take}: {len(images)} moments" + ("" if len(images) == want else f", but {want} ordered")


jobs = []
for name in names:
    used = sum((out / f"{name}-{c}.jpg").exists() for c in "abcdefghijkl")
    jobs += [(name, "abcdefghijkl"[used + i]) for i in range(spec[name].get("takes", 1))]
with ThreadPoolExecutor(12) as pool:
    for line in pool.map(make, jobs):
        print(line, flush=True)
