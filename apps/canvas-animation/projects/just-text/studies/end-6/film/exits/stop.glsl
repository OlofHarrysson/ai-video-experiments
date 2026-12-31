// The well of octagons: on its walls hang all the words that did not work. STOP stands in front, and its inside swaps the inks.
uniform sampler2D word, w0, w1, w2, w3, w4, w5, w6; uniform vec4 word_box, w0_box, w1_box, w2_box, w3_box, w4_box, w5_box, w6_box;
uniform float run, ratio, spin, swell, swap_, rim, tight; uniform vec2 size, at, hole;
float say(int k, vec2 q, vec2 h) {
  k = ((k % 7) + 7) % 7;
  return k == 0 ? fitd(w0, w0_box, q, vec2(0), h) : k == 1 ? fitd(w1, w1_box, q, vec2(0), h) : k == 2 ? fitd(w2, w2_box, q, vec2(0), h) : k == 3 ? fitd(w3, w3_box, q, vec2(0), h) :
         k == 4 ? fitd(w4, w4_box, q, vec2(0), h) : k == 5 ? fitd(w5, w5_box, q, vec2(0), h) : fitd(w6, w6_box, q, vec2(0), h);
}
vec4 picture(vec2 p) {
  float f = px * 1.2, l = log(ratio);
  vec2 v = turn(spin) * (p - hole); float r = max(oct(v), .5), u = log(r) / l - run, k = floor(u); u -= k;
  float a = floor(atan(v.y, v.x) / (PI / 4.) + .5); v = turn(-a * PI / 4.) * v;   // now +x looks at the wall
  float side = v.y / v.x / .41421;                                       // -1..1 along the wall
  int ik = int(k), ia = (int(a) + 8) % 8, c = ((ik + (ia % 2)) % 3 + 3) % 3;
  vec2 q = vec2(side * 700., (.5 - u) * l * 700. / .41421);               // the wall rolled out, letters stand towards the middle
  vec2 h = vec2(640., l * 350. / .41421 * .84); float ff = f * 700. / .41421 / r;
  float d = say(ik * 3 + ia * 2, q, h);
  vec3 g = c == 0 ? R : c == 1 ? K : W, ink = c == 0 ? (ia % 4 < 2 ? W : K) : c == 1 ? W : (ia % 4 < 2 ? K : R);
  float dw = fitd(word, word_box, (p - at) / swell, vec2(0), size) * swell;
  bool in_ = dw < 0.;
  if (in_ && swap_ > .5) { g = c == 0 ? W : c == 1 ? W : W; ink = c == 1 ? R : K; }
  vec3 o = ff > 30. ? mix(g, ink, .4) : mix(g, ink, cover(d, ff));
  o = mix(o, K, cover((1. - abs(side)) * 700. - 7., ff)); o = mix(o, K, cover(min(u, 1. - u) * l * 1690. - 7., ff));
  if (swap_ < .5) { o = mix(o, K, cover(dw - rim, f)); o = mix(o, W, cover(dw, f)); }
  else o = mix(o, K, cover(abs(dw - rim * .5) - rim * .5, f));
  return vec4(o, 1.);
}
