// A city of EVERYTHING, thousands of letters, under one giant word that comes down on it; where it has been there is nothing.
uniform sampler2D stamp; uniform vec3 one, two, three, four, five; uniform float press, gone, wide, tall, run, thick; uniform vec3 sun; uniform int solid, turned; uniform float beatjump, sweep;
vec2 middle(int k, vec2 c) { return c * tile * wide + (vec2(float(k % 5), float(k / 5)) - vec2(2., .5)) * tile * wide * vec2(.2, .5); }
float over(vec2 x) { return sd(stamp, x / 1.) ; }
float skip(vec2 x) { return ((turned > 0 ? over(x * wide) + gone * .6 : -over(x * wide) + gone * .6) - 60.) / wide; }
float lift(int k, vec2 c) { vec2 m = middle(k, c); float r = hash(c * 5. + float(k) + beatjump), h = over(m); if (turned > 0) h = -h; float x = tall * (.15 + r * r * 1.1); if (m.x < sweep + (r - .5) * 260.) return 0.;
  if (h < gone * (.6 + .8 * r)) return 0.; return max(x / wide, 6.) ; }
vec4 picture(vec2 p) {
  vec3 o, d, n; ray(p, o, d); highest = tall * 1.3 / wide; vec3 l = normalize(sun);
  Hit h = relief(o / wide, d, 0., 60000., 300); float t = h.t * wide; vec3 q = o + d * t; float s = FAR; vec3 m;
  float z0 = -press - thick, z1 = -press; if (solid > 0) s = prism(stamp, o, d, z0, z1, 90, m);
  vec3 c;
  if (s < t) { q = o + d * s; float e = sd(stamp, q.xy); c = m.z != 0. ? (e > -16. ? vec3(1.2) : two) : fract(q.z / 110. + run) < .5 ? three : two * .35; return vec4(c, 1); }
  if (t > 1e7) return vec4(turned > 0 ? five : four, 1);
  float lit = dot(h.n, l) > 0. ? 1. : 0.; vec3 from = q + h.n * 1.5; if (lit > .5) lit = relief(from / wide, l, .5, 3000., 70).t > 1e8 ? 1. : 0.;
  if (lit > .5 && solid > 0 && prism(stamp, from, l, z0, z1, 60, m) < 1e8) lit = 0.;
  float r = hash(h.cell * 5. + float(h.id)); bool flat_ = h.id < 0 || q.z > -1.;
  if (flat_) { bool empty = turned > 0 || over(q.xy) < gone; c = empty ? mix(three * .55, five, lit) : mix(four * .3, four, lit); }
  else if (h.n.z != 0.) c = mix(four, r > .86 ? two : one, lit); else c = lit > .5 ? three : four * .25;
  return vec4(c, 1);
}
