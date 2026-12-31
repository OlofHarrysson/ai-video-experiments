// The previous frame dragged along a current and faded: what is drawn on top leaves melting trails.
uniform sampler2D last; uniform float pull, scale_, swirl, zoom, fade, hue;
vec4 picture(vec2 p) {
  vec2 q = p / zoom; q = turn(swirl) * q;
  q -= curl(p / scale_ + beat * .15) * pull;
  vec4 c = pic(last, q);
  c.rgb = mix(c.rgb, c.gbr, hue);
  return vec4(max(c.rgb * fade - .0015, 0.), 1.);
}
