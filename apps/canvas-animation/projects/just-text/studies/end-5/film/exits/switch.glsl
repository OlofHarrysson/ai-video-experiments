// OFF as one heavy switch. knob: 0 off, 1 thrown back on by the spring behind it; hit: how deep the whole thing is knocked down.
uniform sampler2D ff; uniform vec4 ff_box; uniform float knob, hit, lit;
vec4 picture(vec2 p) {
  const vec2 H = vec2(1190., 520.); const float B = 470.; float f = px * 1.2;
  float high = 150. * (1. - hit); vec2 q = p + vec2(0, 70. - 110. * hit);
  vec3 ground = R, body = mix(K, W, lit), ink = mix(W, R, lit), c = ground;
  float side = max(roundd(vec2(q.x, max(abs(q.y - high * .5) - high * .5, 0.) * sign(q.y - high * .5)), H, 520.), -1e5);     // the box under it
  c = mix(c, K, cover(side - 26., f)); c = mix(c, stripe(q.x / 56., px / 37.) > .5 ? W : K, cover(side, f));
  float pill = roundd(q, H, 520.); c = mix(c, K, cover(pill - 12., f)); c = mix(c, body, cover(pill, f));
  float x = mix(-H.x + 520., H.x - 520., knob), r = length(q - vec2(x, 0));
  float left = x + B * .86, right = H.x - 40.;                                                    // FF has what room the knob leaves it
  c = mix(c, ink, cover(max(fitd(ff, ff_box, q, vec2(.5 * (left + right), 0), vec2(.5 * (right - left), 400.)), pill + 14.), f));
  float a = -H.x + 90., b = x - B * .55, w = (b - a) / 6.;                                         // the spring: six turns, the far side first
  if (w > 40.) for (int k = 0; k < 2; k++) for (int i = 0; i < 6; i++) {
    float x0 = a + float(i) * w, fat = min(44., w * .30);
    vec2 s0 = k == 0 ? vec2(x0 + w * .5, 300.) : vec2(x0, -300.), s1 = k == 0 ? vec2(x0 + w, -300.) : vec2(x0 + w * .5, 300.), g = q - s0, m = s1 - s0;
    float d = length(g - m * clamp(dot(g, m) / dot(m, m), 0., 1.)) - (k == 0 ? fat * .6 : fat);
    c = mix(c, K, cover(max(d - 12., pill + 14.), f)); c = mix(c, k == 0 ? W : R, cover(max(d, pill + 14.), f));
  }
  vec2 v = q - vec2(x, 0); float rise = 70. * (1. - hit), e = max(length(v - vec2(0, clamp(v.y, -rise, 0.))), 0.);
  c = mix(c, K, cover(e - B - 16., f)); c = mix(c, stripe(v.x / 48., px / 32.) > .5 ? R : K, cover(e - B, f));
  float o = length(v + vec2(0, rise)); c = mix(c, W, cover(o - B, f)); c = mix(c, K, cover(abs(o - B + 14.) - 7., f)); c = mix(c, K, cover(o - 190., f));
  return vec4(c, 1.);
}
