// HALT brakes into the picture and stands still.
uniform sampler2D word, word_ink; uniform vec4 word_box; uniform float skid, lean; uniform vec2 size;
vec4 picture(vec2 p) {
  float f = px * 1.3; vec2 q = p + vec2(skid + lean * p.y, 0); vec3 c = R;
  for (int i = 14; i >= 1; i--) if (skid > 0.) { float d = fitd(word, word_box, q - vec2(-float(i) * skid * .09, 0), vec2(0), size); c = mix(c, i % 2 == 0 ? K : W, cover(d, f)); }
  c = mix(c, K, cover(fitd(word, word_box, q, vec2(0), size) - 22., f));
  vec4 k = fiti(word_ink, word_box, q, vec2(0), size); c = mix(c, W, cover(k.x, f)); c = mix(c, R, cover(k.y, f));
  return vec4(c, 1.);
}
