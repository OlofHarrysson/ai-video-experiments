// Splinters of plate glass, one per letter, each tilted its own way in front of a picture that they bend.
uniform sampler2D behind; uniform vec3 one, two, three, four; uniform float push, run, bend; uniform vec3 sun; uniform vec2 hit;
float skip(vec2 x) { return 0.; }
float lift(int k, vec2 c) { return 60. + push * (.2 + hash1(float(k) + 3.)); }
vec3 back(vec2 q) { return picm(behind, q).rgb; }
vec4 picture(vec2 p) {
  vec3 o, d; ray(p, o, d); highest = 60. + push * 1.2; Hit h = relief(o, d, 0., 20000., 120); vec3 q = o + d * min(h.t, 20000.), l = normalize(sun); vec3 c;
  if (h.id < 0) { c = four; float r = length(q.xy - hit); vec2 a = q.xy - hit; float s = atan(a.y, a.x) * 23. / PI, w = noise(vec2(floor(s) * 7.7, 1.)); 
    if (abs(fract(r / (150. + 90. * w) - run * .1) - .5) < .02 + 3. / r) c = two; }
  else if (h.n.z != 0.) {
    float k = float(h.id); vec2 tilt = vec2(hash1(k + 1.7), hash1(k + 8.1)) - .5; float rim = smoothstep(46., 10., -h.h); vec2 g = side(word, h.q);
    vec2 u = p * (1. - .25 * tilt.x) + tilt * bend + g * rim * 220.; 
    vec3 x; x.r = back(u + g * 18. * rim + tilt * 40.).r; x.g = back(u).g; x.b = back(u - g * 18. * rim - tilt * 40.).b;
    float lum = max(x.r, max(x.g, x.b)); c = lum > .75 ? vec3(1., .82, .05) : lum > .30 ? vec3(1., .16, .0) : hash1(k + 5.) > .5 ? three : three * .55;   // the fire behind, in three inks
    float shine = dot(q.xy, normalize(vec2(1., .55 + tilt.x))) / 520. + tilt.y * 4. + run * .35; float f = fract(shine);
    if (f < .16 || (f > .20 && f < .225)) c = mix(c, vec3(1.15), .82);                                        // hard windows of light
    if (-h.h < 46.) c = mix(c, dot(g, l.xy) > .15 ? vec3(1.4) : dot(g, l.xy) < -.5 ? three : two * .9, .85);  // ground edges
  } else { float f = fract(q.z / 34.); c = dot(h.n, l) > 0. ? mix(two, vec3(1.2), step(f, .5)) : mix(three, two * .5, step(f, .5)); }
  return vec4(c, 1);
}
