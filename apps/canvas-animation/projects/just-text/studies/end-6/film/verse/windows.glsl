// A thick wall with a word cut out of it. We look through the holes at a picture far behind; the sides of the holes run towards one point, the eye of the wall.
uniform sampler2D word, back; uniform vec2 point; uniform float deep, size, shift; uniform vec3 wall, side1, side2, rim;
uniform vec4 ball; uniform vec3 red;
vec4 picture(vec2 p) {
  float d = sd(word, p / size) * size;
  // far behind: the card, and the ball in front of it
  vec2 far = point + (p - point) * (1. + deep);
  vec3 c = picm(back, far - vec2(shift, 0.)).rgb;
  c = lay(c, red, cover(length(p - ball.xy) - ball.z, px));
  // the inner sides: walk from the front edge back towards the point until we leave the hole
  const int N = 160; float hit = -1., was = d;
  for (int i = 1; i <= N; i++) { float z = float(i) / float(N); vec2 q = point + (p - point) * (1. + deep * z); float e = sd(word, q / size) * size;
    if (e > 0.) { hit = z - (e / max(e - was, 1e-3)) / float(N); break; } was = e; }
  if (hit >= 0.) { vec2 q = point + (p - point) * (1. + deep * hit); vec2 n = slope(word, q / size); float up = dot(normalize(n + 1e-5), normalize(vec2(.35, .94)));
    c = mix(side2, side1, smoothstep(-.12, .12, up)); }
  c = lay(c, rim, cover(d, px) * cover(-d - 9., px));
  return vec4(lay(wall, c, cover(d, px)), 1.);
}
