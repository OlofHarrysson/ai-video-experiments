# The End, version 4 as pictures: light, and a way out of the black room

The whole film in order as still pictures, and six of them moving to the song. **Olof's verdict:** "much better", no number turned down, brush words "deep more than the simple", 29 stays for WHO'S IN CONTROL? and the idea of 30 goes to another question. Built from these as [end-11](../end-11/README.md).

- **Why:** of the nine styles in [end-9](../end-9/README.md) he chose light: "I think light is my favorite. I think this has a lot of potential." Flat lettering is "too simple"; "I want the movie to look extremely polished. Basically a lot of work has gone into it." Photos only "a little bit clean". His words in full: [learning journal](../../../../../../docs/olof-learning-journal.md).
- **What that means here:** letters are things in a real room: they are lamps, holes, walls or shadows. Polish comes from depth, real light and real materials, never from lines. One idea a picture, understood in a second. The red full stop is a small lamp that cannot be switched off; it is in every picture, once, with a job.
- **The mistake on the way:** the first 72 pictures were strong one by one and too alike together: half of them were glowing letters on a black mirror floor. [Astra](astra.md) named seven that were "the same picture in another colour". So 22 more were ordered in daylight, snow, sand, water and sky, and night and day now take turns.
- **The film in beats** is the list `FILM` in `storyboard.py`: start, length, line, drawing and what moves. Until 0:57 every drum switches on the next word of a sentence, so it can be read; then a new picture on every beat or second beat; from 1:16 two, then four a beat.
- **Look at it** (local files, not in Git): `output-film/storyboard.html` and `output-film/light-test.mp4`.

## The light test

Eleven seconds, 24 beats from 1:11: PULL THE PLUG, HALT, WHO'S THERE?, NOT ME, I CAN'T STOP, VOID, four beats each. Real places in Blender (Cycles), not moved drawings: the letters stand there as lamps, shadows or paint on a road, most of them cut from the drawings he liked, and the camera, the door, the plug, the ball and the light move with the drums. HALT is the one in daylight, to see whether the sun holds its own beside the lamps.

`room/` holds the tools and the six scenes:

- `room.py` is the stage: letters as lamps, light that runs along the strokes of a word, lamps that light only chosen things, shadows of things nobody sees, motion blur that stops at cuts.
- `s_*.py` is a scene each: `build` puts it up, `act(R, f)` says where everything is at frame f after its first beat.
- `trace2.py` cuts letters out of a drawing, `flow.py` works out when light reaches each point of a word, `post.py` develops the frames (glow, soft highlights, grain, and the red of the full stop kept exact).
- Two things that cost time: a ball that turns more than half a round per picture leaves ghosts in the motion blur, so smooth balls do not turn; and glow that flatters lamps makes daylight milky, so `LOOK` in `post.py` turns it down for HALT.

```sh
cd studies/end-10/room
blender -b --factory-startup -P room.py -- s_who.py out/who 0-42 75 28 .08    # frames, size in percent of 2560x1440, samples, part of a frame after the beat
./contact.sh sheet.jpg 8 320 out/who                                          # all frames side by side
uv run --script film.py OUT.mp4 FOLDER                                        # the six scenes with the song
```

About seven seconds a frame at 1080p on the M4.

## Make more pictures

Run from `just-text`.

```sh
python3 studies/end-10/pictures.py                                 # writes designs.json from the orders in it
uv run --script tools/drawings.py studies/end-10 NAME ...          # two or three takes of each, through the subscription, no paid key
uv run --script studies/end-10/storyboard.py OUT.html              # the film as one page
```

Words in other scripts: compare every stroke with a printed form before using a take. 停 and 끝 first came back with a stroke missing; with the printed form as a reference picture (`refs`, see `kkeut_cut`) all but one take were right.

**Keep `output-takes/`:** the drawings cannot be made again.
