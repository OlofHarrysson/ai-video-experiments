// A word filled with a picture.
uniform sampler2D word, src; uniform vec3 ground, rim; uniform float wide; uniform vec2 zoom;
vec4 picture(vec2 p) {
  float d = sd(word, p / zoom) * min(zoom.x, zoom.y);
  vec3 c = lay(ground, rim, edge(d - wide)); vec4 s = pic(src, p);
  return vec4(lay(c, s.rgb, edge(d)), 1.);
}
