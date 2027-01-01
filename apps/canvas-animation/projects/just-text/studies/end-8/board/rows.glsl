// The lines of a lock-up arrive one by one from the sides. rows: top, bottom, how far it still is from its place, 1 when it is there at all
uniform sampler2D a; uniform vec4 rows[4]; uniform vec3 ground;
vec4 picture(vec2 p) { for (int i = 0; i < 4; i++) if (p.y >= rows[i].x && p.y < rows[i].y) { if (rows[i].w < .5) return vec4(ground, 1.);
    float x = p.x - rows[i].z; if (abs(x) > 1280.) return vec4(ground, 1.); vec3 c = vec3(0.); for (int k = 0; k < 8; k++) c += pic(a, vec2(x + rows[i].z * .05 * float(k), p.y)).rgb; return vec4(c / 8., 1.); }
  return vec4(ground, 1.); }
