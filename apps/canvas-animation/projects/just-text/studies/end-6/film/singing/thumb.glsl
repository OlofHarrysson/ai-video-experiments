// An O that stands on the ground, x 81, and is pressed flat by what comes down on it. lift: how far above its last place that still is.
uniform sampler2D src; uniform vec3 face, inner, rim; uniform float lift;
vec4 picture(vec2 p) {
  float top = max(470. - lift, -60.), H = (712. - top) * .5, squash = clamp((470. - top) / 530., 0., 1.), W = mix(748., 440., squash); vec2 v = p - vec2(81., 712. - H);
  float e = (length(v / vec2(W, H)) - 1.) * min(W, H), wide = W * mix(.76, .46, squash), high = H * mix(.20, .58, squash), u = v.x / wide;
  float h = squash > 0. ? (length(vec2(u, v.y / high)) - 1.) * min(wide, high) : max(abs(v.y) - high * (1. - u * u), (abs(u) - 1.) * 40.);
  vec3 o = lay(pic(src, p).rgb, rim, edge(e - 9.)); o = lay(o, face, edge(e)); return vec4(lay(o, inner, edge(h)), 1.);
}
