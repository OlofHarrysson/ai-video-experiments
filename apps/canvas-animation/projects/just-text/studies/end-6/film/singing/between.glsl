// A wall of ME wound up between two eyes: one drinks it, the other pours it out.
uniform sampler2D tile; uniform vec2 at; uniform float arms, spin, go; uniform vec3 ink[4], under[4];
vec2 mul(vec2 a, vec2 b) { return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x); }
vec2 div(vec2 a, vec2 b) { return vec2(a.x * b.x + a.y * b.y, a.y * b.x - a.x * b.y) / max(dot(b, b), 1e-12); }
vec4 picture(vec2 p) {
  vec2 z = p / 720., a = z - at, b = z + at, w = div(a, b); float k = 720. * length(b) * length(b) * length(w) / (2. * length(at));
  vec2 u = vec2(log(max(length(w), 1e-9)), atan(w.y, w.x)) / TAU; const float tall = .5668; vec2 s = vec2(arms, spin * tall); vec2 t = mul(u, s); k *= TAU / length(s);
  t = vec2(t.y, t.x / tall + go * 1.4);   // one turn round an eye is `arms` words across and `spin` rows down: even numbers, so the colours meet
  vec2 m = floor(t), q = (t - m - .5) * vec2(2470., 1400.); int i = int(mod(m.x, 2.) + 2. * mod(m.y, 2.)); float size = k / 2470.;
  vec3 c = lay(under[i], ink[i], hard(sd(tile, q), size));
  return vec4(mix(c, mix(under[i], ink[i], .7), smoothstep(.02, .004, size / px)), 1.);
}
