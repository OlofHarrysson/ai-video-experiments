// The word stands there and does not move, but through it we see it again, and again, in thin lines, all the way back to a point, and all of these come towards us.
// phase: how far they have come. hatch: the pitch of the lines the front one is engraved with.
uniform sampler2D word; uniform vec2 vanish; uniform float phase, twist, shrink, size, wide, lit, hatch, glint; uniform vec3 near_, mid_, deep_, far_;
vec4 picture(vec2 p) {
  vec3 o = vec3(0.); float open = 1., run = fract(phase);
  for (int i = 0; i < 48; i++) {
    float u = i == 0 ? 0. : float(i) - run, z = size * pow(shrink, u); vec2 q = vanish + turn(-twist * u) * (p - vanish) / z;
    float d = sd(word, q) * z, t = clamp(u / 34., 0., 1.), s = sqrt(t);
    vec3 c = s < .33 ? mix(near_, mid_, s * 3.) : s < .7 ? mix(mid_, deep_, (s - .33) / .37) : mix(deep_, far_, (s - .7) / .3);
    float w = wide * (.35 + .65 * z), force = i == 0 ? 1.5 : (.75 * pow(1. - t, .8) + .10) * smoothstep(0., .8, u);
    o += open * c * force * (line(d, w * (i == 0 ? 1.25 : 1.)) * 1.5 + .09 * halo(d, 18. * z + 3.));
    if (i == 0 && d < 0.) {                                   // the front one is engraved: line inside line, each finer than the one before
      float k = -d / hatch, b = abs(fract(k + .5) - .5) * hatch, n = floor(k + .5), fine = 4.6 * exp(-n * .11) + .6, shine = exp(-pow((dot(q, normalize(vec2(1., .5))) - glint) / 170., 2.));
      if (n > .5) o += open * mix(mix(near_, mid_, smoothstep(0., 5., k)), deep_, smoothstep(4., 11., k)) * line(b, fine * (1. + 1.2 * shine)) * (1.05 * exp(-n * .07) + 1.6 * shine);
      o += open * mid_ * .05;
    }
    open *= 1. - (i == 0 ? .985 : .90) * cover(d, px); if (open < .01) break;
  }
  return vec4(o * lit, 1.);
}
