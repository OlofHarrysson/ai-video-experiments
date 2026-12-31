// A round dot grows eight straight edges and is a stop sign. round_ 1 is a dot, 0 the sign.
uniform sampler2D word; uniform vec4 word_box; uniform float r, round_, rim, letters, turn_; uniform vec2 at; uniform vec3 ground, red, edge, face;
vec4 picture(vec2 p) {
  vec2 q = turn(turn_) * (p - at); float d = mix(oct(q), length(q), round_) - r; vec3 o = ground;
  o = lay(o, edge, cover(d, px) * step(.5, rim)); o = lay(o, red, cover(d + rim, px));
  if (letters > 0.) o = lay(o, face, cover(max(fitd(word, word_box, q, vec2(0.), vec2(.90, .43) * r * letters), d + rim), px * 1.2));
  return vec4(o, 1.);
}
