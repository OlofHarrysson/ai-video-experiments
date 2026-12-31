// White letters on white ground, readable only by their shadow. Each letter stands or has sunk by its own amount; pits are lined in a third ink.
uniform float high[32]; uniform vec3 one, two, three, four; uniform vec3 sun; uniform float run, stage;
float skip(vec2 x) { return 0.; }
float lift(int k, vec2 c) { return high[k]; }
vec4 picture(vec2 p) {
  vec3 o, d; ray(p, o, d); highest = 1.; for (int i = 0; i < 16; i++) highest = max(highest, high[i]);
  Hit h = relief(o, d, 0., 40000., 200); vec3 l = normalize(sun), q = o + d * min(h.t, 40000.); 
  bool pit = q.z > 4.; float lit = dot(h.n, l) > 0. && relief(q + h.n * 2., l, 1., 9000., 140).t > 1e8 ? 1. : 0.;
  vec3 c = mix(two, one, lit); if (stage > 0. && h.id < 0 && q.z > -4.) c = mix(four, three, lit); if (h.n.z == 0.) c = lit > .5 ? one * .93 : two * .55;
  if (pit) { float k = floor(q.z / 150. - run); bool e = mod(k, 2.) < 1.; c = h.n.z == 0. ? (e ? three : four) : vec3(0.02, 0., .02); if (lit > .5 && h.n.z == 0.) c = e ? three * 1.3 : one; }
  return vec4(c, 1);
}
