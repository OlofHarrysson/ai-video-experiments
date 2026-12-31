// One board, one hinge: the old card's top half falls and shows the next.
uniform sampler2D old, next; uniform float t; uniform vec3 crack;
vec4 picture(vec2 p) {
  vec4 c = p.y < 0. ? pic(next, p) : pic(old, p);
  if (p.y < 0.) c.rgb *= 1.; else c.rgb *= 1. - .4 * smoothstep(.2, .5, t) * step(p.y, 720. * abs(cos(PI * t)) + 200.);
  float a = cos(PI * t), s = sin(PI * t);
  if (a * p.y < 0.) {  // on the side where the falling half is
    float far = 1900., y = abs(p.y), h = y / max(abs(a) + y * s / far, 1e-4);  // height on the card through this point
    float k = 1. + h * s / far; vec2 q = vec2(p.x * (1. - h * s / (far + h * s)) , (a > 0. ? -1. : 1.) * h);
    if (h < 720.) { c = a > 0. ? pic(old, q) : pic(next, q); c.rgb *= a > 0. ? 1. - .3 * s : 1. - .15 * s; if (h > 708.) c.rgb = crack; }
  }
  if (abs(p.y) < 5.) c.rgb = vec3(0.);
  return c;
}
