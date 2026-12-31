// OUT OF. act 0 it bursts round a hole, 1 it is wrung round the hole while copies come out, 2 inside out.
uniform sampler2D word, me; uniform float g, n, swell, burst, wring, hole; uniform int act;
const vec2 H = vec2(0., -10.);
vec3 inked(float d, float k, vec3 ground, vec3 ink, float t) {
  d *= k; vec3 c = lay(ground, NIGHT, hard(d - 22., 1.)); c = lay(c, ink, hard(d, 1.));
  return c; }
vec4 picture(vec2 p) {
  vec3 c; vec2 v = p - H; float r = length(v), a = atan(v.y, v.x);
  vec3 rays = lay(PINK, VIOLET, stripes(a * 11. / TAU + .35 * sin(r / 190. - n * .4) , .5)); rays = lay(rays, NIGHT, stripes(a * 11. / TAU + .35 * sin(r / 190. - n * .4) + .03, .06) ); rays = lay(rays, NIGHT, stripes(a * 11. / TAU + .35 * sin(r / 190. - n * .4) + .53, .06) );
  if (act == 0) {
    vec2 q = H + v * pow(r / 720., burst); q += 18. * vec2(sin(q.y / 200. + n * .5), 0.);
    float d = sd(word, q);
    c = lay(rays, NIGHT, edge(d - 24.)); c = lay(c, ACID, edge(d));
    c = lay(c, NIGHT, edge(d + 22.) * edge(-d - 30.)); if (g > 4.5) c = lay(c, hex(0x2FA800), edge(d + 44.) * stripes((r - n * 26.) / 120., .42));
    float h = r - 330.; 
    c = lay(c, NIGHT, edge(r - 300. + 14. * sin(a * 7. + n)));
    c = lay(c, PINK, edge(r - 262.) * stripes((r - n * 24.) / 130., .5));
  } else if (act == 1) {
    c = rays;
    for (int k = 0; k < 4; k++) { float K = float(k), e = K - fract(g / 5.5) * 0. + g * .16 - .5; float S = pow(1.9, e); vec2 u = turn(wring * exp(-r / (520. * S)) * 2.2 * (k % 2 == 0 ? 1. : -1.) + .16 * (K - 1.)) * v / S; float d = sd(word, u + H) * S;
      vec3 ink = k == 0 ? CREAM : k == 1 ? PINK : k == 2 ? ACID : VIOLET;
      c = lay(c, NIGHT, edge(d - 24.)); c = lay(c, ink, edge(d)); c = lay(c, NIGHT, edge(d + 20.) * edge(-d - 28.)); }
  } else {
    // inside out: the word turned through a circle; in the middle, where the rim of the frame has gone, it comes out anew
    float R = hole; vec2 z = v * R * R / max(r * r, 1.); z = turn(.16 * sin(n * .4)) * z; z.x += 30. * sin(z.y / 180. + n * .5); float d = sd(word, z + H);
    c = lay(PINK, NIGHT, stripes(log(max(r, 1.)) * 5. - n * .17, .5));
    c = lay(c, NIGHT, edge(d - 24.)); c = lay(c, ACID, edge(d)); c = lay(c, NIGHT, edge(d + 20.) * edge(-d - 29.)); c = lay(c, hex(0x2FA800), edge(d + 44.) * stripes(-d / 60. + n * .1, .4));
    float rim = r - R * R / 1460. * .92; vec2 q = v / wring; q.x += 24. * sin(q.y / 200. + n * .5); d = sd(word, q + H) * wring;
    vec3 i = lay(VIOLET, hex(0x4A00D8), stripes(atan(v.y, v.x) * 12. / TAU + n * .05, .5)); c = lay(c, NIGHT, edge(rim - 26.)); c = lay(c, i, edge(rim));
    c = lay(c, NIGHT, edge(d - 24.)); c = lay(c, CREAM, edge(d)); c = lay(c, PINK, edge(d + 14.) * edge(-d - 26.));
  }
  return vec4(c, 1.);
}
