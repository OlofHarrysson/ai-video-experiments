# Overload — eight seconds from scratch (v019)

2026-12-26. Olof approved the plan with "Yes build it": a new version built from nothing, eight seconds with sound, meant to stand next to *Enter the Void*. NEW MODEL → BILLIONS → NEXT → KEEP UP → black.

REVIEW_STATUS

## The idea in one paragraph

The [Astra comparison](../astra-comparison-v018/README.md) found that our October cuts show finished pictures while the reference uses them up. So a word is never one design here. Three clocks run at once at 128 BPM: the word changes once a bar (45 frames), its design once an eighth note, and its treatment every one or two frames. Each move causes the next: a red dot in the O grows into a sticker, the S of the chart goes through the roof and lands as a banknote, the X of NEXT crosses out the last bar, an arrow shoves a word out of frame. A version counter runs under it, from AI 1.0 to AI 95.9.

| Frames | Picture | Sound |
|---|---|---|
| 0–44 | A small calm NEW MODEL, interrupted by newer versions of itself; the first red | A humming machine, dry relay clicks |
| 45–89 | BILLIONS: headline, ticker, chart, banknote, marquee, slot reels, script, a growing pile | The beat; one throttled synthetic voice barks |
| 90–134 | NEXT, its X always red; NEXT MODEL holds six frames, then strips of old versions cut into it | The voice stammers, bends up alone, is chopped |
| 135–179 | KEEP UP: five designs, a wall of thousands of cards, one calm moment, one fall into pure pattern | The heaviest hit, a crowd, near silence, one scream |
| 180–191 | Black | Digital silence |

## How it is made

- **Designs.** `designs.json` holds 49 prompts; `generate.py` draws them with GPT Image 2.6 Sunburst at 2560×1440. Every word is spelled correctly, so none was redrawn for spelling.
- **Shapes.** `prepare.py` separates each picture into its flat inks (`inks.json`), measures the distance to every edge and labels the letters. After this step no picture is played back: code redraws the lettering in any colour, outline, ring, stack, dot board or engraving, at any size, one letter at a time.
- **Frames.** `film.py` is the whole cut as data, one stack of layers per frame. `engine.py` and `looks.glsl` draw it on the GPU with four samples per pixel, light mixed linearly, a little glow and grain. Fast moves average 40–96 moments per frame. The ending interpolates between four words and re-measures the distances at every step, so its rings stay even.
- **Sound.** `score.py` writes the track against the same frame numbers. The beat is cut from two drum takes by Google Lyria 4 (`music.py`, prompts in `music-prompts.json`): `throttled-7` and `short-circuit-7`. Everything else is synthesised in `synth.py`, including the voice, a distorted oscillator behind a moving throat.

## Reproduce

```sh
OPENAI_API_KEY=...     uv run --script generate.py designs.json output-designs   # pays only for missing designs
OPENROUTER_API_KEY=... uv run --script music.py throttled 7 output-music         # and: short-circuit 7
uv run --script prepare.py                                                       # about 30 s
uv run --script score.py output-sound/NAME                                       # mix.wav and one stem per bus
uv run --script render.py film output-film/NAME.mp4 output-sound/NAME/mix.wav    # about 30 s
uv run --script check.py NAME=output-film/NAME.mp4                               # change and flash counts
```

Generated originals exist only in the ignored `output-designs/` (101 MB) and `output-music/` (33 MB). Both generators are not repeatable bit by bit, so keep these folders. `output-shapes/` (1.6 GB) is rebuilt by `prepare.py`.

CHECKS

## What we learned

LEARNED

## Cost

COST
