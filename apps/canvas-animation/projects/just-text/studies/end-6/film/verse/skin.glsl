// A skin of two flat inks, and something under it that pushes: where the lump lifts it, the skin shows the dots it is printed with, the larger the more it is stretched.
// lump: x, y, radius, how high (0 to 1).
uniform sampler2D word; uniform vec4 lump; uniform float cell, size; uniform vec3 g1, d1, g2, d2, shade;
vec4 picture(vec2 p) {
  vec2 v = p - lump.xy; float r = length(v) / lump.z, f = 1.;
  if (r < 1.) f = mix(1., asin(r) / max(r, 1e-3) * .6366 * mix(1., .42 + .58 * r, lump.w), lump.w);
  vec2 q = lump.xy + v * f; float w = max(length(dFdx(q)), length(dFdy(q)));
  vec2 g = (fract((q - lump.xy) / cell + .5) - .5) * cell, mid = q - g; float far = length(mid - lump.xy) / lump.z;   // how far out this dot sits on the skin
  float fat = .47 * sqrt(clamp(1. - far * far * 1.15, 0., 1.)), dot_ = fat > .05 ? cover(length(g) - cell * fat, w) : 0., in_ = cover(sd(word, q / size) * size, w);
  vec3 c = mix(mix(g1, d1, dot_), mix(g2, d2, dot_), in_);
  float fall = max(lump.z - length(v), length(v - vec2(.05, .10) * lump.z * lump.w) - lump.z); c = lay(c, shade, cover(fall, px));
  return vec4(c, 1.);
}
