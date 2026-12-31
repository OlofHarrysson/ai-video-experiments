// A switch. The full stop is its knob, and the O of the word that is printed on it.
uniform sampler2D word; uniform vec4 word_box; uniform vec2 at, size; uniform vec4 pill; uniform vec3 ground, rim, track, face;  // pill: x, y, half length, half height
vec4 picture(vec2 p) {
  vec2 h = pill.zw; vec3 o = ground;
  o = lay(o, rim, cover(roundd(p - pill.xy, h + 34., h.y + 34.), px));
  float in_ = roundd(p - pill.xy, h, h.y); o = lay(o, track, cover(in_, px));
  o = lay(o, face, cover(max(fitd(word, word_box, p, at, size), in_), px * 1.2));
  return vec4(o, 1.);
}
