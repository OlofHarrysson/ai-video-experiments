import json
W="#FFFFFF";B="#38B6FF"
d={k:{"inks":[W,B],"sil":[0,1],"rows":True} for k in "im in clock locked padlock control".split()}
for k in "op tight tightb".split(): d[k]={"inks":[W],"sil":[0],"rows":True}
d["bars"]={"inks":[W],"sil":[0],"rows":False,"border":5}
for k in "could dont this you younear whos whosb why stopit".split(): d[k]={"inks":[W],"sil":[0],"rows":False}
d["op"]["smooth"]=1.5
json.dump(d,open("inks.json","w"),indent=1)
