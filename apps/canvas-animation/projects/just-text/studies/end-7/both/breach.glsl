// The screen with the word in light, and under it the drawing. holes: x, y, how far it reaches, seed. Where the full stop hits it the screen breaks into a star; cracks run on from its corners (runs: how far), and the pieces between them have slipped.
uniform sampler2D screen, under; uniform vec4 holes[12]; uniform float runs[12]; uniform vec3 edge; uniform float lit;
const int N = 15;
float cross2(vec2 a, vec2 b) { return a.x * b.y - a.y * b.x; }
vec2 corner(vec4 h, int k) { float f = float(k) + h.w * 31., a = TAU * (float(k) + .75 * hash1(f + 1.)) / float(N); return vec2(cos(a), sin(a)) * h.z * (k % 2 == 0 ? .62 + .30 * hash1(f + 5.) : .95 + .75 * pow(hash1(f + 9.), 2.)); }
float along(vec2 v, vec2 a, vec2 b) { vec2 e = b - a; return length(v - a - e * clamp(dot(v - a, e) / dot(e, e), 0., 1.)); }
vec4 picture(vec2 p) {
  float d = 1e5, crack = 0., close = 0., tone = .5; vec2 slip = vec2(0.);
  for (int i = 0; i < 12; i++) {
    vec4 h = holes[i]; if (h.z <= 0.) continue;
    vec2 v = p - h.xy; float run = runs[i], e = 1e5; if (length(v) > h.z * 1.75 + run) continue;
    bool in_ = false; int piece = 0;
    for (int k = 0; k < N; k++) {
      int m = (k + 1) % N; vec2 a = corner(h, k), b = corner(h, m); e = min(e, along(v, a, b));
      if ((a.y > v.y) != (b.y > v.y) && v.x < (b.x - a.x) * (v.y - a.y) / (b.y - a.y) + a.x) in_ = !in_;
      float f = float(k) + h.w * 47., la = length(a), lb = length(b); vec2 u = a / la, u2 = b / lb, w = vec2(-u.y, u.x);
      float s = dot(v, u), reach = la + run * (.30 + .70 * hash1(f + 20.)), t = clamp((s - la) / (reach - la), 0., 1.);
      float bend = run * .05 * (noise(vec2(s * .010, f)) - .5) * smoothstep(0., .3, t) + run * .012 * (noise(vec2(s * .05, f + 9.)) - .5) * t;
      if (s > la * .98 && s < reach) crack = max(crack, line(dot(v, w) - bend, mix(4.2, 1.2, t)) * (.35 + .65 * noise(vec2(s * .03, f * 3.))) * (1. - t * t));
      if (cross2(a, v) >= 0. && cross2(b, v) < 0.) {
        piece = k;                                                                                                                    // between which two cracks we are
        for (int j = 0; j < 2; j++) { float q = j == 0 ? .10 : .34, g = float(m) + h.w * 47.; if (hash1(f + 60. + float(j)) < .68) crack = max(crack, line(along(v, u * (la + run * q * (.6 + .8 * hash1(f + 70.))), u2 * (lb + run * q * (.6 + .8 * hash1(g + 70.)))), j == 0 ? 3. : 2.) * (j == 0 ? .8 : .5)); }
      }
    }
    if (in_) e = -e;
    float c = exp(-max(e, 0.) / (run * .30 + 40.)), f = float(piece) + h.w * 13.;
    if (c > close) { float big = .10 + .90 * smoothstep(20., 160., h.z); close = c; tone = mix(.5, hash1(f), big); slip = (hash2(vec2(f, 2.)) - .5) * min(run * .16, 90.) * c * big; }
    d = min(d, e);
  }
  vec3 glass = vec3(pic(screen, p + slip).r, pic(screen, p + slip * 1.14).g, pic(screen, p + slip * 1.28).b) * (1. + (tone - .5) * 1.1 * close);
  float thick = 5. + 13. * tone * smoothstep(0., 120., runs[0]);
  glass += (edge * .55 + .10) * smoothstep(thick, 0., d) * (.35 + .9 * noise(p * .035)) + edge * .012 * close * tone;                                     // the broken edge is as thick as the glass and catches the light
  glass += (edge * .75 + .25) * crack * (.55 + 1.2 * luma(pic(screen, p).rgb)) + vec3(.9) * (line(d, 4.) + .5 * line(d - thick, 2.)) * step(d, 1e4);
  vec3 flesh = pic(under, p).rgb * mix(.16, 1., smoothstep(6., -90., d)) * mix(1., .55 + .45 * smoothstep(0., -260., d), .6);                       // and it throws a shadow on what is under it
  return vec4(mix(glass * lit, flesh, cover(d, px * 1.4)), 1.);
}
