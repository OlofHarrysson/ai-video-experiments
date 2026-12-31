// A question that turns on itself: a spiral behind, the counter-spiral in the letters, and more and more askers round the same point.
uniform sampler2D word, word_ink; uniform float copies, radius, zoom, spin, arms, twist, inner; uniform vec2 mid; uniform vec3 one, two, face, face2, dot_;
vec4 picture(vec2 p) {
  float r = max(length(p), 1.), a = atan(p.y, p.x), l = log(r / 300.);
  float t = a / TAU * arms + twist * l + spin * arms, f = arms * px / (TAU * r) * (1. + abs(twist) * TAU / arms);
  vec3 c = mix(one, two, stripe(t, .5, f));
  vec2 q = p; if (copies > 1.) { float w = TAU / copies, u = mod(a + PI * .5 + spin * 3. + w * .5, w) - w * .5; q = r * vec2(sin(u), -cos(u)) + vec2(0., radius); }
  q = q / zoom + mid; float d = sd(word, q) * zoom, g = px / zoom;
  float t2 = a / TAU * arms - twist * l - spin * arms;
  c = lay(c, one, cover(d - 26., px)); 
  vec3 in_ = inner > 0. ? mix(face, face2, stripe(t2, inner, f)) : face;
  vec4 k = pair(word_ink, q); c = lay(c, in_, cover(k.r, g)); c = lay(c, dot_, cover(k.g, g));
  return vec4(c, 1.);
}
