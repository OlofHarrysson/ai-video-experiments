// The word goes, its hollow stays in the wall, and its tail is still caught on the full stop: it is pulled long and thin.
uniform sampler2D whole, word, tail, middle; uniform float when, lag, taut, twang, tip, size, shake; uniform vec3 dot_; uniform vec3 wall, hollow, line_, face, rim, pin;
float gone(float x) { float u = max(when - lag * (x + 1280.) / 2560., 0.); return 74. * pow(u, 2.2); }
vec4 picture(vec2 p) {
  p = p / size; float g = px / size; float w = max(sd(whole, p), abs(p.x) - 1278.);
  vec3 c = lay(wall, hollow, cover(w, g)); c = lay(c, line_, cover(abs(w + 34.) - 4., g)); c = lay(c, line_, cover(abs(w + 62.) - 3., g));
  p.y -= shake;
  float jx = -830. - gone(-830.), u = (p.x - jx) / (tip - jx), qx = mix(-830., 1150., clamp(u, 0., 1.));
  float mid = texture(middle, vec2((clamp(u, 0., 1.) * 49. + .5) / 50., .5)).r, thin = mix(1., .16, taut);
  float shown = mix(mid, mix(340., 90., u), taut) + twang * sin(u * PI * 3.) * u * (1.15 - u);
  vec2 q = vec2(qx + (u < 0. ? min(p.x - jx, 0.) : u > 1. ? p.x - tip : 0.), mid + (p.y - shown) / thin);
  float d = sd(tail, q), f = max(fwidth(q.y), 1e-3) * 1.; f = max(g / thin, g);
  float dt = d * thin; if (tip > jx + 40. && u > 0.) { c = lay(c, rim, cover(dt - 15., g)); c = lay(c, face, cover(d, f)); }
  float a = -1700., b = 6000.; for (int i = 0; i < 22; i++) { float m = .5 * (a + b); if (m - gone(m) < p.x) a = m; else b = m; }
  if (a < 1330. && a > -1300.) { q = vec2(a, p.y); float e = gone(a + 1.) - gone(a - 1.), s = max(sd(word, q), -1276. - a); f = g; s /= mix(1., length(slope(word, q) / vec2(1. - min(e * .5, 0.), 1.)), 1.) + 1e-3; s = clamp(s, -400., 400.);
    c = lay(c, rim, cover(s - 15., g)); c = lay(c, face, cover(s, g)); }
  float o = length(p + vec2(0., shake) - dot_.xy) - dot_.z; c = lay(c, rim, cover(o - 15., g)); c = lay(c, pin, cover(o, g));
  return vec4(c, 1.);
}
