// The drawing burns: its own outline, let go upwards five times, each further, thinner and in the next ink; the drawing itself flickers with them.
uniform sampler2D word, word_ink; uniform vec2 size, at; uniform float tall, wild, thin, bend; uniform vec3 flames[5]; uniform vec3 ground, ink1, ink2, gap; uniform float line;
float tongue(float x) { float a = noise(vec2(x / 150., beat * 1.2)), b = noise(vec2(x / 62. + 9., beat * 1.8)); return .12 + 1.25 * pow(1. - abs(2. * a - 1.), 2.6) + .5 * pow(1. - abs(2. * b - 1.), 3.); }
vec2 blow(vec2 p, float u, float far) {
  float h = clamp((500. - p.y) / 1200., 0., 1.);
  float a = noise(vec2(p.x / 210., p.y / 300. + beat * 2. + u * 3.)) - .5, b = noise(vec2(p.x / 90. + 7., p.y / 210. + beat * 3.)) - .5;
  return p + vec2((a * wild + b * wild * .35) * (far + bend * h), far * tall * tongue(p.x + 60. * sin(p.y / 130. + beat * 2.)));
}
vec4 picture(vec2 p) {
  p -= at; float f = px * 1.5, k = min(size.x, size.y); vec3 c = ground;
  for (int i = 4; i >= 0; i--) {
    float u = float(i + 1) / 5.; float d = 1e5;
    for (int j = 0; j < 14; j++) { float w = u * (1. - float(j) / 14.); vec2 q = blow(p, 0., w); d = min(d, sd(word, q / size) * k + w * w * thin); }
    c = mix(c, flames[i], cover(d - 30. * (1. - u), f));
  }
  vec2 q = blow(p, 0., 0.) / size; float d = sd(word, q) * k;
  c = mix(c, gap, cover(d - line, f)); vec4 v = inks(word_ink, q) * k;
  c = mix(c, ink1, cover(v.r, f)); c = mix(c, ink2, cover(v.g, f));
  return vec4(c, 1.);
}
