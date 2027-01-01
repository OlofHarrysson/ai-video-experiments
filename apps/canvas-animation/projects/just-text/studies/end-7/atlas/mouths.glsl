// Eight mouths in two rows of four. pick_: which drawing each one takes, 0 to 4; size: how far it is blown up; shift: how far it is pushed. ids: whose lips a place belongs to. With over = 1 they stand on the picture `ground`, and a mouth with pick_ -1 is not there yet.
uniform sampler2D a, b, c, d, e, ids1, ids2, ground; uniform float pick_[8], size[8], seed, zoom, rot, over; uniform vec2 shift[8], pivot;
vec3 take(int k, vec2 q) { return k == 0 ? drawing(a, q) : k == 1 ? drawing(b, q) : k == 2 ? drawing(c, q) : k == 3 ? drawing(d, q) : drawing(e, q); }
float mine(int k, int i, vec2 q) {                    // 1 where the place belongs to mouth i of drawing k
  vec2 u = (q / D + .5) * vec2(1280., 720.) - .5, f = fract(u); ivec2 t = ivec2(floor(u)); float s = 0.;
  for (int y = 0; y < 2; y++) for (int x = 0; x < 2; x++) { ivec2 w = clamp(t + ivec2(x, y), ivec2(0), ivec2(1279, 719)); float v = k < 3 ? texelFetch(ids1, w, 0)[k] : texelFetch(ids2, w, 0)[k - 3]; s += (abs(v - float(i + 1)) < .5 ? 1. : 0.) * (x == 0 ? 1. - f.x : f.x) * (y == 0 ? 1. - f.y : f.y); }
  return smoothstep(.25, .75, s);
}
vec4 picture(vec2 p) {
  vec3 o = over > 0. ? pic(ground, p).rgb : vec3(0.); p = pivot + turn(-rot) * (p - pivot) / zoom;
  for (int i = 0; i < 8; i++) {
    vec2 m = vec2((float(i % 4) - 1.5) * 640., (float(i / 4) - .5) * 720.), v = (p - m - shift[i]) / size[i], h = abs(v) - vec2(320., 360.); if (max(h.x, h.y) > 110.) continue;
    if (pick_[i] < 0.) continue; int k = int(pick_[i]); vec2 q = m + v; if (max(abs(q.x) - 1280., abs(q.y) - 720.) > 0.) continue;
    vec3 c = take(k, boil(q, seed + float(i) * 3.)); float in_ = mine(k, i, q);
    o = over > 0. ? mix(o * (1. - .30 * (mine(k, i, m + v / 1.03) + mine(k, i, m + v / 1.07))), c, in_) : max(o, c * in_);
  }
  return vec4(o, 1.);
}
