# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Turn output-designs/*.png into distance shapes: cd studies/NAME && uv run --script ../../tools/prep.py output-designs output-shapes [name ...]"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "title-sequence-study/studies/overload-v019"))
import prepare

prepare.CONFIG = json.loads(Path("inks.json").read_text())
if __name__ == "__main__":
    names = sys.argv[3:] or list(prepare.CONFIG)
    with ProcessPoolExecutor(6) as pool:
        for line in pool.map(prepare.prepare, names):
            print(line, flush=True)
