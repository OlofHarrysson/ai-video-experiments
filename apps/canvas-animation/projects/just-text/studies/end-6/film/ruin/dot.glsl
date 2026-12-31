// A black dot that carries the word on its round belly; full stops all round it swell until everything is black.
uniform sampler2D word; uniform float r, many, zoom; uniform vec3 ground, black, face;
vec4 picture(vec2 p) {
  vec3 c = ground; float g = 2. * 430.; vec2 id = floor(p / g + .5), v = p - id * g;
  if (id != vec2(0.)) c = mix(c, black, cover(length(v) - many, px));
  float l = length(p) / r; c = mix(c, black, cover(length(p) - r, px));
  if (l < .999) { vec2 q = p / r * (asin(l) / max(l, 1e-3)) * 1010. / zoom; c = mix(c, face, cover(sd(word, q), px * 1010. / zoom / r * 1.8)); }
  return vec4(c, 1.);
}
