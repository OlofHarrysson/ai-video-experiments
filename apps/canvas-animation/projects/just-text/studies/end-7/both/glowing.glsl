// The tattoo lights up in the folds of the skin and the hands go out, finger by finger. ink: the letters of the tattoo; out_: how far the dark has come, in fingers; on: how bright the ink is. rest: x, y and width of the light that stays on the last finger.
uniform sampler2D under, ink; uniform float out_, on; uniform vec3 cold, white, rest;
vec4 picture(vec2 p) {
  float finger = (p.x + 1280.) / 325. + .25 * sin(p.y * .006), dark = smoothstep(-.2, 1.5, out_ - finger), stay = exp(-pow(length(p - rest.xy) / rest.z, 2.));
  vec3 o = pic(under, p).rgb * mix(1., .0, clamp(dark, 0., 1.) * (1. - stay)); float d = sd(ink, p), lively = .72 + .28 * noise(p * .03 + on * 9.);
  float gone = smoothstep(2.9, 2.0, finger) * smoothstep(1.6, 3.2, out_);                                                        // B and E go out with their fingers
  o = mix(o, vec3(0.), .85 * on * cover(d, 3.) * (1. - gone));
  o += on * (1. - gone) * lively * (white * 1.9 * smoothstep(-4., -15., d) + cold * .9 * cover(d, px * 1.5) + cold * .34 * halo(max(d, 0.), 34.));       // the strokes glow from their middle
  return vec4(o, 1.);
}
