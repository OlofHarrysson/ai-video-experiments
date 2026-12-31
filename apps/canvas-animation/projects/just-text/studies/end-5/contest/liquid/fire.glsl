// Heat rises from a word, wavers and cools; r is the heat of the last frame.
uniform sampler2D last, word, wires; uniform float g, feed, start; uniform vec2 size;
vec4 picture(vec2 p) {
  if (start > .5) return vec4(smoothstep(14., 0., abs(sd(wires, p) + 7.)) * .9, 0., 0., 1.);
  float t = frame * .11; vec2 v = vec2(22. * (noise(vec2(p.x / 150., p.y / 170. + t * 9.)) - .5) + 16. * (noise(vec2(p.x / 60. + 9., p.y / 70. + t * 16.)) - .5), 27.);
  float h = cubic(last, p + v).r;
  h -= .012 + .055 * pow(noise(vec2(p.x / 95. + 3., p.y / 210. + t * 8.)), 2.) + .002 * h;
  float d = sd(word, p / size); h = max(h, smoothstep(6., -6., d) * feed);
  return vec4(clamp(h, 0., 1.2), 0., 0., 1.);
}
