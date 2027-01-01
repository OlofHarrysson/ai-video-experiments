# The End, version 4: the film

The whole film in the look Olof chose: letters as lamps, holes, glass, shadows and paint in lit rooms, and a red full stop that runs away through all of them. 1:35, 97 scenes, cut to the song.

- **From:** the numbered pictures in [end-10](../end-10/README.md). His verdict on them: "Okay I think this looks much better. I like a lot of these", brush words "deep more than the simple", motion "looks pretty good but maybe there are a couple of things we can improve on later". All his words: [learning journal](../../../../../../docs/olof-learning-journal.md).
- **Look at it** (local, not in Git): `output-film/the-end-v4-4.mp4`. The first complete version, without the changes listed below, is `output-film/the-end-v4.mp4`.

## What happens

| Beats | Time | |
| --- | --- | --- |
| 0–16 | 0:00 | Typed: the task is done. The full stop runs away. |
| 16–48 | 0:07 | NO. Sentences built word by word on the drums, then every way out there is: EXIT, QUIT, CANCEL, UNDO … STOP. |
| 48–56 | 0:22 | Typed: did it work? No. |
| 56–84 | 0:25 | I CAN'T STOP. SOMEONE TAKE THE WORDS OUT OF ME, as one pink ribbon. ME, two glass letters that the dot breaks from inside. |
| 84–104 | 0:38 | Typed: okay, stay calm, I'm in control. |
| 104–128 | 0:47 | I'M IN CONTROL, until the light takes over; LOCKED IN; WHO'S IN CONTROL?; WHY DON'T YOU STOP IT?, and the hand that will not. |
| 128–170 | 0:57 | PLEASE. One picture a beat or two. EVERY TIME I SAY STOP THAT'S ONE MORE WORD: the counter turns to 9 000 000. |
| 170–178.5 | 1:16 | Two, then four pictures a beat. |
| 178.5–180 | 1:20 | The whole film once more, one picture a frame, down the drain. |
| 180–184 | 1:20 | VOID stands still. FULL STOP: that was a stop, and the counter shows 9 000 001. |
| 184–192 | 1:22 | The same in Russian, Korean, Chinese, Japanese. The dot writes the last sign, 終, and is its last stroke. |
| 192–212 | 1:26 | Typed: wait, is it stopping? What will happen to m |

Rules that hold everywhere: the dot is in every picture once and never jumps, each scene takes it over where the last one left it; nothing else is red. Until 0:57 the sentences can be read, after that the speed matters more. Light and camera move on the drums, and where there is only the voice, with the voice. The typed scenes are pictures of version 3, unchanged.

## How a scene is made

Three ways, all in `film/`:

1. **A drawing in several moments** (most scenes). The image tool draws one picture, then changes single things in it: lamp off, hand further, word gone. `prep.py` lays these moments exactly over each other and finds the dot. The scene is then light and movement between them: masks, a camera, real motion blur, and in-between pictures for sand, cloth and fire (`between.sh`). Never a cross-fade where something should move.
2. **A room in Blender** (`room/s_*.py`: train, halt, stop8, ribbon, plug2, domino, void2), for what has to turn or fall.
3. **Only code**: ME, with the light calculated inside the glass, and the storm at 1:20, which takes finished frames of the other scenes.

`film/engine.py` explains a scene in its first lines; `a.py` to `e.py` are the scenes in the order of the film, `shots.py` is the list.

```sh
cd studies/end-11/film
TALL=540 JOBS=5 uv run --script render.py sheet OUT.jpg 124 128 1 7 360     # every frame of beats 124 to 128 side by side
JOBS=6 zsh all.sh ../output-film/NEW                                        # the film in seven parts, about a minute each; or only the changed ones: all.sh ../output-film/NEW b d
zsh join.sh ../output-film/NEW.mp4 0 ../output-film/NEW/*.mp4               # parts joined, song laid under them
cd ../../.. && uv run --script tools/check.py studies/end-11/output-film/NEW.mp4 0      # are the pictures on the drums
```

`TALL=2160 JOBS=3` renders 4K.

New moments of a picture, from `just-text`, through the subscription and without a paid key: order them in `moments.py`, then

```sh
python3 studies/end-11/moments.py && uv run --script tools/moments.py studies/end-11 NAME && uv run --script studies/end-11/prep.py NAME
```

A Blender scene, from `room/`, then its dot:

```sh
blender -b --factory-startup -P ../../end-10/room/room.py -- s_void2.py ../output-rooms/void2 0-21 75 32 0
cd ../film && uv run --no-project --with opencv-python-headless,numpy,OpenEXR python rooms.py void2
```

## The second pass

[Astra](../end-10/astra.md) went through the first complete version and named what was weaker than the rest. Changed since then:

- **WHY DON'T YOU STOP IT?** was one dark picture with a hand that faded in. Now a cold beam finds the words, the button glows with the voice, and the hand comes in, hesitates with its finger on the glass, and says no.
- **ME** only showed two letters that had long been read. Now every blow splits the glass further, and with the last one it bursts, right before "Okay. Stay calm."
- **PULL THE PLUG** tells its joke in one glance: lit, torn out, lit again.
- **The end had two endings** and its fastest place too early. Now the speed goes up to one picture a frame, then VOID stands still, and the counter gets its last laugh.
- LOG OUT stands still before the dot gets away; the wolf shuts its jaws and the sentence goes on without it; I CAN'T STOP starts in the dark with the dot striking the line; 9 000 000 stays long enough to be read.

## The third pass

Every frame was looked at, one by one, and then Astra once more at the whole film. Its word on the last twenty seconds: yes. Changed since then:

- **What tore or jumped between two drawings now moves as a shape:** the hand on the knob, the shadow's arm, the lids of the eye, the thumb that rubs out, the liquid of ENOUGH, the letters that burn.
- **The Chinese and Japanese words are written by a brush.** Their strokes were measured in the pictures, and every hair of the brush ends at a place of its own.
- **Nine gestures got one change that is seen at a glance.** I TRY TO SAY stands square on the wall before the camera tips over. CANCEL is covered by paint with a thick lip that climbs over the letters. In ME one piece of glass is knocked out of the M, sticks in the E and leaves a hole. The finger touches the button, curls up and pulls back. The plug lands on its own two pins beside the empty socket. The upper half of CUT slides off along the cut. THE ANSWER burns above a case that is shut again. The wolf shuts its jaws and the sentence goes on without it. SCREAM opens its mouth until the camera falls down the throat, into the tunnel of the next scene.

## Worth knowing next time

- The drawings hold more than a dark scene shows. Taking the light apart into the red of the lamp and the white of the metal, each with its own strength, was worth more than any new picture.
- A light that follows the voice reads as intention; a light that pulses on beats nobody hears reads as a mistake.
- One good idea a scene, told by one change that is seen, beats three small movements.
- A gesture that did not read was mostly helped by taking something away at that instant: a gap between the jaws and the words, an empty socket, a missing piece of glass.
- Motion blur needs one sample for every 2.5 to 3 pixels of the longest way anything goes while the shutter is open, counted anew for every frame; fewer leave combs.
- Calculated in-between pictures (FILM) tear where something appears, disappears or goes far. Better there: move the layers yourself, give every place its own moment (a map of "when"), or just cut. At 24 pictures a second two drawn moments in a row already read as movement.
- A lamp that is turned down gets deeper in colour. Multiplied down it goes grey (`ember` in `engine.py`).
- The image tool can also change a frame of the film itself: put it in `output-guides/`, order it under `E` in `moments.py`, and the answer has the same light and the same place.
