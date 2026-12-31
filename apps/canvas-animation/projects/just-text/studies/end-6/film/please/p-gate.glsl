// The word inside the opening of its own A, for ever. gate: the opening as a triangle (top x, top y, foot y, half width of the foot) in word pixels.
uniform sampler2D word; uniform vec4 gate; uniform float zoom, inner, gap, run, tilt; uniform vec3 face[4]; uniform vec3 ring[4]; uniform float faces;
float tri(vec2 q) { q.x = abs(q.x - gate.x); vec2 e = normalize(vec2(gate.z - gate.y, -gate.w)); return max(dot(q - vec2(0., gate.y), vec2(e.x, e.y)), q.y - gate.z); }
vec4 picture(vec2 p) {
  vec3 c = ring[0];
  vec2 focus = vec2(gate.x, mix(gate.y, gate.z, .64));
  for (int k = 7; k >= 0; k--) {
    float z = zoom * pow(inner, float(k)); if (z < .004) continue;
    vec2 q = turn(tilt * float(k)) * (p - focus * vec2(1.) * min(1., 1. / max(zoom, 1.)) ) / z + focus;
    float d = sd(word, q) * z, f = px * 1.2;
    float open = tri(q) * z;                         // below 0 inside the opening: leave what lies deeper
    float t = d / gap - run, i = floor(t), x = t - i, w = min(1., px * 1.3 / gap);
    vec3 r = mix(ring[int(mod(i - 1. + float(k) + 40., 4.))], ring[int(mod(i + float(k) + 40., 4.))], clamp(x / w + .5, 0., 1.));
    c = mix(r, c, cover(open, f));
    c = mix(c, face[int(mod(float(k) + faces, 4.))], cover(d, f));
  }
  return vec4(c, 1.);
}
