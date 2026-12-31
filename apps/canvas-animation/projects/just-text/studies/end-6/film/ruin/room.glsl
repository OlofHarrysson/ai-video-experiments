// A box from inside: the word on all four walls and on the back, no way out. near: how close the back wall is.
uniform sampler2D word; uniform vec2 eye; uniform float near, run; uniform vec3 back, face, wall, print_, dark;
vec4 picture(vec2 p) {
  vec2 v = (p - eye * (1. - near)) / vec2(1280., 720.); vec2 u = v; float z = max(abs(u.x), abs(u.y)); vec3 c;
  if (z < near) c = mix(back, face, cover(sd(word, u / near * vec2(1280., 720.)), px / near * 1.5));
  else { bool side = abs(u.x) > abs(u.y); float t = side ? u.y / z : u.x / z, depth = (1. / z - 1.) / (1. / near - 1.); depth = clamp(depth, -.3, 1.);
    vec2 q = side ? vec2((depth - .5) * 2560. * sign(-u.x), t * 720.) : vec2(t * 1280., (.5 - depth) * 1440. * -sign(u.y));
    float ff = px * 2.2 / z / near * .6; c = mix(side ? wall : dark, side ? dark : print_, cover(sd(word, q), max(ff, 2.))); if (abs(z - near) < .008) c = face; }
  return vec4(c, 1.);
}
