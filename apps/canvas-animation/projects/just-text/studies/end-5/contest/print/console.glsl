// A wall of rows; a cursor wipes them one after the other. done: rows finished; a fraction is the row under way. Behind it lies `under`.
uniform sampler2D src, under; uniform float rows, done, wide, flash; uniform vec3 cursor, cursor2;
vec4 picture(vec2 p) {
  float h = 1440. / rows, r = floor((p.y + 720.) / h), k = floor(done), x = 1280. - fract(done) * 2560., f = px * 1.2;
  if (mod(r, 2.) > .5) { }
  bool gone = r < k || (r == k && p.x > x);
  vec3 c = gone ? pic(under, p).rgb : pic(src, p).rgb;
  if (r == k && done < rows) { float y = fract((p.y + 720.) / h); c = mix(c, mix(cursor, cursor2, step(.5, fract((p.x - x) / (wide / 3.) ))* flash), cover(abs(p.x - x) - wide * .5, f)); }
  return vec4(c, 1.);
}
