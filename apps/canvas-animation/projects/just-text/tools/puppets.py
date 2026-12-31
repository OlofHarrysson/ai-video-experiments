"""Letters that act. They are cut out of a drawing, and then each of them goes its own way: jumps, leans, bends, is squashed, dragged behind by its own speed, or turns
over in space with a thickness of its own.

    cast = s.actors("fall", "b")            the separate blue shapes of output-plates/fall.png from left to right, each an Actor with .box .mid .foot .head .size
        join=[(0, 1)]                       shapes that belong together (numbers in that order); rows=2: count them line by line; least: smaller specks (in pixels) are left out
        cut=[outline, box, ...]             instead of separate shapes: everything in these inks inside an outline [(x, y), ...] or a box (left, top, right, bottom)
        beyond=400                          a shape that is cut off by the edge of the drawing goes on for so many pixels
    s.press("fall~", inks, ...)             the drawing without what was cut out of it; what was behind is filled with the colour next to it
    s.play(ground, [(cast[0], inks, dict(at=(40, 0), rot=.2)), ...], eye=dict(zoom=1.1))
                                            lays them on a Picture (or None) in this order; eye moves all of them like the at, pivot, zoom and rot of s.press

A pose is worked out in this order, round pivot ("mid", "foot", "head" or a place in the drawing):
    warp    a function that gets places (n, 2) in the drawing and returns where they go
    drag    (x, y): what is at the back lags behind by this much
    zoom    1.1 or (1.2, .8);  lean: the top goes so far to the right for each pixel of height;  bend: the body is bent through this angle from foot to head
    rot     clockwise;  flip (round x, round y): turned over in space;  at (x, y);  z: how far away from us
    deep    how thick it is, and side the ink of its sides

act(n, {0: pose, 3: pose, ...}, smear=.5) is the pose between key poses at frame n; what a pose leaves out is at rest, and smear drags it by that share of its speed.
"""
import cv2
import moderngl
import numpy as np

import shapes
from engine import linear

FOCUS = 2600.0
INKS = np.array([(0, 0, 0), (255, 255, 255), (255, 0, 0), (0, 255, 0), (0, 0, 255)], np.float32)
REST = dict(at=(0.0, 0.0), zoom=(1.0, 1.0), rot=0.0, lean=0.0, bend=0.0, flip=(0.0, 0.0), drag=(0.0, 0.0), z=0.0, deep=0.0)

V = """#version 410
in vec3 p; in vec2 t; uniform vec3 push; out vec2 uv;
void main() { vec3 q = p + push; uv = t; gl_Position = vec4(q.x / 1280., q.y / 720., 0., 1. + q.z / %.1f); }""" % FOCUS
F = """#version 410
in vec2 uv; out vec4 o; uniform sampler2D src; uniform vec3 ink[5]; uniform float see[5]; uniform vec4 all_;
void main() {
  vec4 c = texture(src, uv); vec2 q = uv * vec2(textureSize(src, 0));
  float size = max(length(dFdx(q)), length(dFdy(q))), sharp = clamp(1.2 / max(size, 1e-4), 1., 24.);
  float a = clamp((c.a - .5) * sharp + .5, 0., 1.);
  if (a <= 0.) discard;
  if (all_.a > 0.) { o = vec4(all_.rgb * a, a); return; }
  float w = min(c.r, min(c.g, c.b)); vec3 s = c.rgb - w; float k = 1. - w - s.r - s.g - s.b;
  float part[5] = float[5](k, w, s.r, s.g, s.b); vec3 sum = vec3(0.); float n = 0., shown = 0.;
  for (int i = 0; i < 5; i++) { float v = clamp((part[i] - .5) * sharp + .5, 0., 1.); n += v; v *= 1. - see[i]; sum += ink[i] * v; shown += v; }
  a *= shown / max(n, 1e-3); o = vec4(sum / max(shown, 1e-3) * a, a);
}"""


class Actor:
    def __init__(self, box, texture):
        self.box, self.texture = box, texture
        l, t, r, b = box
        self.mid, self.foot, self.head, self.size = ((l + r) / 2, (t + b) / 2), ((l + r) / 2, b), ((l + r) / 2, t), (r - l, b - t)

    def place(self, warp=None, drag=(0, 0), zoom=1.0, lean=0.0, bend=0.0, rot=0.0, flip=(0, 0), at=(0, 0), z=0.0, pivot="mid", points=None, **_):
        """Where places of the drawing go: (n, 3), and the direction away from us of its flat side."""
        l, t, r, b = self.box
        q = self.net if points is None else np.asarray(points, float)
        q = q if warp is None else np.asarray(warp(q.copy()), float)
        px, py = getattr(self, pivot) if isinstance(pivot, str) else pivot
        v = q - (px, py)
        far = np.hypot(*drag)
        if far > 1e-6:
            way = np.array(drag) / far
            along, whole = v @ way, np.array([(x - px, y - py) for x in (l, r) for y in (t, b)]) @ way
            v = v - np.outer((whole.max() - along) / max(np.ptp(whole), 1), drag)
        v = v * (zoom if isinstance(zoom, tuple) else (zoom, zoom))
        x, up = v[:, 0] - lean * v[:, 1], -v[:, 1]
        if abs(bend) > 1e-6:
            tall = (b - t) * (zoom[1] if isinstance(zoom, tuple) else zoom)
            a = bend * up / tall
            x, up = tall / bend * (1 - np.cos(a)) + x * np.cos(a), tall / bend * np.sin(a) - x * np.sin(a)
        c, s = np.cos(rot), np.sin(rot)
        x, y, w = c * x + s * up, s * x - c * up, np.zeros(len(x))
        away = np.array([0.0, 0.0, 1.0])
        for angle, one, two in ((flip[0], 1, 2), (flip[1], 0, 2)):
            if angle:
                p, (c, s) = np.stack([x, y, w], 1), (np.cos(angle), np.sin(angle))
                for k in (p, away[None]):
                    k[:, one], k[:, two] = c * k[:, one] + s * k[:, two], -s * k[:, one] + c * k[:, two]
                x, y, w = p.T
        return np.stack([x + px + at[0], y + py + at[1], w + z], 1), away


def act(n, keys, smear=0.0, **always):
    """The pose between key poses {frame: pose} at frame n."""
    def value(m):
        frames = sorted(keys)
        m = min(max(m, frames[0]), frames[-1])
        a = max(k for k in frames if k <= m)
        b = min(k for k in frames if k >= m)
        u = (m - a) / (b - a) if b > a else 0.0
        out = {}
        for k in {*keys[a], *keys[b]}:
            one, two = (keys[i].get(k, REST.get(k)) for i in (a, b))
            if k not in REST:
                out[k] = one if one is not None else two
                continue
            one, two = (tuple(v) if isinstance(v, (tuple, list)) else (v, v) if isinstance(REST[k], tuple) else v for v in (one, two))
            out[k] = tuple(p + (q - p) * u for p, q in zip(one, two)) if isinstance(one, tuple) else one + (two - one) * u
        return out
    now = value(n)
    if smear and n > min(keys):
        x, y = now.get("at", (0, 0))
        p, q = value(n - 1).get("at", (0, 0))
        now["drag"] = tuple(a + smear * b for a, b in zip(now.get("drag", (0, 0)), (x - p, y - q)))
    return {**always, **now}


class Puppets:
    """What the stage can do with them."""

    def _plate(self, name):
        x = cv2.cvtColor(cv2.imread(str(self.here / f"output-plates/{name}.png")), cv2.COLOR_BGR2RGB)
        near = np.stack([((x.astype(np.float32) - c) ** 2).sum(-1) for c in INKS], -1).argmin(-1)
        return near.astype(np.uint8)

    def _sprite(self, near, mask, shift, by):
        ys, xs = np.where(mask)
        l, r, t, b = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        pad = 8
        m = cv2.copyMakeBorder(mask[t:b, l:r].astype(np.uint8), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        c = cv2.copyMakeBorder(near[t:b, l:r], pad, pad, pad, pad, cv2.BORDER_REPLICATE)
        _, lab = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        look = np.zeros(lab.max() + 1, np.uint8)
        look[lab[m > 0]] = c[m > 0]
        rgba = np.dstack([INKS[look[lab]] / 255, m.astype(np.float32)])
        rgba = cv2.GaussianBlur(rgba, (0, 0), 0.9)
        tex = self.gl.texture((rgba.shape[1], rgba.shape[0]), 4, rgba.astype(np.float16).tobytes(), dtype="f2")
        tex.build_mipmaps()
        tex.filter, tex.repeat_x, tex.repeat_y = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR), False, False
        box = (l - shift - by[0], t - shift - by[1], r - shift - by[0], b - shift - by[1])
        a = Actor(tuple(map(float, box)), tex)
        nx, ny = (int(np.clip(v / 50, 4, 40)) for v in a.size)
        u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1))
        a.net = np.stack([box[0] - pad + u.ravel() * (r - l + 2 * pad), box[1] - pad + v.ravel() * (b - t + 2 * pad)], 1)
        a.uv = np.stack([u.ravel(), v.ravel()], 1)
        i = np.arange((nx + 1) * ny).reshape(ny, nx + 1)[:, :-1].ravel()
        a.faces = np.stack([i, i + 1, i + nx + 1, i + 1, i + nx + 2, i + nx + 1], 1).ravel().astype("i4")
        return a

    def actors(self, name, inks="k", join=(), rows=1, least=1500, cut=None, beyond=0):
        key = ("actors", name, inks, str(join), rows, least, str(cut), beyond)
        if key in self.images:
            return self.images[key]
        near = cv2.copyMakeBorder(self._plate(name), beyond, beyond, beyond, beyond, cv2.BORDER_REPLICATE)
        mine = np.isin(near, ["kwrgb".index(c) for c in inks])
        if cut is None:
            n, lab, stat, mid = cv2.connectedComponentsWithStats(mine.astype(np.uint8), connectivity=8)
            big = [k for k in range(1, n) if stat[k][4] >= least]
            order = sorted(big, key=lambda k: (int((mid[k][1] - beyond) * rows / 1440), mid[k][0]))
            groups = [list(g) for g in join] + [[i] for i in range(len(order)) if not any(i in g for g in join)]
            masks = [np.isin(lab, [order[i] for i in g]) for g in sorted(groups, key=min)]
        else:
            masks, taken = [], np.zeros(near.shape, bool)
            for c in cut:
                c = [(c[0], c[1]), (c[2], c[1]), (c[2], c[3]), (c[0], c[3])] if isinstance(c[0], (int, float)) else c
                m = np.zeros(near.shape, np.uint8)
                cv2.fillPoly(m, [np.round(np.array(c) + (1280 + beyond, 720 + beyond)).astype(np.int32)], 1)
                masks.append((m > 0) & mine & ~taken)
                taken |= m > 0
        cast = [self._sprite(near, m, beyond, (1280, 720)) for m in masks]
        gone = np.any(masks, 0)[beyond:beyond + 1440, beyond:beyond + 2560] if beyond else np.any(masks, 0)
        gone = cv2.dilate(gone.astype(np.uint8), np.ones((5, 5), np.uint8))
        plate = near[beyond:beyond + 1440, beyond:beyond + 2560] if beyond else near
        _, lab = cv2.distanceTransformWithLabels(gone, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        look = np.zeros(lab.max() + 1, np.uint8)
        look[lab[gone == 0]] = plate[gone == 0]
        self.still(self.here / f"output-plates/{name}~.png", INKS[look[lab]] / 255)
        self.images[key] = cast
        return cast

    def play(self, ground, parts, eye=None):
        """parts: (actor, inks, pose), from back to front. inks: five as for s.press, or one for all of it."""
        if "puppets" not in self.programs:
            self.programs["puppets"] = self.gl.program(vertex_shader=V, fragment_shader=F)
        prog, b = self.programs["puppets"], self.buffer()
        if ground is not None:
            self._lay(b, [ground], 1.0)
        b.use()
        self.gl.enable(moderngl.BLEND)
        self.gl.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        for actor, inks, pose in parts:
            p, away = actor.place(**pose)
            if eye:
                c, s = np.cos(eye.get("rot", 0)), np.sin(eye.get("rot", 0))
                z = eye.get("zoom", 1.0)
                zx, zy = z if isinstance(z, tuple) else (z, z)
                (ox, oy), (ax, ay) = eye.get("pivot", (0, 0)), eye.get("at", (0, 0))
                x, y = (p[:, 0] - ox) * zx, (p[:, 1] - oy) * zy
                p[:, 0], p[:, 1] = c * x - s * y + ox + ax, s * x + c * y + oy + ay
            data = np.hstack([p, actor.uv]).astype("f4")
            vbo, ibo = self.gl.buffer(data.tobytes()), self.gl.buffer(actor.faces.tobytes())
            vao = self.gl.vertex_array(prog, [(vbo, "3f 2f", "p", "t")], ibo)
            actor.texture.use(0)
            prog["src"].value = 0
            flat = [inks] * 5 if isinstance(inks, str) else inks
            prog["ink"].value = [linear(c or "#000000")[:3] for c in flat]
            prog["see"].value = [float(c is None) for c in flat]
            deep = pose.get("deep", 0)
            if deep:
                prog["all_"].value = (*linear(pose["side"])[:3], 1.0)
                n = int(np.clip(deep / 3, 6, 90))
                for i in range(n, 0, -1):
                    prog["push"].value = tuple(map(float, away * deep * i / n))
                    vao.render(moderngl.TRIANGLES)
            prog["all_"].value, prog["push"].value = (0, 0, 0, 0), (0, 0, 0)
            vao.render(moderngl.TRIANGLES)
            vao.release(); vbo.release(); ibo.release()
        self.gl.disable(moderngl.BLEND)
        return self.picture(b)
