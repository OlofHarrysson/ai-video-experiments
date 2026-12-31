// A page of nothing but stripes, two inks, and still the word stands there: in every letter the same stripes run another way.
uniform sampler2D word; uniform usampler2D word_cell; uniform float gap, phase, wob, tighten, open_; uniform vec2 size; uniform vec3 one, two;
vec4 picture(vec2 p) {
  vec2 q = p + wob * vec2(sin(p.y / 190. + beat * 6.), .6 * sin(p.x / 230. - beat * 7.));
  float k = min(size.x, size.y), d = sd(word, q / size) * k; int l = letter(word_cell, q / size);
  float a = PI / 2. + open_ * (l % 2 == 0 ? 1. : -1.) * (.62 + .16 * float(l % 3));
  float t = d < 0. ? dot(q, vec2(cos(a), sin(a))) / gap - phase * 1.5 + mix(0., d / gap, tighten) : q.y / gap + phase;
  float w = min(1., px * 1.5 / gap), b = clamp(min(fract(t), .5 - fract(t)) / w + .5, 0., 1.);
  vec3 c = mix(one, two, b); c = mix(c, two, cover(abs(d) - 5. * open_, px * 1.4) * step(.01, open_));
  return vec4(c, 1.);
}
