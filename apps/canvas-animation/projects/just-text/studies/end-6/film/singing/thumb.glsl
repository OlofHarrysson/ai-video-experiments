// A thumb as big as the picture comes down on the O of STOP. lift: how far it is above; hop: how far the blow throws the other letters up.
uniform sampler2D src; uniform vec3 k_, w_, r_, g_, b_, eye_; uniform float lift, hop;
vec4 picture(vec2 p) {
  bool other = p.x < (p.y < -150. ? -440. : p.y < 400. ? -566. : -640.) || p.x > (p.y < -300. ? 604. : 806.);
  vec2 q = p; if (other) q.y += hop;
  vec4 c = pic(src, q); vec2 a = kw(c); vec3 s = rgb5(c);
  bool eye = length(q - vec2(1045., -205.)) < 170.;
  vec3 o = (eye ? eye_ : k_) * a.x + w_ * a.y + b_ * (s.b + s.r + s.g);
  if (q.y > 720.) o = b_;
  if (lift > 1. && p.y > 440. && p.y < 702. && (p.x > -720. && p.x < -640. || p.x > 806. && p.x < 900.)) o = w_;   // the bites the flat O takes out of its neighbours
  if (lift > 1. && !other) {            // the O while it is not flat yet: its top gives way to the thumb
    o = b_; float top = max(470. - lift, -60.), H = (712. - top) * .5, flat_ = clamp((470. - top) / 530., 0., 1.), W = mix(720., 440., flat_); vec2 v = p - vec2(81., 712. - H);
    float e = (length(v / vec2(W, H)) - 1.) * min(W, H), h = (length(v / vec2(W * mix(.76, .46, flat_), H * mix(.33, .58, flat_))) - 1.) * min(W, H) * .4;
    o = lay(o, w_, edge(e)); o = lay(o, k_, edge(h));
  }
  if (lift != 0.) { vec4 t = pic(src, vec2(p.x, min(p.y + lift, 719.))); vec3 u = rgb5(t); if (p.y + lift < 719. && abs(p.x - 81.) < 720.) { o = mix(o, r_, clamp(u.r, 0., 1.)); o = mix(o, g_, clamp(u.g, 0., 1.)); } }
  else o += (r_ - b_) * s.r + (g_ - b_) * s.g;
  return vec4(o, 1.);
}
