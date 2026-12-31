// LAST, and after the last one the next: a wedge that never reaches its point (bend 0) or winds down into it (bend 1).
uniform sampler2D word; uniform vec4 word_box; uniform sampler2D word_ink; uniform float rays, run, ratio, bend, arms; uniform vec2 at; uniform vec3 one[4], two_[4], ground, ray;
vec4 picture(vec2 p) {
  vec2 q = p - at; vec2 u; float id, w;
  if (bend < .5) {
    float d = max(-q.x, .01), t = log(d / 2440.) / log(ratio) + run;
    id = floor(t); u = vec2(t - id, q.y / d / .60 + .5); w = d * (1. - ratio);
    if (q.x > -2.) return vec4(ground, 1.);
    if (u.y < 0. || u.y > 1.) { float r = fract(atan(q.y, -q.x) * 16. + (q.y > 0. ? 1. : -1.) * rays); return vec4(mix(ground, ray, step(.5, r)), 1.); }
    // x within a word: straight letters, so undo the logarithm
    u.x = (1. - pow(ratio, u.x)) / (1. - ratio);
  } else {
    float r = length(q), a = atan(q.y, q.x) / TAU + .5, b = log(max(r, .01) / 1000.) / log(ratio) + a + run;  // one step inwards per turn
    float turn_ = floor(b), v = b - turn_, s = (a - turn_) * arms; id = floor(s);
    u = vec2(fract(s), 1. - v); u.y = (u.y - .5) * 1.04 + .5; w = r * TAU / arms;
    if (r < 60.) return vec4(ground, 1.);
    u.y = (1. - pow(ratio, v)) / (1. - ratio);
    id += turn_;
  }
  vec2 k = mix(word_box.xy, word_box.zw, (u - .5) * vec2(1.05) + .5);
  float f = px * (word_box.z - word_box.x) / max(w, 1.) * 1.2; int c = int(mod(id, 4.));
  if (u.y < 0. || u.y > 1.) return vec4(ground, 1.);
  vec4 n = inks(word_ink, k); vec3 col = ground;
  col = mix(col, one[c], cover(sd(word, k), f)); col = mix(col, two_[c], cover(n.g, f));
  return vec4(col, 1.);
}
