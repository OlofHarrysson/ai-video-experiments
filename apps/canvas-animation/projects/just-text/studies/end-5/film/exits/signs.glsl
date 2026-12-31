// A wall of STOP signs; a gigantic STOP is only where their inks are swapped.
uniform sampler2D word; uniform vec4 word_box; uniform float cell, swell, rim; uniform vec2 size, slide; uniform vec3 g1, g2, i1, big, bigink;
vec4 picture(vec2 p) {
  float f = px * 1.2; vec2 z = p + slide, id = floor(z / cell + .5), u = z - id * cell;
  float dw = fitd(word, word_box, p, vec2(0), size); bool in_ = dw < 0.; bool alt = mod(id.x + id.y, 2.) > .5;
  float o = oct(u) - cell * .5 * .97, t = fitd(word, word_box, u, vec2(0), vec2(.40, .21) * cell);
  vec3 g = in_ ? big : alt ? g1 : g2, k = in_ ? bigink : i1, gap = in_ ? bigink : K;
  vec3 c = mix(gap, k, cover(o, f)); c = mix(c, g, cover(o + cell * .025, f)); c = mix(c, k, cover(t, f));
  return vec4(mix(c, K, cover(abs(dw - rim * .5) - rim * .5, f)), 1.);
}
