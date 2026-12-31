// The word splits along its middle and opens and shuts like something that talks.
uniform sampler2D word, word_ink, babble; uniform float tiles, pace, open_, half_, sink, gap, run, line_; uniform vec2 size, at; uniform vec3 one, two, face, dot_, deep, chat;
vec4 picture(vec2 p) {
  float Z = 1., OPEN = open_; if (tiles > 1.) { vec2 cell = D / tiles, id = floor(p / cell + .5 * mod(tiles, 2.)); p = (p - (id + .5 - .5 * mod(tiles, 2.)) * cell) * tiles; Z = tiles; OPEN *= .5 + .5 * sin(pace * 2.3 + id.x * 2.1 + id.y * 3.7); if (mod(id.x + id.y, 2.) != 0.) p.x = p.x; }
  float px = px * Z; vec2 v = p - at; float x = clamp(v.x / half_, -1., 1.), lens = 1. - x * x, gape = lens * lens, up = OPEN * gape * .92, down = OPEN * gape * 1.25, mid = sink * lens;
  float room = 640. * sqrt(max(lens, .02));
  float y = v.y - mid; vec2 q; float in_ = min(y + up, down - y);
  if (y < 0.) q = vec2(v.x, mid + (y + up) * (1. + .55 * up / room)); else q = vec2(v.x, mid + (y - down) * (1. + .55 * down / room));
  q = q / size; float k = min(size.x, size.y), d = sd(word, q) * k;
  float o = in_ > 0. ? 1e3 : d;
  float ring = in_ > 0. ? 0. : d; vec3 c = mix(one, two, stripe(ring / gap - run, .5, foot(ring / gap)));
  c = lay(c, one, cover(d - 16., px));
  c = inked(c, word_ink, q, px * 1.3 / k, face, dot_);
  vec3 g = deep;
  vec4 b = pic(babble, p); g = lay(g, chat, b.r);
  c = lay(c, one, cover(-in_ - line_ * gape, px) * step(1., OPEN)); c = lay(c, g, cover(-in_, px) * step(1., OPEN));
  return vec4(c, 1.);
}
