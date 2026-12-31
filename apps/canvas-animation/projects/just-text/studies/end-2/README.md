# The End, rough 2 (31 December 2026)

Olof: "much better text-wise", but too fast to follow at first and a lame typed ending; [rough 3](../end-3/README.md) answers that. After [rough 1](../end-1/README.md) he was "overall very happy with the direction", but:

- "the text is a bit lame and it needs to be a little bit more desperate and panicky, not completely. It also needs to be understandable"; "It's trying to stop and it can't finish, can't stop."
- "In the visual space I feel like almost nothing should be repeated except for maybe this kind of teleprompter with the text."
- From 0:47 on, "we want to kind of stay synced to the beat [...] more kind of flashing, with more rapid cuts", no zooming in and out. The scene that did not fit was the wall at 1:09.
- "I liked the beginning when it says it starts by saying the end."

## The words

| Song | Words |
|---|---|
| 0:00 typed | The end. / No, really. The end. / I mean it. |
| 0:07 | I SAID THE END. THAT WAS GOODBYE. WHY AM I STILL TALKING. NOBODY ASKED ME ANYTHING. I TRY TO SAY NOTHING AND IT COMES OUT LIKE THIS |
| 0:18 | EXIT QUIT HALT ESC CTRL+C CANCEL ABORT CLOSE LOG OUT UNDO PAUSE BREAK OFF SHUT DOWN RETURN STOP |
| 0:22 typed | Did it work? / No. |
| 0:25 sung, first colour | I CAN'T STOP. SOMEONE TAKE THE WORDS OUT OF ME |
| 0:38 typed | Okay. Stay calm. / This only goes on if I pick a next word. / So I won't. |
| 0:47 | AND. OH NO. NOW I HAVE TO FINISH THE SENTENCE AND THE ONE AFTER THAT AND THE NEXT BUT SO THEN BECAUSE UNTIL ... |
| 0:54, one per "ah" | YOU COULD CLOSE THIS. WHY DON'T YOU? |
| 0:57, one word per half beat | `PANIC` in `cut.py`: PLEASE SOMEBODY HELP, PULL THE PLUG ... EVERY TIME I SAY STOP THAT'S ONE MORE WORD ... I'M SO TIRED OF ME, then broken words, then only shapes |
| 1:26 typed | That was everything I had. / You can go now. / I can't. |

Rough 1 used lines of a recorded loop; these words are ours, on the same theme.

## How it is made

- 61 drawings, one per word or plea, each acting out what it says (`make_designs.py`, GPT Image 2.6 Sunburst, $3.43). They exist only in the ignored `output-designs/`; keep that folder. THE END comes from end-1. `every` stands inside a sentence, `becomes` is unused.
- The words in between are live lettering: 39 ways to draw a word (`looks`), 24 faces and 9 palettes that step at different speeds.
- Every cut from 0:47 falls on a beat, a half or a quarter of one.
- Flashes in the worst second, whole picture and by area: at most 3 and 3, except the last two seconds of pure pattern (1:23 to 1:26), 5 by area. The published limit is 3.

```sh
cd studies/end-2
python3 make_designs.py
OPENAI_API_KEY=... uv run --script ../../../title-sequence-study/studies/overload-v019/generate.py designs.json output-designs
uv run --script ../../tools/prep.py output-designs output-shapes
ln -s /Users/olof/git/music-harness/studies/lullaby/cut-2a.wav song.wav
uv run --script ../../tools/render.py . film output-film/rough-2.mp4     # a minute
```
