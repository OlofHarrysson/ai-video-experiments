// The pliers go on outside their drawing: two handles that run apart, and the rest of the joint.
uniform float far, down; uniform vec3 ground, handle, joint;   // far: how many times the drawing is stretched from the left
vec4 picture(vec2 p) {
  vec2 q = vec2(-1280. + (p.x + 1280.) / far, p.y - down);
  vec3 c = mix(ground, handle, cover((385. - abs(q.y) + 2.25 * (q.x - 1280.)) / 2.46, px));
  return vec4(mix(c, joint, cover(length(q - vec2(1009.4, -5.)) - 306., px)), 1.);
}
