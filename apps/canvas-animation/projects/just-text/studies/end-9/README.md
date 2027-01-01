# The End, posters: the second search for a style

Still pictures only. Every phrase as a poster one would steal from a wall, in nine poster languages that differ in medium, light and colour. **Waiting for Olof to say which languages and which posters.** Nothing is animated until he likes the stills.

- **Why:** the [style board](../end-8/README.md) was not it: "too much of these small lines", "pretty uniform", "a bit too cluttery"; he wants "really captivating posters", "something cleaner", and the style settled before the movement. One of his favourites there was number 47. His words in full: [learning journal](../../../../../../docs/olof-learning-journal.md).
- **What his favourites share** (the assistant's reading, see [astra.md](astra.md)): big, solid, clean letters; one idea that is understood in a second; few colours and a lot of calm; a red full stop that is part of the idea.
- **The law for every poster** is in `posters.py`: one idea, strong silhouette, very few elements, three or four colours, nothing drawn inside the letters, no fine lines, no small print, and exactly one red disc with a job: a clown's nose, the ball of a joystick, the iris of an eye, a door knob where there is no door.
- **What the strongest ones do:** you read what the words say and see in the same glance what is really going on. HELP is the ledge somebody hangs from; I'M IN CONTROL starts with a joystick whose cable is cut; PULL THE PLUG burns on although its plug lies on the floor; ME throws a shadow that says NOT ME. Posters that only illustrate their word are the ones that were thrown out.
- **Look at it** (local file, not in Git): `output-film/posters.html`, 40 posters chosen from 50 ideas with about three drawings each. `choice.json` is the selection, `numbers.json` says which number is which drawing.

## Make more

Run from `just-text`.

```sh
python3 studies/end-9/posters.py                                  # writes designs.json from the orders in it
uv run --script tools/drawings.py studies/end-9 NAME ...          # three takes of each, through the subscription, no paid key
uv run --script studies/end-9/page.py OUT.html                    # the posters named in choice.json as one page
```

**Keep `output-takes/`:** the drawings cannot be made again.
