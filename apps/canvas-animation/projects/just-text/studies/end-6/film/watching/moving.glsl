// A word that is not there. Every frame is nothing but black and white squares, thrown at random; in the letters they move up and round them down. So the word is only
// there as long as it moves: stop the film, and it is gone. cell: how large a square is; up: how many squares they have moved, in halves.
uniform sampler2D word; uniform float cell, up, size; uniform vec3 one, two;
vec4 picture(vec2 p) {
  vec2 q = p / cell; float k = fract(up), row = floor(q.y + k), y = (row + .5 - k) * cell;
  float in_ = step(sd(word, vec2((floor(q.x) + .5) * cell, y) / size), 0.);
  float n = in_ > .5 ? floor(q.y + up + .001) : floor(q.y - up + .001);
  return vec4(mix(one, two, step(.5, hash(vec2(floor(q.x), n) + (in_ > .5 ? vec2(311., 57.) : vec2(7., 131.))))), 1.);
}
