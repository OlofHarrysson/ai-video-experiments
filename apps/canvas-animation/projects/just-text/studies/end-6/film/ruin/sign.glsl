// A road sign, point down, with the word squeezed into it; its rim goes on across the whole field.
uniform sampler2D word; uniform float size, phase; uniform vec3 red, white, field, other;
vec4 picture(vec2 p) {
  vec2 q = p / size; q.y += 90.; float d = max(-q.y - 560., dot(vec2(abs(q.x), q.y), normalize(vec2(1.30, 1.))) - 560.) ; float f = px / size * 1.5;
  vec3 c = mix(field, other, stripes(d / 150. - phase * .5, f / 150.)); c = mix(c, white, cover(d - 50., f)); c = mix(c, red, cover(d, f));
  float narrow = clamp(1. - (q.y + 480.) / 1450., .1, 1.); vec2 w = vec2(q.x / (.62 * narrow / .78), (q.y + 170.) * 2.35); w.y = (q.y + 235.) * 2.6;
  c = mix(c, white, cover(sd(word, w), f * 3.));
  return vec4(c, 1.);
}
