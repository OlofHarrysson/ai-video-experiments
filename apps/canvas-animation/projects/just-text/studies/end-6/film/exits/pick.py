"""Take the chosen drawings and say which inks they have, then: uv run --script ../../../../tools/prep.py output-designs output-shapes"""
import json, shutil
W, R = "#FFFFFF", "#FF2A1F"
PICK = dict(exit=2, quit=3, cancels=3, undo=1, halt=2, esc=2, abort=3, closes=2, ctrlc=2, logout=1, off=1, shut=2, stop=1, stopmad=3)
PICK["breaks"] = 1
PICK["halt2"] = 4
for n, k in PICK.items():
    shutil.copy(f"output-takes/{n}-{k}.png", f"output-designs/{n}.png")
inks = {n: {"inks": [W], "sil": [0], "rows": n in ("exit", "quit", "cancels", "undo")} if n in ("exit", "cancels", "esc", "breaks", "shut", "stop", "halt2") else {"inks": [W, R], "sil": [0, 1]} for n in PICK}
inks["ff"] = {"source": "off", "inks": [W, R], "sil": [1]}
inks["stopmad"]["close"] = 14
json.dump(inks, open("inks.json", "w"), indent=1)
