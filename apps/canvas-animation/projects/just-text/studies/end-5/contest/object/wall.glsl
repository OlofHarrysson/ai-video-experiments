// A wall of letters as fitted stones, each pushed in or out by its own amount; what is missing lets light through the wall.
uniform float high[32]; uniform vec3 one, two, three, four, glow, pink; uniform vec3 sun, lamp; uniform float beams, bands, run;
float skip(vec2 x) { return 0.; }
float lift(int k, vec2 c) { return high[k]; }
vec4 picture(vec2 p) {
  vec3 o, d; ray(p, o, d); highest = 1.; for (int i = 0; i < 12; i++) highest = max(highest, high[i]);
  vec3 l = normalize(sun); Hit h = relief(o, d, 0., 30000., 190); vec3 c = four; vec3 q = o + d * min(h.t, 30000.);
  if (h.t < 1e8) {
    vec3 from = q + h.n * 2.; bool lit = dot(h.n, l) > 0.; if (lit) lit = relief(from, l, 2., 6000., 90).t > 1e8;
    bool face = h.n.z != 0.; float depth = q.z;
    if (face && h.id >= 0 && high[h.id] < -900.) c = glow * 1.5;                       // open to the other side
    else if (face) { c = h.id < 0 ? four : h.id % 3 == 0 ? one : h.id % 3 == 1 ? one : one; if (h.h > -9. && h.id >= 0) c = mix(c, vec3(1), .75); if (!lit) c = h.id < 0 ? four * .25 : pink; }
    else { float k = fract(q.z / bands + run); c = k < .5 ? two : three; if (!lit) c = k < .5 ? one * .75 : four * .3; if (q.z > 5.) c = k < .5 ? (q.z > 260. ? glow : one) : four * .4; }
  }
  if (beams > 0.) { // light that comes through the holes, from a lamp behind the wall
    float reach = min(h.t, 6000.), sum = 0.; const int N = 46; float j = hash(gl_FragCoord.xy + frame);
    for (int i = 0; i < N; i++) { vec3 x = o + d * reach * (float(i) + j) / float(N); if (x.z > 0.) break;
      vec2 a = x.xy + (lamp.xy - x.xy) * (x.z / (x.z - lamp.z)); float w = sd(word, a);
      if (w < 0. && high[letter(word_cell, a)] < -900.) sum += exp(x.z / 2600.); }
    c += glow * beams * sum / float(N) * reach / 1500.;
  }
  return vec4(c, 1);
}
