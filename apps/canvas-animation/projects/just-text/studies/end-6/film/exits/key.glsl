// A fat key. high: how far its top stands above the board.
uniform sampler2D word; uniform vec4 word_box; uniform float high; uniform vec3 ground, hole_, side, top_, face;
vec4 picture(vec2 p) {
  vec2 c = vec2(0., 90.); vec3 o = ground;
  o = lay(o, hole_, cover(roundd(p - c - vec2(0., 40.), vec2(1130., 560.), 130.), px));
  float s = roundd(p - c - vec2(0., -.5 * high), vec2(1090., 510. + .5 * high), 120.); o = lay(o, side, cover(s, px));
  vec2 q = p - c + vec2(0., high + 34.); o = lay(o, top_, cover(roundd(q, vec2(985., 430.), 90.), px));
  o = lay(o, face, cover(fitd(word, word_box, q, vec2(0.), vec2(850., 330.)), px * 1.2));
  return vec4(o, 1.);
}
