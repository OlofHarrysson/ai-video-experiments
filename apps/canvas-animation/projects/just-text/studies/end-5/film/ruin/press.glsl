// The picture before this one comes down as a block and presses the word flat against the floor.
uniform sampler2D word, block; uniform float high; uniform vec3 ground, face, edge;   // high: what is left for the word, 1 to 0
vec4 picture(vec2 p) {
  float line_ = 720. - 1440. * high, y = 720. - (720. - p.y) / high; vec2 q = vec2(p.x / (1. + .10 * (1. - high)), y);
  q.x += (1. - high) * 90. * sin(q.y / 200.) * step(high, .99);
  vec3 c = mix(ground, face, cover(sd(word, q) * high, px * 1.5));
  if (p.y < line_) c = pic(block, vec2(p.x, p.y - line_ + 720.)).rgb;
  return vec4(mix(c, edge, cover(abs(p.y - line_ + 24.) - 24., px) * step(high, .99)), 1.);
}
