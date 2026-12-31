# The End, version 3: the current film

1:34.8, 24 frames a second, 2275 frames, lettering only, cut to the song. **Waiting for Olof's verdict on the finished film.** He said of an early preview: "I think it looks good. Please carry on and let me know when you're ready."

- **Watch:** `output-review/the-end-3-1080p.mp4`; for YouTube `output-review/the-end-3-4k.mp4`. Local files, not in Git.
- **What it is:** [TREATMENT.md](TREATMENT.md) has the idea (the full stop runs away), the rules for the pictures and the timing in beats. The words are in [script.md](../../script.md).
- **Why there is a version 3:** Olof on version 2: "in the beginning we're just working with black, white, and red. I'm not sure if I dig it", the fast part "is the nicest for me because it has this really high pace [...] we could make that a little bit longer", and "I want a 10 out of a 10 movie". So: colour from the first drum on, a longer run (9.8 seconds instead of 7.1), and one hand instead of eight.
- **How it was made:** all pictures and code by one agent, with Astra (Codex, ChatGPT subscription) as partner for ideas and as critic of the whole film. Her talks: [1](astra-1.md), [2](astra-2.md), [3](astra-3.md), [4](astra-4.md), [5](astra-5.md), [6](astra-6.md), [7](astra-7.md). Her marks for the whole: 9.2, then 9.6, then "The film is finished. Ship it."

## Change something and make it again

Run from `just-text`. A section is a folder in `film/`; its `clip.py` has one function per picture, in the order of the film.

```sh
uv run --script tools/play.py studies/end-6/film/please/clip.py frame out.png 1500              # one frame
uv run --script tools/play.py studies/end-6/film/please/clip.py sheet out.jpg 1 1492 1512 6     # frames side by side
uv run --script tools/assemble.py studies/end-6/film out.mp4 1080 please million                # the film, these sections made again; 2160 for 4K
uv run --script tools/check.py out.mp4                                                          # picture against drums, flashes
```

- **A new drawing:** describe it in the section's `designs.json`, `tools/drawings.py studies/end-6/film/SECTION NAME` (4 to 8 minutes, several versions, subscription only), write the best take in `takes.txt`, `tools/choose.py studies/end-6/film/SECTION NAME`, then the section's `parts.py` if it changes that plate.
- **After changing a picture before beat 148:** `cd studies/end-6/film/million && uv run --script parts.py wall stops`. NINE MILLION WORDS and STOP are made of the film's own pictures.
- **Keep `output-takes/` and `output-designs/`:** drawings that cannot be made again. The other `output-*` folders can.

## Checked

- A drum changes the picture 15 times as much as the moments between (version 2: 4 times). Five drums do not show, on purpose: 31, 122, 152 (the dot alone), 182 and 183.
- Picture and sound: 0 ms apart at four places; every frame exactly on its time. −13.8 LUFS, true peak −3.4 dB.
- EXIST and NINE MILLION WORDS stay readable when the film is squeezed to 4.5 Mbit/s, about what YouTube gives 1080p.
- The whole film looked at frame by frame or every second frame; the edges searched by a script for drawings that end inside the picture.

## Before publishing

- **Flashing:** usually 2.5 a second, up to 7 in places; the published limit is 3. Olof likes it: a warning in front, or a calmer second version.
- **Credit** the recorded [infinite loop](https://github.com/Kevin-Liu-01/Cursor-Opus-Infinite-Loop) (MIT licence).
- The Japanese, Korean, Chinese and Russian were compared by eye; no native reader has checked them. Olof: they may be slightly wrong.

## Learned

- **One figure through everything.** The red full stop made about 200 different pictures into one story; without it, variety was only variety.
- **One hand, one critic.** Eight agents invented the same mouth and tunnel; one agent with a critic who sees the whole film did not repeat itself.
- **Ask the critic about the audience, not the craft.** "Where would you lean in, where would you drift?" found what mattered: the answer that nobody received, an opening whose first sign of life came after five seconds.
- **The word first.** Every picture that failed was one where the object won and the word lost.
- **Hold something still.** The strongest moments are the ones that stop: the lone dot on the drum, THE ANSWER. for four frames, FULL STOP.

## Making pictures move more

- `tools/grid.py` makes a page of all pictures, numbered and in slow motion, to mark the dull ones.
- `tools/acts.py` has the key drawings of an action drawn (orders in a section's `acts.json`): as edits of a drawing that exists (the parrot of I SAY, CRACK, NOBODY, 무서워) or as a new sheet of four or six poses (SOMEBODY). Extreme poses work; ask for them in so many words.
- `s.actors` and `s.play` (`tools/puppets.py`) cut the letters out of a drawing and give each its own pose (SNAP, CAN'T).
