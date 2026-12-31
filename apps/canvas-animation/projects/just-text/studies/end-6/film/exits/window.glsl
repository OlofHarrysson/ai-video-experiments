// A window; the full stop is its close button and stays where it is. a: left, top, right, bottom.
uniform sampler2D word, word_ink; uniform vec4 word_box, a; uniform float bar; uniform vec3 ground, frame_, title, paper, one, two;
vec4 picture(vec2 p) {
  vec2 m = .5 * (a.xy + a.zw), h = .5 * (a.zw - a.xy); vec3 o = ground;
  o = lay(o, frame_, cover(roundd(p - m - vec2(26., 34.), h + 14., 60.), px));
  o = lay(o, frame_, cover(roundd(p - m, h + 14., 60.), px));
  float in_ = roundd(p - m, h, 46.); o = lay(o, paper, cover(in_, px)); o = lay(o, title, cover(max(in_, p.y - a.y - bar), px));
  vec2 c = vec2(m.x, .5 * (a.y + bar + a.w)), z = vec2(h.x - 70., .5 * (a.w - a.y - bar) - 60.);
  if (z.y > 6. && z.x > 6.) { vec4 k = fiti(word_ink, word_box, p, c, z); float f = px * max(1280. / z.x, 1.); o = lay(lay(o, one, cover(max(k.x, in_), f)), two, cover(max(k.y, in_), f)); }
  return vec4(o, 1.);
}
