// Panes of coloured glass in rays from one point, with lead lines between them.
uniform vec2 centre; uniform float spin, count, light; uniform vec3 tint[4];
vec4 picture(vec2 p) { vec2 v = p - centre; float r = length(v), t = (atan(v.y, v.x) + spin) / TAU * count, w = .32 * sin(floor(t * .5) * 2.7), k = floor(t), x = fract(t);
  float cut = .5 + w; int i = int(mod(k * 2. + step(cut, x), 4.)); i = hash(vec2(k, 3.)) < .25 ? 0 : i;
  float d = min(abs(x - cut), min(x, 1. - x)) / count * TAU * r; vec3 c = tint[i] * (1. + light * exp(-r / 500.));
  return vec4(mix(c * (1. - cover(d - min(2.2, r * .005), px * 1.6) * smoothstep(60., 260., r)), vec3(1., .93, .62), exp(-r / 46.)), 1.); }
