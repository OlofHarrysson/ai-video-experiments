"""Beats 56 to 88: I CAN'T STOP, SOMEONE TAKE THE WORDS OUT OF ME, SOMEONE / ANYONE / NO ONE."""
from engine import *
from rooms import Room


class CantStop(Room): at, scene = (56, 8), "stop8"
class Ribbon(Room): at, scene = (64, 12), "ribbon"


class Crowd(Room):
    """SOMEONE, ANYONE, NO ONE. The letters are the lamps of a concert and the dot is a ball that the hands throw up at them, one throw per drum; with the last drum all the light goes out while the ball is at its top, it falls, and there is NO on the first of the lonely notes, ONE on the second, and nobody in front of it."""
    at, scene = (76, 12), "crowd"
    def grade(s, x, i): return x * (i < 124)  # silence is black


LIST_B = [CantStop, Ribbon, Crowd]
