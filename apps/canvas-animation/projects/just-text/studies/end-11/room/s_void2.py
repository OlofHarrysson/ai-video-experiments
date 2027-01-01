"""VOID in two beats: the O falls shut over everything, and there stands the whole word; not a thing moves until the next drum, then the O swallows the rest and only the dot is left. The room is the one of end-10/room/s_void.py."""
import importlib.util, math
from pathlib import Path
sp=importlib.util.spec_from_file_location("void",Path(__file__).resolve().parents[2]/"end-10/room/s_void.py"); V=importlib.util.module_from_spec(sp); sp.loader.exec_module(V)
BLUR=.5; build=V.build; IN=[.6,1.7,2.8]; PULL=10.3                       # frames in which V, I, D are there; when the O begins to grow
def act(R,f):
    pull=V.ease((f-PULL)/8.6)**1.6; kick=math.exp(-max(f,0)/2.)+.8*math.exp(-max(f-PULL,0)/2.)*(f>=PULL-.5); k=lambda u: 1+1.5*math.exp(-max(u,0)/.9)*math.cos(max(u,0)*.9)*(u<7)
    for (ob,x,y),a in zip(R.l,IN):
        q=k(f-a) if f>=a-.5 else 1; ob.hide_render=f<a-.5; ob.location=(x*(1-pull),2.2*pull-(q-1)*1.5,y); ob.scale=(q*(1-.97*pull),q*(1-.8*pull),1)
    grow=1+3.1*math.exp(-f/.62)*(f<7)+2.6*pull; R.o.scale=(grow,.55*grow,grow); R.o.hide_render=False
    R.dot.location=(0,-1.55*grow-.1,0); R.dot.scale=(1,)*3; R.dot.hide_render=False
    R.f.node_tree.nodes["lamp"].inputs[1].default_value=1.0+.55*kick; g=1-.1*kick; R.f.node_tree.nodes["size"].inputs["Scale"].default_value=(g/12.5,g/7.4,1)
    R.aim((.6-.6*pull,-16.9+.7*pull,0),(.6-.6*pull,0,0))
