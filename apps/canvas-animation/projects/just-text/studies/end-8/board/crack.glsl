// A picture that breaks along a crooked line: the lower part slides, turns and falls, and `b` shows through the gap.
uniform sampler2D a, b; uniform vec2 line[14]; uniform vec2 by; uniform float lean;
float crack(float x) { for (int i = 0; i < 13; i++) if (x < line[i + 1].x || i == 12) return mix(line[i].y, line[i + 1].y, clamp((x - line[i].x) / (line[i + 1].x - line[i].x), 0., 1.)) + 10. * (noise(vec2(x * .03, 3.)) - .5); return 0.; }
vec4 picture(vec2 p) { vec2 q = turn(-lean) * (p - by); if (q.y > crack(q.x)) { if (abs(q.x) > 1280. || q.y > 720.) return vec4(pic(b, p).rgb, 1.); return vec4(pic(a, q).rgb, 1.); }
  if (p.y < crack(p.x)) return vec4(pic(a, p).rgb, 1.); return vec4(pic(b, p).rgb, 1.); }
