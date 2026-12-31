// The columns of a picture run down, each at its own speed: nothing moves above `top`, far below it they are `most` times as long.
uniform sampler2D src; uniform float top, most, seed;
vec4 picture(vec2 p) {
  float n = .5 * noise(vec2(p.x * .0045, seed)) + .5 * noise(vec2(p.x * .013, seed + 7.)), k = 1. + (most - 1.) * smoothstep(.25, .8, n);
  float y = p.y - top; if (y > 0.) y /= mix(1., k, smoothstep(0., 700., y + 260.));
  return pic(src, vec2(p.x, top + y));
}
