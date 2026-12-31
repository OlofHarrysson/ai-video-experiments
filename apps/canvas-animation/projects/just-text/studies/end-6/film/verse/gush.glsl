// The words run over: folded into a face, and everything past the distance `keep` is dragged out of the frame in streaks.
uniform sampler2D word, word_ink; uniform float keep, twist, folds, zoom, edge, tilt, flow; uniform vec2 mid; uniform vec3 paper, ink1, ink2, rim;
vec4 picture(vec2 p) {
  float r = max(length(p), 1.), o = max(r / keep, 1.), l = log(o); vec2 q = turn(tilt + twist * l) * p / r * (min(r, keep) + flow * l);
  if (folds == 1.) q.x = abs(q.x); if (folds == 2.) q = abs(q); if (folds > 2.) { float w = PI / folds, a = atan(q.y, q.x); a = abs(mod(a + tilt, 2. * w) - w); q = length(q) * vec2(cos(a), sin(a)); }
  q = q / zoom + mid; float f = px / zoom * mix(1., 1. / o, .7);
  vec4 k = pair(word_ink, q); float d = sd(word, q); vec3 c = paper;
  c = lay(c, rim, cover(abs(d - edge * 2.) - edge * .5, f) * step(.1, edge));
  c = lay(c, ink1, cover(k.r, f)); c = lay(c, ink2, cover(k.g, f));
  return vec4(c, 1.);
}
