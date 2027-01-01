// A split-flap board turns from picture a to picture b. rows: top, hinge, bottom of each row of letters; cols: their edges; t: how far the board has turned
uniform sampler2D a, b; uniform vec3 rows[2]; uniform float cols[10]; uniform float t, spread;
vec4 picture(vec2 p) {
  for (int j = 0; j < 2; j++) for (int i = 0; i < 4; i++) { vec3 r = rows[j]; if (p.y < r.x || p.y >= r.z || p.x < cols[j * 5 + i] || p.x >= cols[j * 5 + i + 1]) continue;
      float u = clamp(t - spread * hash(vec2(i, j + 5)), 0., 1.), h = r.y, k; vec3 c;
      if (p.y < h) { c = pic(b, p).rgb * mix(.45, 1., u); k = cos(min(u, .5) * PI); float y = h - (h - p.y) / max(k, .02); if (u < .5 && y > r.x) c = pic(a, vec2(p.x, y)).rgb * mix(1., .55, u * 2.); }
      else { c = pic(a, p).rgb * mix(1., .4, u); k = sin(max(u - .5, 0.) * PI); float y = h + (p.y - h) / max(k, .02); if (u >= .5 && y < r.z) c = pic(b, vec2(p.x, y)).rgb * mix(1.5, 1., u * 2. - 1.); }
      return vec4(c, 1.); }
  return vec4(mix(pic(a, p).rgb, pic(b, p).rgb, step(.3, t)), 1.); }
