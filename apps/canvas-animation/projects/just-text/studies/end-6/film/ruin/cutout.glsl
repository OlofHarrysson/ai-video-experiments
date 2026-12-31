// The word is missing from the picture: a hole with thickness, and behind it nothing.
uniform sampler2D word, src; uniform vec2 depth; uniform float grow; uniform vec3 behind, wall;
vec4 picture(vec2 p) {
  vec3 c = pic(src, p).rgb; float h = cover(sd(word, p) - grow, px * 1.4), in_ = 1.;
  for (int i = 1; i <= 24; i++) in_ = min(in_, cover(sd(word, p - depth * float(i) / 24.) - grow, px * 1.4));
  return vec4(mix(c, mix(wall, behind, in_), h), 1.);
}
