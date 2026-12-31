// The word pulled apart into columns that go up and down on their own, like something typing itself.
uniform sampler2D word, word_ink; uniform usampler2D word_cell; uniform vec4 at[8]; uniform float high[8]; uniform vec3 one, two, face, mark;
vec4 picture(vec2 p) {
  float w = 320., i = clamp(floor((p.x + 1280.) / w), 0., 7.); int k = int(i); vec4 b = at[k];
  float x = p.x + 1280. - (i + .5) * w, m = mod(i, 2.) * 2. - 1., top = mix(-690., 690. - 2. * high[k], step(0., m)), y = (p.y - top) / (2. * high[k]);
  vec2 z = vec2((b.z - b.x) / (w - 34.), (b.w - b.y) / (2. * high[k])); vec2 q = vec2(mix(b.x, b.z, .5) + x * z.x, b.y + y * (b.w - b.y));
  bool in_ = (k == 7 || letter(word_cell, q) == k) && y > -.04 && y < 1.04 && abs(x) < w * .5;
  float s = min(z.x, z.y); vec2 n = slope(word, q); vec4 e = pair(word_ink, q); float d = (k == 7 ? e.g : e.r) / max(length(n * z), .2);
  vec3 c = mix(one, two, step(0., m));
  float rest = m > 0. ? top - 22. - p.y : p.y - (top + 2. * high[k] + 22.);                       // the free end of the column is striped
  if (rest > 0.) c = mix(c, one == c ? two : one, stripe(rest / 46., .5, px / 46.));
  if (in_) c = lay(c, k == 7 ? mark : face, cover(d, px));
  return vec4(c, 1.);
}
