"""Writes designs.json and inks.json: the last frames of films that never existed."""
import json
from pathlib import Path

HERE = Path(__file__).parent
STUDY = HERE.parents[2] / "title-sequence-study/studies/overload-v019"
flat = json.loads((STUDY / "designs.json").read_text())["styles"]["flat"]
W, R, Y, C, P, O, G, B = "#FFFFFF", "#FF2A1F", "#FFE100", "#00D5FF", "#FF1E8C", "#FF7A00", "#19E37A", "#1F5BFF"
NAMES = {W: "pure white", R: "signal red", Y: "bright yellow", C: "cyan", P: "hot pink", O: "orange", G: "bright green", B: "electric blue"}
CARDS = {  # name: inks, whether it has two rows, prompt
    "noir": ([W], 1, "The words The End as the closing title of a 1940s Hollywood melodrama: a huge, luxurious brush script, The above End, thick wet swelling strokes and hairline joins, the d whipping back over the word in one long proud flourish. About 80% of the frame width"),
    "western": ([W, R], 1, "The words THE END as the closing title of a 1960s spaghetti western: massive Tuscan wood type with split spurred serifs and pinched waists, THE small between two thick rules, END enormous and nearly filling the frame, a solid drop shade to the lower right in the second colour"),
    "silent": ([W], 1, "The words The End as a 1910s silent film intertitle in extravagant Art Nouveau lettering: organic whiplash curves, high waists, swollen terminals, letters locked into each other like plants. No border. About 75% of the frame width"),
    "horror": ([G], 0, "The words THE END as the closing title of a 1950s drive-in horror film on one line: shivering hand-cut capitals with jagged torn edges, uneven heights, long pointed drips hanging from the horizontal strokes. About 88% of the frame width and 60% of its height"),
    "kanji": ([W], 0, "The single Japanese character 終 as the closing title of a 1950s samurai film: one gigantic, violent, dry brush character with ragged stroke ends that fills almost the full height of the frame. Correct strokes. Hard black and white edges"),
    "owari": ([W, R], 0, "The Japanese hiragana word おわり on one line as the closing title of a 1970s action television show: very heavy slanted angular letters with speed cuts, a thick extruded side in the second colour. About 85% of the frame width"),
    "fin": ([W], 0, "The word Fin as the closing title of a 1960s French film: enormous, impossibly elegant high-contrast italic Didone, the F with a long hanging swash, hairlines like wire, a small round dot on the i. About 65% of the frame height"),
    "fine": ([R], 0, "The Italian word FINE as the closing title of a 1970s giallo thriller: ultra-condensed razor-sharp capitals running from the top edge to the bottom edge of the frame, sliced by one clean diagonal cut that shifts the lower half sideways. About 80% of the frame width"),
    "ende": ([W], 0, "The word ENDE as the closing title of a 1920s German expressionist film: crooked, wedge-shaped, leaning black-forest letters like broken architecture, wildly different stroke weights, each letter pushing the next. About 90% of the frame width"),
    "konets": ([W, R], 0, "The Russian word КОНЕЦ as the closing title of a 1920s constructivist film: massive geometric block capitals climbing diagonally across the frame, one heavy bar in the second colour underneath with the same slope. Correct Cyrillic spelling К О Н Е Ц"),
    "kkeut": ([W, B], 0, "The single Korean syllable 끝 as a closing title: an enormous modular geometric Hangul character built from thick bars and quarter circles, two colours divided cleanly between its parts, nearly the full height of the frame. Correct syllable"),
    "cartoon": ([Y, R], 1, "The words THE END as the closing card of a 1930s rubber-hose cartoon: fat bouncing round letters at different angles, each with a thick outline and a chunky solid shade in the second colour. About 85% of the frame width"),
    "deco": ([W], 1, "The words THE END in extreme Art Deco: tall capitals made from sets of five parallel lines that turn corners together, perfect arcs, THE and END justified to the same width, filling the frame height"),
    "disco": ([O, P, Y], 0, "The words THE END on one line in a 1970s disco alphabet: each letter drawn as one ribbon of three parallel stripes, orange, hot pink and yellow, with round turns and overlapping loops. About 92% of the frame width"),
    "vhs": ([C, P], 1, "The words THE END as the closing title of a 1980s straight-to-video film: hard slanted wedge capitals sliced by horizontal bars that get thinner towards the bottom, a sharp offset outline in the second colour. About 88% of the frame width"),
    "psych": ([P, O], 1, "The words THE END as a 1967 San Francisco psychedelic poster: swollen melting letters that stretch and warp until together they fill the entire frame like one liquid shape, only narrow even black channels between them, THE as the upper half and END as the lower half, small inner details in the second colour"),
    "op": ([W], 0, "The word END as pure op art: three letters built only from thick concentric parallel white stripes with equal black gaps, filling the whole frame edge to edge, dazzling"),
    "ransom": ([W, R, Y, C], 0, "The words THE END on one line as a ransom note: six completely different cut-out letters, each on its own crooked flat coloured paper shape in white, red, yellow or cyan with the letter itself in black. About 92% of the frame width"),
    "pixel": ([G], 1, "The words THE END as an 8-bit arcade screen: chunky pixel capitals built from big square blocks with a one-block notch in every corner, filling 85% of the frame width"),
    "tall": ([W], 0, "The words THE END on one line in ultra-condensed heavy capitals stretched to the full height of the frame, straight sides, tiny counters, almost touching each other, running edge to edge"),
    "metal": ([W], 0, "The words THE END as an extreme symmetrical black metal band logo: barbed roots and thorns growing out of every letter, still readable, spreading over 95% of the frame width"),
    "graffiti": ([C, W, B], 0, "The words THE END on one line as a wild graffiti piece: interlocking inflated letters with arrows, thick outlines and highlights, three flat colours. About 92% of the frame width"),
    "comic": ([Y, R, W], 1, "The words THE END exploding out of the frame as a comic book panel: heavy perspective capitals coming at the viewer, solid sides in red, a jagged white burst behind them, all letters complete inside the frame"),
    "spiral": ([W], 0, "The words THE END THE END THE END set again and again along one continuous tight spiral that starts at the edges of the frame and disappears into its centre, heavy condensed capitals that shrink towards the middle, every word readable"),
}
designs, inks = {}, {}
for name, (colours, rows, prompt) in CARDS.items():
    used = " and ".join(f"{NAMES[c]} {c}" for c in colours)
    designs[name] = {"prompt": f"{prompt}. Flat colours only, exactly these: {used}."}
    inks[name] = {"inks": colours, "rows": bool(rows), "sil": list(range(len(colours)))}
inks["western"]["sil"] = inks["owari"]["sil"] = inks["cartoon"]["sil"] = inks["graffiti"]["sil"] = [0]
inks["comic"]["sil"] = [0, 1]
(HERE / "designs.json").write_text(json.dumps({"model": "gpt-image-2.6-sunburst", "size": "2560x1440", "quality": "high", "styles": {"flat": flat}, "designs": designs}, indent=1, ensure_ascii=False))
(HERE / "inks.json").write_text(json.dumps(inks, indent=1))
