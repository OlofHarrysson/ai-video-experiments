// LOCKED as one padlock whose shackle falls shut; then we are pulled through its keyhole.
uniform sampler2D word_ink; uniform sampler2D word; uniform float open_, zoom, light_, run; uniform vec2 at; uniform vec3 one, two, ground, rule, inside_;
vec4 picture(vec2 p) {
  p = p / zoom + at; float f = px / zoom; vec2 v = p - vec2(30., -100.);
  vec3 c = mix(ground, rule, step(.5, fract(atan(v.y, v.x) * 48. / TAU + run)));
  vec2 d = inks(word_ink, p).xy; if (p.y < -384.) d = vec2(1e5);
  vec2 q = p + vec2(0, open_); float sh = q.y < -384. ? inks(word_ink, q).y : 1e5;
  if (q.y >= -384. && p.y < -384.) { sh = abs(abs(q.x + 7.5) - 877.) - 102.; }
  if (q.y > -470. && q.y < -384. && abs(q.x + 7.5) < 740.) sh = 1e5;
  float h = min(min(d.x, d.y), sh);
  c = mix(c, vec3(0), cover(h - 24., f)); c = mix(c, two, cover(sh, f)); c = mix(c, one, cover(d.x, f)); c = mix(c, two, cover(d.y, f));
  if (light_ > 0. && d.y > 0. && abs(v.x) < 110. && abs(v.y + 5.) < 190.) c = mix(c, inside_, light_);
  return vec4(c, 1.);
}
