// The full stop, drawn in red pencil, and its light on the drawing round it. at: x, y, r, how long; heart: x, y, r of the ball in its own drawing.
uniform sampler2D src, ball_; uniform vec4 at; uniform vec3 heart, one; uniform float lean, glow, spin;
vec4 picture(vec2 p) {
  vec2 v = p - at.xy, u = vec2(cos(lean), sin(lean)); vec2 k = vec2(dot(v, u) / at.w, dot(v, vec2(-u.y, u.x)) * sqrt(at.w)); k = vec2(k.x * u.x - k.y * u.y, k.x * u.y + k.y * u.x); float r = length(k), d = r - at.z;
  vec3 o = pic(src, p).rgb; float l = luma(o), far = max(d, 0.);
  o = mix(o, l * one * 1.9, .75 * exp(-far / (at.z * .9 + 60.)) * min(glow, 1.)) + l * one * 3.2 * glow * exp(-far / (at.z * .55 + 34.));       // red light on the strokes round it
  o *= 1. - .55 * smoothstep(at.z * .30, 0., far) * step(0., d);                                                        // and a dark rim where it touches the page
  vec3 c = pic(ball_, heart.xy + turn(spin) * k / at.z * heart.z).rgb;
  return vec4(mix(o, c, cover(d, px * 1.6)), 1.);
}
