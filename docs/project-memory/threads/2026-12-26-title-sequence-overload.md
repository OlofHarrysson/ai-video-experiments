---
thread_id: mcp:launch:70f4c1b4a75b757729044c8e0d6b25685058cc944b86f9e3300a7ddf0bc58ade
title: "Title sequence: another go with newer AI models"
provider: claudeAgent
model: claude-opus-5-6
created: 2026-12-26T15:53:30.676Z
covered_until: 2026-12-26T22:45:44.636Z
link: "[Title sequence: another go with newer AI models](t3-thread://v2/071bdbdb-bba7-4e87-b692-3de2e92037b2/mcp:launch:70f4c1b4a75b757729044c8e0d6b25685058cc944b86f9e3300a7ddf0bc58ade)"
---

## Outcome

The title sequence was rebuilt from scratch as "Overload" (v019), an eight-second
film about AI news overload: NEW MODEL, BILLIONS, NEXT, KEEP UP, black. Olof
approves the picture ("looks amazing") but not the music quality, so the chat ended
by building a separate music harness and six rough sketches that await his ear.

## Decisions

- October's v016 was "much better than it was in the beginning" but "still not nearly
  as good as Enter the Void". GPT-6.3 Astra compared both with sound: our cuts are
  mostly still, while the reference uses each picture up and throws it away.
- Olof approved a new eight-second version with sound ("Yes build it"). Image models
  supply the lettering; code redraws the shapes, so a word changes design about four
  times a second at 128 BPM.
- First soundtrack rejected: he wants it darker and more bassy. Of three dark ones he
  picked Bounce, then level 2 of three harder beats. Level 2 is the current film.
- Suno: one month of Pro bought, renewal cancelled, ends 2027-01-26. The songs were
  high quality but "way too grungy"; Bassline 1 was the best. Two cleaner soundtracks
  built from its parts lost to level 2.
- "We haven't really figured out how to produce good music. I am not happy with this
  quality." He asked for research, a harness and a skill usable from any project.
- Method from that research: choose sounds first, let him hear 3-4 different rough
  sketches, then at most two rounds of changes. AI listeners only look for faults;
  Astra matched his club-music taste in 6 of 16 tries.

## Changes

- `apps/canvas-animation/projects/title-sequence-study/studies/`: model-probe-v017
  (bf68dd7), astra-comparison-v018 (2eaee6b), overload-v019 (d806ec7 to f3116e4). The
  film is `overload-v019/output-film/film-07-2.mp4`; the study README has the recipe
  and costs (about $13.30).
- New repository `/Users/olof/git/music-harness` with the `music-harness` skill and 65
  of his past verdicts. It has no remote, so it exists only on this Mac.
- Suno's MCP server is connected for all Claude Code projects, not for Codex.

## Open ends

- Olof to say which of the six sketches in `music-harness/studies/bakeoff-1/` (four
  local clips, two on Suno) sounds closest and which is wrong, and to name two or
  three real tracks whose sound he loves.
- Then a new Overload soundtrack from the music harness.
- Before publishing: a proper flash test, and the licence of the 909 drum samples used
  in level 2, whose collection states none.
- He wondered whether the film is a bit too fast, or is the peak of something longer.
  Not settled.
- Second Suno batch (cleaner songs and loops): no verdict.

## Working preferences

- Show each version to compare as its own labelled video, not one combined clip.
- He dislikes going to Suno's website and does not want downloads spent on songs he
  won't use; a private playlist in the browser panel "worked well".
