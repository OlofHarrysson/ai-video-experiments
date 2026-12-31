// Three words on rays round a place: on.x, on.y and on.z say which of them are already there. a: the picture without, b: with them.
uniform sampler2D a, b; uniform vec2 at; uniform vec3 on; uniform float far;
vec4 picture(vec2 p) {
  vec2 v = p - at; float w = degrees(atan(v.y, v.x)), k = w > 130. || w < -161. ? on.x : w < -49. ? on.y : w < 16. ? on.z : 1.;
  return mix(pic(b, p), pic(a, p), length(v) > far ? 1. - k : 0.);
}
