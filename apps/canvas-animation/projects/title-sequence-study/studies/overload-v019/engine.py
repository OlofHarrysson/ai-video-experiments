"""Draw frames as stacks of layers on the GPU. Colours are mixed in linear light."""
from functools import lru_cache
from pathlib import Path
import json

import cv2
import moderngl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
SHAPES = HERE / "output-shapes"
FONTS = HERE.parents[1] / "fonts"
INKS = json.loads((HERE / "inks.json").read_text())
LOOKS = ["ink", "solid", "line", "rings", "stack", "hatch", "dots", "mosaic", "checker", "rays", "flat"]
TRIANGLE = "#version 410\nin vec2 p; void main() { gl_Position = vec4(p, 0, 1); }"
DEFAULTS = dict(
    pos=(0, 0), pivot=(0, 0), stretch=(1, 1), scale=1.0, rot=0.0, skew=0.0, alpha=1.0,
    slices=(0, 0, 0, 0), wave=(0, 1, 0, 0), bulge=(0, 0, 0, 1), twirl=(0, 0, 0, 0), tile=(0, 0, 0, 0),
    polar=(0, 0, 0, 0), crop=(-1e5, -1e5, 1e5, 1e5), clipBox=(0, 0, 1e5, 1e5), clipRot=0.0,
    maskMode=0, maskPlace=(0, 0, 1, 0), maskGrow=0.0, A=(0, 0, 0, 0), B=(0, 0, 0, 0),
    scroll=(0, 0), byCell=0, shift=0, cellBits=-1, tileColour=0, sliceColour=0)

POST = """#version 410
out vec4 o; uniform sampler2D big, glow; uniform vec2 size; uniform float seed, bloom, grain; uniform vec2 weave;
float h(uvec3 v) { v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; return float(v.x) / 4294967295.; }
void main() {
  vec2 uv = (gl_FragCoord.xy + weave) / size;
  vec3 c = texture(big, uv).rgb + bloom * texture(glow, uv).rgb;
  float n = h(uvec3(gl_FragCoord.xy, uint(seed))) + h(uvec3(gl_FragCoord.xy, uint(seed) + 9999u)) - 1.;
  c = mix(12.92 * c, 1.055 * pow(max(c, 0.), vec3(1. / 2.4)) - .055, step(.0031308, c));
  float l = dot(c, vec3(.299, .587, .114));
  o = vec4(clamp(c + n * grain * (.25 + .75 * smoothstep(0., .25, l)), 0., 1.), 1.);
}"""
ADD = """#version 410
out vec4 o; uniform sampler2D src; uniform float share; void main() { o = share * texelFetch(src, ivec2(gl_FragCoord.xy), 0); }"""
BLUR = """#version 410
out vec4 o; uniform sampler2D src; uniform vec2 dir; uniform vec2 size;
void main() { vec3 c = vec3(0.); float w = 0.;
  for (int i = -14; i <= 14; i++) { float g = exp(-.5 * pow(float(i) / 5.5, 2.)); c += g * texture(src, (gl_FragCoord.xy + dir * float(i)) / size).rgb; w += g; }
  o = vec4(c / w, 1.); }"""


@lru_cache(None)
def linear(hex_colour):
    """'#RRGGBB' or '#RRGGBBAA' to linear RGBA; None is transparent."""
    if hex_colour is None:
        return (0.0, 0.0, 0.0, 0.0)
    v = [int(hex_colour[i:i + 2], 16) / 255 for i in range(1, len(hex_colour), 2)]
    rgb = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v[:3]]
    return (*rgb, v[3] if len(v) > 3 else 1.0)


def typeset(spec):
    """Distance fields for "text:FONT:SIZE:WORDS", set on one line in the middle of the frame."""
    _, font, size, words = spec.split(":", 3)
    im = Image.new("L", (2560, 1440))
    ImageDraw.Draw(im).text((1280, 720), words, fill=255, anchor="mm", font=ImageFont.truetype(str(FONTS / font), int(size)))
    big = cv2.resize(np.asarray(im), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) > 127
    m = big.astype(np.uint8)
    d = np.where(big, 0.5 - cv2.distanceTransform(m, cv2.DIST_L2, 5), cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - 0.5) / 2
    d = cv2.resize(d, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA).astype(np.float32)
    return d, d[..., None].astype(np.float16), np.zeros(d.shape, np.uint8)


def melt(spec):
    """Distance fields for "melt:WORD:WORD:SHARE": the shape part of the way between two words, both 2400 wide.

    Averaging two distance fields gives a good shape but uneven distances, so the distances are measured again.
    """
    _, first, second, share = spec.split(":")
    fields = []
    for name in (first, second):
        a, b, c, e = json.loads((SHAPES / f"{name}.box").read_text())
        s = 2400 / (c - a)
        sil = np.load(SHAPES / f"{name}.npz")["sil"]
        x = (np.arange(2560, dtype=np.float32) - 1279.5) / s + (a + c) / 2
        y = (np.arange(1440, dtype=np.float32) - 719.5) / s + (b + e) / 2
        x, y = np.meshgrid(x, y)
        u, v = np.clip(x, -1279, 1279), np.clip(y, -719, 719)
        fields.append((cv2.remap(sil, u + 1279.5, v + 719.5, cv2.INTER_LINEAR) + np.hypot(x - u, y - v)) * s)
    inside = (fields[0] * (1 - float(share)) + fields[1] * float(share) < 0).astype(np.uint8)
    d = np.where(inside > 0, 0.5 - cv2.distanceTransform(inside, cv2.DIST_L2, cv2.DIST_MASK_PRECISE), cv2.distanceTransform(1 - inside, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) - 0.5)
    d = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 2.5)
    return d, d[..., None].astype(np.float16), np.zeros(d.shape, np.uint8)


def whole(spec):
    """Distance fields for "whole:WORD:LETTER": one letter on its own, where it stands in the word.

    Neighbours cut into the left side of a letter, so its right side is mirrored in the line through its two notches.
    """
    _, name, letter = spec.split(":")
    saved = np.load(SHAPES / f"{name}.npz")
    m = ((saved["sil"] < 0) & (saved["cell"] == int(letter))).astype(np.float32)
    rows, columns = np.where(m > 0)
    middle = range(columns.min() + 120, columns.max() - 120)
    head = max(middle, key=lambda x: np.argmax(m[:, x]))
    foot = max(middle, key=lambda x: np.argmax(m[::-1, x]))
    a = np.array([head, np.argmax(m[:, head])], np.float32)
    b = np.array([foot, 1439 - np.argmax(m[::-1, foot])], np.float32)
    n = np.array([b[1] - a[1], a[0] - b[0]]) / np.hypot(*(b - a))
    x, y = np.meshgrid(np.arange(2560, dtype=np.float32), np.arange(1440, dtype=np.float32))
    side = np.minimum((x - a[0]) * n[0] + (y - a[1]) * n[1], 0) * 2
    m = cv2.remap(m, x - side * n[0], y - side * n[1], cv2.INTER_LINEAR)
    inside = (cv2.GaussianBlur(m, (0, 0), 3) > 0.5).astype(np.uint8)
    d = np.where(inside > 0, 0.5 - cv2.distanceTransform(inside, cv2.DIST_L2, cv2.DIST_MASK_PRECISE), cv2.distanceTransform(1 - inside, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) - 0.5)
    d = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 1.5)
    return d, d[..., None].astype(np.float16), np.zeros(d.shape, np.uint8)


class Engine:
    def __init__(self, width=1920, height=1080, supersample=2):
        self.size, self.big = (width, height), (width * supersample, height * supersample)
        g = self.gl = moderngl.create_standalone_context(require=410)
        corners = g.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4"))
        self.program = g.program(vertex_shader=TRIANGLE, fragment_shader=(HERE / "looks.glsl").read_text())
        self.layer = g.simple_vertex_array(self.program, corners, "p")
        self.canvas = g.framebuffer([g.texture(self.big, 4, dtype="f2")])
        self.canvas.color_attachments[0].filter = (moderngl.LINEAR, moderngl.LINEAR)
        small = (width // 4, height // 4)
        self.halo = [g.framebuffer([g.texture(small, 4, dtype="f2")]) for _ in range(2)]
        self.exposure = g.framebuffer([g.texture(self.big, 4, dtype="f2")])
        self.add = g.program(vertex_shader=TRIANGLE, fragment_shader=ADD)
        self.add_pass = g.simple_vertex_array(self.add, corners, "p")
        for t in [self.canvas, self.exposure] + self.halo:
            t.color_attachments[0].repeat_x = t.color_attachments[0].repeat_y = False
        self.blur = g.program(vertex_shader=TRIANGLE, fragment_shader=BLUR)
        self.blur_pass = g.simple_vertex_array(self.blur, corners, "p")
        self.post = g.program(vertex_shader=TRIANGLE, fragment_shader=POST)
        self.post_pass = g.simple_vertex_array(self.post, corners, "p")
        self.out = g.framebuffer([g.texture(self.size, 4)])
        self.blank = g.texture((1, 1), 1, np.array([1e4], "f4").tobytes(), dtype="f4")
        self.loaded = {}

    def shape(self, name):
        if name not in self.loaded:
            if len(self.loaded) >= 44:
                for t in self.loaded.pop(next(iter(self.loaded))):
                    if t is not None:
                        t.release()
            make = {"text": typeset, "melt": melt, "whole": whole}.get(name.split(":")[0])
            sil, ink, cell = make(name) if make else np.load(SHAPES / f"{name}.npz").values()
            h, w, n = ink.shape
            pad = np.zeros((h, w, 8), np.float16)
            pad[..., :n] = ink
            tex = [self.gl.texture((w, h), 1, sil.tobytes(), dtype="f4"),
                   self.gl.texture((w, h), 4, pad[..., :4].tobytes(), dtype="f2"),
                   self.gl.texture((w, h), 4, pad[..., 4:].tobytes(), dtype="f2") if n > 4 else None,
                   self.gl.texture((w, h), 1, np.ascontiguousarray(cell).tobytes(), dtype="u1")]
            for t in tex[:3]:
                if t is not None:
                    t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR, moderngl.LINEAR), False, False
            tex[3].filter = (moderngl.NEAREST, moderngl.NEAREST)
            self.loaded[name] = tex
        self.loaded[name] = self.loaded.pop(name)
        return self.loaded[name]

    def set(self, name, value):
        if name in self.program:
            self.program[name].value = value

    def draw(self, d):
        d = dict(d)
        name, look = d.pop("design", None), d.pop("look", "ink")
        mask = d.pop("mask", None)
        colours = d.pop("colours", None)
        grow, stroke = d.pop("grow", ()), d.pop("stroke", ())
        tex = self.shape(name) if name else [self.blank, self.blank, None, None]
        config = INKS.get(name, {"inks": ["#FFFFFF"]}) if name else {"inks": []}
        inks = config["inks"]
        if colours is None:
            colours = inks or ["#FFFFFF"]
        for i, t in enumerate(tex):
            (t or self.blank).use(i)
        (self.shape(mask)[0] if mask else self.blank).use(4)
        for i, u in enumerate(["T_sil", "T_ink0", "T_ink1", "T_cell", "T_mask"]):
            self.set(u, i)
        self.set("res", self.big)
        self.set("look", LOOKS.index(look))
        self.set("inks", len(inks))
        self.set("fine", int(config.get("fine", False)))
        self.set("ncol", len(colours))
        self.set("col", [linear(c) for c in colours] + [(0.0,) * 4] * (8 - len(colours)))
        self.set("grow", [float(x) for x in grow] + [0.0] * (6 - len(grow)))
        self.set("stroke", [float(x) for x in stroke] + [0.0] * (6 - len(stroke)))
        if mask:
            d.setdefault("maskMode", 1)
        unknown = set(d) - set(DEFAULTS)
        assert not unknown, f"unknown layer settings {unknown}"
        for k, v in {**DEFAULTS, **d}.items():
            self.set(k, tuple(float(x) for x in v) if isinstance(v, tuple) else v)
        x, y, w, h = d.get("clipBox", (0, 0, 1e5, 1e5))
        if not d.get("clipRot"):  # skip everything outside the box
            px = self.big[0] / 2560
            left, top = (max(0, int((c - r + half) * px) - 1) for c, r, half in ((x, w, 1280), (y, h, 720)))
            right, foot = (min(size, int((c + r + half) * px) + 2) for c, r, half, size in ((x, w, 1280, self.big[0]), (y, h, 720, self.big[1])))
            self.canvas.scissor = (left, top, max(0, right - left), max(0, foot - top))
        self.layer.render()
        self.canvas.scissor = None

    def expose(self, layers):
        self.canvas.use()
        self.gl.clear(0, 0, 0, 1)
        self.gl.enable(moderngl.BLEND)
        self.gl.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        for d in layers:
            self.draw(d)
        self.gl.disable(moderngl.BLEND)

    def frame(self, layers, seed=0, bloom=0.045, grain=0.035, weave=(0.0, 0.0)):
        """Draw one frame. A tuple of layer stacks is one frame exposed over several moments, which is motion blur."""
        g, picture = self.gl, self.canvas
        if isinstance(layers, tuple):
            picture = self.exposure
            picture.clear(0, 0, 0, 0)
            for moment in layers:
                self.expose(moment)
                picture.use()
                self.canvas.color_attachments[0].use(0)
                self.add["src"].value, self.add["share"].value = 0, 1 / len(layers)
                g.enable(moderngl.BLEND)
                g.blend_func = moderngl.ONE, moderngl.ONE
                self.add_pass.render()
                g.disable(moderngl.BLEND)
        else:
            self.expose(layers)
        src, small = picture.color_attachments[0], self.halo[0].size
        for fb, direction in zip(self.halo, ((1, 0), (0, 1))):
            fb.use()
            src.use(0)
            self.blur["src"].value, self.blur["dir"].value, self.blur["size"].value = 0, direction, small
            self.blur_pass.render()
            src = fb.color_attachments[0]
        self.out.use()
        picture.color_attachments[0].use(0)
        src.use(1)
        for k, v in dict(big=0, glow=1, size=self.size, seed=float(seed), bloom=bloom, grain=grain, weave=weave).items():
            self.post[k].value = v
        self.post_pass.render()
        return np.frombuffer(self.out.read(components=3), np.uint8).reshape(self.size[1], self.size[0], 3)
