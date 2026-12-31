// Water that stands a little higher than its glass, a wave that runs along the top of it, and a drop that goes over the edge.
uniform sampler2D src;
uniform float level, swell; uniform vec2 walls;   // walls: left and right, on the inside
uniform vec4 crest;                               // where the wave is, how high, how wide, and how deep the dip behind it
uniform vec3 head, tail;                          // the drop: middle and radius of its two ends; a radius of 0 is no drop
uniform vec3 one;
vec4 picture(vec2 p) {
  float mid = .5 * (walls.x + walls.y), u = (p.x - mid) / (.5 * (walls.y - walls.x)), v = (p.x - crest.x) / crest.z;
  float top = level - swell * sqrt(max(1. - u * u, 0.)) - crest.y * exp(-v * v) + crest.w * exp(-(v - 1.6) * (v - 1.6));
  float d = max(max(max(walls.x - p.x, p.x - walls.y), (top - p.y) * .8), p.y - level - 3.);
  if (head.z > 0.) {
    vec2 a = tail.xy - head.xy, q = p - head.xy; float t = clamp(dot(q, a) / max(dot(a, a), 1.), 0., 1.), e = length(q - a * t) - mix(head.z, tail.z, t);
    float h = clamp(.5 + .5 * (e - d) / 46., 0., 1.); d = mix(e, d, h) - 46. * h * (1. - h);   // the two run together softly
  }
  return mix(pic(src, p), vec4(one, 1.), cover(d, px));
}
