// A key in a sheet of keys. tall: how large its top looks, above 1 it stands up, below 1 it has been driven into its shaft. dent: how far the sheet goes along.
uniform sampler2D word; uniform vec4 word_box; uniform float tall, dent, run, rows; uniform vec2 key, away, pitch;
float level(vec2 p) { vec2 e = pow(abs(p / key), vec2(9.)); return pow(e.x + e.y, 1. / 9.); }
vec4 picture(vec2 p) {
  float s = 1.; for (int i = 0; i < 6; i++) s = level(p - away * (1. - s));                        // the shaft leads away to one side
  float f = px * 1.4, m = min(tall, 1.); vec3 c;
  vec2 u = (p - away * (1. - tall)) / tall; float top = (level(u) - 1.) * key.y * tall;
  if (top < 0.) {                                                                                  // the key
    c = mix(R, K, cover(top + 14. * tall, f)); c = mix(c, W, cover(top + 34. * tall, f));
    return vec4(mix(c, K, cover(fitd(word, word_box, u, vec2(0), key * vec2(.84, .80)) * tall, f)), 1.);
  }
  if (tall < 1. ? s < 1. : s < tall && s >= 1. || s < 1.) {                                         // the walls: of the shaft, or of the standing key
    float z = rows / max(s, .02) - run, w = stripe(z * .5, px * rows * .5 / (s * s * key.y) * 1.5); bool lie = abs((p.x - away.x * (1. - s)) / key.x) > abs((p.y - away.y * (1. - s)) / key.y);
    return vec4(mix(K, lie ? R : W, w), 1.);
  }
  vec2 q = p * (1. + dent * exp(-(s - 1.) * 1.7)); f *= 1. + 2. * dent;                               // the sheet
  vec2 id = floor(q / pitch + .5), v = q - id * pitch; float cap = roundd(v, pitch * .5 - 12., 60.); int k = int(mod(id.x + id.y * 2., 3.));
  vec3 face = k == 0 ? R : k == 1 ? W : K, ink = k == 1 ? K : W;
  c = mix(K, k == 2 ? W : face, cover(cap, f)); c = mix(c, k == 1 ? R : K, cover(cap + 16., f)); c = mix(c, face, cover(cap + 30., f)); 
  c = mix(c, ink, cover(fitd(word, word_box, v, vec2(0), pitch * .5 - vec2(70, 64)), f));
  return vec4(mix(c, K, cover((s - 1.) * key.y - 26., px)), 1.);
}
