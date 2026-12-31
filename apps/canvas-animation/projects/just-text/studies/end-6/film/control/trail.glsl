// CONTROL written by a skidding wheel: what lies right of `front` is not written yet; the last loop comes after it, from right to left and back.
uniform sampler2D src; uniform vec3 k_, w_, b_; uniform float front, back, out_;
vec4 picture(vec2 p) {
  vec4 c = pic(src, p); vec2 a = kw(c); vec3 s = rgb5(c); bool loop = p.y > 400. - .24 * (p.x + 250.) && p.x > -260.;
  bool upper = p.y < 330. + .22 * (900. - p.x) * .55;
  bool on = !loop ? p.x < front : upper ? p.x > back : p.x < out_ && back < -200.;
  float k = on ? a.x : 0.;
  return vec4(k_ * k + w_ * a.y + b_ * (1. - k - a.y), 1.);
}
