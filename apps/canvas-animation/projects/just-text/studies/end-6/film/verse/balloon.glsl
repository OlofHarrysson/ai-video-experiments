// The O swells and presses everything else against the edges; what is inside it is empty.
uniform sampler2D word, word_ink; uniform vec3 o; uniform float hole; uniform float swell, squeeze, run, gap, wob; uniform vec3 paper, line_, face, skin, empty; uniform vec2 at;
vec4 picture(vec2 p) {
  vec2 v = p - at; float r = length(v), a = atan(v.y, v.x), R = o.z * swell * (1. + wob * sin(a * 3. + run * 9.));
  float s = r < R ? r / R * o.z : o.z + (r - R) * squeeze; vec2 q = o.xy + v / max(r, 1.) * s;
  float f = px * max(o.z / R, squeeze), d = sd(word, q);
  float t = d / gap - run; vec3 c = mix(paper, line_, stripe(t, .28, foot(t)));
  c = lay(c, paper, cover(d - 14. * squeeze, f));
  c = inked(c, word_ink, q, f, face, skin);
  c = lay(c, empty, cover(s - hole, f));
  return vec4(c, 1.);
}
