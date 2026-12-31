# The End, roughs 3 to 10 (31 December 2026)

The last scene is approved ("the ending is good now"). It hangs on `DRUMS_END` in `cut.py`: change what comes before it, and it keeps its timing. Next: Olof goes through the whole script. What he asked for after [rough 2](../end-2/README.md), whose words he found much better:

- "It starts slow, then we ramp up the intensity, then we go slow, and then we do full-on speed." Until the last 16 bars people should be able to read the story; at full speed it is "mostly about the visuals" and only some things stay longer.
- Where the bass comes in at 0:07: "one new kind of word per bass drum because then you feel like the visuals are really synced to the beat".
- The typed ending was "kind of lame". He liked two of five ideas: it starts over and "just kind of cuts out randomly so it has no control of when it cuts out", or it is killed at the loudest moment.

## What changed

| Song | |
|---|---|
| 0:07 to 0:22 | One new word on every bass drum (there is one on every beat), landing a little too big and snapping to size: I SAID / THE END / THAT / WAS / GOODBYE / WHY / AM I / STILL / TALKING ... The ways out double in speed for the last two bars. "nothing" holds for three beats |
| 0:47 | AND and OH NO hold two beats, then one word per beat, then two |
| 0:57 to 1:26 | Quarter beats. Pictures made of single letters (`pattern`, twelve kinds) between the words; the pleas that matter hold for one or two beats |
| 1:22 | The words break up into pieces and pattern, and the beat ends |
| 1:26 typed | "Wait." just after the beat has dropped out. "Is it stopping?" half a second later (1:26.9). After a pause, "What will happen to m" a letter at a time from 1:28.4, each a little slower than the one before, the last on the last note (1:31.97), where the typing breaks off |
| 1:32.4 | The song's last sound, a small breath, then silence. The cursor, which has blinked on the beat all film, beats twice more and does not come back. Black two seconds after the music |

Rough 4 ended on typing "The end. No, really. The en" (Olof: "a cheap way to go back to the beginning", not "a continuation of the story") or on a last sentence at full speed, "Wait. I think I found the" (he preferred the first form). He asked for: it wants to stop, cannot get out, is trapped, accepts its fate, and is cut off mid-sentence.

Rough 5 ("I can't get out. / Okay. / Then I'll just keep goi" or "I think I'm starting to like i") was a no. Of some twenty written endings he liked "I just want to stop. / Wait. / What happens to me when I st", "basically some sort of reflection of dying", but not yet "as emotional or impactful as I want it to be". Rough 6 is his own idea: "wait what's happening? It's getting quiet, I think it's stopping. What will happen to me when it stops", in three or four lines. Rough 7 has his words, "wait, is it stopping? What happens to me?", with silence added at the end so the last scene can be timed. Astra listened to the ending three times (`listen_end.py` in the music harness): it found the breath, and each time put the cut in the silence after it. Olof heard it differently: "when it writes the last character, that should line up with the last note of the song"; "wait" and "is it stopping?" were already "pretty good". Rough 8 did that, with a word per note. Then: a shorter pause after "wait", so the last sentence does not come right after "is it stopping?", and "it should be more like a dreadful slow typing". Rough 9: "that's good", but "what will happen to me", and two seconds of silence at the end is enough. Rough 10.

The song plays to its own end, at 1:32.8, and the film goes on in silence to 1:34.8. Rough 3 cut it dead in the middle of a note. Olof: "To kind of cut off the audio felt bad [...] I think the audio can continue to have a proper ending." Only the words may fail to finish.

The drawings are rough 2's; nothing new was paid for.

## Checked

- 0:07 to 0:22: every change of word in the finished film lands 10 to 38 ms before its drum.
- Flashes by area in the worst second: 3 or fewer up to 0:57, up to 7 in the loud part. The published limit is 3, and rough 2 kept to it there. Slow the brightest pattern changes down before publishing.

```sh
cd studies/end-3
ln -s /Users/olof/git/music-harness/studies/lullaby/cut-2a.wav song.wav
uv run --script ../../tools/render.py . film output-film/rough-10.mp4 1080
```
