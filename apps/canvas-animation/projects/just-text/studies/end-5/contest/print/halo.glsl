// Circles of the word around the word: rings of lettering that turn against each other, thinner towards the middle.
uniform sampler2D word, centre; uniform vec4 word_box; uniform float times, turnby, zoom, rows, csize, cringe, run; uniform vec2 eye; uniform vec3 a, b, c1, c2, face;
vec4 picture(vec2 p) {
  vec2 v = p - eye; float r = max(length(v), 1.), an = atan(v.y, v.x), f = px * 1.4;
  float l = log(r / 200.) / rows + zoom, row = floor(l), y = fract(l) - .5, sgn = mod(row, 2.) * 2. - 1.;
  float u = an / TAU * times + turnby * sgn + row * .37, x = fract(u) - .5;
  vec2 bs = word_box.zw - word_box.xy, bm = .5 * (word_box.xy + word_box.zw);
  vec2 q = bm + vec2(x * bs.x * 1.06, y * bs.y * 1.13);
  float k = TAU * r / times / (bs.x * 1.06), d = sd(word, q) * min(k, rows * r / (bs.y * 1.13));
  bool odd = mod(row, 2.) > .5; vec3 g = odd ? a : c1, h = odd ? b : c2;
  vec3 c = mix(g, h, cover(d, f));
  float e = sd(centre, v / csize) * csize;
  if (e < cringe) { float t = e / 30. - run, bb = clamp(min(fract(t), .5 - fract(t)) / min(1., f / 30.) + .5, 0., 1.); c = mix(c, mix(a, c2, bb), cover(e - cringe, f)); c = mix(c, face, cover(e, f)); }
  return vec4(c, 1.);
}
