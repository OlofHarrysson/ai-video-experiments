"""Simulations for stage.py: pictures of a fixed size, so a liquid behaves the same at sheet size and at 1080, and crisp re-inking.

    lab = Lab(s)              once per frame; it forgets everything at a cut
    lab.sim("name", (w, h), "shader", steps=1, **values)   run a shader on its own last result (uniform `last`), keep it, return it
    lab.shader("name", **values)                           s.shader, with common.glsl in front
"""
from pathlib import Path

import moderngl

import stage
from engine import TRIANGLE
import numpy as np

HERE = Path(__file__).resolve().parent


class Lab:
    def __init__(self, s):
        self.s = s
        self.state, self.pool, self.f = {}, {}, -9

    def at(self, f, starts):
        if f in starts:
            for p in self.state.values():
                self.pool.setdefault(p.size, []).append(p)
            self.state = {}
        return self

    def ready(self, name):
        s = self.s
        if name not in s.programs:
            path = next(p for p in (HERE / f"{name}.glsl", stage.HERE / "glsl" / f"{name}.glsl") if p.exists())
            code = "\n".join([(stage.HERE / "glsl/stage.glsl").read_text(), (HERE / "common.glsl").read_text(), "#line 1", path.read_text(),
                              "void main() { stage_out = picture(gl_FragCoord.xy * px - .5 * D); }\n"])
            p = s.gl.program(vertex_shader=TRIANGLE, fragment_shader=code)
            corners = s.gl.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4"))
            s.programs[name] = p, s.gl.simple_vertex_array(p, corners, "p")

    def used(self, name, values):
        """Leave out what the compiler threw away."""
        known = set(self.s.programs[name][0])
        return {k: v for k, v in values.items() if k in known or f"{k}_ink" in known}

    def shader(self, name, **values):
        self.ready(name)
        return self.s.shader(name, **self.used(name, values))

    def _buffer(self, size):
        if self.pool.get(size):
            p = self.pool[size].pop()
        else:
            t = self.s.gl.texture(size, 4, dtype="f4")
            t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR, moderngl.LINEAR), False, False
            p = stage.Picture(self.s.gl.framebuffer([t]))
            p.size = size
        p.buffer.use()
        p.buffer.clear(0, 0, 0, 0)
        return p

    def sim(self, name, grid, shader, steps=1, **values):
        self.ready(shader)
        s, keep_big, keep_buffer = self.s, self.s.big, self.s.buffer
        for _ in range(steps):
            old = self.state.get(name) or self._buffer(grid)
            new = self._buffer(grid)
            s.big, s.buffer = grid, lambda *_: new.buffer
            try:
                known = set(s.programs[shader][0])
                s.shader(shader, **self.used(shader, values), **({"last": old} if "last" in known else {}))
            finally:
                s.big, s.buffer = keep_big, keep_buffer
            self.pool.setdefault(grid, []).append(old)
            self.state[name] = new
        return self.state[name]
