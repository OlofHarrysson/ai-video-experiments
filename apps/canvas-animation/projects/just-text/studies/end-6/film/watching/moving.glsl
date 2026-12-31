// A word that is not there. Every frame is nothing but black and white squares, thrown at random: those in the letters stay where they are, those round them drift
// to the right. So the word is only there as long as the film runs: stop it, and it is gone. cell: how large a square is; gone: how many squares they have drifted.
uniform sampler2D word; uniform float cell, gone, size; uniform vec3 one, two;
vec4 picture(vec2 p) {
  vec2 q = floor(p / cell); bool in_ = sd(word, (q + .5) * cell / size) < 0.;
  return vec4(mix(one, two, step(.5, hash(in_ ? q + vec2(311., 57.) : vec2(q.x - gone, q.y) + vec2(1007., 131.)))), 1.);
}
