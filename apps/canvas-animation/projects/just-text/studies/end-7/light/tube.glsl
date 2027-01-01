// The screen of an old monitor whose beam writes the letters. ends, who: the pieces of their lines and which letter each belongs to; power: how bright each letter
// is written now; stay: what is left of it in the phosphor, which goes from blue-white to yellow-green while it dies. glass: scratches, dust and a hand on the glass.
uniform sampler2D glass; uniform vec4 ends[24]; uniform float who[24]; uniform int count; uniform float clock_, bulge, shake, lit, hand; uniform vec3 power, stay, fresh, old_, grid, coalLight; uniform vec4 coal;
vec3 strokes(vec2 p) {
  vec3 m = vec3(1e4);
  for (int i = 0; i < count; i++) { vec2 a = ends[i].xy, v = ends[i].zw - a; float d = length(p - a - v * clamp(dot(p - a, v) / dot(v, v), 0., 1.)); int k = int(who[i]); m[k] = min(m[k], d); }
  return m;
}
vec4 picture(vec2 p) {
  vec2 q = p * (1. + bulge * dot(p, p) / 2.1e6); q.x += shake * (noise(vec2(floor(q.y / 9.), clock_ * 60.)) - .5) * smoothstep(.55, .9, noise(vec2(q.y * .006, clock_ * 9.)));
  vec3 m = strokes(q), o = vec3(0.);
  vec2 g = abs(fract(q / 160. + .5) - .5) * 160., h = abs(fract(q / vec2(32., 160.) + .5) - .5) * vec2(32., 160.);                       // the grid etched into the screen
  o += grid * (line(min(g.x, g.y), 1.6) * .5 + (cover(max(h.x - .8, h.y - 8.), px) + cover(max(abs(fract(q.y / 32. + .5) - .5) * 32. - .8, g.x - 8.), px)) * .4) * (.35 + .65 * exp(-dot(q, q) / 9e5));
  float raster = .72 + .28 * smoothstep(.2, .5, abs(fract(p.y / 5.) - .5));
  for (int i = 0; i < 3; i++) {
    float d = m[i], w = 0., s = 0.;
    for (int k = 0; k < 4; k++) { float r = float(k) * 21.; float e = abs(d - r); w += line(e, k == 0 ? 7. : 3.4) * (k == 0 ? 1.5 : .95 - .16 * float(k)) + .13 * halo(e, 13.); s += exp(-e / 7.) * (1. - .2 * float(k)); }
    o += (fresh * w * 1.35 + vec3(1.) * line(d, 4.) * 1.6 + fresh * .20 * exp(-max(d - 60., 0.) / 90.)) * power[i];
    o += mix(old_, fresh, .15) * s * .62 * stay[i];
  }
  o *= raster;
  float far = length(p - coal.xy); vec3 red = coalLight * coal.w / (1. + pow(far / 330., 2.)); vec3 k = pic(glass, p).rgb; float scratch = dot(k, vec3(.33));
  float near_ = 0.; for (int i = 0; i < 3; i++) near_ += (power[i] + .3 * stay[i]) / (1. + pow(max(m[i] - 50., 0.) / 210., 2.));
  o += scratch * (fresh * near_ * .55 + red * hand * 5.);                                                          // light catches in what is on the glass
  float edge = max(abs(p.x) / 1280., abs(p.y) / 720.); vec2 c = abs(p) - vec2(1130., 570.); float corner = length(max(c, 0.)) - 130.; o *= smoothstep(20., -60., corner);
  o += (vec3(.012, .016, .022) + red * .05) * smoothstep(-10., 60., corner) * (.6 + .8 * noise(p * .5));
  return vec4(o * lit, 1.);
}
