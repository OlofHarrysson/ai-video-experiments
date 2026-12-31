// The door of a vault falls shut on I'M. wide: 1 as drawn, 4.4 shut; spin turns its wheel.
uniform sampler2D src; uniform vec3 k_, w_, r_, g_, b_, dot_; uniform float wide, spin;
vec3 five(vec4 c) { vec2 a = kw(c); vec3 s = rgb5(c); return k_ * a.x + w_ * a.y + r_ * s.r + g_ * s.g + b_ * s.b; }
vec4 picture(vec2 p) {
  const float H = -1190.; const vec2 HUB = vec2(-955., 0.); vec3 o = five(pic(src, p)); float s = smoothstep(1., 4.3, wide);
  vec2 q = vec2(H + (p.x - H) / wide, p.y), e = abs(q - vec2(-920., 0.)) / vec2(286. + 22. * s, 722. + 60. * s);
  bool door = p.x > H && pow(e.x, 2. + .5 * s) + pow(e.y, 2. + .5 * s) < 1., bolt = p.x > H && q.x > -760. && q.x < -556. && rgb5(pic(src, q)).r > .5;
  if (wide > 1. && p.x > H && p.x < -640. && rgb5(pic(src, p)).b > .02) o = g_;   // where the open door stood there is wall
  if (bolt && !door) o = r_;
  if (door) {
    float k = min(wide, 388. / 190.);                                         // the wheel is round as soon as the door is seen from the front
    vec2 v = turn(-spin) * vec2((p.x - H - (HUB.x - H) * wide) / k * 388. / 190., p.y), u = HUB + v * vec2(190. / 388., 1.); float r = length(v); o = b_;
    if (r < 396.) o = mix(b_, w_, clamp(kw(pic(src, u)).y, 0., 1.));
    o = mix(o, dot_, edge(r - 92.));
  }
  return vec4(o, 1.);
}
