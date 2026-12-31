// A head whose only features are the words of its question. wiped: from the top down, how many of the three lines are gone.
uniform sampler2D word; uniform float wiped, zoom, run; uniform vec3 skin, ink_, one, two, line_;
float head(vec2 p) { float w = 610. * (1. - .20 * p.y / 690. - .10 * pow(max(p.y, 0.) / 690., 3.)); return (length(vec2(p.x / w, p.y / 680.)) - 1.) * 600.; }
vec4 picture(vec2 p) {
  p /= zoom; float f = px / zoom * 1.5, d = head(p), ear = (length(vec2((abs(p.x) - 640.) / 85., (p.y + 40.) / 165.)) - 1.) * 85., neck = max(abs(p.x) - 300. - 260. * smoothstep(620., 760., p.y), 420. - p.y);
  float all_ = min(min(d, ear), neck);
  vec3 c = mix(one, two, stripes(d / 150. - run, f / 150.));
  c = mix(c, line_, cover(all_ - 22., f)); c = mix(c, skin, cover(all_, f));
  c = mix(c, line_, cover(abs(d) - 7., f) * step(60., p.y) * step(0., -neck));                   // the jaw on the neck
  float row = floor((p.y / .87 + 720.) / 480.), y = (row > 1.5 ? 400. : p.y) / 640., w = 540. * (1. - .20 * y) * sqrt(max(1. - .80 * y * y, .02)); vec2 q = vec2(p.x / w * 1250., p.y / .87);
  if (row >= wiped) c = mix(c, ink_, cover(sd(word, q) * w / 1250., f) * step(d, -10.));
  return vec4(c, 1.);
}
