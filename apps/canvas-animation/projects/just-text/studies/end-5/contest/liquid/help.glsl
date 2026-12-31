// SOMEBODY is an eye. It opens, and what is inside it screams HELP.
uniform sampler2D body, thin, fat; uniform sampler2D next_; uniform vec2 eye; uniform float zoom; uniform float g, bass, open_, loud; uniform int act; uniform usampler2D body_cell;
float scream(vec2 q, float m) { return mix(sd(thin, q), sd(fat, q), m); }
vec4 picture(vec2 p) {
  vec3 c;
  if (act == 0) {
    float s = g < .5 ? 1.1 : .93, lens = max(0., 1. - pow(abs(p.x) / 1330., 2.)), o = open_ * lens;
    vec2 q = p; float inside = abs(p.y) - o;
    q.y = sign(p.y) * max(abs(p.y) - o, 0.) ; if (o > 1.) q.y *= 1. + open_ / 900.;
    q.x += 26. * sin(q.x / 150. + g * 1.9) ; q.y *= 1. + .05 * sin(q.x / 190. - g * 1.6); q /= s;
    float d = sd(body, q) * s;
    float o2 = d; 
    c = three_inks(o2 / 150. - g * .19 + .04 * sin(p.x / 120. + g), TURQ, RED, NIGHT);
    c = lay(c, NIGHT, edge(d - 24.)); c = lay(c, ORANGE, edge(d));
    c = lay(c, CREAM, edge(d + 16.) * edge(-d - 27.));
    if (g > 1.5) c = lay(c, RED, edge(d + 40.) * stripes(-d / 30. + g * .3, .5));
    if (o > 1.) {
      c = lay(c, NIGHT, edge(inside - 22.));
      float h = scream(p / vec2(.80, clamp(open_ / 900., .05, 1.)), 0.) ;
      vec3 in_ = three_inks(inside / 120. + g * .33, RED, NIGHT, RED);
      in_ = lay(in_, NIGHT, edge(h - 40.)); in_ = lay(in_, CREAM, edge(h));
      c = lay(c, in_, edge(inside));
    }
  } else if (act == 1) {
    // the scream: thin, fat, thin, and its waves
    float m = loud; vec2 q = p / vec2(1., 1. + .0 * m); q.y *= 1. - .10 * m * sin(p.x / 300. + g);
    q /= .9 + .08 * m; float d = scream(q, m);
    vec2 u = p; float a = atan(p.y, p.x);
    c = three_inks(d / 170. - g * .37, RED, NIGHT, TURQ);
    c = lay(c, NIGHT, edge(d - 22.)); c = lay(c, CREAM, edge(d));
    c = lay(c, RED, edge(d + 22.) * stripes(-d / 40. - g * .5, .42) * step(.5, m));
  } else {
    // down into the hole of the P, where the next words already turn
    vec2 at = mix(vec2(0.), eye, ease(g / 2.6)); float S = zoom; vec2 q = at + turn(.045 * g * g) * (p - at * (1. - ease(g / 3.5))) / S;
    q.x += 16. / S * sin(p.y / 90. + g * 2.);
    float d = sd(fat, q); bool hole = d > 0. && length((q - eye) * vec2(1., .75)) < 215.;
    float D_ = d * sqrt(S);
    c = three_inks(D_ / 130. - g * .37, RED, NIGHT, TURQ);
    c = lay(c, NIGHT, edge(D_ - 22.)); c = lay(c, CREAM, edge(D_));
    c = lay(c, RED, edge(D_ + 22.) * stripes(-D_ / 40. - g * .5, .42));
    if (hole) c = lay(NIGHT, pic(next_, (q - eye) * mix(3.2, S, ease((S - 1.) / 9.))).rgb, edge(20. - D_));
  }
  return vec4(c, 1.);
}
