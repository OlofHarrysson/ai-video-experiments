// A fat key on a spring. sunk: how far it is pressed into the board; cap: x, y, turn and size of the key once it has come off; loose: 1 then; spring: its height and how far it sways.
uniform sampler2D word; uniform vec4 word_box; uniform float sunk, loose; uniform vec4 cap; uniform vec2 spring; uniform vec3 ground, hole_, side, top_, face;
vec4 picture(vec2 p) {
  vec2 c = vec2(0., 110.); vec3 o = lay(ground, hole_, cover(roundd(p - c - vec2(0., 40.), vec2(1110., 540.), 130.), px));
  if (loose > .5) {
    o = lay(o, side, cover(roundd(p - c - vec2(0., 250.), vec2(560., 190.), 110.), px)); o = lay(o, hole_, cover(length((p - c - vec2(0., 225.)) / vec2(430., 128.)) * 128. - 128., px));
    for (int i = 0; i < 7; i++) {                                         // the coils, from the foot up
      float t = float(i) / 6.; vec2 v = p - c - vec2(spring.y * t * t, 225. - spring.x * t), e = v / vec2(330., 88.); float l = length(e);
      float d = abs(l - 1.) * l / max(length(e / vec2(330., 88.)), 1e-5) - 30.; float front = step(0., v.y);
      o = lay(o, hole_, cover(d - 15., px)); o = lay(o, mix(side, top_, max(front, .0)), cover(d, px));
    }
  }
  vec2 q = turn(-cap.z) * (p - c - cap.xy) / cap.w; float f = px / cap.w;
  float high = loose > .5 ? 70. : 34.;
  float s = roundd(q - vec2(0., sunk + .5 * (high - 34.)), vec2(1070., 495. + .5 * (high - 34.)), 120.);
  o = lay(o, hole_, cover(s - 26., f) * loose); o = lay(o, side, cover(s, f));
  vec2 k = q - vec2(0., sunk - 34.); o = lay(o, top_, cover(roundd(k, vec2(965., 420.), 90.), f));
  return vec4(lay(o, face, cover(fitd(word, word_box, k, vec2(0.), vec2(835., 322.)), f * 1.2)), 1.);
}
