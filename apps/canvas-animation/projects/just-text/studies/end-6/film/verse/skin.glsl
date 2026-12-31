// A skin printed with dots, and something under it that pushes: a ball-shaped lump lifts dots and letters alike. lump: x, y, radius, how high (0 to 1).
uniform sampler2D word; uniform vec4 lump; uniform float cell, size; uniform vec3 g1, d1, g2, d2, shade;
vec4 picture(vec2 p) {
  vec2 v = p - lump.xy; float r = length(v) / lump.z, f = 1.;
  if (r < 1.) f = mix(1., asin(r) / max(r, 1e-3) * .6366 * mix(1., .42 + .58 * r, lump.w), lump.w);
  vec2 q = lump.xy + v * f; float w = max(length(dFdx(q)), length(dFdy(q)));
  vec2 g = (fract(q / cell) - .5) * cell; float dot_ = cover(length(g) - cell * .36, w), in_ = cover(sd(word, q / size) * size, w);
  vec3 c = mix(mix(g1, d1, dot_), mix(g2, d2, dot_), in_);
  float fall = max(lump.z - length(v), length(v - vec2(.05, .10) * lump.z * lump.w) - lump.z); c = lay(c, shade, cover(fall, px));
  return vec4(c, 1.);
}
