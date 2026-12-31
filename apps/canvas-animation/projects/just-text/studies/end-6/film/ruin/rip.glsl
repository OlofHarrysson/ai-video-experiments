// Paper torn open along up to 4 lines: angle, offset, half width of the gap, slide. The torn edge shows the white core.
uniform sampler2D src, under; uniform vec4 rips[4]; uniform float n, seed, core; uniform vec3 paper;
vec4 picture(vec2 p) {
  vec2 q = p; float gap = -1e5, rim = -1e5;
  for (int i = int(n) - 1; i >= 0; i--) {
    vec4 k = rips[i]; vec2 al = vec2(cos(k.x), sin(k.x)), ac = vec2(-al.y, al.x); float s = dot(p, ac) - k.y, x = dot(p, al), side = sign(s);
    float open_ = k.z * (1. + .35 * tri(x / 1900. + hash1(float(i) + seed))) + jag(x, float(i) * 5. + seed + side * 2.) * min(1., k.z / 60.);
    if (k.z <= 0.) continue;
    gap = max(gap, open_ - abs(s)); rim = max(rim, open_ + core * (.4 + noise(vec2(x / 34., seed + side + float(i))) * 1.2) * step(0., side * (mod(float(i), 2.) * 2. - 1.)) - abs(s));
    q -= side * (ac * k.z * .55 + al * k.w);
  }
  vec3 c = picm(src, q).rgb; c = mix(c, paper, cover(-rim, px * 1.5));
  return vec4(mix(c, pic(under, p).rgb, cover(-gap, px * 1.5)), 1.);
}
