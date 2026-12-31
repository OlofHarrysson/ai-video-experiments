// A picture cut in pieces, each of which goes its own way. ids: a plate that holds 16 times the number of the piece every place belongs to, from 1 on.
// home: the middle of each piece; way: how far it has gone to the right and down, how far it has turned, how large it is (0: gone). The rest is `under`.
uniform sampler2D src, ids, under; uniform int count; uniform vec2 home[15]; uniform vec4 way[15];
int piece(vec2 q) { ivec2 i = ivec2(q + .5 * D); return any(lessThan(i, ivec2(0))) || i.x > 2559 || i.y > 1439 ? 0 : int(texelFetch(ids, i, 0).r * 255. / 16. + .5); }
vec4 picture(vec2 p) {
  for (int i = count - 1; i >= 0; i--) { if (way[i].w <= 0.) continue; vec2 q = home[i] + turn(-way[i].z) * (p - home[i] - way[i].xy) / way[i].w; if (piece(q) == i + 1) return pic(src, q); }
  return pic(under, p);
}
