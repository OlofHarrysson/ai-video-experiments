// A laugh goes through a picture: bands jerk sideways in one spasm, the middle swells, the inks trade places.
uniform sampler2D src; uniform float jerk, bandy, swell, seedy, ghost; uniform vec2 pull; uniform vec3 ghostink;
vec4 picture(vec2 p) {
  float y = p.y + 30. * sin(p.x * .004 + seedy); float a = sin(y / bandy * TAU + seedy * 2.1), b = sign(a) * pow(abs(a), .35);
  vec2 q = p + vec2(b * jerk, 0.); float r = length((p - pull) / vec2(1400., 800.)); q = pull + (q - pull) * (1. - swell * exp(-r * r * 3.));
  return vec4(picm(src, q).rgb, 1.);
}
