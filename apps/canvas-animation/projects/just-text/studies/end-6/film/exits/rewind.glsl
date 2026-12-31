// The film runs backwards behind the word, torn like a tape; the word drags its own shadow back into itself.
uniform sampler2D word, word_ink, src; uniform vec4 word_box; uniform float tear, run, trail; uniform vec2 size; uniform vec3 a, b;
vec4 picture(vec2 p) {
  float f = px * 1.3, row = floor(p.y / 90.), j = hash(vec2(row, floor(run * 9.))) - .5; vec2 q = p + vec2(j * tear * 3., 0);
  vec3 c = pic(src, q).rgb;
  for (int i = 10; i >= 1; i--) { float d = fitd(word, word_box, p + vec2(-float(i) * trail, 0), vec2(0), size); c = mix(c, i % 2 == 0 ? K : W, cover(d - 14., f)); }
  float d = fitd(word, word_box, p, vec2(0), size); vec4 k = fiti(word_ink, word_box, p, vec2(0), size);
  c = mix(c, W, cover(d - 40., f)); c = mix(c, K, cover(d - 22., f)); c = mix(c, a, cover(k.x + 7., f)); c = mix(c, b, cover(k.y, f));
  return vec4(c, 1.);
}
