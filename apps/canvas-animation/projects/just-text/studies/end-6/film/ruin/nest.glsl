// A word in the hole of a word in the hole of a word. phase 0 to 1 dives one level.
uniform sampler2D word; uniform vec4 hole; uniform float phase, turn_; uniform vec3 ground[4], face[4]; uniform float start;   // hole: middle x, y, half width, half height
vec4 picture(vec2 p) {
  vec2 k = hole.zw / vec2(1280., 720.), fix_ = hole.xy / (1. - k); vec2 q = fix_ + (p - fix_) * pow(k, vec2(phase)); float f = px * 1.5; vec3 c = vec3(0.);
  for (int i = 0; i < 6; i++) {
    int j = (i + int(start)) % 4; vec2 e = abs(q) - .5 * D; if (i == 0 || max(e.x, e.y) < 0.) { c = mix(ground[j], face[j], cover(sd(word, q), f)); }
    q = (q - hole.xy) / k; f /= min(k.x, k.y);
  }
  return vec4(c, 1.);
}
