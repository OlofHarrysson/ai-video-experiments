# What newer image models change — probe v017

2026-12-26. Olof wants to continue the title sequence: same idea, clearly higher quality, using newer models. This is a still-image check made before agreeing on a new test. It contains no new animation, and Olof has not yet judged it.

## What held October back

- **Too few designs.** `measure-changes.py` counts frame-to-frame layout changes, ignoring most dimming. *Enter the Void* (110–130 s) has about 8 per second and *All Of The Lights* (82–120 s) about 5. Our v016 has 2.7, mostly letters arriving; it contains three designs in six seconds. The count is a rough comparison, not a quality score.
- **Parts cut from one flat picture.** Mid-move, v015's letters have nibbled edges and its crown ends in straight cuts, because hidden areas were never drawn.

## Probe

Eight stills through OpenRouter, $0.71 reported: `openai/gpt-image-2.6-sunburst` (released November 2026) and `google/gemini-nano-banana-3` (December 2026). `prompts.json` holds the text-to-image prompts, `probe.py` the layer prompts and settings.

| Test | GPT Image 2.6 Sunburst (1536×864) | Nano Banana 3 (4K setting, 5440×3060) |
|---|---|---|
| October's exact BILLIONS prompt | Richer, fills the frame, ribbons weave behind the letters | Cleaner but smaller and quieter |
| Nine identities of one word | Stronger scale and variety | Several cards small or thin |
| Old artwork, letters only | Clean, but loses the diamond insets | Clean and keeps the insets |
| Old artwork, ornament only | Complete, no letter holes; the middle is newly invented | Leaves ghosts of B and S |

Every word is spelled correctly. Assistant's choice: Sunburst for designs and ornament, Nano Banana 3 for lifting letters into a clean transparent layer. One attempt per test, so this does not establish reliability.

Stills are in `output-stills/`, comparisons in `output-review/` (ignored by Git; the rhythm comparison contains reference pixels).

## Proposed next test

About four silent seconds of the single word BILLIONS, passing through roughly twenty designs from calm to frantic, then landing on the engraved version rebuilt from clean layers with independently moving letters. Compare directly with v015. Awaiting Olof's decision.
