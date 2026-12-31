// EXIST has a body only where it is looked at. The gaze is an almond; outside it the word falls into its letters, which drift away from the eye.
uniform sampler2D word, word_ink; uniform vec2 gaze; uniform vec2 span; uniform float all_, run, size;
uniform vec3 flesh, fold, glow; uniform sampler2D crumbs;
float almond(vec2 v, vec2 s) { v = abs(v) / s; return (v.y - (1. - v.x * v.x)) * s.y * .8; }   // below 0 inside
vec4 picture(vec2 p) {
  float a = almond(p - gaze, span);
  vec3 c;
  c = pic(crumbs, p).rgb;     // what is not looked at: a swarm of its letters, made in clip.py
  // the gaze: rings of light, the word whole and in flesh
  vec3 b = mix(fold * .30, fold, stripes(a / 46. + run, .5));
  float d = sd(word, p / size) * size; vec3 w = lay(flesh, glow, soft(-d - 0., 1.) );
  vec3 in_ = flesh; in_ = lay(in_, mix(flesh, fold, .35), stripes(d / 40. - run * .5, .22) * step(d, -30.));
  in_ = lay(in_, vec3(1., .93, .8), soft(abs(d + 20.) - 6., px));
  in_ = lay(in_, fold, soft(inks(word_ink, p / size).g * size, px));
  b = lay(b, vec3(.02, 0., .01), soft(d - 26., px)); b = lay(b, in_, soft(d, px));
  float seen = max(all_, soft(a, px)); c = mix(c, b, seen);
  if (all_ < .5) { c = lay(c, vec3(.01, 0., .01), soft(abs(a - 12.) - 14., px)); c = lay(c, glow, soft(abs(a - 44.) - 9., px)); }
  return vec4(c, 1.);
}
