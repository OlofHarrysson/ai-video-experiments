# Overload — eight seconds from scratch (v019)

2026-12-26. Olof approved the plan with "Yes build it": a new version built from nothing, eight seconds with sound, meant to stand next to *Enter the Void*. NEW MODEL → BILLIONS → NEXT → KEEP UP → black.

**Picture: approved.** Olof on film-05: "I think it looks very good. It's very fast-paced and looks amazing." Film-06 only adds small repairs.

**Sound: Bounce, level 2.** Olof turned down the first soundtrack (`score.py`): "I think it should be a little bit more dark and bassy … a bit too fast-paced but maybe that is because I asked for it." Of three darker ones (`dark.py`: club, bounce, slow) he picked Bounce: "Bounce is the best. I think it's a really cool intro with music. But the main beat, when it's 4 seconds in or something, is not as high-energy as I want it. It's a little bit too chill." So `bounce.py` keeps that opening and that bass line and puts our own drums on them, in three levels: `output-film/film-07-1.mp4`, `film-07-2.mp4` and `film-07-3.mp4`. `film-07-compare.mp4` plays the old beat and the three levels in a row. Olof chose level 2: "level 2 is the best one". `film-07-2.mp4` is the film. The Suno trial is described [below](#suno-trial); two cleaner versions made from it, `film-08-ours.mp4` and `film-08-suno.mp4`, await his verdict.

## The idea in one paragraph

The [Astra comparison](../astra-comparison-v018/README.md) found that our October cuts show finished pictures while the reference uses them up. So a word is never one design here. Three clocks run at once at 128 BPM: the word changes once a bar (45 frames), its design once an eighth note, and its treatment every one or two frames. Each move causes the next: a red dot in the O grows into a sticker, the S of the chart goes through the roof and the word lands as a banknote, the X of NEXT crosses out the last bar, an arrow shoves a word out of frame. A version counter runs under it, from AI 1.0 to AI 95.9.

| Frames | Picture | Sound |
|---|---|---|
| 0–44 | A small calm NEW MODEL, interrupted by newer versions of itself; the first red | The track is already playing, heard through a wall |
| 45–89 | BILLIONS: headline, LED ticker, chart, banknote, marquee, slot reels that stop between dollar signs, stacks of chips, a growing pile | The door opens on kick, clap and bass. For the last beat the low end drops out |
| 90–134 | NEXT, its X always red; old news shows through it until the X swells; NEXT MODEL holds six frames; a list of NEXTs doubles; the X runs at the camera | Everything lands at once, now with driving hats; a snare roll climbs until the red X shuts the door at frame 129 |
| 135–179 | KEEP UP. WHAT DID I MISS? KEEP UP again, the first of 687 cards on a wall of news; one calm moment; one fall into pure pattern | The door flies open on the first beat of a new phrase, the heaviest moment. Outside again for the calm moment, inside for the fall |
| 180–191 | Black | Digital silence |

## How it is made

- **Designs.** `designs.json` holds 63 prompts; `generate.py` draws them with GPT Image 2.6 Sunburst at 2560×1440. Every word is spelled correctly, so none was redrawn for spelling. The cut uses 53 of them. The headlines and numbers on the news cards are invented.
- **Shapes.** `prepare.py` separates each picture into its flat inks (`inks.json`), measures the distance to every edge and labels the letters. After this step no picture is played back: code redraws the lettering in any colour, outline, ring, stack, dot board or engraving, at any size, one letter at a time.
- **Frames.** `film.py` is the whole cut as data, one stack of layers per frame. `engine.py` and `looks.glsl` draw it on the GPU with four samples per pixel, light mixed linearly, a little glow and grain. Fast moves average 40–96 moments per frame. The ending interpolates between three KEEP UPs and re-measures the distances at every step, so its rings stay even.
- **Sound.** The picture is frantic, so the music is implacable: one club track runs under the whole film and ignores the fast cuts. What changes is whether we are in the room with it. The bass line and the tail of the kick come from a generated track (Google Lyria 4, take `concrete-7`, prompt in `music-prompts.json`). Demucs separates that track, which lets us throw out a bleeping arpeggio in it. The rest is made in code by `bounce.py`: a hard front on every kick that joins the track's own kick in phase, a TR-909 written out step by step, a distorted double of the bass, and a deep hit under each opening door. The beat is a table of digits (`BEAT`), so changing a digit changes the beat.
- **The three levels** differ in what plays, not only in loudness. Level 1 is kick, clap and off-beat hat. Level 2 adds sixteenth-note hats and a ride from NEXT on. Level 3 also claps on every beat of KEEP UP, rolls faster and distorts more.

## Reproduce

```sh
OPENAI_API_KEY=...     uv run --script generate.py designs.json output-designs   # pays only for missing designs
OPENROUTER_API_KEY=... uv run --script music.py concrete 7 output-music           # one take of the track
uv run --script prepare.py output-designs output-shapes                          # about 30 s
ffmpeg -i output-music/concrete-7.mp3 -af "atrim=140:185,asetpts=PTS-STARTPTS" -ar 48000 -c:a pcm_f32le excerpt.wav
uvx --with numpy --with soundfile demucs -n htdemucs --float32 --shifts 2 -o split excerpt.wav   # about 15 s
mkdir -p output-music/concrete-7-split && mv split/htdemucs/excerpt/*.wav output-music/concrete-7-split/
uv run --script bounce.py 2 output-sound/bounce-2                                # level 1, 2 or 3: mix.wav and one stem per part
uv run --script render.py film output-film/NAME.mp4 output-sound/bounce-2/mix.wav  # about a minute
uv run --script check.py NAME=output-film/NAME.mp4                               # change and flash counts
```

The drum samples in `output-music/kit/` (`bd sd cp hh oh rd cr`) are the RolandTR909 set of the [tidal-drum-machines](https://github.com/geikha/tidal-drum-machines) collection, which `apps/music` also uses. The collection states no licence, so settle that or swap the samples before publishing.

Generated originals exist only in the ignored `output-designs/` (128 MB) and `output-music/` (147 MB). Both generators are not repeatable bit by bit, so keep these folders. `output-shapes/` (2 GB) is rebuilt by `prepare.py`.

## Checks

`check.py` measures the picture on the finished files, the same way for all four:

| | Layouts replaced per second | Nearly still | Whole-picture flashes in the worst second |
|---|---|---|---|
| Enter the Void 0:20–0:40 | 1.7 | 0% | 8 |
| Enter the Void 1:51–2:11 | 10.3 | 0% | 5 |
| October's v016 | 3.7 | 69% | 1 |
| This cut | 13.2 | 12% | 3 |

- 192 frames, 24 fps, 8.000 s of picture and sound. The three levels sit at −12.1, −11.3 and −10.6 LUFS with true peaks at or below −1.2 dBFS, start in step with the picture and are digitally silent from frame 180. Until the door opens they are identical to the version Olof liked, sample for sample.
- At NEXT, the moment he called too chill, the levels are 4, 7 and 8 dB louder than the old beat between 2 and 5 kHz, and 2, 3.5 and 5 dB louder on a laptop, which plays nothing below about 160 Hz. The deepest bass stays within 1 dB. KEEP UP is the loudest part; on a laptop the fall comes level with it.
- Three whole-picture flashes in a second is the published limit. Counted by area, where parts of the picture swap light and dark, the worst second has eight. The estimate is ours, so run a certified photosensitivity test and add a warning before anyone outside sees it.
- The assistant cannot listen. Judgments about sound come from GPT-6.3 Astra and from measurements.

Astra also watched the cut cold, with no word of explanation (`prompt-cold-view.md`). It read "the ridiculous speed at which AI is advancing, the money being thrown at it, and the pressure to constantly stay up to date", remembered NEW MODEL, BILLIONS, NEXT, KEEP UP in that order, and asked "billions of what?". The slot machine now stops between rows of dollar signs. A model is not a person who has never heard of the film; show it to one.

## Suno trial

Olof bought one month of Suno Pro (2026-12-26, renewal cancelled, ends 2027-01-26). Listening on suno.com is free; every download costs one of 27 credits, and one credit unlocks a song together with all its separated parts. So songs go into a private playlist, Olof listens there ("this playlist idea worked well"), and only what he picks is downloaded.

**First batch, eight clips** ([playlist](https://suno.com/playlist/10d3a335-2142-418e-84a8-46799d7dc08d)): industrial, warehouse and bass-led techno, model v6.1, and two drum loops. Olof: "pretty high-quality stuff but it's not the sound that I want … way too grungy or it's not clean enough. I think the best one is Bassline 1." He suggested using Suno for "Lego pieces" instead of whole tracks, and called our own version "not half bad".

**Bassline 1 taken apart** (`19d3bb1c-d12c-4dda-ae5d-4d52479951a2`, one download; parts in `output-music/bassline-1/` as mp3). Measured at its main part (0:43 on), its bass is close to a pure 37 Hz tone with an octave jump at the end of the bar. Its kick stands alone, with silence between hits. Its claps contain the chopped "hey" voice, and an AI listener heard its cymbals as the gritty part. Kick and bass are therefore the usable pieces.

**`clean.py`** makes two versions. Both keep the opening, claps, hats and rolls of level 2 and use the kick of Bassline 1. `ours` replays level 2's bass line note for note on a synth without distortion; `suno` uses the bass line of Bassline 1 at 128 BPM.

Olof prefers level 2 to both and calls the Suno bass "clearly the worst one", so level 2 stays. He is "not happy with this quality" either; the next soundtrack comes out of the [music harness](/Users/olof/git/music-harness/README.md).

**Second batch, asked to be clean** ([playlist](https://suno.com/playlist/c425f65a-5709-43b1-acba-482f29be8f8e)): two remixes of Bassline 1, two new songs, two bass loops, two drum loops. Nothing downloaded; no verdict yet.

```sh
uv run --script clean.py ours output-sound/clean-ours   # or: suno output-sound/clean-suno; needs output-sound/bounce-2
```

## What we learned

- **Distances beat pictures.** Once a flat drawing is stored as "how far is the nearest edge", one design gives any number of treatments and every frame is sharp at any size. The image model supplies the taste of the lettering, code supplies the time.
- **The jump came from causes, not from more designs.** Astra's strongest moments are the ones where a word does what it says: the chart that goes through the roof, the X that cancels, the wall that shrinks its own headline. Its weakest were always a row of attractive designs without a reason.
- **An AI's taste is not Olof's.** The first soundtrack had a synthesiser that talked, and seven rounds with Astra took it to 8.8 out of 10. Olof disliked it at once. `apps/music` already said why: he approves heavy bass lines and strong drums, and rejects what sounds playful. Read the recorded taste first, and let him hear a rough sketch before polishing. Astra stays useful for faults: it caught two basses overloading in one mix. It also changed its favourite of the new versions between two calls.
- **"Dark and bassy" can be measured.** In the two music pieces Olof approved, nearly all the energy sits below 250 Hz. The soundtrack he turned down was about 15 dB louder between 500 Hz and 4 kHz. The new ones sit close to the approved balance.
- **Take away before you give back.** A growl into KEEP UP made it feel smaller. Shutting everything off for a quarter of a second made it bigger. NEXT got the same treatment: one beat without kick or bass in front of it.
- **"Too chill" can be measured as well.** The old beat had the right bass, but its kick took 5 ms to arrive and slid down in pitch for 100 ms, its claps and hats were about 12 dB quieter than the reference's, and nothing changed at 3.75 s, where the picture speeds up. The answer is arrangement before loudness: a kick with a hard front, sixteenths that begin at NEXT, and the gap before it. In the last check (`prompt-listen-12.md`, names shuffled) Astra gives the old beat 5 out of 10 for energy and the new levels 7, 9 and 9; the step up at NEXT goes from 4 to 6, 9 and 9. It can hardly tell level 2 from level 3. Olof picked level 2.
- **Listen to every part of a generated track.** The later, stronger bars of the take carry the same bass line, but also the kind of game-like blips he rejects. They only showed up once the track was split.
- **Similar brightness, different everything else.** Swapping solid, outline and colour gives the nerves of the reference's strobing with 3 whole-picture flashes in the worst second instead of its 5 to 8.
- **Compare inside one session.** Astra's absolute scores drift between calls. Useful answers came from two versions and the reference in the same call, asking which is better, where and by how much. It called two nearly identical mixes a tie, which makes its preferences more believable.

## Cost

About $13.30, calculated from reported usage at list price: lettering $3.70, music takes $2.00, Astra's reviews of sound and picture the rest.
