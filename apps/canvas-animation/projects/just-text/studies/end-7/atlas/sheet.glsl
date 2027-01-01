// A drawing as it lies there, pushed, blown up or turned, with a lamp over it. lamp: x, y, how wide its light falls, how dark it is outside.
uniform sampler2D src; uniform vec2 at, pivot; uniform float zoom, rot, seed, blur; uniform vec4 lamp;
vec4 picture(vec2 p) {
  vec2 q = pivot + turn(-rot) * (p - at - pivot) / zoom; vec3 o = vec3(0.); int n = blur > 1. ? 9 : 1;
  for (int k = 0; k < n; k++) o += drawing(src, boil(q + vec2(0., n > 1 ? (float(k) / 8. - .5) * blur : 0.), seed)) / float(n);
  return vec4(o * mix(1. - lamp.w, 1., exp(-pow(length(p - lamp.xy) / lamp.z, 2.) * .7)), 1.);
}
