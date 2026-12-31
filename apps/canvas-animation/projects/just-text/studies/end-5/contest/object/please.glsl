// PLEASE cut out of an endless block, seen as an oblique poster (mode 0) or standing on a floor (mode 1), bowing (bow) until it lies on its face.
uniform int mode; uniform vec3 one, two, three, four, haze; uniform float run, bow, depth, floor_, open_; uniform vec3 sun; uniform float gapz;
vec3 pre(vec3 q) { // bend: the higher up, the further it has come towards us
  float h = max(floor_ - q.y, 0.), a = bow * h / 1300.; vec2 v = vec2(q.y - floor_, q.z); v = turn(a) * v; q.y = v.x + floor_; q.z = v.y; return q; }
float map(vec3 q) { vec3 u = pre(q); vec2 w = vec2(sd(word, u.xy) + 6., abs(u.z - depth) - depth + 6.); return min(max(w.x, w.y), 0.) + length(max(w, 0.)) - 6.; }
vec4 picture(vec2 p) {
  vec3 o, d, n; ray(p, o, d);
  if (mode == 0) {
    float t = prism(word, o, d, 0., 60000., 90, n);
    vec2 v = p - shift; float a = atan(v.y, v.x); vec3 far = band(a * 17. / PI + run * .3, .5, .003) > .5 ? haze : four;
    if (t > 1e8) return vec4(far, 1);
    vec3 q = o + d * t;
    if (n.z != 0.) { float h = sd(word, q.xy); return vec4(h > -16. ? two : one, 1); }
    float z = log2(1. + max(q.z, 0.) / 900.) * 3.2 - run; float k = mod(floor(z), 3.);
    vec3 c = k < 1. ? two : k < 2. ? three : four; float up = dot(n.xy, normalize(vec2(-.5, -.8)));
    c = mix(c * vec3(.42, .3, .45), c, smoothstep(-.25, .15, up));
    return vec4(mix(c, four, smoothstep(12000., 60000., q.z)), 1);
  }
  float far = 9000., t = march(o, d, 0., far, 170, .72), g = (floor_ - o.y) / d.y; vec3 l = normalize(sun);
  if (g > 0. && g < t) {
    vec3 q = o + d * g; float s = march(q - vec3(0, 3, 0), l, 4., 5000., 90, .8);
    float lit = s > 1e8 ? 1. : 0.; float r = length(q.xz - vec2(0, -300)) / 2600.;
    vec3 c = lit > .5 ? two : four; if (lit > .5 && r > 1.) c = three;
    return vec4(mix(c, haze, smoothstep(2500., 8000., g)), 1);
  }
  if (t > 1e8) { vec2 v = d.xy / d.z; float a = atan(d.x, -d.y); float b = band(a * 11. / PI + run * .15, .5, .004); return vec4(mix(haze, three, b), 1); }
  vec3 q = o + d * t; n = normal(q, 4.); float s = march(q + n * 5., l, 5., 5000., 90, .8), lit = s > 1e8 ? step(.05, dot(n, l)) : 0.; vec3 u = pre(q);
  bool face = abs(u.z) < 3.;
  vec3 c = face ? mix(three, one, lit) : (fract(u.z / 90.) < .5 ? mix(four, two, lit) : mix(four * .5, three, lit));
  return vec4(c, 1);
}
