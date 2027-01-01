"""VOID in two beats: the O falls shut over everything, then V, I and D with the next quarters of the beat, and there stands the whole word. With the second drum the O swallows half of it, half a beat later the rest, and only the dot is left. The room is the one of end-10/room/s_void.py."""
import importlib.util, math
from pathlib import Path
sp=importlib.util.spec_from_file_location("void",Path(__file__).resolve().parents[2]/"end-10/room/s_void.py"); V=importlib.util.module_from_spec(sp); sp.loader.exec_module(V)
BLUR=.5; build=V.build; beat=lambda f: (f+.5+.088)/10.6667               # frame 0 is frame 1930, beat 180 is at 1929.912
IN=[.25,.5,.75]; GULP=[(1.,.40),(1.5,.60)]                                # the beats on which V, I, D are there; how much of the way the O grows with each gulp
def act(R,f):
    b=max(0,beat(f)); pull=sum(w*(1-(1-min(1,max(0,(b-at+.12)/.30)))**3) for at,w in GULP); beats=[0.]+IN+[at for at,_ in GULP]; kick=sum((1. if at in (0.,1.,1.5) else .5)*math.exp(-(b-at)/.15) for at in beats if b>=at)
    for (ob,x,y),at in zip(R.l,IN):
        u=(b-at+.14)/.14; q=1+2.2*max(0,1-u)**1.5-.10*(math.exp(-(u-1)/.5)*math.sin((u-1)*5) if u>1 else 0); ob.hide_render=u<0; ob.location=(x*(1-pull),2.2*pull-(q-1)*1.5,y); ob.scale=(q*(1-.97*pull),q*(1-.8*pull),1)
    grow=1+3.1*math.exp(-b/.058)*(b<.7)+2.6*pull; R.o.scale=(grow,.55*grow,grow); R.o.hide_render=False
    R.dot.location=(0,-1.55*grow-.1,0); R.dot.scale=(1+.25*math.exp(-(b-1.5)/.12)*(b>=1.5),)*3; R.dot.hide_render=False
    R.f.node_tree.nodes["lamp"].inputs[1].default_value=1.0+.75*kick; g=1-.1*kick; R.f.node_tree.nodes["size"].inputs["Scale"].default_value=(g/12.5,g/7.4,1)
    s=.05*kick; R.aim((.6-.6*pull+s*math.sin(f*2.3),-16.9+.7*pull+.9*kick*(b>=1),s*math.cos(f*2.9)),(.6-.6*pull+s*math.sin(f*2.3),0,s*math.cos(f*2.9)))
