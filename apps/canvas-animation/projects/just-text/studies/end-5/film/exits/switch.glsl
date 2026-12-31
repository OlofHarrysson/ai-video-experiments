// OFF as switches that flip back. cells: how many across and down; flip per cell from its number and `tick`.
uniform sampler2D ff, o; uniform vec4 ff_box, o_box; uniform vec2 cells; uniform float tick, knob, seed;
vec4 picture(vec2 p) {
  vec2 s = vec2(2560, 1440) / cells, id = floor((p + D * .5) / s), q = p + D * .5 - (id + .5) * s; float f = px * 1.2;
  float k = cells.x > 1. ? (hash(id + seed + floor(tick)) > .5 ? 1. : 0.) : knob;       // 0: off, 1: back on
  vec2 h = s * .5 - 24. / sqrt(cells.x); float r = h.y, pill = roundd(q, h, r);
  bool odd = mod(id.x + id.y, 2.) > .5;
  vec3 g = odd ? K : R, body = k > .5 ? W : K, ink = k > .5 ? R : W; if (odd && k < .5) body = R;
  vec3 c = mix(g, K, cover(pill - 14. / cells.x - 4., f)); c = mix(c, body, cover(pill, f));
  float x = mix(-h.x + r, h.x - r, k); vec2 u = q - vec2(x, 0);
  float d = length(u);
  vec2 room = vec2(h.x - r - 30. / cells.x, r * .70); float side = k > .5 ? -1. : 1.;
  c = mix(c, ink, cover(max(fitd(ff, ff_box, vec2(q.x, q.y), vec2(side * r * .84, 0), room * vec2(.94, 1.)), pill + 6.), f));
  c = mix(c, body, cover(d - r * .96, f)); c = mix(c, k > .5 ? K : W, cover(abs(d - r * .62) - r * .25, f));
  return vec4(c, 1.);
}
