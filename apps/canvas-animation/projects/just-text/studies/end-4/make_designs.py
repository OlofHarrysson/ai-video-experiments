"""Writes designs.json (the new drawings) and inks.json (those and the ones kept from end-2), and links end-2's shapes in."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "end-2"
flat = json.loads((OLD / "designs.json").read_text())["styles"]["flat"]
W, R, Y, C, P, O, G, B, L, V = "#FFFFFF", "#FF2A1F", "#FFE100", "#00D5FF", "#FF1E8C", "#FF7A00", "#19E37A", "#1F5BFF", "#C8FF00", "#8A2BFF"
NAMES = {W: "pure white", R: "signal red", Y: "bright yellow", C: "cyan", P: "hot pink", O: "orange", G: "bright green", B: "electric blue", L: "acid lime", V: "violet"}
CARDS = {  # name: inks, words, how they are drawn
    "no": ([W, R], "NO", "two colossal letters slammed down like fists, blunt ultra heavy slabs, short red impact wedges bursting out from behind them to the frame edges"),
    "quiet": ([W], "QUIET", "five letters pressing themselves flat and wide against the floor, extremely wide and low heavy letters, the tail of the Q as one finger raised in front of the word, one line across the whole frame"),
    # in control
    "control": ([W, R], "CONTROL", "one line of perfectly engineered letters, constructed with ruler and compass, exactly even, thin red construction lines and circles running through them, calm and proud, filling the frame width"),
    "control-2": ([W, R], "CONTROL", "one line of letters that were a perfect row and now slide apart: each letter tipped, sunk or lifted differently, sharp gaps opening, the last O rolling away, red behind the gaps"),
    "control-3": ([W, R], "CONTROL", "seven heavy letters hanging as marionettes from thin red strings that come down from the top edge, some limbs lifted, some limp, unsettling"),
    "locked-in": ([W, R], "LOCKED IN", "two lines LOCKED / IN squeezed inside one enormous padlock, the letters bent to fill its body exactly, the shackle on top, a red keyhole inside the letter O"),
    # losing it
    "dead-end": ([Y, R], "DEAD END", "two lines as a road sign wall: massive letters blocked by a thick red bar on the right, every horizontal stroke crashing into it"),
    "full-stop": ([W, P], "FULL STOP", "two lines of tight heavy grotesque capitals and one gigantic round pink dot that pushes the last letters aside without hiding them"),
    "game-over": ([G, V], "GAME OVER", "two lines of chunky pixel letters from an old arcade machine, melting downwards into square drops, second colour as hard shadow"),
    "lights-out": ([Y, B], "LIGHTS OUT", "two lines of letters made of round light bulbs in rows, half of the bulbs dark blue as if they had gone out, crisp circles"),
    "trapped": ([O, W], "TRAPPED", "seven letters crushed into a cube seen from inside, bent along its walls, ceiling and floor, claustrophobic, filling the frame"),
    "upside-down": ([C, P], "UPSIDE DOWN", "two lines, UPSIDE normal at the top, DOWN rotated 180 degrees at the bottom, interlocking exactly like puzzle pieces, one colour each"),
    "inside-out": ([L, R], "INSIDE OUT", "two lines of letters turned inside out like gloves, thick peeled edges curling back and showing the second colour, grotesque and round"),
    "slipping": ([B, W], "SLIPPING", "eight letters sliding down a steep slope from the upper left to the lower right, falling over each other, long scratch marks behind them in the second colour"),
    "scream": ([R, Y], "SCREAM", "six letters stretched to the full height of the frame like one long open throat, wavy vibrating outlines around them in the second colour, extremely tall"),
    "whos-there": ([V, G], "WHO'S THERE", "two lines of heavy letters full of eyes: every closed counter and round letter is a staring flat eye with a pupil, two flat colours"),
}
ROWS = {"locked-in", "dead-end", "full-stop", "game-over", "lights-out", "upside-down", "inside-out", "whos-there"}
designs, inks = {}, json.loads((OLD / "inks.json").read_text())
for name, (colours, words, prompt) in CARDS.items():
    used = " and ".join(f"{NAMES[c]} {c}" for c in colours)
    designs[name] = {"prompt": f"The exact text “{words}”: {prompt}. Large and readable at one glance, every letter complete inside the frame. Flat colours only, exactly these: {used}."}
    inks[name] = {"inks": colours, "rows": name in ROWS, "sil": list(range(len(colours)))}
(HERE / "designs.json").write_text(json.dumps({"model": "gpt-image-2.6-sunburst", "size": "2560x1440", "quality": "high", "styles": {"flat": flat}, "designs": designs}, indent=1, ensure_ascii=False))
(HERE / "inks.json").write_text(json.dumps(inks, indent=1))
(HERE / "output-shapes").mkdir(exist_ok=True)
for f in (OLD / "output-shapes").iterdir():
    if not (link := HERE / "output-shapes" / f.name).exists():
        link.symlink_to(f)
print(len(CARDS), "new designs")
