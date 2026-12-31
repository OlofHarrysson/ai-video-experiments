// A picture in big blocks, each with a lit and a dark edge; row by row they come down.
uniform sampler2D src; uniform float cell, fall, seed; uniform vec3 joint;
vec4 picture(vec2 p) {
  float col_ = floor(p.x / 160.), drop = fall * floor(hash(vec2(col_, 5.)) * 4.) / 3.; p.y -= drop; if (p.y < -720.) return vec4(joint, 1.);
  vec2 id = floor(p / cell), v = p - (id + .5) * cell; vec3 c = pic(src, (id + .5) * cell).rgb; float h = cell * .5, e = cell * .10;
  c = mix(c, mix(c, vec3(1.), .55), cover(h - e - max(-v.x, -v.y) , px)); c = mix(c, c * .28, cover(h - e - max(v.x, v.y), px));
  return vec4(c, 1.);
}
