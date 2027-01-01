// One picture inside the letters, another around them.
uniform sampler2D a, b, field; uniform vec2 at, pivot, zoom; uniform float rot, rim; uniform vec3 line;
vec4 picture(vec2 p) { float d = dist(field, unmove(p, at, pivot, zoom, rot)) * min(zoom.x, zoom.y);
  vec3 c = mix(pic(b, p).rgb, pic(a, p).rgb, cover(d, px * 1.6)); if (rim > 0.) c = mix(c, line, cover(abs(d) - rim, px * 1.6)); return vec4(c, 1.); }
