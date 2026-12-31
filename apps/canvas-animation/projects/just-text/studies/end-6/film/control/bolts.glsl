// LOCKED: the letters are plates that arrive apart, the bolts shoot through them. word: inks 0 plates, 1 bolts.
uniform sampler2D word_ink; uniform sampler2D word; uniform usampler2D word_cell; uniform float apart, shot, run; uniform vec3 one, two, ground, rule, hole; uniform float zoom; uniform vec2 at;
vec4 picture(vec2 p) {
  p = (p - at) / zoom; float f = px / zoom; vec3 c = ground;
  float row = abs(p.y + 336.) < 60. || abs(p.y - 5.) < 60. || abs(p.y - 420.) < 60. ? 1. : 0.;
  c = mix(c, rule, step(.5, fract(p.y / 60. + .25)) * step(abs(mod(p.x - run, 320.) - 160.), 130.) * .999);
  float plate = 1e5, bolt = 1e5, rim = 1e5;
  for (int i = 0; i < 6; i++) {
    float s = (float(i) - 2.5) * apart; vec2 q = p - vec2(s, (i % 2 == 0 ? 1. : -1.) * apart * 1.6);
    if (letter(word_cell, q) == i) { vec2 d = inks(word_ink, q).xy; plate = min(plate, d.x); bolt = min(bolt, d.y); }
  }
  float rod = min(min(abs(p.y + 336.), abs(p.y - 5.)), abs(p.y - 420.)) - 45.;
  rod = max(rod, p.x - mix(-1600., 1400., shot)); 
  c = mix(c, vec3(0), cover(min(plate, bolt) - 18., f)); c = mix(c, two, cover(min(bolt, 1e5), f));
  if (min(plate, bolt) > 3.) { c = mix(c, vec3(0), cover(rod - 14., f)); c = mix(c, two, cover(rod, f)); }
  c = mix(c, one, cover(plate, f));
  return vec4(c, 1.);
}
