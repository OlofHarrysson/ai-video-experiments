// A slab that breaks along its crack: the halves part and `under` looks through.
uniform sampler2D word, under; uniform vec4 word_box; uniform float open_, slide, turn_, teeth; uniform vec2 size; uniform vec3 ground, face, lip;
float crack(float x) { float t = x / 230. + 40., i = floor(t), u = t - i; return mix(hash(vec2(i, 5.)) - .5, hash(vec2(i + 1., 5.)) - .5, u) * 330. + x * .12; }
vec4 picture(vec2 p) {
  float f = px * 1.3; vec3 c = pic(under, p).rgb;
  for (int s = -1; s <= 1; s += 2) {
    float S = float(s); vec2 q = turn(-S * turn_) * (p - vec2(S * slide, S * open_)); float e = (crack(q.x) - q.y) * S;   // below 0 on this half
    vec3 g = mix(ground, face, cover(fitd(word, word_box, q, vec2(0), size), f));
    vec2 z = q - vec2(0, S * -54.); float side = (crack(z.x) - z.y) * S;
    if (side < 0. && e > 0.) c = mix(c, stripe(q.x / 40., px / 26.) > .5 ? lip : K, step(1., open_));
    c = mix(c, K, cover(e - 9., f)); c = mix(c, g, cover(e, f));
  }
  return vec4(c, 1.);
}
