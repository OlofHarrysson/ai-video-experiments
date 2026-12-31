// ST P round a glowing full stop: black letters on black, there is no other light than its own on their edges.
uniform sampler2D word; uniform usampler2D word_cell; uniform vec3 at, one; uniform float power, zoom;
vec2 lean(vec2 p) {                                                           // which way the edge of a letter falls, smoothed over the steps of the distance map
  vec2 g = vec2(0); for (int i = 0; i < 8; i++) { float a = TAU * (float(i) + .5) / 8.; vec2 e = 13. * vec2(cos(a), sin(a)); g += e * sd(word, p + e); } return g / max(length(g), 1e-3);
}
vec4 picture(vec2 p) {
  p /= zoom; vec2 v = at.xy - p; float r = length(v), d = sd(word, p); bool in_ = d < 0. && letter(word_cell, p) != 2;
  float fall = power / (1. + pow(r / 760., 2.));
  vec2 g = lean(p); vec3 n = normalize(vec3(in_ ? g * 1.7 * smoothstep(-74., -4., d) : vec2(0), 1.)), L = normalize(vec3(v, in_ ? 150. : 60.));
  float a = max(dot(n, L), 0.); vec3 c = one * a * a * fall * (in_ ? 3.0 : .5);
  c += vec3(1., .42, .25) * pow(a, 7.) * fall * (in_ ? .8 : 0.);
  c = mix(c, one * min(1.6 * power, 1.), cover((r - at.z) * zoom, px));
  return vec4(c, 1.);
}
