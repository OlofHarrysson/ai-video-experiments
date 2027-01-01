"""The film in order. Every shot knows the one before it, because it takes the ball over from there."""
import cv2
import numpy as np

import engine as E
from engine import END11, Fixed, Shot
from a import *
from b import *
from c import *
from d import *
from e import *
from rooms import Room


class Typed(Shot):
    """The typed scenes of version 3, picture by picture; the ball is where its last picture has it."""
    part, last = 0, (1010, 540, 890)
    def raw(s, i, n):
        f = sorted((END11 / "output-typed" / str(s.part)).glob("*.png")); im = cv2.imread(str(f[min(i, len(f) - 1)]))[..., ::-1]
        return im if im.shape[1] == E.W else cv2.resize(im, (E.W, E.H), interpolation=cv2.INTER_AREA if im.shape[1] > E.W else cv2.INTER_CUBIC)
    def seen(s, b): return s.last


class Typed0(Typed):
    """Starts with the song, ten frames before the first drum."""
    at, part = (-.929, 16.929), 0
    def raw(s, i, n): return super().raw(max(0, i - 1), n)


class Typed48(Typed): at, part, last = (48, 8), 48, (391, -40, 22)  # it falls out at the bottom and comes in again from above


class Typed88(Typed):
    """Starts with the voice. Its pictures were made for a start at 84: the two lines come three beats later than there, the end, where the dot runs off to the synth, stays in its place."""
    at, part, last = (88, 16), 84, (-40, 503, 22)  # it runs out on the right and comes in again from the left
    def raw(s, i, n): return super().raw(i + 11 if i < 117 else i + 43, n)


class Typed192(Typed): at, part = (192, 20.4), 192


class Train(Room):
    """THAT WAS GOODBYE. A night train with words for windows; its tail lamp is the full stop."""
    at, scene = (19, 3), "train"
    def take(s, i): return i if i < 12 else i - 3 * min(1, (i - 12) / 10)
    def grade(s, x, i): m = x.max(2, keepdims=True); return x * (1 + .9 * np.clip((m - .25) / .8, 0, 1) * (x[..., 1:2] > .2 * x[..., :1]))


class Halt(Room):
    """The braking at the end of an empty road."""
    at, scene = (41, 1), "halt1"


ORDER = [Typed0, No, Page, Train, Talking, Quiet, Nothing, Prism, Exit, Quit, Cancel, Undo, Halt, Esc, Abort, Close, Ctrl, LogOut, Break, Off, ShutDown, Stop, Typed48, *LIST_B, Typed88, *LIST_C, *LIST_D, *LIST_E, Typed192]
LIST, before = [], Fixed(1010, 540, 890)
for c in ORDER:
    LIST.append(c(before)); before = LIST[-1]
