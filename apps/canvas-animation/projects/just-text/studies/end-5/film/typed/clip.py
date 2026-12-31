"""The typed lines, exactly as Olof approved them in rough 11 (0 to 16, 48 to 56, 84 to 104, and the ending from 192)."""
import importlib.util
from pathlib import Path

from stage import frame_at

spec = importlib.util.spec_from_file_location("rough11", Path(__file__).resolve().parents[3] / "end-4/cut.py")
rough = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rough)
FIRST, LAST = 0, rough.FRAMES
CUTS = [frame_at(b) for b in (16, 48, 56, 84, 104, 192)]


def draw(s, f):
    return s.layers(rough.frame_layers(f))


def light(f):
    return dict(bloom=rough.glow(f))
