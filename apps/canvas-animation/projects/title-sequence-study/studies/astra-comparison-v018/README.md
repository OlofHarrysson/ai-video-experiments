# Why Enter the Void still beats us — Astra comparison v018

2026-12-26. Olof's verdict on the October version: much better than the beginning, still "not nearly as good as Enter the Void". He asked for GPT-6.3 Astra, which can take in video with sound, to compare the reference with our best attempt and explain the difference. A new version from scratch follows.

## Method

`ask_astra.py` uploads local videos to OpenAI, asks through the hosted `video_read` tool, logs every segment Astra read, and deletes the uploads. Two separate runs, without our own theory in the prompt:

- `prompt-dissect.md`: the reference alone.
- `prompt-compare.md`: reference (A), v016 (B) and v010 (C). It says A is the quality target.

The logs show both runs read the whole 1:50–2:12 passage at source frame rate, and all of v016 and v010. Frames were small (about 200–250 px wide) with some larger spot checks, so remarks about fine finish carry less weight. Cost about $2.50, calculated from reported tokens at list price. Full answers are local under `output-runs/`.

## Findings, checked against the files

`check-claims.py` classifies every frame-to-frame step:

| | Layout replaced | Same layout, brightness jump | Practically still |
|---|---|---|---|
| Enter the Void 0:20–0:40 | 8% | 92% | 0% |
| Enter the Void 1:51–2:11 | 44% | 53% | 0% |
| v016 | 15% (mostly letters arriving) | 1% | 69% |
| v010 | 9% | 0% | 89% |

1. **We present finished pictures; the reference uses them up.** One name lasts 0.75–1.75 s and usually changes design every two frames.
2. **Three clocks run at once:** the name (30–40 frames), the design (about 2 frames), the light (1 frame). Reading stays anchored while everything else changes.
3. **It escalates by instability, not only by speed.** `measure-arc.py`: about 2 layout changes per second in the early credits, a steady 4 from 1:10 to 1:50, then 7–10. v016 has no layout changes in its last two seconds.
4. **Sound carries the body.** About 129–130 BPM. Bass rises around 1:25–1:30, and the picture jumps at 1:51. Sound and picture meet at the big moments; fine cuts mostly ignore the beat (20% land within 25 ms of one, chance is 11%). The stop at 2:11.8 falls to near silence.
5. **The lettering finish is not the problem.** Astra finds BILLIONS more elaborate than many reference frames and prefers v010's editing.

The two runs weigh flicker differently: the dissection ranks one-frame brightness alternation first, the comparison ranks density of new designs first. Astra's split of one-third sound and two-thirds picture is its judgment, not a measurement.

## Consequence for the new version

Design a family of states per word, make picture and sound together, and give the film three clocks. Replace the reference's roughly 12 Hz full-brightness flicker with swaps between solid, outline and colour at similar brightness, and check the result for flashes. Astra can now review each cut against the reference before Olof sees it.
