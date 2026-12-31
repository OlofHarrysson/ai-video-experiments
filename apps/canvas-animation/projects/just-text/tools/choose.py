# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "pillow"]
# ///
"""Copy the chosen drawings of a section to their places and make their plates.

    uv run --script tools/choose.py FOLDER [name ...]

FOLDER/takes.txt says which take a name uses, one "name take" to a line; take is a file in output-takes without its .png."""
import shutil, subprocess, sys
from pathlib import Path

folder, only = Path(sys.argv[1]), sys.argv[2:]
chosen = dict(line.split() for line in (folder / "takes.txt").read_text().splitlines() if line.strip())
names = only or list(chosen)
(folder / "output-designs").mkdir(exist_ok=True)
for name in names:
    shutil.copyfile(folder / f"output-takes/{chosen[name]}.png", folder / f"output-designs/{name}.png")
subprocess.run(["uv", "run", "-q", "--script", str(Path(__file__).with_name("plates.py")), str(folder), *names], check=True)
