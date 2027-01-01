// The screen turns out to be a sheet of paper. It buckles round the full stop, and where its folds have turned to the lamp, the drawing is on them. pin: where the folds meet in their own picture, and its scale; at: where they meet here; turned: the facets that have turned, as distances, one channel for each step.
uniform sampler2D screen, under, folds, leans, turned; uniform vec3 pin, dust; uniform vec2 at; uniform float amount, step_, lit;
vec4 picture(vec2 p) {
  vec2 t = pin.xy + (p - at) * pin.z; float off = smoothstep(40., 240., length(p - at)), f = luma(picm(folds, t).rgb);
  vec2 s = p + picm(leans, t).xy * 64. * amount * off; float relief = mix(1., .22 + 1.9 * (1. - exp(-f * 17.)), min(amount, 1.) * off);
  vec3 a = pic(screen, s).rgb * relief * lit + dust * f * amount * 1.6, b = pic(under, p).rgb;
  float d = picm(turned, t)[int(step_)] / pin.z;                                                                                          // how far it is to the edge of the facets that have turned
  vec3 o = mix(a * mix(.22, 1., smoothstep(0., 80., d)), b, cover(d, px * 1.5));                                                          // the paper that has come up throws a shadow on the screen
  return vec4(o + (dust * .8 + .1) * (.15 + 7. * f) * line(d, 3.6), 1.);
}
