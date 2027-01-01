// Four pictures at once, each pressed into a strip.
uniform sampler2D a, b, c, d; uniform vec4 zoom, mid_, slide; uniform float gap;
vec4 picture(vec2 p) {
  float h = 360., k = clamp(floor((p.y + 720.) / h), 0., 3.), y = p.y + 720. - (k + .5) * h; int i = int(k);
  vec2 q = vec2(p.x + slide[i], mid_[i] + y * zoom[i]);
  vec4 o = i == 0 ? pic(a, q) : i == 1 ? pic(b, q) : i == 2 ? pic(c, q) : pic(d, q);
  return vec4(o.rgb * cover(abs(y) - .5 * h + gap, px), 1.);
}
