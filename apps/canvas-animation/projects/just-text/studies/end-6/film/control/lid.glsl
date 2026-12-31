// A tin with I'M IN in it. shut: how far the lid has been rolled down over them. tin: where the tin is in the drawing.
uniform sampler2D src, tin; uniform vec3 k_, w_, r_, g_, b_, lid1, lid2; uniform float shut;
float over(vec2 q) { return q.y - (-332. - .1326 * q.x); }                   // above the lower edge of the roll: below 0
vec4 picture(vec2 p) {
  vec4 c = pic(src, p); vec2 a = kw(c); vec3 s = rgb5(c); vec3 o = k_ * a.x + w_ * a.y + r_ * s.r + g_ * s.g + b_ * s.b;
  if (shut > 0.) {
    if (over(p) < 0.) o = k_;                                                 // the roll has left
    vec2 q = p - vec2(shut * .10, shut), u = vec2(p.x, p.y + .1326 * p.x);     // u: along the slope of the lid
    float R = 230.; vec2 m = abs(u - vec2(3., 170.)) - vec2(1271. - R, 502. - R);
    bool sheet = over(q) < 0. && u.y > -332. && (u.y < -80. ? length(max(m, 0.)) < R : pic(tin, p).r > .5);
    if (over(q) < 0. && u.y < -80.) o = k_;
    if (sheet) o = mix(lid1, lid2, step(.5, fract((u.y + 300.) / 190.)));
    if (over(q) < 6.) { vec4 t = pic(src, q); vec3 w = rgb5(t); if (q.y > -720. && w.r + w.b > .5) o = r_ * w.r / (w.r + w.b) + b_ * w.b / (w.r + w.b); }
  }
  return vec4(o, 1.);
}
