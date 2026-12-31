// The striped word laid over itself, white where one of the two is and not where both are; when they meet it stands clear.
uniform sampler2D word, word_ink; uniform vec4 a, b; uniform float turnd; uniform vec3 paper, face, both, halo; uniform float grow, squash;   // a, b: x, y, scale x, scale y
vec4 picture(vec2 p) {
  p.y *= squash;
  vec2 q = turn(turnd) * (p - a.xy) / a.zw, r = turn(-turnd) * (p - b.xy) / b.zw;
  float x = cover(pair(word_ink, q).r - grow, px * squash / a.w), y = cover(pair(word_ink, r).r - grow, px * squash / b.w);
  float s = cover(min(sd(word, q), sd(word, r)) - 30., px);
  vec3 c = lay(paper, halo, s); c = lay(c, face, x + y - 2. * x * y); c = lay(c, both, x * y);
  return vec4(c, 1.);
}
