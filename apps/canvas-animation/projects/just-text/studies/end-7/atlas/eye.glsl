// An eye whose pupil is a letter. iris: x, y, r. look: where it turns; wide: how far the pupil opens.
uniform sampler2D src; uniform vec3 iris; uniform vec2 look, wide; uniform float seed, zoom, rot; uniform vec2 pivot;
vec4 picture(vec2 p) {
  vec2 q = pivot + turn(-rot) * (p - pivot) / zoom; q = boil(q, seed);
  vec2 v = q - iris.xy; float r = length(v) / iris.z;
  q -= look * smoothstep(1.16, .97, r);                                                                          // the ball turns in its white
  v = q - iris.xy; r = length(v) / iris.z; float in_ = smoothstep(.98, .10, r); q = iris.xy + v / mix(vec2(1.), wide, in_);
  return vec4(drawing(src, q), 1.);
}
