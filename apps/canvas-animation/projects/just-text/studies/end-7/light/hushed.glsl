// The word is one bent tube of light, and the noise stands on it like iron on a magnet, in three coats. Less and less of it, until there is only the line.
uniform vec4 seg[112]; uniform float along[112]; uniform float count, loud, core, clock_, lit; uniform vec3 near_, mid_, tip, white;
vec4 picture(vec2 p) {
  float best = 1e9, s = 0., side = 0.;
  for (int i = 0; i < int(count); i++) {
    vec2 a = seg[i].xy, b = seg[i].zw, v = b - a; float L = length(v); v /= L; float t = dot(p - a, v), c = clamp(t, 0., L); vec2 r = p - a - v * c; float d = dot(r, r);
    if (d < best - .01) { best = d; float n = dot(p - a, vec2(-v.y, v.x)), e = t - c; side = sign(n); s = along[i] + c + sign(e) * atan(abs(e), abs(n)) * 95.; }
  }
  float d = sqrt(best); vec3 o = vec3(0.);
  if (loud > 1.) for (int k = 0; k < 3; k++) {
    float gap = k == 0 ? 7.5 : k == 1 ? 11. : 17., i = floor(s / gap), x = abs(fract(s / gap) - .5) * gap, f = float(k);
    float swell = .30 + .70 * noise(vec2(i * gap * .011 + side * 40. + f * 9., clock_ * 2.5 + f)), h = hash(vec2(i + f * 311., side * 3. + 7. + floor(clock_ * 12.)));
    float high = core * 1.7 + loud * (k == 0 ? .42 : k == 1 ? .72 : 1.15) * swell * (.25 + .75 * h);
    float u = clamp((d - core * 1.7) / max(loud * .8, 1.), 0., 1.);
    o += dye(u, near_, mid_, tip) * clamp((gap * .17 - x) / px + .5, 0., 1.) * clamp((high - d) / px + .5, 0., 1.) * step(core * 1.45, d) * (1.25 - .8 * u);
  }
  o += white * 1.7 * cover(d - core * .55, px) + white * .5 * line(d - core, max(core * .12, 3.)) + mix(near_, white, .3) * .34 * halo(max(d - core * .5, 0.), 60. + loud * .1) ;
  return vec4(o * lit, 1.);
}
