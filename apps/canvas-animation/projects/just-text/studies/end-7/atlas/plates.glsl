// Four plates on one sheet. push_: how far each is blown up; lit: how much light falls on it.
uniform sampler2D a, b, c, d; uniform vec4 push_, lit; uniform float gap;
vec4 picture(vec2 p) {
  int i = (p.x > 0. ? 1 : 0) + (p.y > 0. ? 2 : 0); vec2 m = vec2(p.x > 0. ? 640. : -640., p.y > 0. ? 360. : -360.), v = p - m, q = v * 2. / push_[i], h = abs(v) - vec2(640., 360.) + gap;
  vec3 o = i == 0 ? drawing(a, q) : i == 1 ? drawing(b, q) : i == 2 ? drawing(c, q) : drawing(d, q);
  return vec4(o * lit[i] * cover(max(h.x, h.y), px), 1.);
}
