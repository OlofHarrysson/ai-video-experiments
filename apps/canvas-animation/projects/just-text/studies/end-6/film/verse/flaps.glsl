// A board of slats: every slat turns over on its own axis and has the next word on its back.
uniform sampler2D front, back; uniform float rows, go, spread, tilt, slide; uniform vec3 edge1, edge2;
vec4 picture(vec2 p) {
  float h = 720. / rows, i = floor((p.y + 720.) / (2. * h)), mid = (i + .5) * 2. * h - 720., y = p.y - mid;
  float a = PI * clamp(go * (1. + spread) - spread * fract(i * .381966), 0., 1.); a = a > 0. && a < PI ? PI * (.5 - .5 * cos(a)) : a;
  a += tilt * sin(i * 1.9 + beat * 9.) * (a > 0. && a < PI ? 0. : 1.);
  float k = .0009 * h * 4., ca = cos(a), sa = sin(a), v = y / (h * ca - y * k * sa * .5), x = p.x * (1. + k * v * sa * .5);
  float e = (abs(v) - 1.) * h * max(abs(ca), .02);
  x -= slide * (mod(i, 2.) * 2. - 1.);
  vec3 under = mix(edge1, edge2, stripe((p.x + p.y * .6) / 60., .5, px / 60.));
  vec3 c = ca >= 0. ? picm(front, vec2(x, mid + h * v)).rgb : picm(back, vec2(x, mid - h * v)).rgb;
  return vec4(lay(under, c, a > 0. && a < PI ? cover(e, px) : 1.), 1.);
}
