# The End, rough 11 (31 December 2026)

Waiting for Olof. The first film to the [script](../../script.md) worked out with him; rough 10 in [end-3](../end-3/README.md) had the older words.

- **Intro:** "Finally. Quiet." while the lullaby fades, "What's that?" in the near silence at 0:06.7, and the bass answers. NO, then a new word on every drum as before.
- **0:47:** I'M IN CONTROL with a perfectly built word, then one that slides apart, a padlock, and letters on puppet strings for WHO'S IN CONTROL?
- **1:18.7 to 1:22, the build before the words break:** Olof turned down LET ME SLEEP / I'M SO TIRED OF ME here ("It needs to kind of accelerate [...] more kind of insanity and kind of losing control"), and hammering STOP, rhymes, opposites and scrambled earlier lines. What he asked for: "mix and match", "new words but they should be pretty short and simple", connected to stop, end, quit; "You will hardly see these words anyway". So: 22 of them, half a beat each at first, then a quarter.
- **From 1:22** nothing changed; the last scene is pixel for pixel rough 10's.

Sixteen new drawings (`make_designs.py`, $0.90), the rest are end-2's. The originals exist only in the ignored `output-designs/`; keep that folder.

Flashes by area in the worst second: 3 or fewer up to 0:57, up to 7 in the loud part, where the published limit is 3. Slow the brightest pattern changes down before publishing.

```sh
cd studies/end-4
python3 make_designs.py     # also links end-2's shapes in
OPENAI_API_KEY=... uv run --script ../../../title-sequence-study/studies/overload-v019/generate.py designs.json output-designs
uv run --script ../../tools/prep.py output-designs output-shapes no quiet control ...     # the new names
ln -s /Users/olof/git/music-harness/studies/lullaby/cut-2a.wav song.wav
uv run --script ../../tools/render.py . film output-film/rough-11.mp4     # a minute
```
