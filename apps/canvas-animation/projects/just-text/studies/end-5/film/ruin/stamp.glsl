// Round seals slammed on paper, the character left white in the ink; the ink runs dry.
uniform sampler2D word; uniform vec4 at[5]; uniform float dry, seed; uniform vec3 paper, ink_;
vec4 picture(vec2 p) {
  float m = 0.;
  for (int i = 0; i < 5; i++) { if (at[i].z <= 0.) continue; vec2 q = turn(-at[i].w) * (p - at[i].xy) / at[i].z; float r = length(q), f = px / at[i].z * 1.4;
    float a = cover(r - 640. - 10. * noise(q / 40.), f) * (1. - cover(abs(r - 588.) - 14., f)) * (1. - cover(sd(word, q / vec2(.5, .68)) * .55, f * 1.2));
    float g = step(0., fbm(q / 60. + seed + float(i) * 7.) - .22 - dry * (i < 4 ? .3 : .22)); if (i < 4) a *= g; else a *= g;
    m = a + m - a * m; if (i == 4) m = mix(m, a, cover(r - 640., f)); }
  return vec4(mix(paper, ink_, m), 1.);
}
