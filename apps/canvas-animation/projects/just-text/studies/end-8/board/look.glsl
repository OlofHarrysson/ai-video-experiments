// A drawing on the screen: moved, struck by the ring that runs out from the full stop, rippled along its letters, cut in strips, printed in other inks.
uniform sampler2D art, field;
uniform vec2 at, pivot, zoom; uniform float rot;
uniform vec4 shock;            // where the ring comes from, its radius and its width
uniform float push, flash;     // how far the ring moves the drawing (pixels), and how much light it carries
uniform vec4 flow;             // ripple across the letters' edges: height, length, phase, how far from the letters
uniform vec4 strip;            // strips: height, how far they slip, seed, share of them
uniform int n;                 // inks found in the drawing; the first is the ground
uniform vec3 pal[6], ink[6];   // their colours in the drawing, and the ones to print with
uniform vec2 off[6];           // how far each plate is from its place
uniform float printed;         // 0 the drawing's own colours, 1 the inks above
uniform vec3 duo[3];           // or three tones from dark to light
uniform float toned, gain;
uniform float mirror;          // 1: beyond its edges the drawing is mirrored, 0: the ground goes on

vec3 see(vec2 q) { vec3 c = mirror > .5 ? picm(art, q).rgb : pic(art, q).rgb; return c; }
float share(vec3 c, int k) {   // how much of ink k there is in a colour
  vec3 g = gamma(c); float all = 0., mine = 0.;
  for (int i = 0; i < n; i++) { float d = distance(g, gamma(pal[i])), w = exp(-d * d / .018); all += w; if (i == k) mine = w; }
  return all > 1e-6 ? mine / all : 0.; }
vec4 picture(vec2 p) {
  if (strip.y != 0.) { float row = floor((p.y + 720.) / strip.x), h = hash(vec2(row, strip.z)); if (hash(vec2(row, strip.z + 9.)) < strip.w) p.x += strip.y * (h - .5) * 2.; }
  float light = 0.;
  if (shock.w > 0.) { vec2 v = p - shock.xy; float r = length(v), w = (r - shock.z) / shock.w, e = exp(-w * w); p += v / max(r, 1.) * push * 2.33 * w * e; light = e * flash; }
  vec2 q = unmove(p, at, pivot, zoom, rot);
  if (flow.x != 0.) { float d = dist(field, q); q += normal(field, q) * flow.x * sin(TAU * (d / flow.y - flow.z)) * exp(-abs(d) / flow.w); }
  vec3 c = see(q);
  if (printed > 0.) { vec3 o = ink[0]; for (int i = 1; i < n; i++) o = mix(o, ink[i], share(see(q + off[i]), i)); c = mix(c, o, printed); }
  if (toned > 0.) { float l = gamma(vec3(lum(c))).r; c = mix(c, l < .5 ? mix(duo[0], duo[1], smoothstep(.02, .5, l)) : mix(duo[1], duo[2], smoothstep(.5, .95, l)), toned); }
  return vec4(c * (gain + light), 1.); }
