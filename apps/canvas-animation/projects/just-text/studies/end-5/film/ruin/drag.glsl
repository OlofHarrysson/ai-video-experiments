// Ink that is pulled along: behind every edge it runs on in streaks, each streak as long as it likes. pull = direction times length.
uniform sampler2D word; uniform vec2 pull; uniform float streak, seed, bands, minimum; uniform vec3 ground, face, one, two; uniform vec2 size, at;
vec4 picture(vec2 p) {
  float len = length(pull); vec2 d = pull / len, n = vec2(-d.y, d.x), q = p - at; float f = px * 1.4, k = min(size.x, size.y);
  float row = floor(dot(p, n) / streak), L = len * (minimum + (1. - minimum) * pow(hash(vec2(row, seed)), 1.6)), off = dot(p, n) - (row + .5) * streak;
  float v = sd(word, q / size) * k; if (v < -f) return vec4(face, 1.);
  vec3 c = ground; vec2 base = q - n * off; float t = 0.;
  for (int i = 0; i < 60; i++) {
    float s = sd(word, (base - d * t) / size) * k; if (s < 0.) break; t += max(s * .95, 5.); if (t > L) break; }
  if (t <= L) { float end = L - t, tip = streak * .5 - max(0., streak * .5 - end) ; c = mix(c, stripes(t / bands, px / bands) > .5 ? one : two, cover(abs(off) - tip - (end > streak * .5 ? 3. : 0.), f)); }
  return vec4(mix(c, face, cover(v, f)), 1.);
}
