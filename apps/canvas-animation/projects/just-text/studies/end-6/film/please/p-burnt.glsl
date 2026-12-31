// Paper that burns: round holes grow through `src` and find the letters of `next`, so what is left open at the end is the next word. heat 0 to 1.
uniform sampler2D src, inside, next; uniform float heat, size, rim; uniform vec3 char_, ember, flame;
vec4 picture(vec2 p) {
  float d = sd(next, p), n = noise(p / size + 3.7) * .7 + noise(p / size * 2.3 + 9.1) * .3;
  float o = (n - .10 - heat * 1.05) * size * 1.25 + (noise(p / 40. + vec2(0., beat * 2.)) - .5) * 34. * (1. - heat);
  float v = max(o, d - 26. - 700. * pow(1. - heat, 1.5)), f = px * 1.5;
  vec3 c = pic(src, p).rgb;
  c = mix(c, char_, cover(v - 64. * rim, f)); c = mix(c, ember, cover(v - 42. * rim, f)); c = mix(c, flame, cover(v - 20. * rim, f));
  return vec4(mix(c, pic(inside, p).rgb, cover(v, f)), 1.);
}
