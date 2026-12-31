// A picture cut by up to 6 straight cuts one after the other; what lies beside a cut slides along it and a gap opens on `under`.
uniform sampler2D src, under; uniform vec4 cuts[6]; uniform float n, edge; uniform vec3 blade;   // cut: angle, offset, slide, gap
vec4 picture(vec2 p) {
  vec2 q = p; float gap = -1e5, f = px * 1.3;
  for (int i = int(n) - 1; i >= 0; i--) {
    vec4 k = cuts[i]; vec2 along = vec2(cos(k.x), sin(k.x)), across = vec2(-along.y, along.x);
    float s = dot(q, across) - k.y, side = sign(s);
    gap = max(gap, k.w - abs(s));
    q -= side * (across * k.w + along * k.z);
  }
  vec3 c = picm(src, q).rgb;
  c = mix(c, blade, cover(-gap - edge, f)); 
  return vec4(mix(c, pic(under, p).rgb, cover(-gap, f)), 1.);
}
