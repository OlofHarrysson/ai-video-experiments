// BREAK THE SCREEN: struck, its shards slip and bleed; then the screen shows itself, in itself, in itself.
uniform sampler2D word, next_; uniform float g, bass, slip, far_, turn_; uniform int act, last_level;
const vec2 HIT = vec2(505., -480.);
float box(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }
vec4 picture(vec2 p) {
  vec3 c;
  if (act == 0) {
    vec2 e = p - HIT; float r = length(e), a = atan(e.y, e.x) / TAU + .5;
    float ray = a * 17. + .35 * sin(a * 31.); float i = floor(ray), ring_ = pow(r / 300., .7) + .35 * hash1(i), j = floor(ring_);
    vec2 id = vec2(i, j); vec2 k = hash2(id + 3.) - .5;
    float gap = min(min(fract(ray), 1. - fract(ray)) * r * TAU / 17., min(fract(ring_), 1. - fract(ring_)) * 340.);
    vec2 q = p - slip * (normalize(e) * (30. + 90. * hash(id)) + k * 130.); q = HIT + turn(slip * k.x * .55) * (q - HIT) / (1. + slip * k.y * .35);
    float s = .97; float d = sd(word, q / s), red = sd(word, (q + vec2(26. + 40. * slip, 0.)) / s);
    bool flip = hash(id + 9.) < slip * .45;
    vec3 one = CYAN, two = BLACK; if (flip) { one = RED; two = CREAM; }
    c = two; c = lay(c, flip ? CYAN : RED, edge(red)); c = lay(c, two, edge(d - 12.)); c = lay(c, one, edge(d));
    // the dead lines of the panel, in the letters
    float bleed = r - slip * 700. + 260. * (noise(p / 120. + 3.) - .5);
    c = lay(c, two, stripes(p.x / 22., .45) * edge(d + 16.) * edge(bleed - 300.) * step(.05, slip));
    float crack = gap - 9. * slip * (1. + r / 900.); c = lay(c, BLACK, clamp(.5 - crack / px, 0., 1.) * step(.01, slip));
    // the liquid runs out of the cracks
    float ooze = r + 260. * (noise(p / 170. + 1.) - .5) + 70. * (noise(p / 60.) - .5) + 60. * sin(atan(e.y, e.x) * 11.) - max(0., slip - .3) * 620.;
    if (slip > .3) { c = lay(c, CREAM, edge(ooze - 34.)); c = lay(c, hex(0xFF1E8C), edge(ooze)); c = lay(c, BLACK, edge(ooze + 40.)); c = lay(c, hex(0xFF1E8C), edge(ooze + 90.) * stripes(-ooze / 74. - g * .3, .45)); }
    if (g < .5) c = lay(c, CREAM, edge(r - 210. - 130. * step(.5, fract(a * 13.)) * 1.) );
  } else {
    float K = .335; vec2 q = turn(turn_) * p * pow(K, fract(far_)) ; float size = pow(K, fract(far_)); int level = int(floor(far_));
    q /= 1.0; int L = level;
    for (int i = 0; i < 7; i++) { float b = box(q, vec2(1262., 706.) * K, 90. * K); if (b > 0. || L >= last_level) break; q = turn(.16) * q / K; size /= K; L++; }
    float w = px * size;
    int m = L % 3; vec3 one = m == 0 ? CYAN : m == 1 ? RED : BLACK, two = m == 0 ? BLACK : m == 1 ? CREAM : hex(0xFF1E8C);
    float d = sd(word, q);
    c = two; c = lay(c, one, clamp(.5 - d / w, 0., 1.));
    c = lay(c, two, stripes(-d / 40. + far_ * 2.0, .32) * clamp(.5 - (d + 18.) / w, 0., 1.));
    if (L >= last_level) { d = sd(next_, q / .9); c = lay(ULTRA, ORANGE, clamp(.5 - d / w, 0., 1.)); }
    else { float b = box(q, vec2(1262., 706.) * K, 90. * K); c = lay(c, CREAM, clamp(.5 - (b - 34.) / w, 0., 1.)); c = lay(c, BLACK, clamp(.5 - (b - 20.) / w, 0., 1.)); }
  }
  return vec4(c, 1.);
}
