// A word standing in water made of stripes. level: how far down the surface is. Below it the stripes swallow and refract the letters.
uniform sampler2D word; uniform float level, swell, gap, relief, run, sink; uniform vec2 size; uniform vec3 sky1, sky2, sea1, sea2, dry, wet, foam;
vec4 picture(vec2 p) {
  float wave = swell * (sin(p.x / 170. + beat * 3.) + .55 * sin(p.x / 71. - beat * 4.));
  float top = p.y - level - wave, f = px * 1.3;
  // air: sun rings of the word itself
  float d = sd(word, (p - vec2(0., sink)) / size) * min(size.x, size.y);
  float t = d / 46. - run, w = min(1., f / 46.), b = clamp(min(fract(t), .5 - fract(t)) / w + .5, 0., 1.);
  vec3 c = mix(mix(sky1, sky2, b), dry, cover(d, f)); c = mix(c, sky1, cover(abs(d - 9.) - 9., f));
  if (top > -2.) {
    float deep = max(top, 0.), g = gap * (1. + deep / 500.);
    float row = floor(deep / g * 2.);
    vec2 q = p - vec2((30. + deep * .16) * sin(p.y / 58. + beat * 3.) + 26. * (mod(row, 2.) - .5), sink);
    float e = sd(word, q / size) * min(size.x, size.y), h = relief * (1. - exp(min(e, 0.) / 60.));
    float s = (p.y + 900. + swell * .8 * sin(p.x / 120. - beat * 3. + deep / 90.) * smoothstep(0., 90., deep) - h) / gap - run;
    float u = min(1., max(fwidth(s), 1e-4)), v = clamp(min(fract(s), .5 - fract(s)) / u + .5, 0., 1.);
    vec3 a = mix(sea1, sea2, v), o = mix(sea1, wet, v);
    c = mix(c, mix(a, o, cover(e, f)), cover(-top, f));
    c = mix(c, foam, cover(abs(top) - 9., f));
  }
  return vec4(c, 1.);
}
