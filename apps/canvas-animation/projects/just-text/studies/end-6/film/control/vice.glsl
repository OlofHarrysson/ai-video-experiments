// The word in a vice: whatever is not the word is four walls of straight lines that come nearer.
uniform sampler2D word; uniform vec4 word_box; uniform vec4 jaw;  // half width, half height, and the middle
uniform vec2 word_space;   // where the line is parted, and how wide
uniform float dent, gap, run, fat, duty; uniform vec3 face, back, one, two;
vec4 picture(vec2 p) {
  vec2 v = p - jaw.zw, a = abs(v) - jaw.xy; float d = max(a.x, a.y);
  if (d < 0.) {
    vec2 q = v / jaw.xy * (word_box.zw - word_box.xy + vec2(word_space.y, 0)) * .5 + (word_box.xy + word_box.zw) * .5, k = (word_box.zw - word_box.xy) * .5 / jaw.xy;
    float cut = q.x - word_space.x; bool parted = word_space.y > 0. && abs(cut) < word_space.y * .5;
    if (word_space.y > 0.) q.x -= sign(cut) * word_space.y * .5;
    float w = parted ? 1e4 : sd(word, q), f = length(vec2(k)) * .7 * px;
    vec3 c = face; if (dent > 0.) for (int i = 0; i < 4; i++) c = mix(c, i % 2 == 0 ? one : back, cover(abs(w + dent - float(i) * 26.) - 6., max(f, .5)));   // the pressure runs inwards
    return vec4(mix(back, c, cover(w - fat, max(f, .5))), 1.);
  }
  float t = pow(d + 40., .8) / gap * 3. - run; bool side = a.x > a.y; float w = fwidth(t);
  return vec4(mix(side ? one : two, vec3(0), band(t, duty, w)), 1.);
}
