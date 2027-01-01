// Colours run sideways (or along `way`) out of the picture in long thin streaks, every strip its own length.
uniform sampler2D a; uniform vec2 way; uniform float long_, strip, seed, dark;
vec4 picture(vec2 p) { vec2 w = normalize(way), o = vec2(-w.y, w.x); float row = floor(dot(p, o) / strip), h = hash(vec2(row, seed)), len = long_ * h * h * h; vec3 best = pic(a, p).rgb;
  for (int i = 1; i <= 24; i++) { float u = float(i) / 24.; vec3 c = pic(a, p - w * len * u).rgb; c = dark > .5 ? c : c * (1. - .5 * u); if (dark > .5 ? lum(c) < lum(best) : lum(c) > lum(best)) best = c; }
  return vec4(best, 1.); }
