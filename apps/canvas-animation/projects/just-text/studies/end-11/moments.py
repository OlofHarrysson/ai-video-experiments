"""The other moments of each picture (see tools/moments.py): python3 moments.py writes moments.json."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = lambda name: name if name.endswith(".png") else f"output-takes/{name[3:]}.png" if name.startswith("11:") else f"../end-9/output-takes/{name[2:]}.png" if name.startswith("9:") else f"../end-10/output-takes/{name}.png"
M = {
 # 16-37
 "no_first": ("no_first-2", [
  "the light inside the letters is off: N and O are only dark glass blocks that can just be made out against the black, there is no beam and no light on the floor.",
  "only the N is lit, as bright as in image 1, with its own small pool of light on the floor; the O is still dark glass and there is no beam."]),
 "page": ("said_end_page-2", [
  "the page lies flat and closed: the whole creamy page is smooth up to all four edges of the frame, nothing of the blue below can be seen, the sentence stands in exactly the same place.",
  "the page is being turned: its right side has lifted far up and bends over towards the left in one big, smooth, shining curve whose underside is creamy white too; END already stands almost upright and is bent with the paper; a broad area of bright blue has opened on the right.",
  "the page is almost over: it stands as one high, steep wave at the left third of the frame, we see mostly its empty underside and its glowing edge; the rest of the frame is the saturated blue below."]),
 "page8": ("said_end_page-2", [f"the page is being turned, step {i} of 7 of one even, flowing movement, as a fast camera would catch it. The sheet bends over from the lower right corner and its right edge towards the upper left. In this step the fold line (the highest, rounded part of the bending sheet) crosses the middle of the frame at {x} percent of its width; right of it we see the saturated blue below with the soft shadow of the sheet, at the fold the smooth, creamy, empty underside of the paper; left of it the page still lies as it did. The black letters are printed on the paper: where the sheet bends, they bend with it, and where it has been turned over, they are gone from sight." for i, x in enumerate((88, 76, 64, 52, 40, 28, 14), 1)]),
 "talking_mic": ("still_talking-1", [
  "the wall is empty: none of the words are there, neither on the wall nor in the reflection on the floor; only the violet wall with its glow along the floor, and the microphone.",
  "the wall is empty as well, and its light is almost off: a deep, dark violet room with only the thin glowing line where the wall meets the floor, and the black outline of the microphone."]),
 "quiet": ("9:quiet-1", [
  "there is no finger: the gap between QU and ET is empty and shows the face behind. The mouth is wide open, shouting, lips stretched, the inside of the mouth dark violet.",
  "there is no finger: the gap between QU and ET is empty and shows the face behind. The mouth is half open in the middle of a word, the upper teeth just visible.",
  "the mouth is almost closed. The finger is on its way up: only its tip has come into the picture, in the gap between QU and ET, its nail at the height of the lower third of the letters."]),
 "nothing": ("nothing_white-2", [
  "the wall is completely smooth, even and white with the same soft light: no letters, no small line of text, no bulges at all.",
  "the wall is smooth; only the small line I TRY TO SAY is there, in the same place and size as in image 1; NOTHING is not there at all."]),
 "prism": ("like_this-1", [
  "there is no light yet: no white ray, no small line of text, no rainbow. Only the clear glass prism with faint edges; the letters T H I S are unlit black glass that can just be made out; the floor is black.",
  "the thin white ray with its small line of text comes in from the left and hits the prism, whose edges shine white; but nothing comes out yet: there is no rainbow and T H I S are unlit black glass.",
  "image 1 at far too much power: the rainbow and the letters glow overbright and wide, with white-hot cores in every stripe and long coloured streaks over the floor."]),
 # 64-76: the ribbon is a real one in Blender; the head and the hand come from here
 "rib": ("ribbon-1", [
  "no ribbon and no hand anywhere: only the smooth ultramarine ground and the dark head at the upper left, in the same place and size, its lips closed softly.",
  "no ribbon and no hand anywhere: only the smooth ultramarine ground and the dark head at the upper left, in the same place and size; the mouth is wide open now, the chin has dropped, as in a long high note: a clear dark opening between the lips in the outline of the profile.",
  "no ribbon and no head anywhere: only the smooth ultramarine ground and the dark hand at the lower right, in the same place and size, finger and thumb pressed together as if they held a small ball, though there is none.",
  "no ribbon and no head anywhere: only the smooth ultramarine ground and the dark hand at the lower right, its wrist in the same place, but the hand open: finger and thumb spread wide apart, about to grasp something small that flies between them.",
  "the empty ultramarine ground and nothing else: no ribbon, no head, no hand."]),
 "head": ("11:head_big-1", [
  "the mouth is closed: the lips rest softly on each other and the chin has come up with them; forehead, eye, nose and throat stay exactly where they are.",
  "the mouth is only a little open, a hand's breadth less than in image 1: the lips are about to close; forehead, eye, nose and throat stay exactly where they are."]),
 # 37-48
 "exit": ("9:exit-2", ["the light is off: black, only the faintest dark green hint of the letters E X I T."]),
 "quit": ("quit_switch-1", [
  "the big rocker of the switch has been flipped to the other side: now its left end with the Q is pressed deep down into the frame and its right end with the T stands up high, with a thick, visible edge and a new, longer shadow; the letters are tilted with the rocker.",
  "the rocker is exactly in the middle of flipping: it lies level, slightly blurred by its own speed."]),
 "cancel": ("cancel_paint-1", [
  "no paint at all yet: all six glossy black letters C A N C E L stand free on the pink wall, with the same hard shadows as the last three letters have.",
  "the thick turquoise paint has just begun to roll in from the left edge: it covers only the C; its glossy, bulging front edge stands right behind the C. A N C E L are free, glossy black, with their shadows.",
  "the paint has rolled on over two more letters: everything up to and including the second E is covered, bulging under the paint; only the L is still free and black.",
  "the paint covers the whole wall from edge to edge: CANCEL is only a soft relief of six letters under glossy turquoise paint."]),
 "undo": ("undo-1", ["the light trails are gone: no light in the letters at all; where they were, only the faint, dark grey track of an empty mountain road in the shape of the word; the mountains lie in deep blue night."]),
 "esc": ("esc-1", [
  "the key is being pressed: the whole big key with its letters has sunk about a tenth of the picture's height deeper between its neighbours, the gap under it is closed, and turquoise light bursts out flat and bright on all sides along the floor.",
  "the light is off: the key, its letters and its neighbours are dark, only faint grey-turquoise edges can be seen."]),
 "abort": ("abort_chute-2", [
  "the parachute has not opened yet: it is a long, narrow, tightly crumpled, fluttering bundle of orange and white cloth that streams diagonally through the frame from the grip at the lower right to the upper right, in the open blue sky; no readable letters, only torn pieces of them in the folds.",
  "the parachute is just opening: the cloth is billowing out on the left, half its final size, with deep wild folds; the word ABORT is crumpled in them and only partly readable."]),
 "close": ("close-1", ["the two halves of the steel door are completely shut: no slit, no pink light between L and S, only a hairline of pink along the joint; the floor is dark."]),
 "ctrl": ("ctrl_c-1", ["the white plus sign is not there and its light is off: between the two blue blocks there is only darkness."]),
 "log_out": ("log_out_sky-2", []),
 "break_it": ("break_it-2", [
  "before the blow: all letters are whole, solid, unbroken black steel; there are no cracks and no yellow light, only a dim grey light from above on their tops; the floor is almost black.",
  "the blow goes on: the cracks have opened much wider, the letters have burst into several big pieces each that are flying apart with yellow light blazing out between them; the word can still just be read."]),
 "off": ("off-1", ["all the bulbs are off: the letters are the same brass shells with rows of dark, grey glass bulbs in front of black, only faint cold glints on the metal; the floor is black."]),
 "shut_down": ("9:shut_down-2", ["the light is off: black; only the thin bright line on the floor is still there, and the letters can just be made out as dark brown shapes."]),
 # 104-128
 "control_a": ("control_1-2", [
  "the knob is turned all the way back and the hand has only just taken hold of it, its wrist turned further to the left; all the letters are dark, unlit, only just visible as dark bronze shapes; the floor is black; the hand has only a faint turquoise edge light.",
  "the knob has been turned a quarter of its way, the hand has turned a little with it; only the word I'M glows, weakly and deep orange; IN and CONTROL are still dark.",
  "the knob has been turned half of its way, the hand has turned with it; I'M IN glows warm and bright, CONTROL is just beginning to glow deep orange from its left side."]),
 "control_b": ("control_2-3", [
  "the hand still holds the knob at the lower right, its fingers around it; the light is warm and golden but not blinding: the wall is deep amber, the letters glow clearly.",
  "the hand has just let go, as if it had burnt itself: fingers spread, a hand's width above the knob; the light has become much brighter.",
  "the hand is gone; everything is almost swallowed by white light: wall and floor are blinding white, the letters are only pale yellow outlines."]),
 "im_in": ("im_in-1", [
  "the glass box is not there: the tall white letters I'M IN stand free in the dark on the reflecting floor, lit white, without any turquoise.",
  "the glass box is coming down over the letters from above like the glass cover of a museum case: its lower edge is at half the height of the letters; its edges shine; the turquoise light only begins where the glass is."]),
 "locked": ("locked_in-1", [
  "nothing blocks the keyhole: it is a bright light-blue keyhole-shaped opening. There are no letters on the floor: only the bright light-blue fan of light on the floor and the dark around it.",
  "the keyhole is completely blocked and dark: the whole room is black, only a hair-thin blue ring of light shows the edge of the round part of the keyhole."]),
 "puppet": ("9:puppet-1", [
  "the red disc behind the hand is gone too: behind the hand is only black. The hand has pulled up its thumb side: the strings on the left are pulled up, so that WHO'S has been jerked up and hangs crooked, higher than the rest; IN and CONTROL? hang slack and tilted, lower. The fingers have moved to fit.",
  "the red disc behind the hand is gone too: behind the hand is only black. The hand has pulled up its little-finger side: the strings on the right are tight, CONTROL? has been jerked up and hangs crooked, higher than the rest; WHO'S IN hangs slack and tilted, lower. The fingers have moved to fit.",
  "the red disc behind the hand is gone too: behind the hand is only black. All fingers have let go: the hand is open, the strings are slack curves, and all the letters have tumbled into a heap along the lower edge, each turned a different way, still whole."]),
 "you_could": ("you_could-2", [
  "there is no shadow of a person on the wall: the wall is evenly lit by the warm light with all the words in it, the switch on the right.",
  "the shadow of the person is only just coming in from the left edge of the frame: its shoulder and the edge of its head; the rest of the wall is lit.",
  "the shadow has come close: bigger, further to the right, and its long arm reaches over the words along the wall towards the switch; the shadow of its stretched finger ends a hand's width before the switch."]),
 "why_dont": ("why_dont_you-1", [
  "the big button is lit exactly as in image 1, but there is no hand behind the glass.",
  "the big button is lit exactly as in image 1. The hand has come closest: its flat palm and all five fingertips press against the glass from behind, pale red and sharp where they touch, right beside the button, not on it.",
  "the big button is not lit: dark red glass without any glow; the room is black and the letters can just be made out by thin grey edges; no hand."], {"but": " (except the big round button in the middle, which is part of the scene and stays as each moment says)"}),
 # 128-157
 "please": ("9:please-1", [
  "the praying hands are apart: both hands stand a good way from each other, each leaning outwards, palms facing; P L E on the left and S E on the right have moved outwards with them, towards the edges of the frame; yellow shows between them.",
  "the hands are just about to meet: a narrow yellow gap between the palms."]),
 "help_snow": ("help_snow-2", []),
 "pull_out": ("pull_out-2", [
  "the letters do not stick out at all: they lie flat and black in a dark wall, and only a hair-thin line of orange light shows around their edges.",
  "the letters have come out halfway: their black faces are smaller than in image 1, the shining violet and orange sides behind them are only half as long."]),
 "cut": ("cut-1", [
  "nothing is cut: all the glass letters CUT THE POWER are fully lit in turquoise from left to right, top to bottom; there is no diagonal line.",
  "everything is off: all the letters are dark, clear glass with faint turquoise edges; there is no diagonal line."]),
 "burn": ("burn_paper-3", [
  "the sheet of blue paper is still whole and clean, evenly lit from the front; no letters, no holes, no scorching, no rays of light.",
  "the very first instant: at the places where the letters will be the paper turns brown from behind, and a few small glowing holes with white-yellow edges have just opened inside the strokes; the words can only be guessed.",
  "half burnt: every letter is open in the middle of its strokes and can already be read, but the strokes are only half as wide as in image 1, with bright white-yellow glowing edges that are eating outwards; sparks fly off.",
  "far too much: the holes have grown into each other, most of the paper between the letters is gone, only scorched, glowing, curling scraps of blue paper hang in front of a wall of orange fire."]),
 "screen": ("screen-1", [
  "the screen is whole: one flat, shining blue glass screen with the words BREAK THE SCREEN in white; no cracks, no hole, no gaps.",
  "the very instant of the blow: the screen is still in place, but a fine, dense, bright star of cracks runs from the middle to all edges.",
  "a moment later: the shards are flying towards the camera, turned in space, big and sharp, with pieces of the white letters on them and blue light on their edges; the black behind them is open."]),
 "tape": ("finish_tape-2", [
  "the ball is not there yet and the white finishing tape is stretched straight and taut across the track, from the left edge of the frame to the upper right corner, with the words I WAS FINISHED readable on it and its shadow on the ground.",
  "the ball is gone; the tape has been torn in two: both ends whip through the air to the left and to the right, with pieces of the words on them."]),
 "answer": ("answer-1", [
  "the suitcase is closed and the room is dark: only a thin golden line of light comes out of the gap between its lid and its bottom; the letters can only just be made out as black shapes.",
  "the suitcase is open only a hand's width: a flat golden fan of light comes out of it and lights the lower half of the wall behind THE ANSWER."]),
 "smear": ("9:smear-3", [
  "the face is whole and clean, an invented person who looks straight at us; nothing is smeared; the big thumb is only just coming in from the right edge and does not touch the face yet.",
  "the thumb has wiped over the right half of the face only: one broad smear begins there; the left half of the face is still clean.",
  "the thumb has wiped everything: the whole head is only broad, horizontal, black and white smears on the pink; the thumb has reached the left side of the shape."]),
 "enough": ("enough-2", [
  "all the letters of ENOUGH? are empty clear glass vessels with only thin green light along their edges; there is no liquid and no puddle.",
  "the letters are half full: luminous green liquid stands in every letter up to half its height, with a tilted, moving surface and small bubbles; no puddle.",
  "every letter is full to the brim, the liquid bulges over the upper edges and the first thick tongue is just starting to run down from U and G; no puddle on the floor yet.",
  "far too much: thick green liquid pours down over all the letters and the floor is one rising, shining green flood that already stands a third of the way up the letters."]),
 "sleep": ("9:open_eye-1", [
  "the eye is closed: the upper and the lower lid meet in one curved line of dark lashes; both fingertips only rest on the lids. The words are in the same place.",
  "the fingertips have pulled the lids a third of the way open: a narrow slit of the pale violet eyeball shows; no iris, no pupil.",
  "the lids are as wide open as in image 1; the eyeball is empty: only pale violet with its fine veins, no iris, no pupil."]),
 "no_big": ("9:no-3", []),
 "one_more": ("one_more-1", [
  "all light is off: the words are unlit dark amber glass, the seven number tubes are dark with only thin grey wires; faint cold edges on the glass.",
  "the words are lit as in image 1, and the seven number tubes now show 9 0 0 0 0 0 0, glowing brighter than before."]),
 "million": ("million-1", [
  "there are no words: the sea of small golden lights runs unbroken over the whole plain to the horizon."]),
 "where": ("where_rich-1", ["the light is off: the letters are dark, glossy glass with thin violet edges, and the coloured light trails on the floor are not there."]),
 "not_here": ("where-1", [
  "the whole wall is evenly lit by the same warm light, without any circles: all the words on it can be seen at once in the same places: WHERE IS IT? at the top, NOT HERE, NOT THERE.",
  "the whole wall is in the dark: no circles of light; the words are only just visible as darker shapes on dark green."]),
 "like": ("like-1", [
  "there are no hands behind the glass: only the words and the soft pink and turquoise light.",
  "the hands are further back behind the frosted glass: two big, soft, blurred shadows of hands that are just coming towards us."]),
 # 158-170
 "watching": ("9:watching-1", [
  "the eye is shut: the lid with its lashes is down; there are no words at all, everything else is black.",
  "the eye is half open; there are no words at all, the rest of the frame is black.",
  "the eye is as wide open as in image 1, but there are no words at all: the rest of the frame is black."]),
 "funny": ("funny-1", ["the light is off: the curved band of letters is dark, only just visible by thin yellow edges; the floor is black."]),
 "laughing": ("laughing-1", ["there are no words and no light on the seats: only the rows of dark violet empty seats in the dim theatre."]),
 "talking": ("talking-1", [
  "the shadow animal has its mouth closed: a long closed snout; the real hand at the lower left has its fingers closed to fit; there are no words on the wall, only the orange light.",
  "the shadow animal has its mouth half open; the real hand fits; there are no words on the wall, only the orange light.",
  "the shadow animal has its mouth as wide open as in image 1; there are no words on the wall, only the orange light."]),
 "out": ("9:let_me_out-3", [
  "the pink rubber skin is still completely smooth and taut, with only the faintest soft shading where the letters will press; no hands.",
  "from behind, the first soft bumps press into the skin: the letters LET ME and UT can be guessed as low, blurred hills, and in the two corners fingertips just begin to show.",
  "letters and hands press much harder than in image 1: the skin is stretched thin and shiny over sharp letter edges and over every finger joint, with long tight folds between them, as if it will tear in the next instant.",
  "one instant later the whole skin has snapped back: letters and hands are only shallow, trembling dents, with round waves running outwards through the skin."]),
 "no_door": ("no_door-2", [
  "the light behind the letters and in the frame is off: the letters are dark blue, unlit shapes on a dark wall.",
  "the whole sign with its letters has swung open to the left like a door on its left edge, seen at a steep angle; behind it, lit by the same cold light, is nothing but a bare, closed concrete wall."]),
 # 170-184
 "too_loud": ("too_loud-1", ["the loudspeaker has thrown its cone towards us: the letters bulge out much further, are bigger and bent more strongly around the middle, with longer sides; the whole picture is a little blurred towards its edges by the vibration."]),
 "game_over": ("game_over-2", [
  "the word is whole: GAME OVER stands complete, built of its glowing cubes; no cube is missing, none is falling, none is in the foreground.",
  "the word is coming apart: the R and the E and half of the V have burst into dozens of glowing cubes that fly towards the camera, some of them very big and blurred in the foreground."]),
 "me_shadow": ("9:me_shadow-2", ["the light stands higher: the black shadow NOT ME on the wall is much shorter and smaller, just above the small white ME."]),
 "upside": ("upside-1", []),
 "gone": ("gone_sand-1", [
  "the word is whole: GONE stands complete in solid sandstone, sharp edges, no sand in the air.",
  "almost everything is gone: only the left half of the G still stands; the other letters are low stumps of sand from which long veils of glowing sand blow to the right."]),
 "loop": ("loop-2", ["the light is off: the tube is clear, dark glass with faint grey reflections; the floor is black."]),
 "lights_out": ("9:lights_out-2", ["just before: all lights are on, the letters LIGHTS OUT stand in blinding white light on white, with pale grey edges."]),
 "scream": ("scream-1", []),
 "fall": ("9:fall-1", []),
 "sink": ("sink_sea-3", [
  "the letters stand much higher out of the water: only their lowest quarter is under water.",
  "the letters have gone under completely: the whole word SINK is under water, seen through green water, with rows of bubbles rising from it; above the surface is only the yellow sky."]),
 "burnt": ("burnt_out-2", ["the filament has burnt out: the letters are thin, dark grey, broken wire, a little white smoke curls in the bulb; only a faint warm gleam on the glass."]),
 "who_am_i": ("who_am_i-2", ["the person is not there: between AM and the question mark is an empty place."]),
 "hold_on": ("hold_balloon-2", ["the string has slipped out of the hand: the hand reaches after it with stretched fingers, the end of the string and the balloon letters have risen a little towards the upper right."]),
 "let_go": ("let_go_rich-1", ["the pointed claws of the letters have let go: they have sprung back outwards, away from the middle, and leave a big empty dark space there."]),
 "lost": ("9:marbles-3", ["the head is whole: the upper part of the skull sits exactly on the head, without any gap."]),
 "echo": ("9:echo-3", ["there is no echo: only the flat pink letters ECHO on black, without any violet or blue copies behind them; the O is an open ring."]),
 "nobody": ("9:nobody-2", []),
 "stuck": ("stuck-1", ["the two white walls stand further apart: there is clear air on both sides of the letters, which are not squeezed yet and a little loosely stacked."]),
 "whos_there": ("9:whos_there-3", ["the door is shut: no light; the letters are only just visible as very dark violet shapes; where the door is, only a hair-thin pink line."]),
 "too_late": ("too_late-1", ["the last light is gone: deep blue-violet night, the letters are black against it, with one thin dark red line along the horizon."]),
 "record": ("round_record-1", []),
 "hush": ("hush-1", []),
 "snap": ("snap-1", ["the tube is whole: the N and the A are connected by one unbroken, softly curved glowing tube; nothing is broken."]),
 "blank": ("blank-2", []),
 "full_stop": ("full_stop-1", [
  "on the flat top edges of the letters, as if the two words were a shelf, stands a row of seven big glass number tubes like the ones in image 2 (nixie tubes: an upright cylinder of glass with a rounded dome on top and a low black base). They stand side by side, close together, all of the same size, seen exactly from the front, and the row is as wide as the two words together, from the left edge of the F to the right edge of the P; every tube is half as high again as the letters. They are switched off: smoked, almost black glass with a fine black wire mesh and dark wires inside, clear black shapes against the red disc, with a thin red edge of light.",
  "the same seven tubes in exactly the same places and sizes as in moment 2, now switched on: the glowing wires inside show the seven digits 9 0 0 0 0 0 0 in the amber-yellow light of image 2, thick and very bright, with a small warm glow inside the glass; behind the digits the glass stays dark, so that every digit can be read at once; a little amber light lies on the top edges of the letters.",
  "the same as moment 3, in exactly the same places and sizes, but the last tube on the right shows a 1 instead of the 0: the digits are 9 0 0 0 0 0 1."], {"but": " (except the huge red disc behind the letters: it is part of the scene and stays in every image exactly as it is in image 1)", "refs": ["../end-10/output-takes/one_more-1.png"], "takes": 3}),
 # 184-192
 "konets": ("konets-1", ["the light is off: black; the letters can only just be made out by thin turquoise edges."]),
 "museowo": ("museowo_sheet-2", ["the cloth has nothing behind it: it hangs in smooth, loose, empty folds; no letter shapes press through."]),
 "ting": ("ting_pool-2", []),
 "chukou": ("chukou-1", ["the sign is off: a dark box whose writing can only just be made out; the corridor is almost black, with one faint green gleam on the floor."]),
 "geuman": ("geuman-1", ["the light is off: the letter shapes are dark, clear glass with faint green edges."]),
 "wan": ("wan_sky-2", ["the sky is empty: only the deep blue gradient, no cloud."]),
 "kkeut": ("kkeut_cut-3", []),
 "jiuming": ("jiuming-2", ["the light is off: the letters are dark bronze shapes that can only just be made out; the floor is almost black."]),
 "kietakunai": ("kietakunai-1", ["the light is off: all the letters are dark red-violet glass with thin edges; the floor is almost black."]),
 "tasukete": ("tasukete_rich-2", ["there is no writing: only the deep blue space with its dark reflecting floor."]),
 "tomaranai": ("tomaranai_rich-1", ["the light is off: the letters are dark, clear glass with thin golden edges, the floor is black."]),
 "owari": ("owari_rich-1", ["there is no writing: only the empty background with its light."]),
 # the finger that will not press, and the R that screams
 "why_hand": ("output-moments/why_close-a0.png", [
  "there is no hand at all: the whole metal wall and all the letters that were behind it are there, complete, in the red light of the button.",
  "the finger touches the button: the whole hand has moved a finger's breadth further to the left, and the pad of the index finger is pressed flat against the curved edge of the glass, a little broader and squashed by the pressure, the nail paler at its tip; a small, soft reflection of the fingertip shows in the glass.",
  "the index finger is being drawn back from the button: the wrist, the back of the hand, the thumb and the other fingers stay in exactly the same place as in image 1; only the index finger is bent at both joints, its tip points down to the floor; there is a wide gap between the button and the hand.",
  "the index finger is curled back into the palm: the wrist, the back of the hand and the thumb stay in exactly the same place as in image 1; the hand is a loose, closed fist now, its knuckles towards the button, the thumb in front of the fingers; there is a wide gap between the button and the hand."],
  {"but": " (except the big round red button on the left, which is part of the scene and stays exactly as it is)", "takes": 2}),
 "scream_r": ("11:scream_throat-3", [
  "the R is silent: its hole is the small, narrow hole of an ordinary letter R, its strokes are broad and close together, the glass of the R fills the space where the throat was; the letters beside it stand upright and a little closer to it. No tunnel can be seen.",
  "the scream has just begun: the hole of the R is half as wide and half as high as in image 1, an upright oval with the first two rings of the tunnel in it.",
  "the scream at its loudest: the throat of the R has been torn open so wide that it is as high as the frame and takes up the middle third of it; the strokes of the R are stretched thin round it, and all the other letters lean and bend away from it towards the edges of the frame; deep in the throat the rings of light run into the black."], {"takes": 2}),
 "night": ("11:sky_cut-1", [
  "the words are not there at all, no trace of them: only the plain, dark night sky with its few stars, deep blue-black at the top, violet further down, with the same glowing magenta line along the horizon; where the letters were the sky simply goes on, evenly. The sea is dark and calm: it mirrors nothing but the violet and magenta of the lower sky in long, soft, thin pieces; there is no white light in it. The person is not there either, and there are no rings in the water."]),
 "night_pink": ("output-moments/night_why-a3.png", [
  "the words are not there at all, no trace of them: only the plain night sky with its few stars, black plum at the top, deep magenta-violet further down, with the same glowing hot pink line along the horizon; where the letters were the sky simply goes on, evenly. The sea is dark and calm: it mirrors nothing but the magenta of the lower sky in long, soft, thin pieces; there is no white light in it. The person is not there either, and there are no rings in the water."]),
}
DISC = """behind the hand there is now one flat red disc, exactly the disc of image 2: the same red, the same size (its diameter is 71 percent of the height of the frame) and exactly the same place (its centre at 49.6 percent of the width and 33 percent of the height, its top cut off by the frame).
The hand, the cuffs, the strings and the letters lie in front of the disc. In image 1 the black shadows of the hand cannot be told from the black background; now they are seen against the red, and they are drawn exactly the way image 2 draws them: a firm, solid black shadow all along the right-hand side and the underside of every finger and fingertip, so that each finger is a full, round finger and not a notched one; black under and behind every white cuff; black in the folds between the fingers; black under the wide cuff at the wrist; and the sleeve is solid black between its white stripes, with the disc seen only on the left and the right of the sleeve.
Flat red, flat black, flat light blue and white, nothing else: no outline round the disc, no glow, no gradient, no texture, no red spots between the lines of the hand."""
E = {  # one change to a drawing that is there
 **{f"{n}_sea": (p, "the person is not there: neither the figure nor its dark mirror image in the water below its feet, no trace of them. Where they were, the sky with the glowing line of the horizon simply goes on, and so does the water with all its light: the rings are complete, closed ellipses around an empty middle, as if an invisible foot stood there.", {"versions": 2}) for n, p in (("night", "output-moments/night-a0.png"), ("night_why", "output-moments/night_why-a3.png"))},
 "night_why": ("output-takes/sky_cut-1.png", """it is the next sentence, and the whole world has turned from blue to magenta.
The words: YOU CAN and STOP IT. are gone. Two new lines are cut through the night instead, in exactly the same way as in image 1: the same heavy, round, geometric capital letters with sharp corners, deep openings with sloping inner side walls, the same blazing light behind them. Line 1 reads WHY DON'T (with its apostrophe), line 2, much larger, reads YOU? Image 2 is the layout sheet: every letter stands exactly where its white letter stands there and is exactly as large. Take nothing else from image 2, not its rounded corners and not its flat look.
The point of the question mark is not an opening: it is the small red ball, exactly where the red disc is in image 2 and exactly as large, flat bright red. There is no other ball and no full stop anywhere.
The colours: the night sky is a deep, saturated magenta-violet now, almost black plum at the upper edge, glowing hot pink towards the horizon, and the horizon itself is one burning pink line; the same few stars. The side walls of the openings are deep ultramarine at the top and turn bright turquoise further in. The light behind them is the same ivory white as in image 1 and fills by far the largest part of every letter, so that the words can be read at one glance. The sea is nearly black plum and carries the light of the new words in long, broken, swaying pieces: ivory with edges of pink and magenta, and one short red streak under the red ball.
The person stands in exactly the same place, in the same size and posture, seen from behind, a black outline with pink light along the hair and the shoulders, and the same rings run through the water around the feet.""", {"refs": ["output-guides/why_layout.png"], "versions": 4}),
 **{f"puppet_disc{i}": (f"output-moments/puppet-a{i}.png", DISC, {"refs": ["../end-9/output-takes/puppet-1.png"], "versions": 3}) for i in (1, 2, 3)},
 "control_bare": ("output-plates/control_a/0.png", """the hand and the arm are gone, all of it: the fingers, the thumb, the back of the hand with its turquoise light, and the wrist at the right edge of the frame. What was behind them is there, as if they had never been in front of it: the whole foot of the big glowing L with its straight lower edge and its pointed end, the dark wall to the right of it, the metal table top with its golden light, and the whole big round black knob with its thin golden rim all the way round and its side. There is no red light and no red dot.""", {"versions": 3}),
 "page_bare": ("output-plates/page/1.png", """all the letters are gone: no I SAID, no THE END, no trace of them, no dent, no shadow. Where they were, the thick, creamy white paper simply goes on, with the same fine, soft grain, the same gentle waves and the same warm, low light from the upper left that makes every fibre stand out. One large, empty, beautiful sheet of paper that fills the whole frame up to all four edges, lit exactly as in image 1: bright in the same places, warm and shaded in the same places.""", {"versions": 2}),
 "page_hit1": ("output-plates/page/1.png", """THE END is gone without a trace: where it stood the thick creamy paper simply goes on, with its fine grain and its warm low light from the upper left. Only the small line I SAID at the top left is there, in exactly the same place and size as in image 1, and this is the very instant at which it has fallen from high above and struck the paper: the heavy black letters have sunk a little into the thick, soft paper, the paper is pressed down around them, smooth round waves run away from them over the whole sheet, like the rings in water after a stone, each crest catching the warm light and each trough in soft shade; a burst of fine paper dust and tiny loose fibres shoots out from under the letters in all directions and hangs in the air in the warm light. A razor-sharp high-speed photograph of an impact, clean and elegant, no dirt, no ink, no cracks.""", {"versions": 2}),
 "page_hit2": ("output-plates/page/1.png", """this is the very instant at which the huge black letters THE END have fallen from high above and struck the paper with enormous force. I SAID and THE END stand in exactly the same place and size as in image 1. The thick, soft paper gives way under THE END: it is pressed deep down around the letters, big smooth waves run away from them over the whole sheet in all directions, like the rings in water after a heavy stone, each crest catching the warm light and each trough in soft shade, strongest in the empty lower half of the picture; a burst of fine paper dust and tiny loose fibres shoots out from under the edges of the letters in all directions and hangs in the air in the warm light. A razor-sharp high-speed photograph of an impact, clean and elegant, no dirt, no ink, no cracks.""", {"versions": 2}),
 # the pictures that say what happens (guides: a frame of the film as it was, and the small line of the white wall laid flat)
 "why_close": ("output-guides/why_close.png", """the blurred hand is filmed in perfect focus now, and it is nearer to us: a real, slim, grown-up human hand, life-like down to the pores. It comes in from the right edge of the frame, IN FRONT of the metal wall and in front of the letters, and fills the right half of the picture. The index finger is stretched out to the left, straight towards the big red glass button; its tip stands a finger's breadth away from the edge of the glass, at half the height of the frame, and does not touch it yet. The other three fingers are loosely bent, the thumb lies under them, the wrist leaves the frame on the right.
Everything on the hand is pin-sharp: the fingernail, the wrinkles of the knuckles, the fine lines of the skin. The light on it: the red glow of the button lies strongly on the fingertip, the nail and the undersides of the fingers and gets weaker towards the wrist; from above a cold, pale blue light runs as a clear, bright edge along the top of the index finger, the back of the hand and the wrist; the rest of the hand lies in deep, soft shadow. A beautiful, calm, tense hand in an expensive film; nothing on it is wet, dirty or hurt.""", {"versions": 3, "takes": 2}),
 "answer_words": ("output-plates/answer/0.png", """the lid of the case has just fallen shut. The case stands in exactly the same place with its lid closed, a low, black box; no light comes out of it any more, and the round pool of light on the wall, the beams and the haze are gone. But the two words THE ANSWER go on burning by themselves: the same letters, in exactly the same place and size, are not dark any more, they are solid light, white-hot in the middle and golden yellow towards their edges, overbright like a furnace seen through a stencil; they throw a deep amber glow on the nearly black wall around them and long golden mirror images on the dark glossy floor, and their light lies as a thin golden edge on the top of the closed lid. The small line I GAVE YOU above stays black and can just be read against the amber glow. There is no red light and no red dot.""", {"versions": 3}),
 "nothing_line": ("output-guides/nothing_line.png", """it is in perfect focus and has real material now: the line I TRY TO SAY, the same letters in exactly the same place and size, stands a finger's breadth out of a smooth, matt white wall of fine plaster, letters and wall cast in one piece; seen exactly from the front. Every letter has a flat, pale front, clean, narrow bevelled edges, a thin warm-white gleam along its upper and right edges and a soft, blue-violet shadow that falls to the lower left. The wall has a very fine, even grain; the light on it, pale blue at the upper left, lilac in the middle, a breath of warm white at the upper right, stays as it is. Nothing else is on the wall.""", {"versions": 3}),
 "scream_throat": ("output-plates/scream/0.png", """the R, the third letter, screams. Its hole has been torn open into a gigantic, tall, oval black throat that reaches from just under the top of the letter almost down to the floor; the strokes of the R are stretched round it like the lips of a screaming mouth, and the letters beside it, C and E, are pushed aside and bent away from it, while S, A and M stand almost as before. In the throat you look down a deep tunnel: ring behind ring of the same hot pink and violet light, each smaller and darker than the one before, until it is black in the middle. Elegant, abstract, made of lettering and light only: no teeth, no tongue, no face. The word SCREAM can still be read at once. There is no red light and no red dot.""", {"versions": 3}),
}
if __name__ == "__main__":
    json.dump({**{k: {"from": P(a), "moments": m, **(x[0] if x else {})} for k, (a, m, *x) in M.items()}, **{k: {"from": a, "edit": m, **x} for k, (a, m, x) in E.items()}}, open(HERE / "moments.json", "w"), ensure_ascii=False, indent=1)
    print(len(M), "pictures,", sum(len(v[1]) + 1 for v in M.values()), "drawings")
