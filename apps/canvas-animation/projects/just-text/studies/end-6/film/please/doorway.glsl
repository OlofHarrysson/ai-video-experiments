// The next picture comes through the opening of the A. gate: top x, top y, foot y, half width of the foot, in the pixels of the word; zoom as in p-gate.
uniform sampler2D old, new_; uniform vec4 gate; uniform float zoom; uniform vec3 rim;
vec4 picture(vec2 p) {
  vec2 focus = vec2(gate.x, mix(gate.y, gate.z, .64)), q = p / zoom + focus * (1. - 1. / zoom);
  q.x = abs(q.x - gate.x); vec2 e = normalize(vec2(gate.z - gate.y, -gate.w));
  float d = max(dot(q - vec2(0., gate.y), e), q.y - gate.z) * zoom, f = px * 1.3;
  vec3 c = mix(pic(old, p).rgb, rim, cover(d - 26., f));
  return vec4(mix(c, pic(new_, p).rgb, cover(d, f)), 1.);
}
