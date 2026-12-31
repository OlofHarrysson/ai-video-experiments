// A word between two walls. gap: how much of the frame is still open, 1 to 0; the letters get as narrow as it is. edge: how thick the walls are at their ends.
uniform sampler2D word; uniform float gap, edge; uniform vec3 one, two, three, four;   // the light behind, the letters, the walls, the ends of the walls
vec4 picture(vec2 p) {
  float half_ = 1280. * gap; vec3 c = one;
  if (gap > .001) { vec2 q = vec2(p.x / gap, p.y), g = slope(word, q); c = mix(one, two, cover(sd(word, q) / max(length(vec2(g.x / gap, g.y)), 1e-3), px)); }
  c = mix(c, four, cover(half_ - abs(p.x), px)); c = mix(c, three, cover(half_ + edge - abs(p.x), px));
  return vec4(c, 1.);
}
