# Overload — eight seconds from scratch (v019)

2026-12-26. Olof approved the plan with "Yes build it": a new version built from nothing, eight seconds with sound, meant to stand next to *Enter the Void*. NEW MODEL → BILLIONS → NEXT → KEEP UP → black.

**Picture: approved.** Olof on film-05: "I think it looks very good. It's very fast-paced and looks amazing." Film-06 only adds small repairs.

**Sound: open.** The first soundtrack (`score.py`) was turned down: "it just doesn't have the right feeling … I think it should be a little bit more dark and bassy … a bit too fast-paced but maybe that is because I asked for it." Three darker ones wait for Olof's ears: `output-film/film-06-club.mp4`, `film-06-bounce.mp4` and `film-06-slow.mp4`. The pictures in the three files are identical.

## The idea in one paragraph

The [Astra comparison](../astra-comparison-v018/README.md) found that our October cuts show finished pictures while the reference uses them up. So a word is never one design here. Three clocks run at once at 128 BPM: the word changes once a bar (45 frames), its design once an eighth note, and its treatment every one or two frames. Each move causes the next: a red dot in the O grows into a sticker, the S of the chart goes through the roof and the word lands as a banknote, the X of NEXT crosses out the last bar, an arrow shoves a word out of frame. A version counter runs under it, from AI 1.0 to AI 95.9.

| Frames | Picture | Sound |
|---|---|---|
| 0–44 | A small calm NEW MODEL, interrupted by newer versions of itself; the first red | The track is already playing, heard through a wall |
| 45–89 | BILLIONS: headline, LED ticker, chart, banknote, marquee, slot reels that stop between dollar signs, stacks of chips, a growing pile | The door opens |
| 90–134 | NEXT, its X always red; old news shows through it until the X swells; NEXT MODEL holds six frames; a list of NEXTs doubles; the X runs at the camera | The track goes on; at frame 129 the red X shuts the door |
| 135–179 | KEEP UP. WHAT DID I MISS? KEEP UP again, the first of 687 cards on a wall of news; one calm moment; one fall into pure pattern | The door flies open on the first beat of a new phrase, the heaviest moment. Outside again for the calm moment, inside for the fall |
| 180–191 | Black | Digital silence |

## How it is made

- **Designs.** `designs.json` holds 63 prompts; `generate.py` draws them with GPT Image 2.6 Sunburst at 2560×1440. Every word is spelled correctly, so none was redrawn for spelling. The cut uses 53 of them. The headlines and numbers on the news cards are invented.
- **Shapes.** `prepare.py` separates each picture into its flat inks (`inks.json`), measures the distance to every edge and labels the letters. After this step no picture is played back: code redraws the lettering in any colour, outline, ring, stack, dot board or engraving, at any size, one letter at a time.
- **Frames.** `film.py` is the whole cut as data, one stack of layers per frame. `engine.py` and `looks.glsl` draw it on the GPU with four samples per pixel, light mixed linearly, a little glow and grain. Fast moves average 40–96 moments per frame. The ending interpolates between three KEEP UPs and re-measures the distances at every step, so its rings stay even.
- **Sound.** The picture is frantic, so the music is implacable. `dark.py` cuts four bars in one piece out of a generated bass track and lays them under the whole film. The track ignores the fast cuts; what changes is whether we are in the room with it. Our own layer is one deep hit under each opening door. The three versions differ only in the track: `club` is steady rolling techno (`concrete-11`), `bounce` has a bass line that moves and leaves gaps (`concrete-7`), `slow` runs at half the speed with long bass notes (`basement-7`). The tracks are by Google Lyria 4 (`music.py`, prompts in `music-prompts.json`).

## Reproduce

```sh
OPENAI_API_KEY=...     uv run --script generate.py designs.json output-designs   # pays only for missing designs
OPENROUTER_API_KEY=... uv run --script music.py concrete 11 output-music         # and: concrete 7, basement 7
uv run --script prepare.py output-designs output-shapes                          # about 30 s
uv run --script dark.py club output-sound/club                                   # or bounce, slow: mix.wav and one stem per bus
uv run --script render.py film output-film/NAME.mp4 output-sound/club/mix.wav    # about a minute
uv run --script check.py NAME=output-film/NAME.mp4                               # change and flash counts
```

Generated originals exist only in the ignored `output-designs/` (128 MB) and `output-music/` (82 MB). Both generators are not repeatable bit by bit, so keep these folders. `output-shapes/` (2 GB) is rebuilt by `prepare.py`.

## Checks

`check.py` measures the picture on the finished files, the same way for all four:

| | Layouts replaced per second | Nearly still | Whole-picture flashes in the worst second |
|---|---|---|---|
| Enter the Void 0:20–0:40 | 1.7 | 0% | 8 |
| Enter the Void 1:51–2:11 | 10.3 | 0% | 5 |
| October's v016 | 3.7 | 69% | 1 |
| This cut | 13.2 | 12% | 3 |

- 192 frames, 24 fps, 8.000 s of picture and sound. The three soundtracks sit between −12.8 and −12.4 LUFS with encoded peaks at −1.7 dBFS, start in step with the picture and are digitally silent from frame 180.
- Laptop speakers lose the deepest notes. Measured above 160 Hz, KEEP UP is still the loudest part in all three and the muffled opening is still there.
- Three whole-picture flashes in a second is the published limit. Counted by area, where parts of the picture swap light and dark, the worst second has eight. The estimate is ours, so run a certified photosensitivity test and add a warning before anyone outside sees it.
- The assistant cannot listen. Judgments about sound come from GPT-6.3 Astra and from measurements.

Astra also watched the cut cold, with no word of explanation (`prompt-cold-view.md`). It read "the ridiculous speed at which AI is advancing, the money being thrown at it, and the pressure to constantly stay up to date", remembered NEW MODEL, BILLIONS, NEXT, KEEP UP in that order, and asked "billions of what?". The slot machine now stops between rows of dollar signs. A model is not a person who has never heard of the film; show it to one.

## What we learned

- **Distances beat pictures.** Once a flat drawing is stored as "how far is the nearest edge", one design gives any number of treatments and every frame is sharp at any size. The image model supplies the taste of the lettering, code supplies the time.
- **The jump came from causes, not from more designs.** Astra's strongest moments are the ones where a word does what it says: the chart that goes through the roof, the X that cancels, the wall that shrinks its own headline. Its weakest were always a row of attractive designs without a reason.
- **An AI's taste is not Olof's.** The first soundtrack had a synthesiser that talked, and seven rounds with Astra took it to 8.8 out of 10. Olof disliked it at once. `apps/music` already said why: he approves heavy bass lines and strong drums, and rejects what sounds playful. Read the recorded taste first, and let him hear a rough sketch before polishing. Astra stays useful for faults: it caught two basses overloading in one mix. It also changed its favourite of the new versions between two calls.
- **"Dark and bassy" can be measured.** In the two music pieces Olof approved, nearly all the energy sits below 250 Hz. The soundtrack he turned down was about 15 dB louder between 500 Hz and 4 kHz. The new ones sit close to the approved balance.
- **Take away before you give back.** A growl into KEEP UP made it feel smaller. Shutting everything off for a quarter of a second made it bigger.
- **Similar brightness, different everything else.** Swapping solid, outline and colour gives the nerves of the reference's strobing with 3 whole-picture flashes in the worst second instead of its 5 to 8.
- **Compare inside one session.** Astra's absolute scores drift between calls. Useful answers came from two versions and the reference in the same call, asking which is better, where and by how much. It called two nearly identical mixes a tie, which makes its preferences more believable.

## Cost

About $12.50, calculated from reported usage at list price: lettering $3.70, music takes $2.00, Astra's reviews of sound and picture the rest.
