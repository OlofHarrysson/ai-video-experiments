// A word written by one cable. way: how far along the cable each point is, 0 to 1. Only the stretch from tail to head is there.
uniform sampler2D word, way, plug; uniform float tail, head, run, strands, thick, ringgap, jerk, ringrun, ringhi; uniform vec2 drag, plugat; uniform vec3 ground, ring, one, two, three, metal, lead;
vec4 picture(vec2 p) {
  float f = px * 1.3; vec3 c = ground;
  vec2 q = p - drag; q.y += jerk * sin(q.x / 60. + beat * 30.);
  float d = sd(word, q), g = pic(way, q).r, link = pic(way, q).g;
  float r = d / ringgap - ringrun, w = min(1., f / ringgap), b = clamp(min(fract(r), .5 - fract(r)) / w + .5, 0., 1.);
  c = mix(c, ring, b * cover(d - ringhi, f));
  float on = step(tail, g) * step(g, head);
  // nearest cable point decides, so the rim follows the end
  vec3 k = one; float a = -d / thick;                 // 0 at the edge, 1 in the middle
  float lane = floor(clamp(a, 0., .999) * strands), dash = step(.5, fract(g * run - beat * 2. + lane * .25));
  k = mod(lane, 2.) < .5 ? (link > .5 ? lead : one) : mix(two, three, dash);
  c = mix(c, ground, cover(d - 22., f) * on);
  c = mix(c, k, cover(d, f) * on);
  float e = sd(plug, p - plugat); c = mix(c, ground, cover(e - 22., f)); c = mix(c, metal, cover(e, f));
  return vec4(c, 1.);
}
