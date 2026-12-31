// A line written in one go, as fat as w, from `since` to `to`; where it crosses itself, what came later lies on top, with a gap.
uniform vec3 way[120]; uniform int n; uniform float w, gap, since, to; uniform vec3 ink, ground;
vec4 picture(vec2 p) {
  float at = -1.; vec3 c = ground;
  for (int i = 0; i + 1 < n; i++) {
    if (way[i].z > to) break;
    if (way[i].z < since) continue;
    vec2 a = way[i].xy, b = way[i + 1].xy - a, v = p - a; float t = clamp(dot(v, b) / dot(b, b), 0., 1.), d = length(v - b * t) - w, now = mix(way[i].z, way[i + 1].z, t);
    if (d < gap && at >= 0. && now - at > .12) { c = mix(c, ground, cover(d - gap, px)); if (d < gap - px) at = -1.; }
    if (d < px) { c = mix(c, ink, cover(d, px)); if (d < 0.) at = now; }
  }
  return vec4(c, 1.);
}
