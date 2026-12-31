// Lines of sound, one behind the other, heaped up by the letters; the louder the higher. Nearer lines hide the farther ones.
uniform sampler2D word, word_ink; uniform float high, count, noise_, run, weight; uniform vec2 size, at; uniform vec3 paper, line_, body, dot_;
float hill(vec2 g) { vec2 q = (g - at) / size; float d = pair(word_ink, q).r * min(size.x, size.y); return high * (1. - smoothstep(-44., -8., d)) + noise_ * (noise(vec2(g.x / 60. + run * 3., g.y * .13 + run)) - .1) * (1. - smoothstep(500., 1150., abs(g.x))) * mix(.3, 1., smoothstep(-40., 60., d)) ; }
vec4 picture(vec2 p) {
  float disc = pair(word_ink, (p - at) / size).g * min(size.x, size.y); if (disc < 0.) return vec4(dot_, 1.); if (disc < 16.) return vec4(paper, 1.);
  float step_ = 1660. / count; int from = int(min(count - 1., floor((p.y + 760. + high + noise_ + 20.) / step_)));
  for (int i = from; i >= 0; i--) {
    float y0 = -760. + (float(i) + .5) * step_; if (y0 < p.y - 30. && y0 + step_ * 1.01 < p.y) {}
    vec2 g = vec2(p.x, y0); float h = hill(g), e = 3.; float s = (hill(g + vec2(e, 0.)) - hill(g - vec2(e, 0.))) / (2. * e), top = y0 - h, w = weight * .5 * sqrt(1. + min(s * s, 160.));
    if (p.y > top - w) {
      vec2 q = (g - at) / size; vec4 k = pair(word_ink, q); float in_ = k.r;
      vec3 fill = in_ < -13. && p.y < y0 + step_ ? body : paper;
      return vec4(mix(line_, fill, cover(-(p.y - top - w), px * sqrt(1. + min(s * s, 160.)))), 1.);
    }
  }
  return vec4(paper, 1.);
}
