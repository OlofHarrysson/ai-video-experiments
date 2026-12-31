// HALT brakes into the picture and stands still: red on red, only its edge and its weight show. deep: length of the block behind it.
uniform sampler2D word, word_ink; uniform vec4 word_box; uniform float skid, lean, deep; uniform vec2 size, at;
vec4 picture(vec2 p) {
  float f = px * 1.3; vec2 q = p - at + vec2(skid + lean * p.y, 0); vec3 c = R; float far = 1e5;
  for (int i = 1; i <= 12; i++) far = min(far, fitd(word, word_box, q - vec2(-.35, 1.) * deep * float(i) / 12., vec2(0), size));
  c = mix(c, K, cover(far - 26., f));
  for (int i = 9; i >= 1; i--) if (skid > 0.) { float d = fitd(word, word_box, q + vec2(float(i) * skid * .1, 0), vec2(0), size); c = mix(c, i % 2 == 0 ? R : W, cover(d, f)); }
  float d = fitd(word, word_box, q, vec2(0), size); vec4 k = fiti(word_ink, word_box, q, vec2(0), size);
  c = mix(c, W, cover(d - 26., f)); c = mix(c, R, cover(k.x + 5., f)); c = mix(c, K, cover(k.y, f));
  return vec4(c, 1.);
}
