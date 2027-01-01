// All it has ever said, line over line, and the word is where there is nothing. row: a line of type that repeats after `period`; open_: how far the silence reaches
// beyond the letters; near its edge the type is pushed aside and glows.
uniform sampler2D word, row; uniform float period, open_, clock_, lit, speed, ember; uniform vec3 hot, mid_, low; uniform vec4 stop, place; uniform float reach;
float silence(vec2 p) { float w = sd(word, (p - place.xy) / place.z) * place.z, r = length(p - stop.xy); return min(max(w, r - reach), r - stop.z) - open_; }
vec4 picture(vec2 p) {
  float d = silence(p), e = 4.; vec2 n = normalize(vec2(silence(p + vec2(e, 0.)) - d, silence(p + vec2(0., e)) - d) + 1e-5); vec3 o = vec3(0.);
  for (int k = 0; k < 3; k++) {
    float f = float(k), z = k == 0 ? .34 : k == 1 ? .56 : 1.02, tall = 84. * z;                    // far, nearer, near
    float push_ = (30. + 34. * f) * exp(-max(d, 0.) / (50. + 30. * f)); vec2 q = p - n * push_;
    float r = floor(q.y / tall), y = q.y - (r + .5) * tall, way = hash1(r + 31. * f) < .5 ? -1. : 1., v = (.5 + hash1(r * 3. + f)) * speed * way * (.6 + .5 * f);
    float x = q.x / z + v * clock_ + hash1(r * 7. + f) * period; x = mod(x, period) - period * .5;
    float t = sd(row, vec2(x, y / z)) * z, on = k == 2 ? step(hash1(r * 11. + 4.), .16) : k == 1 ? step(hash1(r * 5. + 2.), .55) : 1.;
    float near_ = exp(-max(d, 0.) / 46.), a = cover(t, px * 1.2) * on * smoothstep(-1., 3., d - 3. * f);
    float beat_ = .55 + .75 * noise(vec2(q.x * .0024 - clock_ * 3. * way, r * 1.7 + f * 9.));
    vec3 c = mix(mix(low, mid_, f * .5) * (.42 + .42 * f) * beat_, hot * 1.9, near_ * .95);
    o = k == 0 ? c * a : mix(o * (1. - .45 * on * cover(t - 10., 8.)), c, a); o += c * .06 * on * halo(t, 16.) * smoothstep(0., 8., d);
  }
  o += ember * (mix(hot, mid_, .55) * .60 * exp(-abs(d) / 5.) + mid_ * .13 * exp(-abs(d) / 38.) * step(0., d)) * (.55 + .9 * noise(p * .02 + clock_ * 9.));
  return vec4(o * lit, 1.);
}
