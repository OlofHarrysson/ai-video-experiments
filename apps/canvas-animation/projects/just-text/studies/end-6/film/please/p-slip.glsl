// The two plates of a drawing, printed off register on a white underlay: where the inks meet they mix as on paper. A third plate is a dot screen of the word's surroundings.
uniform sampler2D word, word_ink; uniform vec2 one, two, size; uniform float turnd, dots, run; uniform vec3 paper, screen_, ink1, ink2, white, key;
vec4 picture(vec2 p) {
  float f = px * 1.3, k = min(size.x, size.y);
  float d = sd(word, p / size) * k;
  mat2 m = turn(.5); vec2 u = m * p / dots, c = (floor(u) + .5) * dots; float e = sd(word, transpose(m) * c / size) * k;
  float r = dots * (.36 + .30 * sin(e / 58. - run * 2.));
  vec3 o = mix(paper, screen_, cover(length(u * dots - c) - r, f));
  float a = cover((inks(word_ink, turn(turnd) * (p - one) / size).r) * k, f), b = cover((inks(word_ink, turn(-turnd) * (p - two) / size).g) * k, f);
  float s = max(cover(sd(word, turn(turnd) * (p - one) / size) * k - 14., f), cover(sd(word, turn(-turnd) * (p - two) / size) * k - 14., f));
  o = mix(o, white, s * cover(d - 400., f));
  o *= mix(vec3(1.), ink1, a); o *= mix(vec3(1.), ink2, b);
  o = mix(o, key, max(cover(abs(inks(word_ink, turn(turnd) * (p - one) / size).r * k) - 5., f), cover(abs(inks(word_ink, turn(-turnd) * (p - two) / size).g * k) - 5., f)));
  return vec4(o, 1.);
}
