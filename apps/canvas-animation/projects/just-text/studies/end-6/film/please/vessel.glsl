// Letters as empty skins with something in them. full: letters from this row on are hollow; bulge bends what is inside like a tight balloon.
uniform sampler2D word, inside; uniform usampler2D word_cell; uniform float from_, size, wall, bulge, gap, run, swell; uniform vec2 at; uniform vec3 ground1, ground2, skin, line, empty;
vec4 picture(vec2 p) {
  float f = px * 1.4; vec2 q = (p - at) / size; q += swell * 9. * vec2(sin(q.y / 90.), sin(q.x / 80.));
  float d = sd(word, q) * size; int k = letter(word_cell, q);
  float t = d / gap - run, w = min(.25, f / gap), b = clamp(min(fract(t), .5 - fract(t)) / w + .5, 0., 1.);
  vec3 c = mix(ground1, ground2, b); c = mix(c, line, cover(d - 20., f)); c = mix(c, skin, cover(d, f));
  if (float(k) >= from_ - .5) {
    vec2 g = vec2(0.); for (int i = 0; i < 4; i++) { float e = 12. * float(i + 1); g += vec2(sd(word, q + vec2(e, 0)) - sd(word, q - vec2(e, 0)), sd(word, q + vec2(0, e)) - sd(word, q - vec2(0, e))) / (2. * e); } g *= .25;
    float deep = clamp(-(d + wall) / 90., 0., 1.); vec2 u = p - g * bulge * (1. - deep) * (1. - deep);
    vec4 x = pic(inside, u); vec3 i = mix(empty, x.rgb, x.a);
    c = mix(c, line, cover(d + wall, f)); c = mix(c, i, cover(d + wall + 9., f));
    if (bulge > 0.) { float s = dot(normalize(g + 1e-5), normalize(vec2(-.6, -.8))); c = mix(c, vec3(1.), .95 * cover(abs(d + wall + 44.) - 8., f) * smoothstep(.72, .74, s)); }
  }
  return vec4(c, 1.);
}
