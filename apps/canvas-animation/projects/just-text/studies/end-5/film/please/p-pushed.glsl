// Lettering pulled out of the depth: 90 flat copies towards a vanishing point, striped, twisting. Nothing is shaded.
uniform sampler2D word; uniform vec2 at, eye; uniform float size, depth, twist, run, per, count, inline_, rot; uniform vec3 face, line, ground1, ground2; uniform vec3 side[4]; uniform float rays, rayrun;
vec4 picture(vec2 p) {
  float f = px * 1.3; vec3 c; 
  { vec2 v = p - eye; float a = (atan(v.y, v.x) / TAU + .5) * rays + rayrun, w = min(.5, px * rays / TAU / max(length(v), 1.)); float b = clamp(min(fract(a), .5 - fract(a)) / w + .5, 0., 1.); c = mix(ground1, ground2, b); }
  float a = 0.;
  for (float i = 0.; i < count; i += 1.) {
    float z = 1. / (1. + i * depth);
    vec2 q = turn(-rot - twist * i) * ((p - eye) / z + eye - at) / size;
    float d = sd(word, q) * size * z;
    if (d < f) {
      float v = cover(d, f) * (1. - a);
      vec3 k = side[int(mod(floor((i + run) / per), 4.))];
      if (i < .5) { k = face; k = mix(k, line, cover(abs(d + inline_) - inline_ * .3, f)); }
      c = mix(c, k, v / max(1. - a, 1e-4) * (1. - a)); a += v; if (a > .99) break;
    }
  }
  return vec4(c, 1.);
}
