---
thread_id: mcp:337dee70-482e-4c4f-93e4-a7a74ac06abe:fork
title: "Title sequence music models"
provider: claudeAgent
model: claude-opus-5-6
created: 2026-12-27T09:36:38.445Z
covered_until: 2026-12-28T20:21:42.841Z
link: "[Title sequence music models](t3-thread://v2/071bdbdb-bba7-4e87-b692-3de2e92037b2/mcp:337dee70-482e-4c4f-93e4-a7a74ac06abe:fork)"
---

Forked from [the Overload chat](2026-12-26-title-sequence-overload.md) to continue the
music harness; this covers only its own turns.

## Outcome

The music harness has a default music model (Suno v6.1), an editor, effects and a tested
AI listener. Since 28 December it also has a listening page where Olof can play each
instrument alone and mark it good or bad, and ACE Music, a free generator running on his
Mac. Six ACE Music songs and the page's first marks await him.

## Decisions

- Suno v6.1 is the default and Lyria 4 second: Olof's three favourites were all Suno
  takes, above all a turntable funk song ("I like the scratching and the vibe").
- A new music model gets the same three briefs and a blind comparison, and takes over
  if it wins two of three. Olof: newer models are better as a rule, and "it would be
  crazy to be on a model that is 1 year old".
- Olof wants generators for samples or songs, then an editor to cut, adjust and overlay
  voices. The agent chose NyxMix, a young free editor run without access to the internet
  or his files, over building one.
- Astra is the listener, but only together with our measurements: 21 of 22 known changes
  found, against 9 by ear. The other three models scored 16 to 18 with measurements. One
  run on one song, about $4. Don't ask any of them what to improve.
- Effects come from free libraries (Pedalboard, Airwindows) instead of our own code.
- Olof likes cuts 1 and 2 of the funk song but hears no "big difference between them"; the
  effects demo was "not that good". The agent will check differences that small by
  measuring and not ask him to judge them.
- Olof wants a tool to say which instruments he likes, because he lacks the music vocabulary
  and good speakers. Hence the listening page, with 12 "sound words" to hear as examples.
- Keeping Suno after 26 January is open: "Maybe, maybe not."

## Changes

In `/Users/olof/git/music-harness` (no remote):

- 2246640: Suno default and the rule for testing new models (`references/models.md`).
- 2529e16, f4028b2: editor (`scripts/editor.sh`, localhost:3950), spectrograms and cut 1
  in `studies/turntable-funk/`.
- 293317f, 08bc53e: listener benchmarks, effects, cut 2 and `studies/listeners-1/`.
- e66b677: listening page (localhost:3960), sound words, his verdicts on the cuts.
- 1921996: ACE Music v1 Flash and six songs in `studies/ace-1/`, from the three briefs given
  to Suno and Lyria. A one-minute song takes about 2.5 minutes and costs nothing.
- One Suno download used; 25 were left.

## Open ends

- Olof to say whether any ACE Music song, A to F (`studies/ace-1/for-olof/`), is as good as
  his Suno favourite. This is not the promised blind test; a fair one would use a few of the
  25 Suno downloads. ACE gives one finished file, so instruments need a separate splitter.
- Olof to mark the instruments in "Turntable funk" on the listening page; the next version
  is made from his marks. None were saved by 29 December.
- The editor has no beat grid, so clips don't snap to the beat; the agent suggested building
  that.
- A badly written stop command restarted several of Olof's apps and services at 11:58 on
  27 December. The services were restored and the affected chat was told.
