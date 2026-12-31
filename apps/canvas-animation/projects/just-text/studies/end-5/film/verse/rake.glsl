// Everything rushes, the word does not: raked lines that part around the letters and tear past them.
uniform sampler2D word, word_ink; uniform float gap, run, reach, wild, hatch_; uniform vec2 size, at; uniform vec3 one, two, face, dash, cut;
vec4 picture(vec2 p) {
  vec2 q = (p - at) / size; float k = min(size.x, size.y), d = sd(word, q) * k;
  vec2 u = p + wild * (vec2(noise(p / 420. + vec2(-run * .5, 0.)), noise(p / 380. + vec2(-run * .6, 9.))) - .5);
  float side = sign(p.y - at.y), y = u.y + side * reach * exp(-max(d, 0.) / (reach * .8));
  float t = y / gap; float w = foot(t), id = floor(t);
  float len = 500. + 900. * hash1(id), s = (p.x / len - run * (1.1 + 1.6 * hash1(id + 5.))) + hash1(id + 9.);
  vec3 on = hash(vec2(floor(s), id)) < .16 ? dash : two;
  float thick = .5 + .22 * sin(s * TAU);
  vec3 c = mix(one, on, stripe(t, thick, w));
  c = lay(c, one, cover(d - 22., px));
  c = lay(c, face, cover(d, px));
  if (hatch_ > 0.) c = lay(c, cut, cover(d + 10., px) * stripe(-(d + 10.) / 40., hatch_, px * 1.3 / 40.));
  return vec4(c, 1.);
}
