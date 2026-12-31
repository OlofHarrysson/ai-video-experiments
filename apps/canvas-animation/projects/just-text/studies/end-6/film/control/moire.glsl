// One exact drawing laid over itself, a little turned; where two lines meet they cancel.
uniform sampler2D word; uniform vec4 copy_[4]; uniform int copies; uniform float fat; uniform vec3 one, two, back;   // x, y, size, turn
vec4 picture(vec2 p) {
  float n = 0., first = 0.;
  for (int i = 0; i < copies; i++) { vec2 q = turn(-copy_[i].w) * (p - copy_[i].xy) / copy_[i].z; float a = cover(sd(word, q) - fat, px / copy_[i].z); n = n + a - 2. * n * a; if (i == 0) first = a; }
  return vec4(mix(back, mix(two, one, first), n), 1.);
}
