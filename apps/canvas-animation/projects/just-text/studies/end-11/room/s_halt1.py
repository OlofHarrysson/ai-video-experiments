"""HALT in one beat: the same road (see end-10/room/s_halt.py), two and a half times as fast, with the blur of that speed."""
import importlib.util
from pathlib import Path
sp=importlib.util.spec_from_file_location("halt",Path(__file__).resolve().parents[2]/"end-10/room/s_halt.py"); H=importlib.util.module_from_spec(sp); sp.loader.exec_module(H)
BLUR=.5; build=H.build
T=[7,11,15,18.6,22,25.2,28.2,31,33.2,35.4,37.4,39.6,42]
def act(R,f): i=min(int(f),len(T)-2); H.act(R,T[i]+(T[i+1]-T[i])*(f-i))
