// SHUT falls, DOWN rises on the heap between them; then the picture itself is switched off, down to one line. top, foot: the two edges.
uniform sampler2D word, under; uniform vec4 word_box; uniform float top, foot, flat_, wide; uniform vec3 ground, face;
vec4 picture(vec2 p) {
  float f = px * 1.3; float e = abs(p.y) - 720. * flat_;
  if (e > 0. || abs(p.x) > wide) return vec4(K, 1.);
  p.y /= flat_; f /= flat_;
  if (flat_ < .06) return vec4(W, 1.);
  vec3 c; vec2 q = p;
  if (p.y < top) q.y = p.y - top; else if (p.y > foot) q.y = p.y - foot;
  else { float t = (p.y - top) / max(foot - top, 1.); return vec4(mix(pic(under, vec2(p.x, (t - .5) * 1440.)).rgb, W, cover(min(p.y - top, foot - p.y) - 9., px)), 1.); }
  return vec4(mix(ground, face, cover(fitd(word, word_box, q, vec2(0), vec2(1255, 706)), f)), 1.);
}
