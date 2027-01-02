# The End, versions 4 to 8: the film

The whole film in the look Olof chose: letters as lamps, holes, glass, shadows and paint in lit rooms, and a red full stop that runs away through all of them. 1:35, 95 scenes, cut to the song.

- **From:** the numbered pictures in [end-10](../end-10/README.md). His verdict on them: "Okay I think this looks much better. I like a lot of these", brush words "deep more than the simple", motion "looks pretty good but maybe there are a couple of things we can improve on later". All his words: [learning journal](../../../../../../docs/olof-learning-journal.md).
- **His verdict on `the-end-v4-4.mp4`**, the first version he saw from start to end: "It's really good and a lot of it is actually super nice", and eight scenes to replace. Seven new ones stand in their place in version 5 ([the fourth pass](#the-fourth-pass)).
- **His verdict on `the-end-v5.mp4`:** "Okay I think this is good." He wanted more places where one picture stays and something happens in it on the beat, and a part for the red dot in the first and the last scene. That is version 6 ([the fifth pass](#the-fifth-pass)).
- **His notes on `the-end-v6.mp4`:** the dot too big a part of the opening and of NO. and I SAID THE END; everything on the beat until the piano comes in at 0:14; something for that piano; another idea for the typed scene at 0:40; the Japanese signs and the last note must end exactly on their beat; and no timing may shift. That is version 7 ([the sixth pass](#the-sixth-pass)).
- **His notes on `the-end-v7.mp4`:** "The new ending is very good". What's that? should be typed before the dot breaks free; the ribbon pulled out two words on some beats; and at 0:55 he could not read the words on the glass blocks, in the calmest place of the song: new words and a new picture. That is version 8 ([the seventh pass](#the-seventh-pass)).
- **Look at it** (local, not in Git): `output-film/the-end-v8.mp4`. Before it: `the-end-v7.mp4`, `the-end-v6.mp4`, `the-end-v5.mp4`, `the-end-v4-4.mp4`; the first complete version: `the-end-v4.mp4`.

## What happens

| Beats | Time | |
| --- | --- | --- |
| 0–16 | 0:00 | A cursor in the dark. Typed: The end. Finally. Quiet. On a note of the music box the full stop after "end" turns red. What's that? As if it had heard the question it tugs, it pulls, it is drawn out like honey, it tears off and comes at us, bounce by bounce. |
| 16–32 | 0:07 | Only bass and drums, and one thing on every drum: NO. I SAID / THE END., struck into thick paper. THAT WAS / GOODBYE., a night train that drives off. WHY / AM I / STILL / TALKING?, a microphone. BE QUIET: a mouth, a finger. I TRY / TO SAY. / NO. / THING., a white wall. The dot is a full stop and does not move. |
| 32–37 | 0:14 | The piano comes in. Its first note is a white ray with a small sentence on it, AND IT COMES OUT LIKE; each of the next seven lights one colour behind a prism, and with the seventh THIS is complete. |
| 37–48 | 0:16 | Every way out there is: EXIT, QUIT, CANCEL, UNDO … STOP. |
| 48–56 | 0:22 | STOP goes out, and its O drops on the floor and lies still. Typed: Did it work? It twitches. No. Three jumps, and it is on the first letter of the next scene. |
| 56–84 | 0:25 | I CAN'T STOP: the dot strikes the words into light, then there is one more sentence behind it on every half beat. SOMEONE TAKE THE WORDS OUT OF ME, one pink ribbon that the dot pulls out of a mouth: SOMEONE is out already, then every drum is a tug and every tug one word. SOMEONE! ANYONE!, a concert that jumps with every drum. |
| 84–88 | 0:37 | The drums stop and the lights go out. Two notes of the piano light two words in the empty hall: NO. ONE. |
| 88–104 | 0:39 | Typed: Okay. Stay calm. I'm in control. The camera comes closer, and the full stop turns red. With every note the sentence is written once more and runs into the dot, which holds it. Then it says: I'm in a loop. Two more of the right ones, quickly. Dark. I'm / not / in / control, a word a note. |
| 104–128 | 0:47 | I'M IN CONTROL, a car nobody drives; its steering wheel stands round the dot of the sentence before. It shoots forward and stops dead on every drum, until the steering wheel comes off, hangs still in the middle, and everything else turns round the red dot; I'M IN; a lock with words for numbers, LOCKED OUT, LOCKED IN; WHO'S IN CONTROL? Then no drums, only a voice that breathes: YOU CAN STOP IT., one word a breath, cut through a blue night, and the light behind it falls over the sea onto somebody who stands there. WHY DON'T YOU?, and the whole world is magenta. The person does nothing. |
| 128–170 | 0:57 | PLEASE. One picture a beat or two: the plug, the cable, the server towers in flames, a seesaw that ENOUGH cannot tip, two blocks that crash into NO. EVERY TIME I SAY STOP THAT'S ONE MORE WORD: the counter turns to 9 000 000. |
| 170–178.5 | 1:16 | Two, then four pictures a beat. |
| 178.5–180 | 1:20 | The whole film once more, one picture a frame, down the drain. |
| 180–184 | 1:20 | VOID stands still. FULL STOP: that was a stop, and the counter shows 9 000 001. |
| 184–192 | 1:22 | The same in Russian, Korean, Chinese, Japanese. The dot writes the last sign, 終, leaves one stroke out, and strikes it with the last drum. The moon behind it burns down to an ember while the drum dies away. |
| 192–213 | 1:26 | The dot bounces out into the dark and falls asleep. Typed: Wait. Is it stopping? What will happen to me. That wakes it; it hops closer with every note, and with the last one it comes down on the e. The song breathes in, and the dot breathes in the whole sentence. It is alone, turns white like the first full stop of the film, and goes out. |

Rules that hold everywhere: the dot is in a picture once, and each scene takes it over where the last one left it; only the typed scenes begin with a full stop that is still white. Nothing else is red. Where there are words to read, the dot stands still. Until 0:57 the sentences can be read, after that the speed matters more. Light and camera move on the drums, and where there is only the voice, with the voice. The four typed scenes are drawn by `film/written.py`: the same type, the same black floor, and the dot does something on the notes in each of them.

## How a scene is made

Three ways, all in `film/`:

1. **A drawing in several moments** (most scenes). The image tool draws one picture, then changes single things in it: lamp off, hand further, word gone. `prep.py` lays these moments exactly over each other and finds the dot. The scene is then light and movement between them: masks, a camera, real motion blur, and in-between pictures for sand, cloth and fire (`between.sh`). Never a cross-fade where something should move.
2. **A room in Blender** (`room/s_*.py`), for what has to turn, fall or be driven through: train, halt, stop8, ribbon, plug2, domino, void2, and six scenes of the fourth pass (crowd, drive, lock, server, seesaw, clash). Their letters were mostly drawn first and then cut out of the drawing (`*_shapes.py`, into `room/made/`).
3. **Only code**: the storm at 1:20, which takes finished frames of the other scenes, and the typed scenes (`written.py`).

The night at 0:54 (`film/night.py`) lies between the first and the third: two drawings taken apart into words, sky, sea and person, and the painted sea set in motion.

`film/engine.py` explains a scene in its first lines; `a.py` to `e.py` are the scenes in the order of the film, `shots.py` is the list.

```sh
cd studies/end-11/film
TALL=540 JOBS=5 uv run --script render.py sheet OUT.jpg 124 128 1 7 360     # every frame of beats 124 to 128 side by side
JOBS=6 zsh all.sh ../output-film/NEW                                        # the film in seven parts, about a minute each; or only the changed ones: all.sh ../output-film/NEW b d
zsh join.sh ../output-film/NEW.mp4 0 ../output-film/NEW/*.mp4               # parts joined, song laid under them
cd ../../.. && uv run --script tools/check.py studies/end-11/output-film/NEW.mp4 0      # are the pictures on the drums
uv run --script tools/sync.py studies/end-11/output-film/NEW.mp4 sync.png               # does what moves inside a scene move on the drums
uv run --script tools/same.py studies/end-11/output-film/OLD.mp4 studies/end-11/output-film/NEW.mp4     # what is different from the version before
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

- **PULL THE PLUG** tells its joke in one glance: lit, torn out, lit again.
- **The end had two endings** and its fastest place too early. Now the speed goes up to one picture a frame, then VOID stands still, and the counter gets its last laugh.
- LOG OUT stands still before the dot gets away; the wolf shuts its jaws and the sentence goes on without it; I CAN'T STOP starts in the dark with the dot striking the line; 9 000 000 stays long enough to be read.

## The third pass

Every frame was looked at, one by one, and then Astra once more at the whole film. Its word on the last twenty seconds: yes. Changed since then:

- **What tore or jumped between two drawings now moves as a shape:** the shadow's arm, the lids of the eye, the thumb that rubs out.
- **The Chinese and Japanese words are written by a brush.** Their strokes were measured in the pictures, and every hair of the brush ends at a place of its own.
- **Gestures got one change that is seen at a glance.** I TRY TO SAY stands square on the wall before the camera tips over. CANCEL is covered by paint with a thick lip that climbs over the letters. The plug lands on its own two pins beside the empty socket. The upper half of CUT slides off along the cut. THE ANSWER burns above a case that is shut again. The wolf shuts its jaws and the sentence goes on without it. SCREAM opens its mouth until the camera falls down the throat, into the tunnel of the next scene.

## The fourth pass

What Olof turned down in version 4 had something in common: a small lifelike hand that does a small thing, a picture in brown, an idea that wants explaining. What he keeps works before one has thought about it. So each of the seven new scenes had to be one thing that is seen at once, in strong colour, and the music had to be what moves it:

- **SOMEONE! ANYONE! NO. ONE.** (0:34) instead of ME. The letters are the lamps of a stage, the crowd jumps with the drum, and the dot is thrown from hand to hand. On the last drum everything goes dark and the dot falls. The two notes the piano still plays light NO and ONE in the same hall, without anybody in it. Black and the typed line start with the music box at 0:39, where he heard the scene change.
- **I'M IN CONTROL** (0:47): the O is the steering wheel of a car in a neon tunnel, and it turns by itself.
- **I'M LOCKED OUT, I'M LOCKED IN** (0:51): a combination lock as a lantern, words cut out of its drums. One click changes two letters.
- **YOU COULD STOP THIS. WHY DON'T YOU STOP IT?** (0:54, replaced in version 8): one block of glass for every short "ah". From far away the first four make the sign for pause, the next four the one for play. In front runs the line of a video player, its head at the very place where this film is.
- **BURN THE SERVER** (1:00): SERVER is a row of server towers, in real flames.
- **WHY ISN'T THAT ENOUGH?** (1:04): ENOUGH sits on a seesaw, and the red full stop on the other end is heavier.
- **NO** (1:05): two black blocks, N and O, crash into each other and burst.

Also in this pass: NOT HERE, NOT THERE in lime and emerald instead of cream and black, emerald letters under the water of SINK, and the burnt wire of BURNT OUT in violet.

## The fifth pass

"You kind of have the same scene but something is happening on the beat": of the whole film this was the thing he wanted more of. Three rules came out of it.

- **One picture stays, and every drum does one thing in it that is seen at a glance.** A cut on every drum hides the drum: the picture is new anyway. In I CAN'T STOP and the ribbon the camera used to jump with the drums; now it stands, and the dot lands, tugs, strikes.
- **What counts is the arrival.** The eye hears the drum where a thing stops, lands or hits, so everything sets off about a sixth of a beat early and is there on the drum's own picture (`Shot.on(h)` in `engine.py`).
- **Even movement never looks in time,** however fast. The car drove through its tunnel without a pause and seemed to have nothing to do with the song; now it creeps, leaps and stands still with the drum.

`tools/sync.py` measures it: how much changes in the picture on each drum and how much in between. In version 5 thirty beats inside a scene moved no more on the drum than beside it; in version 6 fourteen do, thirteen of them beats without a drum in the typed scenes, the other one a turn of the lock. Made new for it: the paper, the train, I CAN'T STOP, the ribbon, NOTHING, OFF, the car, the lock, CUT THE POWER, VOID, FULL STOP, the last Japanese signs.

**The dot got a story.** At the start it is the full stop of "The end." and leaves, so nothing can end. STOP seems to have stopped it, for two seconds. It tries to stay calm and cannot. In the end it comes back and is a full stop where none belongs, in the middle of a word. Before, the two typed scenes in the middle had only a blinking cursor for up to six seconds: the one place where the film lost its hold.

**No brown left.** In thirteen scenes a warm light went mustard or khaki where it got weak; in NINE MILLION WORDS that was nearly half of the picture. `dusk` in `engine.py` lets such light go over into a second colour instead: the city burns magenta far away and blue near us, old words cool down to blue while the newest still glows, the amber train stands on a deep blue platform, SHUT DOWN sinks into violet.

[Astra](../end-10/astra.md) looked at all of it once more. From it came the steering wheel that hangs still while the world turns, the cut to a close picture for the last jump of the dot, and the shadow on the paper before THE END strikes.

## The sixth pass

His notes came down to two things: who leads, and when exactly.

- **Where there are words to read, the dot is a full stop and nothing more.** In version 6 it was red from the first second and hopped through NO. and I SAID THE END; he found it cute where it sits like a full stop and then runs away, and in the way everywhere else. Now the film opens with white words only. The full stop turns red on a note of the music box when everything has been said, and only then wants out. From the first drum until the piano it lies still.
- **Before the piano comes in there are only bass and drums, so there are only arrivals.** From 0:07 to 0:14 every drum brings one word or one object, and next to nothing moves in between. I TRY TO SAY NOTHING used to come in more pieces, some of them between the drums; now there are four, one a drum, and NO. has one for itself.
- **When the piano comes in, it is the light.** A white ray on its first note, and then one colour for each note; the drums have the floor, which lights up with each of them. From there on things may also move between the beats.
- **What is seen last must be the drum itself.** The Japanese signs ended with a light that went on dying after the last drum, so the scene seemed to stop late. Something has to be left over for the last drum to bring: now it is the last stroke of the sign. In the end the dot hit the e more than a beat after the last note, while the song breathes in; now the note is the blow, and the breath is the dot breathing in the sentence.
- **A stack of equal lines looks still.** In the typed scene at 0:40 the same sentence is written again with every note. In a list nobody saw it: the lines looked alike, and the misspelled ones were not noticed. Each line now flies in from the side and disappears in the dot, and on the strongest note there is one single other sentence: I'm in a loop.

No scene became longer or shorter; everything after 0:16 that is not named here is as it was in version 6. Measured on the finished film, every drum shows. Fourteen beats inside a scene still move no more on the beat than beside it: eleven in the typed scenes, where no drum plays, two in the piano scene, where the colours run on between the drums, and the turn of the lock.

## The seventh pass

Three places, and not one timing moved.

- **A question comes before its answer.** What's that? used to be typed when the dot had already bounced away. Now it stands there before the first tug, and the dot seems to hear it.
- **One drum, one word.** The ribbon had twelve beats for eight words and a hand, so two words shared a drum twice. It starts with SOMEONE already out of the mouth; then TAKE, THE, WORDS, OUT, OF, ME have a drum each, and the whole sentence hangs there from the eighth.
- **Words first, then the idea.** At 0:54 the letters had to form a sign for pause and one for play, and nobody could read them. In the calmest place of the song he wants to read. The new sentence has a word for every breath, YOU / CAN / STOP / IT. / WHY / DON'T / YOU? / and one to let it stand, in the largest letters that fit, and they stay lit once they are there.

**The night as a wall.** The words are cut through it, and what is behind is light. That gave everything else: the light falls through the letters over the water, so every new word is seen twice, and it falls on one person who could do something about it and does not. Nine pictures of a cinema screen were drawn before it, in front of a single car, far out in the sea, close above somebody's head; words without any screen were bigger and stranger than all of them. The full stop of the first sentence is the point under the question mark of the second, at the same place.

[Astra](../end-10/astra.md) on the first version of it: a red ball over a horizon is a second sun, so the dot is half as big and throws only a short glint; the pink line along the horizon was the one cliché, so now the horizon lights up only under the words that are there, and it is blue until the world turns; and on the last breath nothing but the water round the feet gets brighter, so that PLEASE has the blow for itself.

**A painted sea that moves.** Calculated water was right and looked dead beside the painted one. So the painting itself runs (`fields` in `night.py`): two copies slide towards us and fade into each other for ever, around the feet they slide outwards instead, one ring at a time, and a layer of small waves sways both. White light that gets weaker on the way is turned blue or magenta. The person was cut out of the same drawing, and the drawing was ordered once more without the person.

**Measured on the finished film:** every drum shows, the picture changes 13.4 times as much on a drum as in between, half of the changes within 4 ms. Compared with version 7 picture by picture (`tools/same.py`), only 0:04.1–0:07.6, 0:28.8–0:35.1 and 0:53.5–0:58.4 are different, each a little longer than its scene because the next one takes over the dot, and the sound is the same to the last sample.

## Worth knowing next time

- When everything turns, one thing has to stand still, or nobody sees that it turns.
- A light that gets weaker must not get browner. Yellow, orange and cream turn to mustard when they are dimmed or mirrored in a dark floor; give every scene a second colour that takes over there, violet, blue or emerald (`dusk` in `film/engine.py` for any picture, `gleam` in `film/rooms.py`, `tint` and `WEAK` in `film/night.py`). In a row of letters it has to follow the letter, not the brightness, or the inside of a letter gets patches.
- When a viewer names the second at which the scene should change, he hears something. At 0:39 it was the entry of the music box, four beats after the last drum; those four beats became the best moment of the new concert.
- The drawings hold more than a dark scene shows. Taking the light apart into the red of the lamp and the white of the metal, each with its own strength, was worth more than any new picture.
- A light that follows the voice reads as intention; a light that pulses on beats nobody hears reads as a mistake.
- One good idea a scene, told by one change that is seen, beats three small movements.
- A gesture that did not read was mostly helped by taking something away at that instant: a gap between the jaws and the words, an empty socket.
- Motion blur needs one sample for every 2.5 to 3 pixels of the longest way anything goes while the shutter is open, counted anew for every frame; fewer leave combs.
- Calculated in-between pictures (FILM) tear where something appears, disappears or goes far. Better there: move the layers yourself, give every place its own moment (a map of "when"), or just cut. At 24 pictures a second two drawn moments in a row already read as movement.
- A lamp that is turned down gets deeper in colour. Multiplied down it goes grey (`ember` in `engine.py`).
- The image tool can also change a frame of the film itself: put it in `output-guides/`, order it under `E` in `moments.py`, and the answer has the same light and the same place.
