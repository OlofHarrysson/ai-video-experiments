// A door of letters. It swings open towards us: behind it is wall. In that wall a door: behind it is wall. The bricks say NO.
uniform sampler2D word, word_ink; uniform vec4 word_box; uniform sampler2D no; uniform vec4 no_box;
uniform float swing[2]; uniform vec3 cam; uniform float depth, slam, yaw; uniform vec3 paint[2], back_[2], face[3], side[3], joint[3], knob, black_, trim;
const vec2 HALF = vec2(330., 640.); const float F = 1500.;
vec3 wall(vec2 q, int k, vec2 view, float w) {
  vec2 cell = k == 2 ? vec2(560., 240.) : vec2(470., 200.); vec3 c = joint[k];
  if (k == 2) q += cell * .5 * vec2(0., 1.);
  for (int i = 8; i >= 0; i--) { vec2 u = q + view * float(i) * 4.; float row = floor(u.y / cell.y); u.x += mod(row, 2.) * .5 * cell.x + (k == 2 ? .5 * cell.x : 0.); u -= (vec2(floor(u.x / cell.x), row) + .5) * cell;
    vec2 b = .5 * (no_box.zw - no_box.xy), z = (cell * .5 - 9.) / b, m = u / z + .5 * (no_box.xy + no_box.zw);
    c = lay(c, i == 0 ? face[k] : side[k], soft(sd(no, m) * z.y, w * 1.2)); }
  return c;
}
vec3 leaf(vec2 q, int k, float a, float w) {
  vec2 b = .5 * (word_box.zw - word_box.xy), m = q / (HALF - 26.) * b + .5 * (word_box.xy + word_box.zw);
  vec3 c = back_[k]; float d = sd(word, m), v = w * b.x / HALF.x;
  c = lay(c, black_, soft(d - 14., v)); c = lay(c, paint[k], soft(d, v)); c = lay(c, black_, soft(abs(d + 24.) - 3.5, v)); c = lay(c, knob, soft(inks(word_ink, m).g, v));
  vec2 e = HALF - abs(q); c = lay(c, black_, soft(min(e.x, e.y) - 14., w)); 
  return mix(c, c * vec3(.95, .30, .38), smoothstep(.35, 1.4, a));
}
vec4 picture(vec2 p) {
  p.x += slam * 34. * sin(p.y * .012 + frame * 2.); vec3 d = normalize(vec3(p, F)), o = cam; d.xz = turn(yaw) * d.xz; vec3 c = black_; float best = 1e9;
  for (int k = 0; k < 3; k++) {
    float z = float(k) * depth, s = pow(.84, float(k)), tw = (z - o.z) / d.z; vec3 g = o + d * tw; vec2 e = abs(g.xy) - HALF * s; float f = max(e.x, e.y); bool hole = k < 2 && f < 0.;
    if (d.z > 0. && tw > 0. && tw < best && !hole) { best = tw; float w = px * tw / F / max(d.z, .2); c = wall(g.xy, k, (g.xy - o.xy) / max(z - o.z, 1.) * .8, w);
      if (k == 1) { float K = pow(.84, float(k - 1)); vec2 x = HALF * K - abs(g.xy - vec2(26., 34.)); c = mix(c, black_, .0 + .75 * step(min(x.x, x.y), 0.) * step(0., f)); }   // the frame before throws its shadow
      if (k < 2) { c = lay(c, black_, soft(f - 58. * s, w)); c = lay(c, trim, soft(f - 46. * s, w)); c = lay(c, black_, soft(abs(f - 22. * s) - 4., w)); } }
    if (k < 2) { float h = k == 1 ? 1. : -1., a = swing[k]; vec3 H = vec3(h * HALF.x * s, 0., z), u = vec3(-h * cos(a), 0., -sin(a)), n = vec3(u.z, 0., -u.x);
      float t = dot(H - o, n) / dot(d, n); vec3 x = o + d * t; float along = dot(x - H, u);
      if (t > 1. && t < best + 1. && along > 0. && along < 2. * HALF.x * s && abs(x.y) < HALF.y * s) { best = t; c = leaf(vec2(h * (HALF.x - along / s), x.y / s), k, a, px * t / F / s / max(abs(dot(d, n)), .08)); } }
  }
  return vec4(c, 1.);
}
