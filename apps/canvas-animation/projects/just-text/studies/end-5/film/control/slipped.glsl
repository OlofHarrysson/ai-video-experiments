// A finished picture cut into exact squares, every one of which is a little wrong.
uniform sampler2D src; uniform float reach, cell, off, twist, seed, fall, step_; uniform vec3 under, line_;
vec4 picture(vec2 p) {
  vec3 c = under * smoothstep(.25, .7, dot(pic(src, p).rgb, vec3(.33))) ; c = mix(c, line_, grid(p, cell, 1.5, px));
  vec2 k0 = floor(p / cell + .5);
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    vec2 k = k0 + vec2(i, j), r = hash2(k + seed * 7.3) - .5; float w = hash(k * 1.7 + seed);
    float go = smoothstep(w * .8, w * .8 + .2, off);
    vec2 m = round(r * 2. * step_) / step_ * cell * reach * go + vec2(0, fall * go * (.4 + w));
    vec2 q = turn(-twist * r.x * go) * (p - k * cell - m);
    if (max(abs(q.x), abs(q.y)) < cell * .5 - 1.5 * go) c = pic(src, q + k * cell).rgb;
  }
  return vec4(c, 1.);
}
