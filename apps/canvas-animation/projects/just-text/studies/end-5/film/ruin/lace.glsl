// Two pictures woven line by line; the lines have slipped, in ink, not in light.
uniform sampler2D a, b; uniform float h, slip, seed, share;
vec4 picture(vec2 p) {
  float i = floor(p.y / h), s = (hash(vec2(floor(i / 3.), seed)) - .5) * slip * step(.55, hash(vec2(floor(i / 5.), seed + 2.))); vec2 q = p + vec2(s, 0.);
  bool first = fract(p.y / h) < share; return vec4(first ? picm(a, q).rgb : picm(b, p - vec2(s, 0.)).rgb, 1.);
}
