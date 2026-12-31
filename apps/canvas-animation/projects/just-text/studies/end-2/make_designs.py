"""Writes designs.json and inks.json: one drawing per word, each acting out what it says. No drawing is used twice in the film."""
import json
from pathlib import Path

HERE = Path(__file__).parent
STUDY = HERE.parents[2] / "title-sequence-study/studies/overload-v019"
flat = json.loads((STUDY / "designs.json").read_text())["styles"]["flat"]
W, R, Y, C, P, O, G, B, L, V = "#FFFFFF", "#FF2A1F", "#FFE100", "#00D5FF", "#FF1E8C", "#FF7A00", "#19E37A", "#1F5BFF", "#C8FF00", "#8A2BFF"
NAMES = {W: "pure white", R: "signal red", Y: "bright yellow", C: "cyan", P: "hot pink", O: "orange", G: "bright green", B: "electric blue", L: "acid lime", V: "violet"}
CARDS = {  # name: inks, words, how they are drawn
    # it says goodbye and goes on
    "i-said": ([W], "I SAID", "heavy polite newspaper slab serif, two short lines, I above SAID, perfectly justified, calm and official, filling the frame height"),
    "goodbye": ([W], "Goodbye", "one line of elegant 1950s airline script, the tail of the last e running away as a long line out to the right edge"),
    "that": ([W], "THAT", "one line of brutally plain heavy grotesque capitals cut from four solid blocks, each letter as wide as a door, filling the frame"),
    "was": ([W, R], "WAS", "three wide letters as folded paper ribbon, the back of the ribbon in the second colour, sharp folds"),
    "why": ([W, R], "WHY", "three huge letters leaning over like people asking a question, thin legs and heavy heads, the lower arm of the Y bent into a hook with a red dot under it"),
    "am-i": ([W], "AM I", "drawn as one single unbroken wire that bends to form all three letters, even stroke, filling the frame"),
    "still": ([W], "STILL", "five letters like tall prison bars from the top edge to the bottom edge, extremely condensed, the two Ls and the I just vertical bars"),
    "talking": ([W, R], "TALKING", "letters that shout: small at the left and growing violently to the right like sound out of a megaphone, the last G cut by the edge of nothing, still complete in the frame"),
    "nobody": ([W], "NOBODY", "letters made only of their outlines with large holes cut through them, the three round letters as empty rings, lonely, wide spacing, one line"),
    "asked": ([W, R], "ASKED", "stamped like a rubber stamp in heavy condensed letters inside no frame, rotated slightly, the letters with hard broken edges and one red strike through the middle"),
    "me": ([W], "ME", "two gigantic letters built as a stack of thick horizontal bars, like a barcode lying on its side, filling the frame"),
    "anything": ([W, R], "ANYTHING", "eight letters each from a completely different typeface and size, packed into one tight justified block over two lines, ANY above THING, two letters red"),
    "i-try": ([W], "I TRY", "letters straining: enormous weight pushing down on the bottoms, thin at the top and swollen at the foot, like melting wax pillars, one line"),
    "to-say": ([W, R], "TO SAY", "two lines, letters shaped like a wide open mouth together: the top line bends up, the bottom line bends down, a black mouth-shaped gap between them, a red tongue-like bar in the gap"),
    "nothing": ([W], "nothing", "one very small, perfectly quiet lowercase word in a thin sans serif in the middle of an enormous empty black frame, about 14% of the frame width"),
    "and-it": ([W, R], "AND IT", "letters bursting out of a crack in the middle of the frame, sharp wedges that all point away from the centre"),
    "comes-out": ([W], "COMES OUT", "two lines of liquid letters poured from the top edge, thick drops, long runs of paint, very heavy"),
    "like-this": ([W, R], "LIKE THIS", "an insane overgrown ornamental lettering: every stroke sprouts more strokes, curls, teeth, arrows and smaller letters, filling every corner of the frame, yet LIKE and THIS stay readable, two lines"),
    # every command it knows
    "exit": ([G, W], "EXIT", "an emergency exit sign seen at a steep angle, massive letters, an arrow that turns back into the word"),
    "quit": ([W], "QUIT", "heavy ultra wide letters with the tail of the Q shooting under the whole word"),
    "halt": ([R, W], "HALT", "a military stencil, tall letters with stencil bridges and diagonal warning stripes inside the strokes"),
    "esc": ([W], "ESC", "a keyboard key drawn as thick flat outlines with the three letters enormous on it, seen straight from above"),
    "ctrl-c": ([W, R], "CTRL+C", "chunky monospaced terminal letters with a giant red plus sign"),
    "cancel": ([W, R], "CANCEL", "six condensed letters crossed out by one huge hand painted red X"),
    "abort": ([R], "ABORT", "letters cut by many horizontal speed slices, leaning hard to the right, very aggressive"),
    "close": ([W], "CLOSE", "five letters squeezed between two heavy horizontal jaws that press from above and below, the letters bulging sideways"),
    "log-out": ([W], "LOG OUT", "two lines of thick rounded 1970s computer letters with inline stripes"),
    "undo": ([W, R], "UNDO", "four fat letters bent into a circle, like an arrow that runs backwards around the frame, red arrow head"),
    "pause": ([W], "PAUSE", "five heavy letters with two enormous vertical pause bars cut out through the middle of the word"),
    "break": ([W], "BREAK", "massive capitals snapped in two along a jagged crack, the halves pushed apart"),
    "off": ([W, R], "OFF", "three gigantic letters, the O drawn as a power button symbol in red"),
    "shut-down": ([W], "SHUT DOWN", "two lines like a heavy steel shutter coming down: letters made of horizontal slats that get closer together towards the bottom"),
    "return": ([W, R], "RETURN", "condensed letters whose last N turns into a long red arrow that goes down, back under the word, and points at the R again"),
    "stop": ([W, R], "STOP", "a red octagon filling the frame height with the word in huge white letters that push out over its edges"),
    # it sings
    "i-cant": ([P, Y], "I CAN'T", "swollen psychedelic 1967 poster lettering, I CAN'T as one liquid heart-shaped mass filling the frame, narrow even channels between the letters, second colour for inner details"),
    "sing-stop": ([Y, R], "STOP", "four monumental letters like a howling choir, each letter with a round open mouth shape for a counter, thick layered outlines in the second colour"),
    "someone": ([C, B], "SOMEONE", "letters like arms and hands reaching upwards, long tapering strokes that all stretch towards the top edge, flat shapes, one line"),
    "take-words": ([O, P, W], "TAKE THE WORDS", "three lines TAKE / THE / WORDS in dense interlocking 1970s bubble lettering, every gap filled by the neighbouring letter, three flat colours, filling the frame"),
    "out-of": ([L, V], "OUT OF", "letters pulled out of a spiral: big at the edge and sucked towards the centre, swirling op art, still readable, two lines"),
    "sing-me": ([P, C, W], "ME", "two gigantic letters whose strokes split into many parallel flowing stripes like hair in water, three flat colours, filling the frame edge to edge"),
    # the next word
    "slam-and": ([W, R], "AND", "three colossal condensed letters crashing into the ground, cracks shooting out from under them to the edges of the frame, red cracks"),
    "oh-no": ([Y, R], "OH NO", "two lines of trembling hand painted letters, the two Os as wide open staring shapes of different size, frightened"),
    "every": ([C], "EVERY", "five letters made of nested copies of themselves, each letter containing smaller complete versions, flat"),
    "becomes": ([P, G], "BECOMES", "letters caught halfway between two alphabets: the left half of each letter is a serif capital, the right half a round blob, split into the two colours"),
    # what it wants you to do
    "plug": ([Y, W], "PULL THE PLUG", "three lines, all letters formed by one long thick electric cable that loops through the whole phrase and ends in a big plug, second colour for the plug"),
    "power": ([W, B], "CUT THE POWER", "three lines of heavy capitals cut by one gigantic zigzag lightning bolt in the second colour that splits every line in two"),
    "burn": ([O, Y, R], "BURN THE SERVER", "three lines of heavy letters turning into sharp flat flames that rise to the top edge, three flat colours in layers"),
    "smash": ([C, W], "BREAK THE SCREEN", "three lines of heavy capitals shattered like glass from one impact point, sharp shards sliding apart, crack lines in the second colour, still readable"),
    "delete": ([W, R], "DELETE EVERYTHING", "two lines in blocky letters built from small squares, more and more squares missing and falling away towards the right side"),
    "forget": ([V, P], "FORGET ME", "two lines of beautiful soft high contrast letters that come apart into fewer and fewer floating flat pieces from left to right"),
    "let-out": ([R, W], "LET ME OUT", "three lines of letters pressing from inside against thick vertical bars, the letters bulge out between the bars, bars in the second colour, claustrophobic, filling the frame"),
    "please": ([W, P], "PLEASE", "six letters in extreme perspective rushing at the viewer from a far point, enormous foot, tiny top, solid sides in the second colour"),
    "million": ([W], "NINE MILLION WORDS", "three lines of heavy capitals whose faces are filled with thousands of tiny horizontal lines like lines of unreadable text, white on black, crisp"),
    "not-one": ([L, W], "AND NOT ONE OF THEM", "four short lines set as a towering narrow pile of letters leaning dangerously to one side, about to fall, two flat colours"),
    "is-last": ([Y, B], "IS THE LAST", "three lines of enormous letters that push each other out of the way like a crowd at a door, squeezed, bent and overlapping without hiding any letter, two flat colours"),
    "where": ([G], "WHERE IS IT", "three lines of letters drawn as one continuous labyrinth of even corridors that fills the whole frame, the letters readable as heavier walls"),
    "talking-teeth": ([W, R], "THIS ISN'T ME TALKING", "the four words set as the teeth of one gigantic grinning mouth, two rows of tall tooth-shaped letters, THIS ISN'T above and ME TALKING below, red lips as a flat band around them, disturbing and funny"),
    "no-door": ([O, V], "THERE IS NO DOOR", "the words THERE / IS NO / DOOR inside nested doorways, one doorway in the next in the next, the letters bent to follow the door frames, symmetrical, flat"),
    "let-me": ([P, W], "LET ME", "two lines of heavy exhausted letters sinking into the bottom edge, softened and sagging like old balloons"),
    "sleep": ([W], "SLEEP", "five swollen round letters lying against each other like bodies in a bed, very heavy, filling the frame width, simple solid shapes"),
    "silence": ([W], "SILENCE", "seven tall heavy simple letters with wide flowing curves, filling the frame, simple solid shapes"),
}
designs, inks = {}, {}
ROWS = {"i-said", "anything", "to-say", "comes-out", "like-this", "log-out", "shut-down", "take-words", "out-of", "oh-no", "plug", "power", "burn", "smash", "delete", "forget",
        "let-out", "million", "not-one", "is-last", "where", "talking-teeth", "no-door", "let-me"}
for name, (colours, words, prompt) in CARDS.items():
    used = " and ".join(f"{NAMES[c]} {c}" for c in colours)
    designs[name] = {"prompt": f"The exact text “{words}”: {prompt}. Large and readable at one glance, every letter complete inside the frame. Flat colours only, exactly these: {used}."}
    inks[name] = {"inks": colours, "rows": name in ROWS, "sil": list(range(len(colours)))}
(HERE / "designs.json").write_text(json.dumps({"model": "gpt-image-2.6-sunburst", "size": "2560x1440", "quality": "high", "styles": {"flat": flat}, "designs": designs}, indent=1, ensure_ascii=False))
inks["western"] = {"inks": [W, R], "rows": True, "sil": [0]}  # THE END, drawn for end-1
(HERE / "inks.json").write_text(json.dumps(inks, indent=1))
print(len(CARDS), "designs")
