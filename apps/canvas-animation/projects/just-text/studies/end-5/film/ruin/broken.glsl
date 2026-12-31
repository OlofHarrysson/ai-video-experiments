// What the press does to a picture when it breaks: a torn strip lets the picture before it through, lines slip, the plates stand off register.
uniform sampler2D src, under; uniform vec4 tear, slip; uniform vec2 off; uniform float seed; uniform vec3 paper;   // tear: angle, place, half width, on. slip: line height, travel, share of lines, on
vec3 ink_(vec2 q) { return vec3(picm(src, q + off).r, picm(src, q).g, picm(src, q - off).b); }
vec4 picture(vec2 p) {
  vec2 q = p;
  if (slip.w > .5) { float i = floor(p.y / slip.x), g = floor(i / 4.); if (hash(vec2(g, seed)) < slip.z) q.x += (hash(vec2(g, seed + 3.)) - .5) * 2. * slip.y + (hash(vec2(i, seed + 5.)) - .5) * slip.y * .12; }
  vec3 c = ink_(q);
  if (tear.w > .5) { vec2 al = vec2(cos(tear.x), sin(tear.x)); float x = dot(p, al), s = dot(p, vec2(-al.y, al.x)) - tear.y;
    float a = s - jag(x, seed + 1.) * .6 - tear.z, b = -s + jag(x + 400., seed + 9.) * .6 - tear.z, d = max(a, b);
    c = mix(c, paper, cover(max(a - 12. - 60. * noise(vec2(x / 30., seed)), b), px * 1.5)); c = mix(c, picm(under, p + al * 300.).rgb, cover(d - 2., px * 1.5)); }
  return vec4(c, 1.);
}
