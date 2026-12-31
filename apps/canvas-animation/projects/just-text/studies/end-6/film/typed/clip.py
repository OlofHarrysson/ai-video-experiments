"""The typed lines, as Olof approved them in rough 11 (0 to 16, 48 to 56, 84 to 104, and the ending from 192, which is locked).

New: a full stop leaves each scene. It turns red on the last ticks of the music, and the sentence it belonged to stays open:
15.17 the one of "The end." hops and leaps at us, 55.05 the one of "No." drips out of the frame, 101 to 104 all three of "I'm in control." hop away."""
import importlib.util
from pathlib import Path

from stage import beats, frame_at

spec = importlib.util.spec_from_file_location("rough11", Path(__file__).resolve().parents[3] / "end-4/cut.py")
rough = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rough)
FIRST, LAST = 0, rough.FRAMES
CUTS = [frame_at(b) for b in (16, 48, 56, 84, 104, 192)]
K = "#000000"


def gone(x, y):
    """The empty place it leaves behind."""
    return dict(look="flat", colours=[K], clipBox=(x, y, 14, 14))


def leap(f):
    """The end."""
    n = f - frame_at(15.17)
    home = (-424, -63.5)
    if n < 0:
        return [], []
    way = [(*home, 11), (*home, 9), (*home, 10), (*home, 9), (-418, -128, 13, 1.25, -1.4), (-396, -178, 24, 1.1, -.8), (-330, -190, 58, 1.1, -.2), (-170, -150, 170, 1.05, .2), (60, 0, 1180)]
    return [home], [way[min(n, len(way) - 1)]]


def drip(f):
    """No."""
    n = f - frame_at(55.05)
    home = (-674, 66.6)
    if n < 0:
        return [], []
    way = [(*home, 11), (*home, 9), (*home, 10), (*home, 11), (-674, 70, 15, 1.12, 1.571), (-674, 78, 19, 1.25, 1.571), (-674, 150, 22, 1.45, 1.571), (-674, 300, 24, 1.6, 1.571), (-674, 540, 26, 1.7, 1.571), (-674, 900, 26, 1.7, 1.571)]
    return [home], [way[min(n, len(way) - 1)]]


LAND = [101.0, 101.51, 102.0, 102.26, 102.49, 103.0, 103.25, 103.5, 103.73, 104.05]  # the synth


def away(f):
    """Okay. Stay calm. I'm in control. The last one goes first; the others follow it, on the notes."""
    p, homes, balls = beats(f), [], []
    for x, y, first in ((-72.3, 66.6, 0), (-22.2, -63.5, 2), (-572.2, -63.5, 3)):
        if p < LAND[first]:
            continue
        homes.append((x, y))
        k = max(i for i, b in enumerate(LAND) if b <= p)
        if k >= len(LAND) - 1:
            continue
        t = (p - LAND[k]) / (LAND[k + 1] - LAND[k])
        hop = k - first  # the first note only turns it red
        step = (1330 - x) / (len(LAND) - 2 - first)
        if hop <= 0:
            balls.append((x, y, 10 + 3 * max(0, 1 - 4 * t)))
            continue
        high = (70 + 26 * hop) * (LAND[k + 1] - LAND[k]) ** .5
        balls.append((x + step * (hop - 1 + t), y - 4 * high * t * (1 - t), 11, 1.18 if .1 < t < .9 else .8, 0 if not .1 < t < .9 else [-.7, .7][t > .5]))
    return homes, balls


def draw(s, f):
    homes, balls = leap(f) if f < CUTS[0] else drip(f) if CUTS[1] <= f < CUTS[2] else away(f) if CUTS[3] <= f < CUTS[4] else ([], [])
    return s.ball(s.layers(rough.frame_layers(f) + [gone(*h) for h in homes]), balls)


def light(f):
    return dict(bloom=rough.glow(f))
