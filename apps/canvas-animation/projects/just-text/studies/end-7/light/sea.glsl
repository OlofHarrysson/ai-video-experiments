// The word stands on water that is quite still, drawn in the lines of light on it, until something falls in. drop: x, distance from us, how long ago; its rings run
// over the lines. coal: the full stop, x y r and how much light it gives.
uniform sampler2D word; uniform float shore, clock_, side, rise, swell, lit; uniform vec4 coal; uniform vec3 drop, face, edge, cool, one;
float lying(vec2 p, vec2 c, float r) { return length(p - c) - r; }
vec3 above(vec2 q, float blur) {
  float d = sd(word, q - vec2(side, rise)); float t = smoothstep(shore - 420., shore, q.y);
  vec3 o = mix(face, edge, .75 * t) * clamp(.5 - d / max(px, blur), 0., 1.) * (.80 - .35 * t);
  float k = -d / 9.; o *= 1. - .55 * clamp((1.3 - abs(k - 2.5) * 9.) / max(px, blur) + .5, 0., 1.);               // a cut line just inside the edge, as in engraved letters
  o += face * .055 * halo(max(d, 0.), 60.);
  float m = length(q - coal.xy) - coal.z, on = step(1., coal.z); o = mix(o, one * 1.25, clamp(.5 - m / max(px, blur), 0., 1.) * on); o += one * coal.w * (.34 * exp(-max(m, 0.) / 34.) + .10 * exp(-max(m, 0.) / 170.)) * on;
  return o;
}
float height(vec2 w) {          // the water at a place, seen from above
  float h = swell * (sin(w.x * .012 + w.y * .05 + clock_ * 2.1) + .7 * sin(w.x * -.021 + w.y * .083 + clock_ * 3.) + .5 * sin(w.y * .2 + clock_ * 4.));
  if (drop.z >= 0.) { float r = length((w - drop.xy) * vec2(1., 5.5)), front = 60. + drop.z * 1500.; h += 20. * sin(r * .036 - drop.z * 30.) * smoothstep(front, front - 160., r) * exp(-r * .0009) * exp(-drop.z * .7); }
  return h;
}
vec3 splash(vec2 p) {            // a crown of drops where it went in
  vec3 o = vec3(0.); if (drop.z < 0.) return o; vec2 c = vec2(drop.x * 330. / drop.y, shore + 26000. / drop.y - 46.); float t = drop.z + .035;
  for (int i = 0; i < 30; i++) {
    float a = TAU * (float(i) + .6 * hash1(float(i))) / 30., v = 1050. + 900. * hash1(float(i) + 40.); vec2 way = vec2(cos(a) * (240. + 420. * hash1(float(i) + 9.)), -v + sin(a) * 90.), at = c + vec2(cos(a) * 46., sin(a) * 12.) + way * t + vec2(0., 3600.) * t * t, vel = way + vec2(0., 7200.) * t;
    if (at.y > c.y + 40.) continue; vec2 w = p - at, dir = normalize(vel); float d = length(w - dir * clamp(dot(w, dir), -.030 * length(vel), 0.)) - 2.2 - 2.6 * hash1(float(i) + 77.);
    o += mix(cool * 1.6 + .5, one * 1.5, .45 + .4 * sin(a)) * (cover(d, px * 1.5) + .10 * exp(-max(d, 0.) / 9.));
  }
  return o;
}
vec4 picture(vec2 p) {
  float y = p.y - shore; vec3 mist = cool * (.06 * exp(-abs(y) / 26.) + .035 * exp(-abs(y) / 170.)) * (.6 + .8 * fbm(vec2(p.x * .0016 + clock_ * .3, p.y * .008)));
  if (y < 0.) {
    vec3 o = above(p, px) + mist;
    vec2 g = floor(p / 34.); float star = hash(g + 5.); vec2 c = (g + .2 + .6 * hash2(g)) * 34.; if (star > .955) o += vec3(.75, .85, 1.) * (star - .95) * 9. * cover(length(p - c) - .9 - 1.2 * hash(g + 9.), px * 1.6) * smoothstep(shore, shore - 300., p.y) * smoothstep(-6., 40., sd(word, p - vec2(side, rise)));
    return vec4((o + splash(p)) * lit, 1.);
  }
  float z = 26000. / (y + 46.); vec2 w = vec2(p.x * z / 330., z);                        // where on the water we look
  float e = 3.; float h = height(w), hx = (height(w + vec2(e, 0.)) - h) / e, hz = (height(w + vec2(0., e)) - h) / e;
  float k = 17. * log2(1. + (y + h * 34. / (z * .34 + 22.)) / 34.), i = floor(k), f = fract(k), pitch = 1. / max(fwidth(k), 1e-4);  // the lines, closer together far away
  float duty = .34 + .20 * hash1(i) + .10 * noise(vec2(p.x * .004, i * 3.)), l = clamp((duty * .5 - abs(f - .5)) * pitch + .5, 0., 1.);
  vec3 o = vec3(0.);
  for (int s = 0; s < 7; s++) {
    float g = (float(s) - 3.) * .33; vec2 q = vec2(p.x + hx * 900. * (y / 330. + .25) + g * 5. * (1. + y * .004), shore - y * (1. + .05 * g) - hz * 1500. * (y / 420. + .2) + g * 16.);
    o += above(q, 5. + y * .03) / 7.;
  }
  o *= 1.05 - .40 * y / 660.; o += cool * (.045 + .75 * max(-hz * 9. + hx * 3., 0.)) + mist;
  return vec4((o * l * smoothstep(0., 4., y) + splash(p)) * lit, 1.);
}
