// Cut strings come down out of the dark and gather on the floor.
uniform sampler2D src; uniform float down, ground_y, power; uniform vec3 string_;
vec4 picture(vec2 p) {
  vec3 c = pic(src, p).rgb;
  for (int i = 0; i < 9; i++) {
    float k = float(i), x0 = (k - 4.) * 285. + 60. * sin(k * 5.3), top = -1900. + down * (1. + .25 * sin(k * 3.7)) , y = p.y;
    float gy = ground_y + 70. * sin(k * 2.3), slack = smoothstep(-900., 0., top);
    float x = x0 + (26. + 60. * slack) * sin(y * .008 * (1. + slack) + k * 1.9 + down * .002);
    float s = (26. + 60. * slack) * .008 * (1. + slack) * cos(y * .008 * (1. + slack) + k * 1.9 + down * .002), d = 1e5;
    if (y > top && y < gy) d = abs(p.x - x) / sqrt(1. + s * s);
    vec2 v = (p - vec2(x0 + 30., gy)) / vec2(1., .34); float r = length(v), a = atan(v.y, v.x);          // the coil on the floor
    float R = 30. + 80. * clamp(down / 2600., 0., 1.); d = min(d, max(abs(fract((r + a * 6.) / 38. + .5) - .5) * 38. * .6, r - R));
    c = mix(c, string_ * power, cover(d - 5.5, px));
  }
  return vec4(c, 1.);
}
