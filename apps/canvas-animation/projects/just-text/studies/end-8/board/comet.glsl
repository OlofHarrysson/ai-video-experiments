// The full stop in flight: round where it is, with a tail that thins out towards where it came from.
uniform sampler2D src; uniform vec3 was, now; uniform vec3 one, rim; uniform float wide;   // x, y, radius; a line of this colour and width around it
vec4 picture(vec2 p) { vec2 v = now.xy - was.xy; float l = max(length(v), 1.), t = dot(p - was.xy, v) / (l * l), side = abs(dot(p - was.xy, vec2(-v.y, v.x))) / l;
  float d = length(p - now.xy) - now.z; if (t > 0. && t < 1.) d = min(d, side - now.z * .96 * pow(t, 1.7));
  vec4 c = pic(src, p); if (wide > 0.) c = mix(c, vec4(rim, 1.), cover(d - wide, px)); return mix(c, vec4(one, 1.), cover(d, px)); }
