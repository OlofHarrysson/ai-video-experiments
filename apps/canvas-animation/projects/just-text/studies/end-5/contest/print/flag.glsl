// A chequered flag in the wind; the letters are the same cloth with the squares swapped.
uniform sampler2D word; uniform float cell, wind, swap, lift, edge; uniform vec2 size, slide; uniform vec3 a, b, ia, ib, rim;
vec4 picture(vec2 p) {
  float f = px * 1.4, ph = p.x / 330. - beat * 5.;
  vec2 q = p + wind * vec2(.8 * cos(ph + p.y / 500.), sin(ph) + .45 * sin(ph * 1.7 + p.y / 400.));
  float d = sd(word, q / size) * min(size.x, size.y), h = 1. - exp(min(d, 0.) / 55.);
  vec2 g = (q + lift * h * normalize(q + .01) + slide + wind * .9 * vec2(sin(ph * 1.1), 0.)) / cell;
  vec2 w = max(fwidth(g), 1e-4), s = abs(fract(g * .5) - .5) * 2. - .5; s = clamp(s / w / 1. + .5, 0., 1.);
  float m = s.x * s.y + (1. - s.x) * (1. - s.y);
  if (max(w.x, w.y) > .6) m = .5;
  vec3 c = mix(mix(a, b, m), mix(ia, ib, mix(m, 1. - m, swap)), cover(d, f));
  c = mix(c, rim, cover(abs(d - edge * .5) - edge * .5, f) * step(.01, edge));
  return vec4(c, 1.);
}
