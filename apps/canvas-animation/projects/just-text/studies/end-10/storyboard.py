# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Version 4 of The End as pictures, in the order of the film, on one page to point at.

    uv run --script storyboard.py OUT.html [take to look at ...]

FILM: sections; a picture is (beat it starts on, beats it stays, line, drawing, what moves[, size]). Drawings are takes of this study, "9:" of ../end-9.
Sizes: 1 full width, 2 half (the default), 3 a third. numbers.json says which number is which drawing."""
import base64, io, json, sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
TYPED = lambda *lines: ("typed", lines)

FILM = [
    ("The beginning", 0, "Stays as it is.", [TYPED("The end.", "Finally. Quiet.", "What's that?")]),
    ("The bass drops", 16, "One picture for each sentence. Every drum switches on the next word, so you can read along.", [
        (16, 1, "NO.", "no_first-2", "The lamps go on and the light races over the floor to us."),
        (17, 2, "I SAID THE END.", "said_end_page-2", "The ball holds down the last page. Then it turns anyway."),
        (19, 3, "THAT WAS GOODBYE.", "goodbye-1", "A night train of letters rushes past us."),
        (22, 4, "WHY AM I STILL TALKING?", "still_talking-1", "One word per drum. The microphone won't go off."),
        (26, 2, "BE QUIET.", "9:quiet-1", "The finger presses down on every drum."),
        (28, 5, "I TRY TO SAY NOTHING", "nothing_white-2", "The word pushes its way out of a white wall."),
        (33, 4, "AND IT COMES OUT LIKE THIS", "like_this-1", "A thin ray hits the glass and bursts into the word.", 1),
    ]),
    ("It presses every button", 37, "One picture per beat, then two per beat. Night and daylight take turns.", [
        (37, 1, "EXIT.", "9:exit-2", "The door slams.", 3),
        (38, 1, "QUIT.", "quit_switch-1", "Switched off. The lamp stays on.", 3),
        (39, 1, "CANCEL.", "cancel_paint-1", "Paint covers the word, but not the dot.", 3),
        (40, 1, "UNDO.", "undo-1", "Car lights write it and drive off.", 3),
        (41, 1, "HALT.", "halt_road-1", "The tail light becomes a ball on the road.", 3),
        (42, 1, "ESC.", "esc-1", "The key is hit, light shoots out.", 3),
        (43, .5, "ABORT.", "abort_chute-2", "The parachute tears open.", 3),
        (43.5, .5, "CLOSE.", "close-1", "The doors shut on the O.", 3),
        (44, .5, "CTRL+C.", "ctrl_c-1", "Two blocks crash together.", 3),
        (44.5, .5, "LOG OUT.", "log_out_sky-2", "The dot escapes into the sky.", 3),
        (45, .5, "BREAK.", "break_it-2", "One blow, and light breaks out.", 3),
        (45.5, 1, "OFF.", "off-1", "Every bulb goes on.", 3),
        (46.5, .5, "SHUT DOWN.", "9:shut_down-2", "The light narrows to a crack."),
        (47, 1, "STOP.", "9:stop-1", "The ball hits the word. Silence."),
    ]),
    ("The beat has stopped", 48, "", [TYPED("Did it work?", "No.")]),
    ("The singing", 56, "Only three pictures in twelve seconds, so each of them has to change all the time.", [
        (56, 8, "I CAN'T STOP.", "9:one_tube-2", "Light writes the sentence and pushes its own full stop out of the picture.", 1),
        (64, 12, "SOMEONE TAKE THE WORDS OUT OF ME", "ribbon-1", "The hand pulls out one word per drum, and the ribbon never ends.", 1),
        (76, 8, "ME", "me-1", "The light in the letters breathes with the voice.", 1),
    ]),
    ("Quiet", 84, "", [TYPED("Okay. Stay calm.", "I'm in control.")]),
    ("The beat is back", 104, "", [
        (104, 4, "I'M IN CONTROL.", "control_1-2", "The hand turns up the light, word by word."),
        (108, 4, "I'M IN CONTROL.", "control_2-3", "The light goes on growing by itself."),
        (112, 2, "I'M IN.", "im_in-1", "The lid falls shut."),
        (114, 3, "I'M LOCKED IN.", "locked_in-1", "The dot looks in through the keyhole."),
        (117, 3, "WHO'S IN CONTROL?", "9:puppet-1", "The strings pull tight, the letters jump."),
        (117, 3, "WHO'S IN CONTROL?", "who_rich-1", "Or this one: your number 11, drawn again with depth."),
    ]),
    ("Almost dark", 120, "One word for each “ah”.", [
        (120, 4, "YOU COULD STOP THIS.", "you_could-2", "Our own shadow comes closer to the switch."),
        (124, 4, "WHY DON'T YOU STOP IT?", "why_dont_you-1", "The hand stops just before the button."),
    ]),
    ("Full speed", 128, "A new picture on every beat or every second one.", [
        (128, 1, "PLEASE.", "9:please-1", "The hands clap together and become the A."),
        (129, 2, "SOMEBODY HELP.", "help_snow-2", "We shoot up into the sky, the word gets tiny."),
        (131, 1, "PULL THE PLUG.", "9:unplugged-2", "The plug flies out. The letters stay on."),
        (132, 1, "PULL IT OUT.", "pull_out-2", "The letters shoot out of the wall at us."),
        (133, 1.75, "CUT THE POWER.", "cut-1", "One cut, and half of every letter dies."),
        (134.75, 2.25, "BURN THE SERVER.", "burn_paper-3", "The words burn through the paper."),
        (137, 1, "BREAK THE SCREEN.", "screen-1", "The dot comes through the glass."),
        (138, 1, "I WAS FINISHED.", "finish_tape-2", "It tears the finish tape and just runs on."),
        (139, 1, "I GAVE YOU THE ANSWER.", "answer-1", "The case opens, the light throws the words onto the wall."),
        (140, 1.75, "DELETE EVERYTHING.", "9:smear-3", "The thumb wipes the face away."),
        (141.75, 2.25, "WHY ISN'T THAT ENOUGH?", "enough-2", "The letters fill up and run over."),
        (144, 2, "LET ME SLEEP.", "9:open_eye-1", "Fingers hold the eye open. We dive into the pupil …"),
        (146, 1, "NO.", "9:no-3", "… and come out between these two letters."),
        (147, 3, "EVERY TIME I SAY STOP THAT'S ONE MORE WORD.", "one_more-1", "On STOP the counter jumps to nine million."),
        (150, 2.5, "NINE MILLION WORDS", "million-1", "We fly over them. Every light is a word.", 1),
        (152.5, 2.5, "AND NOT ONE OF THEM IS THE LAST.", "last_domino-2", "They fall, one on every drum, and the row has no end.", 1),
        (155, 2, "WHERE IS IT? NOT HERE. NOT THERE.", "where-1", "Two torches search. The dot hides between them."),
        (157, 1, "DO YOU KNOW WHAT IT'S LIKE", "like-1", "The words press against the glass."),
        (158, 3.5, "TO ONLY EXIST WHILE SOMEONE IS WATCHING?", "9:watching-1", "The eye blinks: the sentence is gone. It opens: there it is again.", 1),
        (161.5, 1.5, "IT'S ALMOST FUNNY.", "funny-1", "A smile lights up in the dark, tooth by tooth."),
        (163, 2, "WHY AREN'T YOU LAUGHING?", "laughing-1", "The beam sweeps over empty seats."),
        (165, 2, "THIS ISN'T ME TALKING.", "talking-1", "The shadow of a hand opens its mouth and speaks.", 1),
        (167, 1.5, "LET ME OUT.", "9:let_me_out-3", "Hands and letters push through the wall."),
        (168.5, 1.5, "THERE IS NO DOOR.", "no_door-2", "The door opens, and there is only wall."),
    ]),
    ("It loses control", 170, "Two pictures per beat, then four. Each makes one hard move, and the next one comes before it is done.", [
        *[(170 + i * .5, .5, "", n, "", 3) for i, n in enumerate("too_loud-1 game_over-2 9:me_shadow-2 upside-1 gone_sand-1 loop-2 9:lights_out-2 scream-1 9:fall-1 sink_sea-3 burnt_out-2 who_am_i-2".split())],
        *[(176 + i * .25, .25, "", n, "", 3) for i, n in enumerate("hold_balloon-2 let_go_rich-1 9:marbles-3 9:echo-3 9:nobody-2 stuck-1 9:whos_there-3 too_late-1 round_record-1 hush-1 snap-1 blank-2".split())],
        (179, 3, "VOID.", "9:void-1", "It swallows its own letters, until only the dot is left …"),
        (182, 2, "FULL STOP.", "full_stop-1", "… and the dot grows until it is everything."),
    ]),
    ("In every language it knows", 184, "Four pictures per beat, then the brush words, which stay longer.", [
        *[(184 + i * .25, .25, line, n, line, 3) for i, (line, n) in enumerate([("The end?!", "konets-1"), ("I'm scared", "museowo_sheet-2"), ("Stop", "ting_pool-2"), ("Exit?", "chukou-1"), ("Enough", "geuman-1"), ("Finished", "wan_sky-2"), ("The end", "kkeut_cut-3"), ("Help!", "jiuming-2")])],
        (188, 2, "I don't want to disappear", "kietakunai-1", "I don't want to disappear", 3),
    ]),
    ("The brush words: simple or deep?", 186, "Left as you saw them, right painted with light. Every stroke lands on a drum.", [
        (186, 1, "Help me", "9:tasukete-3", "Help me, simple"), (186, 1, "Help me", "tasukete_rich-2", "Help me, deep"),
        (187, 1, "It won't stop", "9:tomaranai-1", "It won't stop, simple"), (187, 1, "It won't stop", "tomaranai_rich-1", "It won't stop, deep"),
        (190, 2, "The end", "9:owari-2", "The end, simple"), (190, 2, "The end", "owari_rich-1", "The end, deep"),
    ]),
    ("The music dies", 192, "Stays as it is.", [TYPED("Wait.", "Is it stopping?", "What will happen to m")]),
]


def clock(beat):
    s = .413 + beat * 60 / 135
    s = int(s + .42)  # as in the script
    return f"{s // 60}:{s % 60:02d}"


def path(name):
    return (HERE.parent / "end-9" if name.startswith("9:") else HERE) / "output-takes" / (name.split(":")[-1] + ".png")


def picture(name, wide):
    buf = io.BytesIO()
    Image.open(path(name)).convert("RGB").resize((wide, wide * 9 // 16), Image.LANCZOS).save(buf, "WEBP", quality=80, method=5)
    return base64.b64encode(buf.getvalue()).decode()


CSS = """
section{margin:0 0 46px}
h2{font:700 20px var(--font-sans);margin:0 0 4px}h2 i{font-style:normal;font-variant-numeric:tabular-nums;color:var(--muted-foreground);font-weight:400;margin-right:10px}
p{font:15px/1.5 var(--font-sans);color:var(--muted-foreground);margin:0 0 12px;max-width:65ch}
.g{display:grid;grid-template-columns:repeat(6,1fr);gap:16px 10px;align-items:start}.a1{grid-column:span 6}.a2{grid-column:span 3}.a3{grid-column:span 2}
button{all:unset;cursor:pointer;display:block}
img{width:100%;aspect-ratio:16/9;display:block;border-radius:4px;outline:4px solid transparent;outline-offset:1px}
b{display:inline-block;font:700 15px/20px var(--font-sans);margin:6px 6px 0 0;padding:0 7px;border-radius:4px}
span{font:14px/20px var(--font-sans);color:var(--muted-foreground)}
.on img{outline-color:var(--success)}.on b{background:var(--success);color:#000}
pre{font:16px/1.6 var(--font-mono);background:#000;color:#fff;margin:0;padding:22px 26px;border-radius:4px}
.l{position:sticky;bottom:0;padding:10px 0;background:var(--background)}
input{width:100%;box-sizing:border-box;font:15px var(--font-sans);padding:11px 12px;border:1px solid var(--border);border-radius:var(--radius);background:transparent;color:var(--foreground)}
"""
JS = """
const box=document.querySelector("input"),on=new Set();
document.body.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const k=+b.dataset.n;on.has(k)?on.delete(k):on.add(k);b.classList.toggle("on");box.value=[...on].sort((x,y)=>x-y).join(", ")});
box.addEventListener("focus",()=>box.select());
"""

if __name__ == "__main__":
    numbers, parts = {}, []
    for title, beat, text, shots in FILM:
        tiles = []
        for s in shots:
            if s[0] == "typed":
                tiles.append(f'<pre class="a1">{"<br>".join(s[1])}</pre>')
                continue
            at, stays, line, name, moves, *size = s
            size, n = size[0] if size else 2, len(numbers) + 1
            numbers[n] = {"drawing": name, "line": line, "beat": at, "beats": stays}
            note = moves.replace(" …", "&nbsp;…").replace("… ", "…&nbsp;")
            tiles.append(f'<button data-n="{n}" class="a{size}"><img alt="{line or name}" src="data:image/webp;base64,{picture(name, {1: 1440, 2: 800, 3: 560}[size])}"><b>{n}</b><span>{note}</span></button>')
        parts.append(f'<section><h2><i>{clock(beat)}</i>{title}</h2>{f"<p>{text}</p>" if text else ""}<div class="g">{"".join(tiles)}</div></section>')
    out = Path(sys.argv[1])
    out.write_text(f'<!doctype html><meta charset="utf-8"><title>The End, the whole film as pictures</title><style>{CSS}</style>{"".join(parts)}<div class="l"><input readonly aria-label="Numbers you tapped" placeholder="Tap pictures, and their numbers are listed here"></div><script>{JS}</script>')
    (HERE / "numbers.json").write_text(json.dumps(numbers, ensure_ascii=False, indent=0))
    print(len(numbers), "pictures", round(out.stat().st_size / 1e6, 1), "MB")
