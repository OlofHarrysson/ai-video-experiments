// A drawing that has got too hot: every column of it runs down by its own length, thins where it is pulled and hangs in drops.
uniform sampler2D word, word_ink; uniform float melt, hold; uniform vec2 size; uniform vec3 ink1, ink2, wet, gap, ground1, ground2;
float pull(float x) { float a = noise(vec2(x / 74., 3.)), b = noise(vec2(x / 210., 8.)); return melt * (.15 + 1.5 * pow(1. - abs(2. * a - 1.), 3.) * b + .35 * b); }
vec4 picture(vec2 p) {
  vec2 q = p / size; float f = px * 1.6, k = min(size.x, size.y);
  float l = pull(q.x), top = hold, y = q.y < top ? q.y : top + (q.y - top) / (1. + l * .9 * smoothstep(top, top + 260., q.y) );
  vec2 u = vec2(q.x + 14. * sin(q.y / 70.) * min(melt, 1.), y);
  float d = sd(word, u) * k; vec4 v = inks(word_ink, u) * k;
  float rows = fract(d / 44.); vec3 c = mix(ground1, ground2, cover(abs(rows - .5) * 44. - 11., f));
  c = mix(c, wet, cover(d - 30., f)); c = mix(c, gap, cover(d - 14., f));
  float hot = q.y - top + 90. * (noise(vec2(q.x / 90., 5.)) - .5);
  c = mix(c, mix(ink1, wet, cover(-hot, f)), cover(v.r, f)); c = mix(c, ink2, cover(v.g, f));
  return vec4(c, 1.);
}
