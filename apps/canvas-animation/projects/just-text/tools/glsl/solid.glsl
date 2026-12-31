// Lettering as a solid object, lit and mirroring a studio. eye: turn left/right, up/down, roll, distance.
uniform sampler2D word; uniform usampler2D word_cell;
uniform vec4 eye; uniform float depth; uniform int material;  // 0 paint, 1 chrome, 2 glass, 3 striped sides
uniform vec3 one, two, three;
mat3 cam;
float scene(vec3 q) { return extrude(word, q, depth, min(14., depth * .4)); }
vec3 normal(vec3 q) { vec2 e = vec2(1.5, 0); return normalize(vec3(scene(q + e.xyy) - scene(q - e.xyy), scene(q + e.yxy) - scene(q - e.yxy), scene(q + e.yyx) - scene(q - e.yyx))); }
vec4 picture(vec2 p) {
  p = turn(eye.z) * p;
  mat2 a = turn(eye.x), b = turn(eye.y);
  vec3 o = vec3(0, 0, -eye.w), d = normalize(vec3(p, 1900.));
  o.yz = b * o.yz; d.yz = b * d.yz; o.xz = a * o.xz; d.xz = a * d.xz;
  float far = eye.w + 2200., t = max(0., eye.w - 1700.), h = 1.; vec3 q;
  for (int i = 0; i < 110 && t < far; i++) { q = o + d * t; h = scene(q); if (h < .4) break; t += h * .9; }
  if (h >= .4 * 4.) return vec4(0.);
  vec3 n = normal(q), l = normalize(vec3(-.5, -.8, -.7)), r = reflect(d, n);
  float light = max(dot(n, l), 0.), rim = pow(1. - max(dot(n, -d), 0.), 3.), face = step(.7, abs(n.z)), shade = 1.;
  for (int i = 1; i <= 4; i++) shade -= max(0., float(i) * 16. - scene(q + n * float(i) * 16.)) / (float(i) * 16.) * .2;
  float s = 20.; float lit = 1.; for (int i = 0; i < 18 && s < 900.; i++) { float g = scene(q + l * s); lit = min(lit, 8. * g / s); s += max(g, 14.); } light *= clamp(lit, .15, 1.);
  vec3 c;
  if (material == 1) c = studio(r, one, two) * shade + three * rim;
  else if (material == 2) { vec3 u = refract(d, n, .75); c = studio(u, one, two) * .5 + spectrum(dot(n, vec3(.7, .4, .3)) + beat * .1) * rim * 1.4 + studio(r, one, two) * .4; }
  else { vec3 k = face > .5 ? one : material == 3 ? (fract(q.z / 44.) < .5 ? two : three) : two; c = k * (.25 + .95 * light) * shade; }
  return vec4(c, 1.);
}
