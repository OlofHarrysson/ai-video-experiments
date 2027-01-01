// Two pictures of the same kind on top of each other; fine lines that lie almost alike throw rings. how: 0 the lighter wins, 1 the darker wins, 2 difference,
// 3 printed over each other, 4 light on light
uniform sampler2D a, b; uniform float how, amount;
vec4 picture(vec2 p) { vec3 x = pic(a, p).rgb, y = pic(b, p).rgb, o;
  if (how < .5) o = lum(x) > lum(y) ? x : y; else if (how < 1.5) o = lum(x) < lum(y) ? x : y; else if (how < 2.5) o = abs(x - y); else if (how < 3.5) o = x * y; else o = x + y;
  return vec4(mix(x, o, amount), 1.); }
