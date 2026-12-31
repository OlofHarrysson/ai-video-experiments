// The same word in seven pictures, k times next to and k times above each other.
uniform sampler2D a, b, c, d, e, f, g; uniform float k, first;
vec3 one(int n, vec2 u) { return (n == 0 ? texture(a, u) : n == 1 ? texture(b, u) : n == 2 ? texture(c, u) : n == 3 ? texture(d, u) : n == 4 ? texture(e, u) : n == 5 ? texture(f, u) : texture(g, u)).rgb; }
vec4 picture(vec2 p) {
  vec2 q = (p / D + .5) * k, i = min(floor(q), k - 1.), u = q - i; int n = int(mod(i.x + 3. * i.y + first, 7.)); vec3 s = vec3(0.);
  for (int y = 0; y < 4; y++) for (int x = 0; x < 4; x++) s += one(n, clamp(u + ((vec2(x, y) + .5) / 4. - .5) * px * k / D, .002, .998));
  return vec4(s / 16., 1.);
}
