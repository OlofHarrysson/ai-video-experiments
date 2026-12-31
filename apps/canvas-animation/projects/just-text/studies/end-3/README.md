# The End, roughs 3 and 4 (31 December 2026)

Waiting for Olof: which ending, and does the new pacing work. What he asked for after [rough 2](../end-2/README.md), whose words he found much better:

- "It starts slow, then we ramp up the intensity, then we go slow, and then we do full-on speed." Until the last 16 bars people should be able to read the story; at full speed it is "mostly about the visuals" and only some things stay longer.
- Where the bass comes in at 0:07: "one new kind of word per bass drum because then you feel like the visuals are really synced to the beat".
- The typed ending was "kind of lame". He liked two of five ideas: it starts over and "just kind of cuts out randomly so it has no control of when it cuts out", or it is killed at the loudest moment.

## What changed

| Song | |
|---|---|
| 0:07 to 0:22 | One new word on every bass drum (there is one on every beat), landing a little too big and snapping to size: I SAID / THE END / THAT / WAS / GOODBYE / WHY / AM I / STILL / TALKING ... The ways out double in speed for the last two bars. "nothing" holds for three beats |
| 0:47 | AND and OH NO hold two beats, then one word per beat, then two |
| 0:57 to 1:26 | Quarter beats. Pictures made of single letters (`pattern`, twelve kinds) between the words; the pleas that matter hold for one or two beats |
| **a** | The words break up and the beat ends. It types "The end." and rests while the humming fades; you believe it. Then on the last bells it starts over, "No, really. The en", and the last bell puts it out |
| **b** | One clear sentence over the noise, WAIT / I THINK / I FOUND / THE. The beat ends and it stands there typed, "Wait. I think I found the", the cursor blinking for a next word through the humming, until the last bell puts it out |

The song plays to its own end in both, 1:34 in all. Rough 3 cut it dead in the middle of a note, at 1:30.7 (a) and 1:25.4 (b). Olof: "To kind of cut off the audio felt bad [...] I think the audio can continue to have a proper ending." Only the words may fail to finish.

The drawings are rough 2's; nothing new was paid for.

## Checked

- 0:07 to 0:22: every change of word in the finished film lands 10 to 38 ms before its drum.
- Flashes by area in the worst second: 3 or fewer up to 0:57 and in b's last seconds, up to 7 in the loud part. The published limit is 3, and rough 2 kept to it there. Slow the brightest pattern changes down before publishing.

```sh
cd studies/end-3
ln -s /Users/olof/git/music-harness/studies/lullaby/cut-2a.wav song.wav
ENDING=b uv run --script ../../tools/render.py . film output-film/rough-4b.mp4 1080
```
