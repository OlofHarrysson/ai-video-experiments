// The outlines of a word running outwards from it, for ever: a ground made of the word itself. Several plates at different depths.
uniform vec3 one, two, three, four; uniform float gap, run, big;
vec4 picture(vec2 p) {
  vec3 c = one;
  for (int i = 0; i < 4; i++) { float s = big * pow(1.55, float(3 - i)); vec2 q = turn(roll * float(i + 1)) * (p + shift * float(i)) / s; float h = sd(word, q);
    float k = fract(h / gap - run * (.6 + .3 * float(i))); if (h > 8. && h < gap * 1.8 && k < .52) c = i % 3 == 0 ? two : i % 3 == 1 ? three : four; }
  return vec4(c, 1);
}
