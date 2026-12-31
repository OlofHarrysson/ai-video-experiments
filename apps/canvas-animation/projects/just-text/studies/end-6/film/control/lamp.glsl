// The full stop is a lamp, and the only light there is; the letters throw their shadows away from it.
uniform sampler2D word; uniform usampler2D word_cell; uniform float lit_[4], ambient; uniform vec2 at; uniform float radius, power, run; uniform vec3 one, two; uniform float zoom;
vec4 picture(vec2 p) {
  p = (p - at * (1. - zoom)) / zoom * 1.;
  vec2 v = p - at; float r = length(v), d = sd(word, p); vec3 c = vec3(0);
  if (r < radius + 3.) return vec4(mix(vec3(0), mix(one, two, smoothstep(.75, .0, r / radius) * .8), cover(r - radius, px / zoom)), 1.);
  bool in_ = d < 0.;
  float lit = 1., t = 0.; vec2 u = -v / r;                    // walk to the lamp
  vec2 q = p; float far = r - radius - 4.;
  float s = in_ ? 0. : 1.;
  if (!in_) for (int i = 0; i < 110 && t < far; i++) { float h = sd(word, p + u * t); if (h < .6) { if (length(p + u * t - at) > radius + 6.) lit = 0.; break; } t += max(h, 1.); }
  float fall = power / (1. + pow(r / 620., 1.6));
  float rays = mix(.30, 1., step(.5, fract(atan(v.y, v.x) * 36. / TAU + run)));
  if (!in_) c = one * (lit * fall * .95 * rays + (1. - lit) * ambient * .32 * mix(.35, 1., rays) / (1. + pow(r / 2600., 2.)));
  else { vec2 g = slope(word, p); float rim = smoothstep(26., 0., -d) * max(dot(normalize(g), u), 0.); c = one * rim * fall * 2.4 + two * pow(rim, 3.) * fall * 1.6; int k = letter(word_cell, p); if (k < 4) c = mix(c * ambient, two, lit_[k]); }
  return vec4(c, 1.);
}
