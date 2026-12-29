---
thread_id: mcp:launch:70f4c1b4a75b757729044c8e0d6b25685058cc944b86f9e3300a7ddf0bc58ade
title: "Title sequence: another go with newer AI models"
provider: claudeAgent
model: claude-opus-5-6
created: 2026-12-26T15:53:30.676Z
covered_until: 2026-12-28T19:29:15.967Z
link: "[Title sequence: another go with newer AI models](t3-thread://v2/071bdbdb-bba7-4e87-b692-3de2e92037b2/mcp:launch:70f4c1b4a75b757729044c8e0d6b25685058cc944b86f9e3300a7ddf0bc58ade)"
---

## Outcome

The title sequence was rebuilt from scratch as "Overload" (v019), an eight-second
film about AI news overload: NEW MODEL, BILLIONS, NEXT, KEEP UP, black. Olof
approves the picture ("looks amazing"); it keeps the level 2 soundtrack for now. The
chat then turned to beats based on "The Spark" by Kabin Crew. Of three sketches that add
layers over its untouched beat, Olof found new drums only "clearly best". A 63-second
version of it, with a few scratches, awaits his ear.

## Decisions

- October's v016 was "much better than it was in the beginning" but "still not nearly
  as good as Enter the Void". GPT-6.3 Astra compared both with sound: our cuts are
  mostly still, while the reference uses each picture up and throws it away.
- Olof approved a new eight-second version with sound ("Yes build it"). Image models
  supply the lettering; code redraws the shapes, so a word changes design about four
  times a second at 128 BPM.
- First soundtrack rejected: he wants it darker and more bassy. Of three dark ones he
  picked Bounce, then level 2 of three harder beats. Level 2 is the current film.
- Suno: one month of Pro bought, renewal cancelled, ends 2027-01-26. The first songs
  were "way too grungy". Two cleaner soundtracks built from one lost to level 2.
- "We haven't really figured out how to produce good music." He asked for research, a
  harness and a skill usable from any project. Its method: choose sounds first, 3-4
  different rough sketches, then at most two rounds of changes. AI listeners only look
  for faults; Astra matched his club-music taste in 6 of 16 tries.
- Of the six sketches, our two code-built ones were "complete trash"; Lyria's version
  (3) had "probably the best sound". He wants "a high-quality studio sound", with Daft
  Punk's Random Access Memories and C2C's Tetra as references. The generators now make
  the music, and the agent directs and edits.
- Three Lyria takes from those references (disco-funk, turntable funk, title theme)
  "sound really good" but are "not what I'm going for in this video".
- Harness and voice work moved to [its own chat](2026-12-27-music-harness-models-editor.md).
- The Spark has "really good background music", best in its opening build-up. Four Suno
  beats modelled on it were not "right at all", and two re-cuts of the original were
  "terrible". New rule: keep the liked beat untouched and add on top, the way his
  references progress.
- On the three layered sketches: 1 (new drums) is "clearly best", with a good hi-hat. In 2
  the guitar competes with the beat: "The main beat should be the dominant one". Some
  scratches at the end of 3 were nice. So the longer version has no guitar or brass, and
  additions stay at least 7 dB below the beat.

## Changes

- `apps/canvas-animation/projects/title-sequence-study/studies/`: model-probe-v017
  (bf68dd7), astra-comparison-v018 (2eaee6b), overload-v019 (d806ec7 to f3116e4). The
  film is `overload-v019/output-film/film-07-2.mp4`; the study README has the recipe
  and costs (about $13.30).
- New repository `/Users/olof/git/music-harness` with the `music-harness` skill and a
  log of his verdicts. It has no remote, so it exists only on this Mac.
- Studies there from 27 December: `references-1` (12b2203), `voices-1` (425e110),
  `buildup-1` (bcf7173), `spark-edit-1` (76c4b4e), `spark-layers-1` (b657294). From 28 December:
  `spark-layers-2` (1f50236), the 63-second version.
- Suno's MCP server is connected for all Claude Code projects, not for Codex.

## Open ends

- Olof to say whether the "underwater" break at 0:33 works in
  `music-harness/studies/spark-layers-2/output/mix.mp3`, and where it gets repetitive.
- Whether a Spark-based beat is meant for Overload was not said.
- Rights: The Spark's beat is for private sketches only. The producer wants a lease for
  commercial use, the beat is marked sold, and its drum break is a second right to check.
- Before publishing the film: a proper flash test, and the licence of the 909 drum
  samples used in level 2, whose collection states none.
- He wondered whether the film is a bit too fast, or is the peak of something longer.
  Not settled.

## Working preferences

- Show each version to compare as its own labelled video, not one combined clip.
- He dislikes going to Suno's website and does not want downloads spent on songs he
  won't use; a private playlist in the browser panel "worked well".
- Keep harness and voice work out of this film chat.
- When he likes a sound, build on the real thing instead of "generating something new
  from scratch".
