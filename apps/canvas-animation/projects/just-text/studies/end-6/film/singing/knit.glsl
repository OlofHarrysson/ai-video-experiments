// ME is knitted, and somebody pulls the thread: everything below `level` is gone, and of the row above it what is right of `upto`.
uniform sampler2D src; uniform vec3 k_, w_, r_, thread; uniform float level, upto, run, slack, away;
vec4 picture(vec2 p) {
  vec4 c = pic(src, p); vec2 a = clamp((kw(c) - .5) * 1.6 + .5, 0., 1.); float all = max(a.x + a.y, 1.); vec3 o = mix(r_, (k_ * a.x + w_ * a.y) / all, clamp(a.x + a.y, 0., 1.));
  if (level < 700. && p.x > 700. && p.y > 530.) o = r_;                    // the drawn thread
  if (p.y > level || p.y > level - 62. && p.x > upto) o = r_;
  float t = clamp((p.x - upto) / max(1280. - upto, 1.), 0., 1.), e = t * t * (3. - 2. * t), y = mix(level - 31., away, e) + slack * sin(p.x / 90. - run) * smoothstep(0., .25, t);
  float d = (p.y - y) / sqrt(1. + pow(dFdx(y) / px, 2.));
  if (level < 700. && p.x > upto) o = lay(o, thread, cover(abs(d) - 13., px));
  return vec4(o, 1.);
}
