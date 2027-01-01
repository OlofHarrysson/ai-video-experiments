# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Have lettering drawn through the ChatGPT subscription; no API key is used.

    uv run --script tools/drawings.py FOLDER [name ...]

FOLDER/designs.json: {"styles": {"flat": "..."}, "designs": {"please": {"prompt": "...", "style": "flat", "takes": 3}}}; "artists" says who is asked, "lettering artists" if left out.
Each name gets `takes` clearly different versions in FOLDER/output-takes/NAME-1.png and on, 2560x1440, and one sheet per name (NAME.jpg) to choose from.
Copy the chosen one to FOLDER/output-designs/NAME.png. Names that already have takes are skipped; run again with a changed name for more.
"""
import fcntl, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

SKILL = Path.home() / ".claude/skills/codex-image-generation/scripts/generate.py"
folder = Path(sys.argv[1])
spec = json.loads((folder / "designs.json").read_text())
takes_dir = folder / "output-takes"
takes_dir.mkdir(exist_ok=True)
SLOTS = 12  # drawings under way at once on this computer, for everyone together
env = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "CODEX_API_KEY")}


def slot():
    while True:
        for i in range(SLOTS):
            f = open(f"/tmp/the-end-drawing-{i}.lock", "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return f
            except BlockingIOError:
                f.close()
        time.sleep(1)


def make(name):
    d = spec["designs"][name]
    n = d.get("takes", 3)
    if (takes_dir / f"{name}.jpg").exists():
        return f"{name}: already there"
    brief = (f"Make {n} separate images, one image_gen call each. They are {n} competing answers by {n} different world-class {spec.get('artists', 'lettering artists')} to the same brief: "
             "each has its own clearly different idea, letter construction and composition, and each goes further than the expected solution. "
             f"Each is landscape 16:9 and as large as possible.\n\nBrief: {d['prompt'].strip()}\n\n{spec['styles'][d.get('style', 'flat')].strip()}")
    with slot(), tempfile.TemporaryDirectory() as tmp:
        cmd = [sys.executable, str(SKILL), "--out", tmp, "--name", name]
        for r in d.get("refs", []):
            cmd += ["--ref", str(folder / r)]
        r = subprocess.run([*cmd, brief], capture_output=True, text=True, env=env)
        found = sorted(Path(tmp).glob("*.png"))
        if not found:
            return f"{name}: FAILED {r.stdout[-600:]} {r.stderr[-300:]}"
        images = [Image.open(p).convert("RGB").resize((2560, 1440), Image.LANCZOS) for p in found]
    sheet = Image.new("RGB", (len(images) * 804, 450), (90, 90, 90))
    for i, im in enumerate(images):
        im.save(takes_dir / f"{name}-{i + 1}.png")
        sheet.paste(im.resize((800, 450), Image.LANCZOS), (i * 804, 0))
    sheet.save(takes_dir / f"{name}.jpg", quality=88)
    return f"{name}: {len(images)} takes"


with ThreadPoolExecutor(6) as pool:
    for line in pool.map(make, sys.argv[2:] or list(spec["designs"])):
        print(line, flush=True)
