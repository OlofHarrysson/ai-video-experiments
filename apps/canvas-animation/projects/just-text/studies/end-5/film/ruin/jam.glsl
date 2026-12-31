// Pictures from earlier in the film jammed under each other in torn strips.
uniform sampler2D a, b, c, d, e; uniform float seed, tilt; uniform vec3 rim;
vec4 picture(vec2 p) {
  vec2 q = turn(tilt) * p; vec3 o = vec3(0.);
  for (int i = 0; i < 6; i++) {
    float y = -900. + float(i) * 300. + (hash1(float(i) + seed) - .5) * 160., t = q.y - y - jag(q.x, float(i) * 9. + seed), r = q.y - y - 16. - jag(q.x + 25., float(i) * 9. + seed + 1.) ;
    vec2 v = p * (1.05 + .5 * hash1(float(i) * 3. + seed)) * .8 + vec2(hash1(float(i) + 9.) - .5, hash1(float(i) + 4.) - .5) * 500.;
    int k = (i + int(seed)) % 5; vec3 x = k == 0 ? picm(a, v).rgb : k == 1 ? picm(b, v).rgb : k == 2 ? picm(c, v).rgb : k == 3 ? picm(d, v).rgb : picm(e, v).rgb;
    o = mix(o, rim, cover(-t, px * 1.5)); o = mix(o, x, cover(-max(min(t, r), t - 60.), px * 1.5));
  }
  return vec4(o, 1.);
}
