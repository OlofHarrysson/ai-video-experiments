# The End, style board for version 4

95 lettering drawings to point at, and 48 of them moving to the last 27 seconds of the beat (0:59 to 1:26). **Turned down as a style** on 2027-01-01: "too much of these small lines", "pretty uniform", "a bit too cluttery". Number 47 was one of his favourites, and the pacing and the movement of the film were "pretty enjoyable to watch"; it may be "a bit more intense" towards the end. The search goes on with [posters](../end-9/README.md); the movement is kept for version 4.

- **Why:** none of the [three style tests](../end-7/README.md) was it. "B is the closest one", but "it looks a little bit uniform"; the best thing in it was QUIET, "a lot of details"; the colours of version 3 "were pretty interesting"; *Enter the Void* "is a good reference"; no typed line at the bottom; "let's try a little bit more", "I can only tell you what I like and when I see it". His words in full: [learning journal](../../../../../../docs/olof-learning-journal.md).
- **The idea:** every word is a title of its own, as in *Enter the Void*: its own alphabet, its own colours and its own fine detail, edge to edge. What holds them together is the red full stop, which lands on every drum and leaves for the next word just before the next one, and the rule that a picture does what its word says: DELETE crumbles, BREAK cracks open to SHUT DOWN, UNDO runs back through the earlier cards, the exit in EXIT is a maze, the eye in WATCHING blinks.
- **Astra's review:** [astra.md](astra.md). Its best idea for the whole film: the machine slowly loses the ability to clear the screen, first one letter survives a cut, then a word, until new words are printed over the old ones and the empty screen of the typed ending is a shock.
- **Look at it** (local files, not in Git, in `board/output-film/`): `style-board.html`, all drawings with their numbers; `style-board.mp4`, the film with sound; `style-board-slow.mp4`, a third of the speed with the number of each drawing in the corner. `board/numbers.json` says which number is which drawing.

## Change something and make it again

Run from `just-text`.

```sh
uv run --script tools/play.py studies/end-8/board/clip.py frame out.png 1420 1440      # one frame; the board is 1417 to 2078
uv run --script tools/play.py studies/end-8/board/clip.py film "$PWD/studies/end-8/board/output-film/style-board-1080p.mp4" 1080
uv run --script studies/end-8/board/show.py film                                       # and `slow`: the two copies to look at
```

- **A new word:** its order goes into `designs.json`; `tools/drawings.py studies/end-8/board NAME` draws two takes of it (subscription, no paid key); how to find the letters in it goes into `cards.json`; `board/prepare.py NAME-1` takes the full stop out, and finds the shape of the letters and the inks; a scene function in `clip.py` says what the word does.
- **What a card can do** is in `cards.py`: print in other inks, run outlines out of the letters, throw rings with itself, split into plates, fall into itself, swirl, drain, crack, blink, pull back to a wall of all cards.
- **Keep `output-takes/`:** the drawings cannot be made again. Everything else in `output-*` can.

## Learned so far

- **Ask for lettering as finished artwork, one word, one technique, two or three inks, edge to edge.** Of 96 drawings one had a wrong letter.
- **Code on top of a drawing needs the shape of its letters,** not layers: one distance field per drawing is enough for rings, outlines, windows and glow.
- **The movement has to come from the word.** The same push on every card looks like a template. Astra's test: swap the word; if the picture loses nothing, it is decoration.
- **A word must be readable in its first frame,** then one thing happens to it. Effects that hide the word at the cut (streaks, rows, mirrors) had to be turned down.
- **The full stop needs a rim** on magenta, orange and pink, or it drowns.
