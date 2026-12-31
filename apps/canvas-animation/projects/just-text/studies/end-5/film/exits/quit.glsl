// The word walks out of the picture in rows; whoever leaves by one side comes in by the other. go: how far each row is, in pictures.
uniform sampler2D word, word_ink; uniform vec4 word_box; uniform float rows, go, trail; uniform vec2 size; uniform vec3 ground, face, bar, echo;
vec4 picture(vec2 p) {
  float h = 1440. / rows, r = floor((p.y + 720.) / h), way = mod(r, 2.) < .5 ? 1. : -1., f = px * 1.2;
  float x = p.x - way * go * 2560. * (1. + .22 * mod(r * 1.7, 1.3)); x = mod(x + 1280., 2560.) - 1280.;
  vec3 c = ground;
  for (int i = 9; i >= 1; i--) {                                         // what it leaves behind
    float y = x + way * float(i) * trail; y = mod(y + 1280., 2560.) - 1280.;
    float d = fitd(word, word_box, vec2(y, p.y), vec2(0), size);
    c = mix(c, i % 2 == 0 ? ground : echo, cover(d, f) * step(1., trail));
  }
  vec4 k = fiti(word_ink, word_box, vec2(x, p.y), vec2(0), size); float d = fitd(word, word_box, vec2(x, p.y), vec2(0), size);
  c = mix(c, ground, cover(d - 14., f)); c = mix(c, face, cover(k.x, f)); c = mix(c, bar, cover(k.y, f));
  if (rows > 1.) c = mix(c, ground, cover(min(fract((p.y + 720.) / h), 1. - fract((p.y + 720.) / h)) * h - 5., f));
  return vec4(c, 1.);
}
