"""Eight seconds of The End, direction "object": every word is a thing that stands in hard light."""
import sys
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))
import shapes
from engine import TRIANGLE, linear
from shards import fly
from stage import HERE as TOOLS, beats, frame_at

FIRST, LAST = frame_at(128), frame_at(146)
shapes.use(HERE)
COMMON = (TOOLS / "glsl/stage.glsl").read_text() + (HERE / "common.glsl").read_text()


def look(s, name, cam=(0, 0, -1500), aim=(0, 0, 0), lens=1500, roll=0, shift=(0, 0), lurch=1.0, **k):
    """One of the shaders of this folder, all of which share a camera."""
    if name not in s.programs:
        code = COMMON + "#line 1\n" + (HERE / f"{name}.glsl").read_text() + "\nvoid main() { stage_out = picture(gl_FragCoord.xy * px - .5 * D); }\n"
        p = s.gl.program(vertex_shader=TRIANGLE, fragment_shader=code)
        s.programs[name] = p, s.gl.simple_vertex_array(p, s.gl.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4")), "p")
    blow = lurch * exp(-5 * (s.beat % 1))  # every drum throws the camera at the word, and it springs back
    cam = tuple(a + (c - a) * (1 - 0.13 * blow) for c, a in zip(cam, aim))
    roll += 0.05 * blow * (1 if int(s.beat) % 2 else -1)
    known = set(s.programs[name][0])
    k = {a: v for a, v in dict(cam=cam, aim=aim, lens=lens, roll=roll, shift=shift, **k).items() if a in known or f"{a}_ink" in known}
    return s.shader(name, **k)


F = frame_at
RED, PINK, WHITE, WINE = "#FF1A2E", "#FF5BA8", "#FFF6EC", "#3B0016"


def please(s, f):
    g = f - F(128)
    ink = dict(one=WHITE, two=RED, three=PINK, four=WINE, haze="#8E0020", word="please")
    if g < 6:
        vx, vy = [(700, 900), (700, 900), (-1300, 800), (-1300, 800), (1050, -800), (1050, -800)][g]
        z, k = [1500, 1560, 1640, 1720, 1700, 1500][g], 1620
        at = (vx * k / z, vy * k / z)
        return look(s, "please", mode=0, cam=(vx, vy, -z), aim=(vx, vy, 0), lens=k, shift=at, lurch=0, run=g * .9, **ink)
    g -= 6
    if g < 5:
        v = dict(cam=(1250 - 90 * g, 560 + 15 * g, -1250), aim=(30, -10, 0), lens=1300, roll=.10, bow=.03 * g)
    else:
        v = dict(cam=(-250 + 60 * (g - 5), 655, -1250), aim=(-60, -110, 0), lens=1050, roll=-.08, bow=.12 + .17 * (g - 5) ** 1.25)
    return look(s, "please", mode=1, run=g * 1.3, depth=170, floor_=690, sun=(-.75, -.75, -.45) if g < 5 else (.7, -.5, -.55), **v, **ink)


LIME, VIOLET, INK = "#C6FF00", "#6A1BFF", "#0E0030"


def somebody(s, f):
    g, n = f - F(129.5), F(130.5) - F(129.5) - 1
    k = min(g / n, 1) ** 1.25
    return look(s, "hall", word="somebody", next="help", cam=(260 * sin(g * 1.1) * (1 - k), 120 * (1 - k), 300 + k * 7750), aim=(0, 0, 9000), lens=900, roll=.35 * sin(g * 1.3) * (1 - k), lurch=0,
                tile=(2560, 1000), one=WHITE, two=LIME, three=VIOLET, four=INK, half_x=1280, half_y=720, end_=9000, sunk=300, run=g * .3)


TELL = {}


def help_(s, f):
    """HELP built of forty thousand letters; the drum blows it apart and the pieces settle as the cable of the next picture."""
    g, b, N = f - F(130.5), beats(f), 42000
    if not TELL:
        r = np.random.default_rng(2)
        TELL.update(a=s.inside("help", N, 1)[0], b=s.inside("plug", N, 2)[0], z=np.maximum(r.random(N) * 1.9 - .9, 0), r=r.random((N, 3)), n=r.normal(size=(N, 3)), k=r.integers(0, 8, N))
        TELL["b"] = TELL["b"][np.argsort(np.arctan2(*TELL["b"].T))][np.argsort(np.argsort(np.arctan2(*TELL["a"].T)))]
    a, z, r, n = TELL["a"], TELL["z"], TELL["r"], TELL["n"]
    ink = np.array([linear(c)[:3] for c in (WHITE, LIME, VIOLET, INK, YELLOW)], "f4")
    pos = np.concatenate([a, z[:, None] * 1500], 1)
    size, turns = 34 + 34 * r[:, 0] ** 2, (n * .12).astype("f4")
    tint = np.where((z <= 0)[:, None], np.where((r[:, 1] < .80)[:, None], ink[0], ink[1] * .8), np.where((z < .12 + .1 * r[:, 2])[:, None], ink[1], np.where((r[:, 2] < .35)[:, None], ink[1] * .35, ink[2])))
    t = max(0, b - 131)
    if t > 0:  # the blow
        d = pos - np.array([0, 700, 900])
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
        go = min(t, .5) ** .55
        pos = pos + d * (500 + 2600 * r[:, 1:2]) * go + n * 260 * go
        turns = turns + n * 5 * go
        size = size * (.8 + 1.5 * go * r[:, 1] ** 3)
        tint = np.where((r[:, 0] < .34)[:, None], ink[0], np.where((r[:, 0] < .62)[:, None], ink[1], ink[2]))
        c, q = cos(1.1 * go), sin(1.1 * go)
        pos[:, :2] = pos[:, :2] @ np.array([[c, q], [-q, c]])
    if b > 131.3:  # and the landing
        m = np.clip((b - 131.3) / .42 * 1.5 - .5 * r[:, :1], 0, 1) ** 2 * (1 - 0) if b < 131.72 else np.ones((N, 1))
        to = np.concatenate([TELL["b"], -40 * r[:, :1]], 1)
        pos, turns, size = pos * (1 - m) + to * m, turns * (1 - m), size * (1 - m[:, 0]) + 26 * m[:, 0]
        tint = np.where(m > .25, ink[4], tint)
    if b < 131.3:
        ground = look(s, "echo", word="help", one=INK, two=VIOLET, three="#2C00A0", four=LIME if t > 0 else VIOLET, gap=90, run=g * .22, big=1.0, roll=.06 * g, shift=(0, 30), lurch=0)
        eye = [(0, 0, 0, 900), (.2, .1, .02, 1000), (.45, .2, .05, 1250), (.62, .3, .08, 1500), (.7, .34, .1, 1600)][min(g, 4)] if t == 0 else (-.5 - .1 * t, .25, -.25, 1500)
    else:
        ground = look(s, "echo", word="plug", one=NAVY, two=COBALT, three="#0B2BC0", four="#0B2BC0", gap=70, run=g * .22, big=1.0, roll=.05, shift=(0, 30), lurch=0)
        k = max(0, 131.72 - b)
        eye = (-.9 * k, .5 * k, -.6 * k, 1450)
    return s.swarm(ground, "SOMEBODY", pos, size, tint, which=TELL["k"], turns=turns, face="block", eye=eye, look=(0, 0, 0) if t else (90 * min(g, 3), 0, 110 * min(g, 3)), focus=[900, 1000, 1150, 1300, 1400][min(g, 4)])


YELLOW, COBALT, NAVY = "#FFD800", "#0A3CFF", "#04104A"


def plug(s, f):
    g = f - F(132)
    k = dict(word="plug", wall="pullitout", one=YELLOW, two=RED, three=COBALT, four="#0B2BC0", five="#0A0A14", thick=50, sun=(-.6, -.7, -.6), run=g * .8)
    if g < 5:
        v = dict(cam=(240, 260, -1700), aim=(20, 0, 0), lens=1480, lie=70, stripes=0)
    elif g < 8:
        v = dict(cam=(-900 + 90 * g, 760, -640), aim=(-60, 60, 0), lens=900, lie=230, stripes=1, roll=-.12)
    else:
        v = dict(cam=(1500, 900, -760), aim=(960 - 40 * (g - 8), 440, -60), lens=1250, lie=150, stripes=1, yank=130 * (g - 8), roll=.18)
    return look(s, "cable", **k, **v)


ORANGE, CYAN = "#FF6A00", "#00E5FF"


def pullout(s, f):
    g = f - F(133.25)
    high = [40 + 30 * (k % 3) for k in range(32)]
    for k in range(4):
        high[k] = [60, 60, 420, 640, 620, 760, 980, 0][min(g, 7)] * (1 - .13 * (k % 3))
    for k in (4, 5):
        high[k] = [60, 60, 60, 60, 420, 560, 760, 0][min(g, 7)]
    for k in (6, 7, 8):
        high[k] = [60, 60, 60, 60, 60, 260, 640, 0][min(g, 7)] * (1 - .1 * (k % 3))
    if g >= 7:
        high = [-1000] * 32
    v = dict(cam=(-1150 + 120 * g, 560, -1500), aim=(-60, 0, 0), lens=1420, roll=-.1) if g < 4 else dict(cam=(820, 900, -1850), aim=(0, -40, -260), lens=1500, roll=.12) if g < 7 else dict(cam=(-90 + 90 * (g - 7), 110, -1640), aim=(0, 0, 0), lens=1560, roll=-.03)
    return look(s, "wall", word="pullitout", high=high, one=ORANGE, two="#FFE100", three="#7A0020", four="#3000B8" if g < 7 else "#0C0038", glow=CYAN, pink="#E0006A", sun=(-.7, -.6, -.8), lamp=(500 - 200 * g, -300, 900), beams=0 if g < 7 else .16, bands=120, run=0, **v)


def neon(s, f):
    g = f - F(134.24)
    on = [1.0 if g in (0, 1, 2) or (k * 7 + g * 3) % 5 > 1 else 0.0 for k in range(32)]
    return look(s, "neon", word="neon", brick="power", on=on, thick=31, one=CYAN, two="#E0007A", three="#7A0060", four="#1A0022", bolt="#FFF36A", cut=0 if g < 5 else 90 * (g - 4), slant=.5, blade=0 if g not in (4, 5) else (40, 14)[g - 4], run=g,
                cam=(700 - 170 * g, 300, -1650), aim=(0, 0, -60), lens=1480)


def city(s, f):
    g = f - F(135)
    v = [dict(cam=(-720, 610, -1750), aim=(20, -40, 0), lens=1420), dict(cam=(-330 + 60 * (g - 5), 670, -560), aim=(40, -560, 300), lens=640, roll=.16), dict(cam=(950, 420, -2000), aim=(110, -10, 0), lens=1560, roll=-.05)][0 if g < 5 else 1 if g < 8 else 2]
    return look(s, "city", word="power", pane="poster:anton:POWER", one="#FFE23A", two="#FF2E9A", three=CYAN, four="#16002E", sky="#FF2E7E" if g < 8 else "#FF3A00", floor_=690, thick=420, dark=[0, 0, 0, .15, .15, .35, .45, .6, .8, .9, 1][min(g, 10)], run=g, storeys=46, rows=4 if g < 8 else 1, **v)


FIRE = dict(one="#C4000F", two="#FF5A00", three="#FFC800", four="#0C0004", five=CYAN)
BURN, THE, SERVER, SCREEN, FINISHED, GAVE, ANSWER, DELETE, EVERY = ("burn", "poster:bowlby:THE", "poster:anton:SERVER", "screen", "finished",
                                                                   "gave", "answer", "delete", "everything")


def burn(s, f):
    g = f - F(136)
    if g < 5:
        k = dict(word=BURN, cam=(-560 + 60 * g, 500, -1600), aim=(-20, -10, 0), lens=1330, tall=250 + 110 * g, hot=-.25 + .06 * g)
    elif g < 8:
        k = dict(word=BURN, cam=(1000, 640, -1000), aim=(100, -160, 0), lens=980, tall=900, hot=.02, roll=-.14)
    else:
        k = dict(word=THE, cam=(300, 200, -1500), aim=(0, 0, 0), lens=1500, tall=700, hot=.05, roll=.05)
    return look(s, "blaze", floor_=690, thick=380, run=g * .9, rage=1, rack=0, copies=0, blazing=.9 + .1 * g, **FIRE, **k)


def server(s, f):
    g = f - F(137)
    v = [dict(cam=(300, 100, -1650), aim=(50, 0, 0), lens=1540), dict(cam=(-1400, 500, -1000), aim=(-60, 0, 0), lens=1080, roll=.1), dict(cam=(700, 660, -900), aim=(60, -240, 0), lens=850, roll=-.1)][0 if g < 5 else 1 if g < 8 else 2]
    p = look(s, "blaze", word=SERVER, floor_=690, thick=420, run=9 + g * .9, rage=[0, .4, .6][0 if g < 5 else 1 if g < 8 else 2] + g * .03, tall=200 + 60 * g, hot=-.4 + .05 * g, rack=1, copies=3, blazing=.8 if g < 5 else 1.7, **FIRE, **v)
    return p


def screen(s, f):
    g = f - F(138)
    behind = look(s, "blaze", word=SERVER, floor_=690, thick=420, run=20 + g * .9, rage=.7, tall=700, hot=.2, rack=1, copies=0, blazing=1.0, **FIRE, cam=(300, 100, -1500), aim=(0, 0, 0), lens=1540)
    v = dict(cam=(-160, 130, -1700), aim=(0, 0, 0), lens=1580, roll=.03) if g < 6 else dict(cam=(620, 380, -1500), aim=(40, 0, 0), lens=1420, roll=-.08)
    return look(s, "pane", word=SCREEN, behind=behind, one=WHITE, two="#00D5FF", three="#0030A0", four="#000010", push=20 + 9 * g + (g > 5) * 40 * (g - 5), run=g, bend=260, sun=(-.6, -.7, -.6), hit=(330, 20), **v)


BLUE = "#1238FF"


def finished(s, f):
    g = f - F(139)
    b = beats(f)
    high = [80.0] * 32
    k = 0 if b < 140 else 1 if b < 140.5 else 2 if b < 141 else 3
    sun = [(-.8, -.5, -.6), (.9, -.45, -.62), (.2, 1, -.25), (-.7, -.7, -.35)][k]
    v = [dict(), dict(), dict(cam=(520 - 300 * (b - 140.5), 720, -1560), aim=(-10, 10, 0), lens=1560, roll=.11), dict(cam=(600, -300, -1300), aim=(0, 50, 0), lens=1250)][k]
    if b > 141.55:  # down the shaft that the stem of the D has left
        m = ((b - 141.55) / .4) ** 1.6
        v = dict(cam=(600 + 190 * m, -300 + 640 * m, -1300 + 1230 * m), aim=(790 * min(1, m * 2), 50 + 290 * min(1, m * 2), 600 * m), lens=1250, roll=-.5 * m)
    if k == 2:
        a = -2.2 + 1.05 * (b - 140.5) * 4
        sun = (cos(a), sin(a), -.42)
        high = [130.0 + 60 * (i % 3) for i in range(32)]
    if k == 3:
        for i in range(16): high[i] = 80 - 5000 * max(0, (b - 141) * 1.6 - ((i * 5) % 12) / 12) ** 1.5
    p = look(s, "plaster", word=FINISHED, high=high, one=WHITE, two=BLUE, three=RED, four="#4A0010", sun=sun, stage=float(k == 2), run=g * .5, **{**dict(cam=(0, 0, -1600), aim=(0, 0, 0), lens=1560), **v})
    if b < 140.2:
        pane = s.last("pane") if g else screen(s, f)
        s.keep("pane", pane)
        p = fly(s, p, pane, .05 + g * .075)
    return p


ROSE = "#FF2E8A"


def answer(s, f):
    g, b = f - F(142), beats(f) - 142
    ink = dict(word=GAVE, other=ANSWER, one=ROSE, two="#00B8FF", three="#FFF6EC", four="#0B0014", wall_="#FFE100", dusk="#FF9A00", run=g)
    if b < 1.48:
        a, r = {5: -96, 6: -116, 7: -148, 8: -172}.get(g, -90 if g < 5 else -180) * pi / 180, 5600
        return look(s, "twoway", cam=(r * cos(a), -260, r * sin(a)), aim=(0, 0, 0), lens=3500, room=1700, ground=760, slice={2: 110, 3: 30, 6: 160, 7: 420, 8: 120, 13: 110, 14: 30}.get(g, 0), corner=0, **ink)
    k = g - (F(143.48) - F(142))
    return look(s, "twoway", cam=(-9200, -2400, -9200), aim=(1500, 100, 1500), lens=4560, room=4500, ground=1500, slice=[0, 0, 0, 260, 900, 2600][min(k, 5)], corner=1, **ink)


def delete(s, f):
    b, g = beats(f) - 144, f - F(144)
    ink = dict(one=WHITE, two="#FF1A2E", three="#9A0018", four="#12000A", five="#FF1A2E", word=EVERY, tile=(2560, 1440), thick=300, run=g * .3)
    if b < 1:
        press = [1100, 300, 60, 60, 60, 200, 900, 2500][min(g, 7)]
        v = dict(cam=(-500, 900, -1700), aim=(0, 0, 0), lens=1500) if b < .5 else dict(cam=(0, 300, -1500), aim=(0, 0, 0), lens=1560)
        return look(s, "field", stamp=DELETE, wide=.055, sweep=-9999, press=press, solid=int(g < 7), turned=0, gone=-9999 if g < 2 else 0, tall=130, beatjump=g // 2, sun=(-.7, -.6, -.55), **ink, **v)
    g -= F(145) - F(144)
    if g < 5:
        v = dict(cam=(-420 + 90 * g, 520, -1650), aim=(0, 0, 0), lens=1580, roll=-.05, gone=20, tall=[50, 50, 80, 130, 190][g], sweep=-9999, beatjump=g // 2)
    else:
        v = dict(cam=(620, 900, -1350), aim=(60, 30, 0), lens=1400, roll=.1, gone=20 + 4 * (g - 5), tall=260, sweep=[-1100, -700, -250, 200, 640, 900][min(g - 5, 5)], beatjump=5)
    return look(s, "field", stamp=EVERY, wide=.045, press=0, solid=0, turned=1, sun=(.8, -.6, -.9 if g < 5 else -.5), **ink, **v)


PLAN = [(128, please), (129.5, somebody), (130.5, help_), (132, plug), (133.25, pullout), (134.24, neon), (135, city), (136, burn), (137, server), (138, screen), (139, finished), (142, answer), (144, delete)]
CUTS = [F(b) for b, _ in PLAN]


def draw(s, f):
    make = [m for b, m in PLAN if f >= F(b)][-1]
    return make(s, f)
