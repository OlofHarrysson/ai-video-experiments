// A word behind a blind. open 0 closed, 1 open; the slats carry their own dark print of the same word, turned round.
uniform sampler2D word; uniform float open_, count, slip; uniform vec3 ground, face, slat, edge, shade;
vec4 picture(vec2 p) {
  float h = 1440. / count, i = floor(p.y / h + .5), y = p.y - i * h, half_ = h * .5 * (1. - open_);
  vec3 c = mix(ground, face, cover(sd(word, p), px * 1.5));
  c = mix(c, shade, cover(abs(y - h * .1) - half_ - 4., px));
  vec2 q = vec2(-p.x + slip * (hash(vec2(i, 3.)) - .5), i * h + y / max(1. - open_, .05)); 
  vec3 s = mix(slat, shade, cover(sd(word, q), px * 2.)); s = mix(s, edge, cover(abs(y + half_ - 7.) - 7., px));
  return vec4(mix(c, s, cover(abs(y) - half_, px)), 1.);
}
