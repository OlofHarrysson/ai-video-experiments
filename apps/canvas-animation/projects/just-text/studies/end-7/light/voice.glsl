// The word stands up out of line after line of sound, like the trace of a voice; one loud place runs through it. Lines in front hide what is behind them.
// loud: where it is (x), how wide, how strong. calm: where no sound is, round the full stop.
uniform sampler2D word; uniform float gap, lift, clock_, top_, foot_, wide, lit; uniform vec3 low, high, tip, loud; uniform vec4 calm;
float rough(float x, float j, float t) { return noise(vec2(x * .020 + j * 17.3, t * 7.)) * .5 + noise(vec2(x * .061 - t * 9., j * 9.1)) * .32 + noise(vec2(x * .17 + t * 21., j * 5.7)) * .18; }
float voice(float x, float y) { return loud.z * exp(-pow((x - loud.x + 90. * sin(y * .006 + 1.)) / loud.y, 2.)); }
float rises(float x, float y, float j, out float in_) {
  vec2 q = vec2(x, y - lift * .45); in_ = smoothstep(4., -20., sd(word, q)); float quiet = smoothstep(calm.z, calm.z + 70., length(q - calm.xy)); in_ *= quiet; float v = voice(x, y);
  return in_ * lift * (.44 + .05 * rough(x, j, clock_) + 1.5 * v * (rough(x, j, clock_) - .12)) + (1. - in_) * (3. + 60. * v) * pow(rough(x, j, clock_ * .7), 2.2) * exp(-pow(x / 1230., 8.)) * quiet;
}
vec4 picture(vec2 p) {
  vec3 o = vec3(0.); int n = int(lift * 2.2 / gap) + 2; float first = floor((min(p.y + lift * 2., foot_) - top_) / gap);
  for (int k = 0; k <= n; k++) {
    float j = first - float(k), y = top_ + j * gap; if (y < top_) break; if (y < p.y - 44.) break;
    float in_, a, h = rises(p.x, y, j, in_), g = (rises(p.x + 2., y, j, a) - h) * .5, d = p.y - (y - h), w = d / sqrt(1. + g * g), v = voice(p.x, y);
    vec3 c = mix(low * (.25 + .45 * hash1(j * 3.1)), mix(high * .62, tip * 1.7, clamp(v * (.35 + .9 * smoothstep(.4, 1.3, h / lift)), 0., 1.)), in_);
    o += c * (line(w, wide * (.75 + in_ * .35 + .7 * v)) * (.8 + .7 * in_) + (.03 + .07 * in_ + .10 * v) * halo(w, 14.));
    if (d > 0.) { o += c * .13 * in_ * exp(-d / 15.); break; }   // behind the line in front; the ridge is lit from its top
  }
  return vec4(o * lit, 1.);
}
