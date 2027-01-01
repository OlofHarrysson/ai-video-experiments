// The full stop as light: a red-hot coal, with its glow on whatever is behind it.
uniform sampler2D src; uniform vec4 at; uniform float lean, glow; uniform vec3 one;
vec4 picture(vec2 p) {
  vec2 v = p - at.xy, u = vec2(cos(lean), sin(lean)); float a = dot(v, u) / at.w, b = dot(v, vec2(-u.y, u.x)) * sqrt(at.w), r = length(vec2(a, b)), d = r - at.z;
  vec3 o = pic(src, p).rgb, w = vec3(1., .82, .62);
  o += one * glow * (.34 * exp(-max(d, 0.) / (at.z * .42 + 6.)) + .10 * exp(-max(d, 0.) / (at.z * 1.7 + 30.)));
  float in_ = cover(d, px * 1.3), k = clamp(r / at.z, 0., 1.);
  vec3 c = one * (1.02 + .35 * smoothstep(.80, .97, k)) + w * .30 * exp(-pow(length(vec2(a, b) + at.z * vec2(.26, .34)) / (at.z * .42), 2.)) * vec3(1., .55, .35);
  return vec4(mix(o, c, in_), 1.);
}
