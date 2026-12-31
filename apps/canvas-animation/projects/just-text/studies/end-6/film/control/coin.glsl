// The full stop as a coin over a picture. at: its middle, r: its radius, turned: 0 flat to us and a quarter of a turn edge-on, thick: its edge, high: how much of its height is still outside the slot.
uniform sampler2D src; uniform vec2 at; uniform float r, turned, thick, high; uniform vec3 one, mill;
vec4 picture(vec2 p) {
  vec4 back = pic(src, p); vec3 sum = vec3(0.); float all = 0.;
  float c = r * cos(turned), t = .5 * thick * sin(turned);
  for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) {
    vec2 q = p + ((vec2(i, j) + .5) / 4. - .5) * px - at; q.y /= high;
    float h = sqrt(max(1. - q.y * q.y / (r * r), 0.)), side = q.x + t;
    if (abs(q.y) > r || abs(q.x) > c * h + t) continue;
    all += 1.;
    bool rim = side > c * h - 7. * sin(turned), cut = side < c * h + 7. * sin(turned) || fract(asin(clamp(q.y / r, -1., 1.)) * 72. / TAU + .5) < .34;
    sum += rim && cut ? mill : one;
  }
  return vec4(mix(back.rgb, sum / max(all, 1.), all / 16.), 1.);
}
