// A smashed pane. cells: r = number of the splinter, g = distance to its edge. Every splinter flies on its own; more and more of them carry a whole other word.
uniform sampler2D cells, zero, w0, w1, w2, w3, w4, w5, behind; uniform vec4 mid[64]; uniform float n, burst, open_, mixed, spin; uniform vec3 crack, side;
vec3 held(int k, vec2 v) { return k == 0 ? pic(w0, v).rgb : k == 1 ? pic(w1, v).rgb : k == 2 ? pic(w2, v).rgb : k == 3 ? pic(w3, v).rgb : k == 4 ? pic(w4, v).rgb : pic(w5, v).rgb; }
float inside(vec2 s, int i) {                             // soft edge of splinter i, from the four nearest points of the map
  vec2 t = (s / D + .5) * vec2(textureSize(cells, 0)) - .5; ivec2 b = ivec2(floor(t)); vec2 f = t - vec2(b); float o = 0.;
  for (int j = 0; j < 4; j++) { ivec2 e = ivec2(j & 1, j >> 1); vec2 v = texelFetch(cells, clamp(b + e, ivec2(0), textureSize(cells, 0) - 1), 0).rg;
    o += (int(v.r + .5) == i ? v.g : -v.g) * (e.x == 1 ? f.x : 1. - f.x) * (e.y == 1 ? f.y : 1. - f.y); }
  vec2 a = .5 * D - abs(s); return min(o, min(a.x, a.y));
}
vec4 picture(vec2 p) {
  vec3 c = pic(behind, p).rgb; float f = px * 1.5;
  for (int i = 0; i < int(n); i++) {
    vec4 m = mid[i];                                     // centre x, y, two random numbers
    float g = burst * (.55 + m.z), a = (m.w - .5) * spin * g, z = 1. + g * g * (m.z * .9 - .25);
    vec2 to = m.xy * (1. + g * 1.15) + vec2(0., g * g * 620. * (.3 + m.w));
    float fx = cos(g * 3.2 * (m.w - .3)); if (abs(fx) < .06) continue;      // it turns over: flat, so it only gets narrow
    float k = z * min(1., abs(fx));
    if (burst > 0.) { vec2 sh = turn(-a) * (p - to - vec2(20., 26.) * min(1., burst * 6.)) / z; sh.x /= fx; c = mix(c, side, cover(-(inside(sh + m.xy, i) - open_) * k, f)); }
    vec2 q = turn(-a) * (p - to) / z; q.x /= fx; vec2 s = q + m.xy; float e = inside(s, i) - open_; if (e * k < -f) continue;
    bool other = fract(m.w * 7.31) < mixed;
    vec3 x = other ? held(i % 6, turn((m.z - .5) * 1.5) * (s - m.xy) * mix(7., 3.3, smoothstep(150., 800., length(m.xy - vec2(330., 30.))))) : pic(zero, s).rgb;
    c = mix(c, mix(crack, x, cover(-(e - 7. * step(3., open_)) * k, f)), cover(-e * k, f));
  }
  return vec4(c, 1.);
}
