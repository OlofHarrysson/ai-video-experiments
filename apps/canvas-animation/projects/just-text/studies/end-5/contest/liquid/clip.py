"""Eight seconds that never dry: every picture grows out of the one before it. 0:57.3 to 1:05.3 of The End."""
import json
from pathlib import Path

import numpy as np

import shapes
from lab import Lab
from stage import frame_at

HERE = Path(__file__).resolve().parent
shapes.use(HERE)
FIRST, LAST = frame_at(128), frame_at(146)
CUTS = [frame_at(b) for b in (130.5, 132, 134, 136, 138, 140, 144)]
LABS = {}


def middles(name):
    """The x of the middle of every letter of a drawing."""
    z = np.load(shapes.SHAPES / f"{name}.npz")
    out = []
    for k in range(int(z["cell"].max()) + 1):
        x = np.where((z["cell"] == k) & (z["sil"] < 0))[1]
        out.append(float(x.min() + x.max()) / 2 - 1280)
    return out


def at(beat):
    return frame_at(beat) - FIRST


def please(s, lab, n, held=99):
    """held: go on with the picture that frame belongs to."""
    acts = [0, at(128.5), at(129), at(129.5), at(130), at(130.5)]
    act = max(i for i, a in enumerate(acts[:5]) if min(n, held) >= a)
    g = n - acts[act]
    hole = [0, 60, 190, 480, 1050][min(g, 4)] if act == 4 else 0.0
    inside = dict(next_=help_(s, lab, 1)) if act == 4 else {}
    return lab.shader("please", **inside, word="please", sway="please-sway", drip="drip", g=float(g), act=act, bass=s.hear("bass"), mid=middles("please"), hole=float(hole))


def help_(s, lab, n, held=99):
    acts = [0, at(131) - at(130.5) + 3, at(131.5) - at(130.5)]
    act = max(i for i, a in enumerate(acts) if min(n, held) >= a)
    g = n - acts[act]
    into = {} if act < 2 else dict(next_=plug(s, lab, 2), eye=EYE, zoom=[1.02, 1.5, 2.9, 6.5, 14][min(g, 4)])
    opened = [0, 0, 0, 0, 60, 230, 560, 760, 900, 900][min(n, 9)]
    loud = [0, 0.5, 1, 0.7, 1][min(g, 4)]
    return lab.shader("help", body="somebody", thin="help", fat="help-fat", g=float(g), act=act, bass=s.hear("bass"), **into, open_=float(opened), loud=float(loud))


def plug(s, lab, n, held=99):
    k = at(133) - at(132)
    if min(n, held) < k:
        return lab.shader("plug", word="plug", gum="out", g=float(n), act=0, bass=s.hear("bass"), drain=float([0, 0, 0, 0, 0, 0, 60, 200, 450, 800, 1250][min(n, 10)]), h=0.0, hole=HOLE)
    g = n - k
    pull = [0, 0, 0, 0, 0, 40, 90, 170, 300, 520, 900][min(g, 10)]
    return lab.shader("plug", word="plug", gum="out", g=float(g), act=1 if g < 5 else 2, bass=s.hear("bass"), drain=0.0, h=float(pull), hole=HOLE)


def cut(s, lab, n, held=99):
    a, b = at(135) - at(134), at(135.5) - at(134)
    if n < a:
        blow = [(-420, 380, -520), (90, -120, 150), (-30, 40, -40), (0, 0, 0), (0, 0, 0)]
        slide = blow[n] if n < 5 else ((-1) ** n * 60, (-1) ** n * -90, (-1) ** n * 120)
        return lab.shader("cut", word="cut", gum="out", g=float(n), act=0, slide=slide, more=float([0, 0, 0, 0, 0, 1, 1, 2, 2, 4][n]), dead=0.0)
    if n < b:
        return lab.shader("cut", word="cut", gum="out", g=float(n - a), act=1, slide=(0, 0, 0), more=0.0, dead=0.0)
    return lab.shader("cut", word="cut", gum="out", g=float(n - b), act=2, slide=(0, 0, 0), more=0.0, dead=min(1, (n - b) / 4))


def burn(s, lab, n, held=99):
    m, k = at(136.5) - at(136), at(137) - at(136)
    kind = 0 if min(n, held) < m else 1 if min(n, held) < k else 2
    name, size = [("burn", (0.90, 0.92)), ("burn-wild", (0.95, 0.95)), ("rack", (0.95, 0.95))][kind]
    if held == 99:
        if n == 0:
            lab.sim("heat", (960, 540), "fire", word=name, wires="cut", start=1.0)
        lab.sim("heat", (960, 540), "fire", steps=5, word=name, wires="cut", start=0.0, feed=1.0, size=size)
    gone = [0, 0, 0, 0, 0, 150, 300, 480, 720, 1100][min(max(n - k, 0), 9)]
    return lab.shader("burn", word=name, heat=lab.state["heat"], next_="break", g=float(n - (0, m, k)[kind]), act=int(kind == 2), cold=float(kind == 1), bass=s.hear("bass"), gone=float(gone), size=size)


def broken(s, lab, n):
    k = at(139) - at(138)
    if n < k:
        slip = [0, .07, .04, .17, .10, .19, .34, .45, .62, .85, 1.2][min(n, 10)]
        return lab.shader("break", word="break", next_="finished", g=float(n), act=0, slip=float(slip), bass=s.hear("bass"))
    g = n - k
    far = [0, .10, .20, .32, .46, .62, .95, 1.35, 1.85, 2.45, 2.98][min(g, 10)]
    return lab.shader("break", word="break", next_="finished", g=float(g), act=1, far_=float(far), turn_=-0.16 * (far % 1), last_level=3, bass=s.hear("bass"))


def answer(s, lab, n, held=99):
    starts = [0, at(142) - at(140), at(143) - at(140), at(143.5) - at(140)]
    reach = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 90, 260, 480, 760, 1200, 2000]
    out, was = reach[min(n, 15)], reach[min(max(n - 1, 0), 15)]
    deep = [0, 0, 0, 8, 14, 32, 48, 64, 84, 120][min(n, 9)]
    size = 0.9
    if held == 99:
        if n == 0:
            lab.sim("coral", (512, 288), "coral", word="finished", start=1.0, size=size)
        for steps, seed in ((1, float(out > was)), (159, 0.0)):
            lab.sim("coral", (512, 288), "coral", steps=steps, word="finished", start=0.0, seed=seed, was=float(was), size=size, out_=float(out), in_=float(deep), feed=.037, kill=.06)
    act = max(i for i, a in enumerate(starts) if min(n, held) >= a)
    g = n - starts[act]
    fan = [.34, .72, 1.0][min(g, 2)]
    spread = [.05, .1, .16, .2, .24, .28][min(g, 5)]
    return lab.shader("answer", done="finished", coral=lab.state["coral"], gave="gave", word="answer", g=float(g), act=act, out_=float(out), in_=float(deep), fan=float(fan), spread=float(spread))


def spans(name):
    z = np.load(shapes.SHAPES / f"{name}.npz")
    out = []
    for k in range(int(z["cell"].max()) + 1):
        x = np.where((z["cell"] == k) & (z["sil"] < 0))[1]
        out.append((float(x.min()) - 1280 - 6, float(x.max()) - 1280 + 6))
    return out


OLD = ["please", "somebody", "plug", "out", "cut", "burn", "break", "finished", "answer", "delete"]


def delete(s, lab, n):
    k = at(145) - at(144)
    if n < k:
        fall = [(0, 620, 0, -640, 0, 660), (0, 170, 0, -190, 0, 210), (0, -30, 0, 34, 0, -38), (0,) * 6][min(n, 3)]
        return lab.shader("delete", word="delete-soft", food="answer", g=float(n), act=0, drop=fall, eaten=min(1.0, n / 6), swell=float([0, 0, 0, 0, 0, 0, 14, 30, 55, 95, 160][min(n, 10)]))
    g = n - k
    left, right = zip(*spans("everything"))
    keep = [10, 10, 10, 10, 9, 8, 6, 5, 3, 2, 1][min(g, 10)]
    w = np.array(right[:keep]) - np.array(left[:keep])
    edges = (-1250 + np.concatenate([[0], np.cumsum(w / w.sum() * 2500)])) * (1.12 if keep == 1 else 1)
    pad = [0.0] * (10 - keep)
    return lab.shader("everything", all_="everything", **{f"w{i}": o for i, o in enumerate(OLD)}, g=float(g), n=keep, left_=left, right_=right, **{"from": [*edges[:-1], *pad], "to": [*edges[1:], *pad]})


PARTS = [(128, please), (130.5, help_), (132, plug), (134, cut), (136, burn), (138, broken), (140, answer), (144, delete)]
HOLE = (-497, 443)  # the drain in PLUG
EYE = (952, -289)  # the hole of the P in HELP


# where the next picture is born in the letters of the last one: beat: (its letters, their size, how far they have spread on each frame)
BIRTHS = {128.5: ("please", .9, (0, 120)), 129: ("please", 1.0, (-20, 60)), 129.5: ("drip", .97, (-14, 90)), 130: ("please", -1, (0, 330)),  136.5: ("burn", .90, (-10, 70)), 143.5: ("answer", .96, (40,))}


def draw(s, f):
    lab = LABS.setdefault(id(s), Lab(s)).at(f, {FIRST, *CUTS})
    beat, part = max((x for x in PARTS if f >= frame_at(x[0])), key=lambda x: x[0])
    new = part(s, lab, f - frame_at(beat))
    for b, (word, size, spread) in BIRTHS.items():
        if 0 <= (k := f - frame_at(b)) < len(spread):
            before, old = max((x for x in PARTS if frame_at(b) > frame_at(x[0])), key=lambda x: x[0])
            was = old(s, lab, f - frame_at(before), held=frame_at(b) - 1 - frame_at(before))
            new = lab.shader("into", old=was, new_=new, word=word, size=size, grow=float(spread[k]))
    return new


def light(f):
    return dict(bloom=0.02, grain=0.02)
