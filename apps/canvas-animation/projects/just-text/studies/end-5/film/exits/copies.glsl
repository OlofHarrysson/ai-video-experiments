// Copies of copies: every field splits in four until `level`, some sooner than others.
uniform sampler2D word, word_ink; uniform vec4 word_box; uniform float level, seed, chance, pad;
vec4 picture(vec2 p) {
  vec2 h = vec2(1280, 720), at = vec2(0); int n = 0; float s = 1.;
  for (int i = 0; i < int(level); i++) {
    if (i > 0 && hash(at * .013 + seed + float(i) * 3.1) > chance) break;
    vec2 w = sign(p - at + 1e-4); h *= .5; at += w * h; n++; s *= .5;
  }
  int c = int(hash(at * .017 + seed * 1.7 + 5.) * 5.);
  vec3 g = c == 0 ? W : c == 1 || c == 4 ? R : K, a = c == 0 ? K : W, b = c == 0 ? R : c == 1 || c == 4 ? K : R;
  vec2 q = p - at; float f = px * 1.2; vec4 k = fiti(word_ink, word_box, q, vec2(0), h - pad * s - 4.);
  vec3 o = mix(g, a, cover(k.x, f)); o = mix(o, b, cover(k.y, f));
  return vec4(mix(K, o, cover(boxd(q, h - 3.), f)), 1.);
}
