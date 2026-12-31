// The word is a shut eyelid; it is torn along its seam and what was behind it looks out.
uniform sampler2D src, inside; uniform float open, rough, seed; uniform vec3 edge1, edge2;
vec4 picture(vec2 p) {
  float k = p.x / 1270., seam = 285. - 375. * k * k, bow = max(1. - k * k, -.2);
  float t1 = abs(fract(p.x / 210. + seed) * 2. - 1.) + .5 * abs(fract(p.x / 83. + seed * 1.7) * 2. - 1.), t2 = abs(fract(p.x / 170. - seed) * 2. - 1.) + .5 * abs(fract(p.x / 61. + seed) * 2. - 1.);
  float up = seam - open * bow * 1000. + rough * (t1 - .75) , down = seam + open * bow * 430. - rough * (t2 - .75);
  if (open <= 0.) return pic(src, p);
  float d = max(up - p.y, p.y - down);
  if (d < 0.) return pic(inside, p);
  if (d < 14.) return vec4(edge1, 1.);
  if (d < 40.) return vec4(edge2, 1.);
  float y = p.y < seam && p.y < up ? -720. + (p.y + 720.) * (seam + 720.) / max(up + 720., 1.) : p.y - (down - seam);
  return pic(src, vec2(p.x, y));
}
