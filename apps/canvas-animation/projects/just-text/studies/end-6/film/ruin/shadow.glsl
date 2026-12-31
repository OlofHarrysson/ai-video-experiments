// The question stands on the horizon with a low sun behind it, and its shadow comes towards us. It does not keep still when the word does.
uniform sampler2D word; uniform float reach, lean, foot; uniform vec3 sky, sun, floor_, black;   // foot: where the word stands; reach: how far the shadow has come
vec4 picture(vec2 p) {
  float f = px * 1.5; vec3 c = mix(sky, sun, cover(length(p - vec2(0., foot)) - 660., f));
  if (p.y < foot) return vec4(mix(c, black, cover(sd(word, vec2(p.x, (p.y - foot) * 1.96 + 680.)) * .51, f)), 1.);
  float t = (p.y - foot) / reach, z = 1. + .22 * t;
  vec2 q = vec2((p.x - lean * t * t * 420.) / z + 22. * sin(t * 6. + lean * 5.) * t, 680. - 1360. * t);
  return vec4(mix(floor_, black, cover(sd(word, q) * .5, f)), 1.);
}
