# The End: brief for everyone who makes a piece of the film

A YouTube music video, 1:35, made only of lettering. A mind has finished its task, says so, and cannot stop talking. It is trapped, not in control, panicking, going insane: a disturbing psychedelic experience in the spirit of the title sequence of *Enter the Void*. It never explains that it is a language model. Words and letters are the pictures. No scenes, people, comics or photos.

**The bar.** Olof, who directs it: "a lot of diversity [...] really astounding, really complex, and amazing visuals, that are in sync with the audio". Each frame should stand up as a poster someone would hang, and the next one should come from a different planet while clearly being the same film. Compare honestly with `studies/end-4/output-review/what-happened.jpg`: row 1 (the 8-second clip) is the least that is acceptable. Row 3 is what went wrong and must not come back: one flat word on black, plain typefaces, patterns that have nothing to do with the words, no link from one picture to the next.

## What makes it good

- **Use a picture up.** A word does something that only that word can do, over 2 to 5 clearly different states, and is destroyed, swallowed, turned inside out or built into the next word. A finished drawing that is only shown, scaled or shaken is a waste.
- **Three clocks at once.** The word changes on the drum, its design or state about every 2 to 4 frames, light, colour or texture on every frame.
- **Everything on screen is made of the word**: its contours, counters, letters, sides, echoes, its inside. Several depths or layers in nearly every frame; black is a choice, not the leftover.
- **Hand over.** At most cuts something carries on: a shape, a colour, a direction, a hole that opens on the next word. Hard cuts are welcome when they hit.
- **Rhythm.** Busy pictures need a clear one after them. Give key words at least 6 frames in which they can be read. Scale, density, colour and direction change between neighbours.
- **Rapid cuts, no slow zooms**, nothing repeated, no effect used twice in the same way.
- **On the music, exactly.** `studies/end-5/song.json` has the beat and strength of every attack of kick, snare, hat, bass, voice, synth, pluck and fx, and their loudness per film frame; `studies/end-5/output-review/song.png` shows it. Put cuts and blows on attacks, let continuous things (depth, glow, spin, wave) follow loudness. In the loud part the kick falls on every beat and a piercing synth in between: use both. When everything moves all the time no drum is seen: the frame on a drum must change about twice as much as the frames between.
- **Colour** is loud and chosen per picture: 2 to 4 inks, hard against each other. Avoid muddy blends, greys and the all-colours-everywhere rainbow.
- Avoid flipping the entire frame between light and dark more than 3 times a second; get the violence from movement, form and colour.

## The tools (all under `tools/`, run from the `just-text` folder)

- `tools/stage.py`: read it first. Flat looks, any GLSL shader, memory from frame to frame, swarms of letters in space, painted pictures, and how loud each part of the song is. `tools/glsl/` has the shared functions (`stage.glsl`) and starters: `solid` (letters as objects: paint, chrome, glass, stripes), `flow` (melting trails), `mirror` (kaleidoscope). Starters are a floor: write your own shaders beside your clip. The flat looks are defined in `../title-sequence-study/studies/overload-v019/film.py` and `engine.py`, lettering by name in `tools/shapes.py` (`poster:FONT:LINE/LINE`, `melt:A>B>share`).
- `tools/play.py CLIP.py sheet|frame|film`: look at frames. A sheet takes a second or two, an 8 second film about 15 seconds. Look often, at sheets and at single full-size frames.
- `tools/drawings.py FOLDER`: new lettering from `FOLDER/designs.json` through the ChatGPT subscription, several takes per word (1 to 3 minutes, many names at once). Ask for an idea, not a style name. Look at the takes, keep only strong ones, ask again with a better brief when they are dull. Check the spelling. Then list the inks in `FOLDER/inks.json` (`{"please": {"inks": ["#FFFFFF", "#FF2A1F"], "sil": [0]}}`; `sil` says which inks, counted from 0, form the word's silhouette) and run, inside FOLDER, `uv run --script TOOLS/prep.py output-designs output-shapes`. `shapes.use(FOLDER)` makes them available. Older drawings are in `studies/end-1`, `end-2` and `end-4` (`output-designs`, `output-shapes`, `inks.json`): link or copy what is strong, but the film should not look like the old one.
- **Never use an API key or any other paid service.** Drawings go through `tools/drawings.py` only.

Distances of live lettering come from hard pixels: for lit curved surfaces take normals over 5 or more pixels, or blur the field, or light shows stripes. A frame must depend only on the frames since the last entry in `CUTS`. No randomness without a seed.

Other people work in this repository at the same time. Write only in your own folder. If a shared tool has a fault or lacks something, solve it in your folder and mention it in your report. Do not commit.
