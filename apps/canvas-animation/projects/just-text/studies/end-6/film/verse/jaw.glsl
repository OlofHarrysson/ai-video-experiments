// The word splits along its middle: two lips. up and down: how far each of them is from the line where they meet.
uniform sampler2D word, word_ink; uniform float up, down, half_, sink, line_; uniform vec2 size; uniform vec3 one, face, dot_, deep;
vec4 picture(vec2 p) {
  float x = clamp(p.x / half_, -1., 1.), lens = 1. - x * x, gape = lens * lens, u = up * gape, v = down * gape, mid = sink * lens, room = 640. * sqrt(max(lens, .02));
  float y = p.y - mid, in_ = min(y + u, v - y); vec2 q;
  if (y < .5 * (v - u)) q = vec2(p.x, mid + (y + u) * (1. + .55 * u / room)); else q = vec2(p.x, mid + (y - v) * (1. + .55 * v / room));
  q = q / size; float k = min(size.x, size.y);
  vec3 c = inked(one, word_ink, q, px * 1.3 / k, face, dot_);
  float open_ = step(1., up + down);
  c = lay(c, one, cover(-in_ - line_ * gape, px) * open_); c = lay(c, deep, cover(-in_, px) * open_);
  return vec4(c, 1.);
}
