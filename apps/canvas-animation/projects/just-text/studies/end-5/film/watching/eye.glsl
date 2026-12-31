// The one great eye. The words are its lids: stretched between the edge of the frame and the lid, so shutting the eye makes them readable.
uniform sampler2D up, down, up_ink, down_ink; uniform vec4 up_box, down_box;
uniform sampler2D ring; uniform vec4 ring_box; uniform sampler2D seen, ball; uniform float lower, near_;
uniform float open, spin, pupil, many, run, veins, fade_seen, irisr; uniform vec2 gaze; uniform vec3 skin1, skin2, line_, white_, iris1, iris2, vein, back;
vec4 eye(vec2 p, vec2 look, float op, float f) {
  float x = clamp(p.x / 1330., -1., 1.), arch = pow(max(1. - x * x, 0.), .8);
  float bow = -46. * (1. - x * x) ;
  float top = mix(lower, look.y * .08 * arch - 590. * arch, op) + bow * (1. - op), foot = mix(lower, look.y * .08 * arch + 575. * arch, op) + bow * (1. - op);
  vec3 c;
  if (p.y < top || p.y > foot) {
    bool u = p.y < top; float e = u ? top : foot, room = abs((u ? -720. : 720.) - e), t = abs(p.y - e) / room;     // t: 0 at the lid, 1 at the frame
    vec4 box = u ? up_box : down_box;
    float bx = (p.x + 90. * sin(t * PI) * x * op * 1.4) / 1262.;
    vec2 q = vec2(mix(box.x, box.z, bx * .5 + .5), u ? mix(box.w, box.y, (t - .035) / .945) : mix(box.y, box.w, (t - .035) / .945));
    float squash = room / (box.w - box.y);
    float d = u ? sd(up, q) : sd(down, q); vec2 g = vec2(dFdx(d), dFdy(d)); float w = max(length(g), 1e-4), h = d / w * px;   // screen distance
    vec3 s = u ? skin1 : skin2;
    s = lay(s, line_, soft(abs(d + 24.) - 4.5, w));
    if (!u) { float y = (p.y - e) / px; c = skin2; c = lay(c, line_, stripes((p.y - e) / 58. * (1. + .5 * x * x) - .25, .16)); }   // under the eye: folds
    else { c = back; c = lay(c, s, soft(d, w * 1.2)); }
    float lid = abs(p.y - e);                                        // the rim of the lid
    c = lay(c, line_, soft(lid - 26. * mix(.5, 1., op), px)); c = lay(c, white_, soft(abs(lid - 17. * mix(.5, 1., op)) - 3.5, px));
    return vec4(c, 1.);
  }
  // the ball
  vec2 v = p - look; float r = length(v), R = irisr;
  float shade = min(p.y - top, foot - p.y);
  float bd = sd(ball, p); c = back; c = lay(c, vec3(.13, 0., .015), stripes(bd / 26. - run, .4)); vec3 wh = white_; 
  // veins that crawl in from the corners
  float side = abs(p.x - look.x * .5); vec2 z = vec2(side * .0042, p.y * .008); z += .55 * (vec2(noise(z * 2.3 + 7.), noise(z * 2.3 + 31.)) - .5) * 2.;
  float n = abs(noise(z * vec2(1., 1.9) + sign(p.x) * 13.) - .5), n2 = abs(noise(z * vec2(2., 3.7) + sign(p.x) * 23.) - .5);
  float far = smoothstep(R + 60., 1250., side + veins * 260.);
  wh = lay(wh, vein, max(edge(n -   .022 * far * (1. + veins)), edge(n2 - .012 * far * (1. + veins)) ) * step(.02, far));
  wh = lay(wh, vein, soft(abs(bd + 20.) - 4., px)); c = lay(c, wh, soft(bd, px)); 
  // the iris: eight letters round the pupil
  float P = pupil, t = (r - P) / (R - P), a = atan(v.x, -v.y) + spin;       // starts at the top, clockwise
  float turn_ = fract(a / TAU + .5);
  vec2 q = vec2(mix(ring_box.x - 16., ring_box.z + 16., turn_), mix(ring_box.w + 26., ring_box.y - 26., t));
  float d = sd(ring, q); vec2 dv = vec2(TAU * r / (ring_box.z - ring_box.x), (R - P) / (ring_box.w - ring_box.y)); float w = px / max(min(dv.x, dv.y), .05);
  vec3 i = iris2; i = lay(i, iris1, soft(d, w)); i = lay(i, iris2, soft(abs(d + 26.) - 5., w));
  c = lay(c, line_ * .25, soft(r - R - 26., px)); if (r < R) c = lay(c, i, 1.); c = lay(c, back, soft(abs(r - R) - 7., px)); c = lay(c, back, soft(r - P, px));
  c = lay(c, iris1, soft(abs(r - P - 14.) - 6., px)); c = lay(c, back, soft(abs(r - P - 4.) - 4., px));
  if (fade_seen > 0. && r < P) { vec2 m = v / (P * .92); float rr = length(m); m *= .6 + .4 * rr * rr; vec4 e = pic(seen, m * vec2(1280., 1280.)); c = lay(c, e.rgb, fade_seen * step(abs(m.y * 1280.), 719.) * soft(r - P * .9, px)); }
  // one hard highlight
  vec2 l = v - vec2(-.36, -.42) * R; c = lay(c, white_, soft(length(l * vec2(1., 1.3)) - R * .13, px)); 
  return vec4(c, 1.);
}
vec4 picture(vec2 p) {
  if (many < 1.5) return eye((p - gaze * .35 * step(1.01, near_)) / near_ + gaze * .35 * step(1.01, near_), gaze, open, px / near_);
  vec2 s = D / many, id = floor(p / s + .5), q = (p - id * s) * many;            // a wall of them, all looking at one spot
  if (mod(many, 2.) < .5) { id = floor(p / s); q = (p - (id + .5) * s) * many; }
  vec2 to = gaze - p + q / many; vec2 look = to / max(length(to), 1.) * min(length(to) * 1.2, 330.) * vec2(1., .5);
  float late = clamp(open * 1.0 , 0., 1.); return eye(q, look, late, px * many);
}
