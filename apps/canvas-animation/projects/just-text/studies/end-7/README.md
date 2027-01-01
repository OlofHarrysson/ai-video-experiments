# The End, style tests for version 4

The same 2.7 seconds of the song, WHY AM I STILL TALKING? / BE QUIET (beats 22 to 28, 0:10.2 to 0:12.8), in three styles. **Waiting for Olof to say which one the film should have.** Nothing else is rebuilt until then.

- **Why:** Olof on [version 3](../end-6/README.md): "a lot of these are very simple, I guess, one- or two-color simple SVGs", "a little bit like a kids' movie or something", wants "more layers with more different textures or different kinds of pencil strokes", and to be able to follow the text until the mania near the end. His marks for every picture are in the [learning journal](../../../../../../docs/olof-learning-journal.md).
- **Watch:** `output-film/both-show.mp4`, `atlas-show.mp4`, `light-show.mp4`: four beats of lead-in, the test, twice at full speed, then every picture slowly. `both-stills.jpg` has 18 numbered pictures of C. Local files, not in Git.

| Test | What it is |
|---|---|
| A `atlas/` | Steel pen and coloured pencil on black paper, drawn by the image model through the subscription, moved by key drawings and by code. |
| B `light/` | Fine lines and glow on black, all in code, close to the 8-second clip. |
| C `both/` | **Recommended by the assistant and by [Astra](astra.md).** On the kick the machine writes a word in clean light (B). On the push of the bass the red full stop touches it and the same word in the same place comes alive (A), every word in its own way. The crack that WHY leaves stays in the screen. |

In all three a line is typed at the bottom, so that the sentence can be followed while the big words change.

## Change something and make it again

Run from `just-text`.

```sh
uv run --script tools/play.py studies/end-7/both/clip.py frame out.png 263 1440    # one frame; the test is 244 to 307
uv run --script tools/play.py studies/end-7/both/clip.py film /full/path/out.mp4 1080
uv run --script studies/end-7/show.py both                                         # from output-film/both.mp4
```

- **A new drawing:** `tools/drawings.py studies/end-7/atlas NAME` for competing takes (`designs.json`), then `tools/acts.py studies/end-7/atlas NAME` for its key drawings as edits of the best take (`acts.json`).
- **To let a drawing stand in front of something:** `atlas/solid.py` cuts it out; `atlas/mouths.py` finds which mouth every place belongs to.
- **Keep `output-takes/`:** drawings that cannot be made again. `output-fields/` and `output-film/` can.

## Learned so far

- **Detail comes from drawings, sense from code.** The image model draws a full-tone plate that code cannot; code makes it breathe, fold, tear and hit the beat.
- **Ask for edits, not for new pictures.** Edits of one drawing stay in place to the pixel, so shut, slit and open are three key drawings of one eye.
- **One effect for all words looks like stock.** Breaking glass at every word was dull; the lid, the fold, the bite, the fist and the glowing ink each belong to one word only.
- **A word may refuse the beat.** STILL stays motionless through its cue and gives in two frames later. That is the meaning of the word.
