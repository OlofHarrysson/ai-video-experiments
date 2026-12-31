// A word that is being rubbed out in wide strokes of a dry brush; what it leaves is a thin outline. gone 0 to 1.
uniform sampler2D word; uniform float gone, wide, lean, seed; uniform vec3 ground, face, ghost;
vec4 picture(vec2 p) {
  vec2 q = turn(lean) * p; float i = floor(q.y / wide), y = q.y / wide - i, dir = mod(i, 2.) * 2. - 1., x = q.x * dir;
  float hair = noise(vec2(q.y / 9., seed)) * 300. + noise(vec2(q.y / 31., seed + 3.)) * 260., go = -1750. + 3700. * clamp(gone * 1.9 - .9 * hash(vec2(i, seed)), 0., 1.) + hair - 280.;
  float w = max(x - go, 18. - (.5 - abs(y - .5)) * wide - 40. * noise(vec2(x / 160., i + seed)) + 12.), d = sd(word, p);
  float left_ = cover(d, px * 1.4) * (1. - cover(w, px * 1.5));
  vec3 c = mix(ground, ghost, cover(abs(d) - 3., px * 1.4)); return vec4(mix(c, face, left_), 1.);
}
