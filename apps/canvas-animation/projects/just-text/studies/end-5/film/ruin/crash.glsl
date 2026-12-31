// A picture that runs into the right edge of the frame: the nearer to it, the more its slats fold up. crush 0 to 1.
uniform sampler2D word; uniform float crush, folds; uniform vec3 trail, ground, wall, a, b, dark;
vec4 picture(vec2 p) {
  float x = p.x + 1280., w = 2560. * (1. - .10 * crush), u = x / w;
  if (u > 1.) return vec4(mix(wall, dark, stripes((p.x + p.y) / 180., px / 120.) * step(1.015, u)), 1.);
  float k = folds, z = fract(u * k), up = z < .5 ? z * 2. : 2. - z * 2.;
  float hard = crush * smoothstep(.15, 1., u);
  vec2 q = vec2((pow(u, 1. + 1.5 * crush) - .5) * 2560., p.y + (up - .5) * 230. * hard);
  q.y /= 1. - .12 * hard;
  float f = px * 2.2; bool back = z > .5 && hard > .02;
  float skid = step(u, .75) * step(hash(vec2(floor(p.y / 24.), 2.)) * .8 , crush) * step(.35, fract(p.y / 24.)) * step(hash(vec2(floor(p.y / 24.), 6.)) * .3, u);
  vec3 g_ = mix(ground, trail, skid);
  vec3 c = mix(g_, back ? mix(a, b, step(.02, hard)) : a, cover(sd(word, q), f));
  return vec4(c, 1.);
}
