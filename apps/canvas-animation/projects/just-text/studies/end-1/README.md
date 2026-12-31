# The End, rough 1 (31 December 2026)

The whole film, 2,266 frames at 24 fps, to test the pacing and the words against the song. Waiting for Olof.

| Song | Picture |
|---|---|
| 0:00 lullaby | Typed: The end. / No, really. The end. / I mean it. The cursor keeps blinking |
| 0:07 beat | A new ending on every beat, white, then with red. NO MORE WORDS AFTER THIS ONE. OR THIS ONE |
| 0:22 stop | hello? is this thing on? |
| 0:25 singing | First colour: I LITERALLY CANNOT STOP, rings running out of the letters |
| 0:38 quiet | I think it finally stopped. What a beautiful dream. (that was a lie) |
| 0:47 beat | END becomes AND: only the first letter changes |
| 0:54 ah ah ah | NOW, eight times |
| 0:57 loud part | Four steps of four bars: endings on eighths; sixteenths, AND rows, the wall; the tunnel; one long melt. Pleas break through |
| 1:26 | Please let this be the last one. / Or this one. / Or this. / and |

- `cut.py` is the film as data, counted in beats. `tools/shapes.py` adds live lettering to the engine of the [Overload study](../../../title-sequence-study/studies/overload-v019/README.md): any words in any of our fonts, stretched to the frame, typed small, or melted into another shape. Changing a line is changing a string.
- `make_designs.py` holds the prompts of 24 endings (GPT Image 2.6 Sunburst, $1.35). They exist only in the ignored `output-designs/`; keep that folder. `kkeut` (Korean) is misdrawn and not used.
- Scene changes come 10 to 38 ms before their sound. Whole-picture flashes in the worst second: 3. Counted by area, 6 between 0:07 and 0:22 and 4 at 0:57 and 1:04, above the published limit of 3, so the fast endings need calming before publishing.

```sh
python3 make_designs.py
OPENAI_API_KEY=... uv run --script ../../../title-sequence-study/studies/overload-v019/generate.py designs.json output-designs
uv run --script ../../tools/prep.py output-designs output-shapes                       # 20 s
ln -s /Users/olof/git/music-harness/studies/lullaby/cut-2a.wav song.wav
uv run --script ../../tools/render.py . film output-film/rough-1.mp4                     # a minute; add 720 for a smaller one
uv run --script ../../tools/render.py . sheet output-review/all.jpg 24                   # one picture per second
```
