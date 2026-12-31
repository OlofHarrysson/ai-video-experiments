// The full stop sits in the O, swells and presses the letters away; then a hole opens in it and there is nothing in there.
// o: middle and outer radius of the O in the drawing. size: how large the full stop is in the drawing's own measure, push_: how far the letters are pressed away.
uniform sampler2D word, word_ink; uniform vec3 o; uniform vec2 at; uniform float zoom, size, push_, hole; uniform vec3 paper, face, ring, red, empty;
vec4 picture(vec2 p) {
  vec2 v = (p - at) / zoom; float r = length(v); vec2 q = o.xy + v / max(r, 1.) * (r < o.z + push_ ? r / (o.z + push_) * o.z : r - push_); float f = px / zoom;
  vec3 c = inked(paper, word_ink, q, f, face, ring);
  c = lay(c, red, cover(r - size, f)); c = lay(c, empty, cover(r - hole, f) * step(1., hole));
  return vec4(c, 1.);
}
