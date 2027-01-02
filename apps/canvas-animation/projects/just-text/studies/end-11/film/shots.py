"""The film in order. Every shot knows the one before it, because it takes the ball over from there."""
import cv2
import numpy as np

import engine as E
from engine import END11, Fixed, Shot, dusk
from a import *
from b import *
from c import *
from d import *
from e import *
from rooms import Room
from written import Calm, Ending, Opening, Still


class Train(Room):
    """THAT WAS GOODBYE. A night train with words for windows; its tail lamp is the full stop."""
    at, scene = (19, 3), "train"
    def take(s, i): return {5: 4, 6: 5, 7: 6}.get(i, i)  # it stands a little longer on the first drum, and moves on only just before the second
    def grade(s, x, i): m = x.max(2, keepdims=True); return dusk(x * (1 + .9 * np.clip((m - .25) / .8, 0, 1) * (x[..., 1:2] > .2 * x[..., :1])), (.03, .14, 1.), .24, .002, .9)


class Halt(Room):
    """The braking at the end of an empty road."""
    at, scene = (41, 1), "halt1"


ORDER = [Opening, No, Page, Train, Talking, Quiet, Nothing, Prism, Exit, Quit, Cancel, Undo, Halt, Esc, Abort, Close, Ctrl, LogOut, Break, Off, ShutDown, Stop, Still, *LIST_B, Calm, *LIST_C, *LIST_D, *LIST_E, Ending]
LIST, before = [], Fixed(1010, 540, 890)
for c in ORDER:
    LIST.append(c(before)); before = LIST[-1]
