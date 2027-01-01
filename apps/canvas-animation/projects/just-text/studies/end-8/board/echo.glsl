// The outline of the letters runs outwards, again and again, in thin lines; the letters stay.
uniform sampler2D src, field; uniform vec2 at, pivot, zoom; uniform float rot;
uniform vec3 tint[4]; uniform vec3 under;
uniform float gap, wide, run, reach, veil;   // veil: how much of the drawing's own ground is hidden behind the lines
uniform float inner;                         // 1: the lines run inwards, inside the letters, instead
vec4 picture(vec2 p) {
  vec2 q = unmove(p, at, pivot, zoom, rot); float z = min(zoom.x, zoom.y), d = dist(field, q) * (inner > .5 ? -1. : 1.);
  vec3 c = pic(src, p).rgb; float out_ = smoothstep(1., 5., d) * smoothstep(reach, reach - 30., d);
  float k = (d - run) / gap, i = floor(k), x = (abs(fract(k) - .5) * gap - wide * .5) * z;
  float line = cover(x, px * 1.6) * out_; int t = int(mod(i, 4.));
  c = mix(c, under, veil * out_);
  return vec4(mix(c, tint[t], line), 1.); }
