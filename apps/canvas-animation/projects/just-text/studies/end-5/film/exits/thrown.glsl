// A word thrown against the right edge: it is squashed there and drags its stripes behind it. squash 0 to 1.
uniform sampler2D word, word_ink; uniform vec4 word_box; uniform float squash, come, streak, run; uniform vec2 size; uniform vec3 ground, a, b, e1, e2;
vec4 picture(vec2 p) {
  float f = px * 1.3, x = p.x - come;
  float u = clamp((1280. - x) / 2560., 0., 2.), k = 1. + squash * 3.2 * exp(-u * 3.);
  x = 1280. - 2560. * (u + squash * .5 * (exp(-u * 1.6) - 1.) * -1.6 * (1. - exp(-u * 3.)) + squash * .9 * u);
  vec2 q = vec2(x, p.y + squash * 60. * sin(p.y / 75. + run) * exp(-u * 4.)); 
  vec3 c = ground; float hitx = -1.;
  float t = 1., far = 26. * streak;                                       // look to the right for a letter that passed here
  for (int i = 0; i < 70 && t < far; i++) { float d = fitd(word, word_box, q + vec2(t, 0), vec2(0), size); if (d < 0.) { hitx = t; break; } t += max(d, 3.); }
  if (hitx > 0.) { float s = step(.5, fract(p.y / 60. + .25)); c = mix(e1, e2, s); c = mix(c, ground, step(1. - hitx / far, hash(vec2(floor(p.y / 30.), 3.)))); }
  vec4 i = fiti(word_ink, word_box, q, vec2(0), size); f *= k; float d = min(i.x, i.y);
  c = mix(c, ground, cover(d - 16., f)); c = mix(c, a, cover(i.x, f)); c = mix(c, b, cover(i.y, f));
  return vec4(c, 1.);
}
