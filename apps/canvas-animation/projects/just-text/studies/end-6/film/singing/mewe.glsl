// ME stands on the water, and what the water says is WE. drift: the reflection moves by itself. look: where the eye is (x, y, how close sideways and up); it can dive to the reflection.
uniform sampler2D word; uniform vec2 size; uniform float foot, drift, tall, ripple, run; uniform vec4 look; uniform vec3 sky, sea, sea2, me, we;
vec4 picture(vec2 p) {
  p = p / look.zw + look.xy; bool wet = p.y > 0.; float deep = abs(p.y); vec2 u = vec2(p.x, -deep);
  if (wet) { u.x -= drift; u.y /= tall; u.x += ripple * smoothstep(0., 90., deep) * sin(deep / 34. - run); }
  float d = sd(word, vec2(u.x / size.x, foot + u.y / size.y));
  vec3 c = wet ? lay(sea, sea2, stripes(log(1. + deep / 110.) * 2.6 - run * .05 + .04 * sin(p.x / 240. + run * .4), .5)) : sky;
  return vec4(lay(c, wet ? we : me, edge(d)), 1.);
}
