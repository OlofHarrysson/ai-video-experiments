// An EXIT sign whose I is a door. Behind it hangs the same sign, turned a quarter, and behind its door the same again. deep: doors gone through.
uniform sampler2D word; uniform vec4 word_box; uniform vec4 door; uniform float deep, ajar, run; uniform vec2 size;   // door: middle, half width, half height in frame pixels
// the door is made wide enough to hold the whole sign; the letters beside it give way
float sign_(vec2 q) { float x = q.x, k = 1.; if (x < -55.) { x = -1280. + (x + 1280.) * 1.193; k = .84; } else if (x > 655.) { x = 1280. - (1280. - x) * 1.146; k = .87; } else x = 182.3 + (x + 55.) * .538;
  return fitd(word, word_box, vec2(x, q.y), vec2(0), size) * k; }
vec4 picture(vec2 p) {
  float s = door.w / 1280.;
  mat2 A = s * mat2(0., 1., -1., 0.);                                   // one door further in
  vec2 c = inverse(mat2(1.) - A) * door.xy;
  float lod = floor(deep), u = fract(deep), k = pow(s, u);
  vec2 q = c + k * (turn(u * PI / 2.) * (p - c)); float f = px * k; int lv = int(lod);
  mat2 back = inverse(A); vec3 col = K;
  for (int i = 0; i < 6; i++) {
    float d = sign_(q), e = boxd(q - door.xy, door.zw);
    int m = lv % 3;
    vec3 g = m == 0 ? R : m == 1 ? K : W, ink = m == 0 ? W : m == 1 ? R : K, g2 = m == 0 ? K : m == 1 ? K : W;
    float ring = stripe(boxd(q - door.xy, door.zw) / 74. - run, f / 74. * 1.4) * step(26., d) * step(0., e);  // the wall runs into the door
    vec3 w = mix(g, m == 0 ? R * .0 : m == 1 ? R * .0 : R, ring * (m == 1 ? 0. : 1.));
    if (m == 1) w = mix(K, W, ring);
    w = mix(w, ink, cover(d, f));
    if (e > 0. && i > 0 || e > f) { col = w; break; }
    if (i == 0 && lv == 0 && ajar < 1.) {                               // the door leaf swings away from us round its left side
      float x = (q.x - door.x) / door.z * .5 + .5, y = (q.y - door.y) / door.w, a = 1. - ajar;
      float edge = a, tall = 1. - .28 * (x / max(a, .001)) * ajar;
      if (x < edge && abs(y) < tall) { float kn = length((q - door.xy - vec2(door.z * (2. * a * .84 - 1.), 0)) / vec2(max(a, .1), 1.)) - 34.; col = mix(mix(R, W, step(.5, ajar) * .0), W, cover(kn, f)); col = mix(col, K, cover(abs(min(edge - x, (tall - abs(y)) * 4.) - .0) * door.z * 2. - 9., f)); break; }
    }
    col = w;
    q = back * (q - door.xy); f /= s; lv++;
    if (f > 60.) break;
  }
  return vec4(col, 1.);
}
