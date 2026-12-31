// A chessboard with something behind it: the letters push it out until it can hardly hold.
uniform sampler2D word; uniform float cell, high, soft, edge, run; uniform vec2 size, at; uniform vec3 rim, one, two, hot, dark;
float lift(vec2 p) { float s = 0., w = 0.; vec2 q = (p - at) / size; float k = min(size.x, size.y); for (int i = 0; i < 8; i++) { float a = float(i) * PI / 4.; s += sd(word, q + vec2(cos(a), sin(a)) * soft * .5); } float d = s / 8. * k; return 1. - smoothstep(-soft * 2.2, soft * .4, d); }
vec4 picture(vec2 p) {
  float e = 7., h = lift(p); vec2 g = vec2(lift(p + vec2(e, 0)) - lift(p - vec2(e, 0)), lift(p + vec2(0, e)) - lift(p - vec2(0, e))) / (2. * e);
  vec2 u = (p + g * high * soft * 1.9) / (cell * (1. + .75 * h * high / 1.)) ; u += vec2(run, 0.);
  vec2 q = (p + g * high * soft * 1.9) / cell; q *= 1. - .30 * h * min(high, 1.4); q += run;
  float w1 = foot(q.x * .5), w2 = foot(q.y * .5);
  float x = stripe(q.x * .5, .5, w1), y = stripe(q.y * .5, .5, w2), m = x + y - 2. * x * y;
  float d = sd(word, (p - at) / size) * min(size.x, size.y), in_ = cover(d + 7., px);
  vec3 c = lay(mix(one, two, m), rim, cover(d - edge, px)); c = lay(c, mix(dark, hot, m), in_);
  return vec4(c, 1.);
}
