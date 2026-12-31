# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Turn output-designs/*.png into distance shapes: uv run --script prep.py output-designs output-shapes [name ...]"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "title-sequence-study/studies/overload-v019"))
import prepare

prepare.CONFIG = json.loads((HERE / "inks.json").read_text())
if __name__ == "__main__":
    names = sys.argv[3:] or list(prepare.CONFIG)
    with ProcessPoolExecutor(6) as pool:
        for line in pool.map(prepare.prepare, names):
            print(line, flush=True)
