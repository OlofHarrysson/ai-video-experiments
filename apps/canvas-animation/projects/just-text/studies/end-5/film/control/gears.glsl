// CONT/ROL as clockwork: both O turn on their axles, the piston of the T pumps, the C rocks.
uniform sampler2D word_ink; uniform sampler2D word; uniform usampler2D word_cell; uniform vec4 wheel[2]; uniform float rock, pump, zoom, run, roll; uniform vec2 at;
uniform vec3 one, two, ground, rule;
vec4 picture(vec2 p) {
  p = turn(-roll) * (p - at) / zoom; float f = px / zoom; vec3 c = mix(ground, rule, step(.5, fract((p.x + p.y) / 48. - run)));
  float a = 1e5, b = 1e5, h = 1e5; int id = letter(word_cell, p); vec2 d = inks(word_ink, p).xy;
  if (id != 1 && id != 8 && id != 0 && id != 6) a = d.x;
  vec2 m = vec2(-928., -378.), q = m + turn(-rock) * (p - m); if (letter(word_cell, q) == 0) a = min(a, inks(word_ink, q).x);   // C
  q = p - vec2(0, pump); if (abs(p.x - 998.) < 70. && p.y > -330. && p.y < 420.) { if (letter(word_cell, q) == 6) a = min(a, inks(word_ink, q).x); a = min(a, max(abs(p.x - 998.) - 32., max(-p.y - 330., p.y - 340.))); }
  for (int i = 0; i < 2; i++) { vec2 v = p - wheel[i].xy; float r = length(v); if (r < wheel[i].z) {
      q = wheel[i].xy + turn(-wheel[i].w) * v; if (letter(word_cell, q) == (i == 0 ? 1 : 8)) b = min(b, inks(word_ink, q).y);
      float spoke = abs(fract(atan(v.y, v.x) / TAU * 5. - wheel[i].w * 5. / TAU + .5) - .5) / 5. * TAU * r;                  // spokes and an axle in the hole
      float s = min(max(spoke - 15., r - wheel[i].z * .56), abs(r - wheel[i].z * .17) - 16.); b = min(b, s); } }
  h = min(a, b); c = mix(c, vec3(0), cover(h - 16., f)); c = mix(c, two, cover(b, f)); c = mix(c, vec3(0), cover(a - 12., f)); c = mix(c, one, cover(a, f));
  return vec4(c, 1.);
}
