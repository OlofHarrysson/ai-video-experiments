// I'M as instruments on a drawing board: the legs of the compasses turn on their hinges and leave arcs; the board is ruled exactly, twice when it slips.
uniform sampler2D word; uniform vec4 word_ink_dummy; uniform sampler2D word_ink; uniform usampler2D word_cell;
uniform vec4 leg[4];       // hinge x, y, letter number, turn
uniform vec3 ground, rule, one, two, pencil; uniform float run, slip, arcs, reach, zoom, tilt; uniform vec2 at;
float ruled(vec2 p, float f) { return max(.55 * grid(p, 80., .7, f), grid(p, 320., 2.6, f)); }
vec4 picture(vec2 p) {
  vec3 c = ground; float f = px;
  c = mix(c, rule, ruled(p + vec2(run, 0), f));
  if (slip != 0.) c = mix(c, rule, ruled(turn(slip) * (p * (1. + abs(slip) * .6)), f));
  vec2 e = .5 * D - abs(p); float edge = min(e.x, e.y), along = e.x < e.y ? p.y : p.x + run;         // rulers all round the board
  float tick = abs(fract(along / 40. + .5) - .5) * 40., big = abs(fract(along / 200. + .5) - .5) * 200.;
  p = turn(-tilt) * (p - at) / zoom; f = px / zoom;
  for (int i = 0; i < 4; i++) {
    vec2 h = leg[i].xy, v = p - h; float r = length(v), a = atan(v.x, v.y);
    for (int k = 0; k < 4; k++) c = mix(c, pencil, cover(abs(r - reach * (1. - .22 * float(k))) - (k == 0 ? 5. : 2.), f) * step(abs(a), arcs));
    c = mix(c, pencil, cover(min(abs(v.x), abs(v.y)) - 1.5, f) * step(r, 330.));
  }
  float halo = 1e5, d1 = 1e5, d2 = 1e5; vec2 d = inks(word_ink, p).xy;
  int id = letter(word_cell, p); bool moving = false;
  for (int i = 0; i < 4; i++) if (id == int(leg[i].z)) moving = true;
  if (!moving) { d1 = d.x; d2 = d.y; }
  for (int i = 0; i < 4; i++) {
    vec2 q = leg[i].xy + turn(-leg[i].w) * (p - leg[i].xy);
    if (letter(word_cell, q) == int(leg[i].z)) { vec2 u = inks(word_ink, q).xy; d1 = min(d1, u.x); d2 = min(d2, u.y); }
  }
  halo = min(d1, d2);
  c = mix(c, ground, cover(halo - 13., f)); c = mix(c, one, cover(d1, f)); c = mix(c, two, cover(d2, f));
  if (edge < 74.) { c = mix(ground, one, step(edge, 68.) * 0. + max(cover(tick - 2., px) * step(edge, 34.), cover(big - 4., px) * step(edge, 62.))); }
  return vec4(c, 1.);
}
