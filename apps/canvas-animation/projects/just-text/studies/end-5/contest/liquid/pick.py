"""Copy the chosen takes to output-designs and list their inks."""
import json, shutil
P, O, V, L, Y, W, C = "#FF1E8C", "#FF7A00", "#8A2BFF", "#C8FF00", "#FFE100", "#FFFFFF", "#00D5FF"
CHOSEN = {"please": ("please-3", P, 0), "please-sway": ("please-1", P, 0), "please-tight": ("please-2", P, 0), "drip": ("please-drip-2", P, 0), "somebody": ("somebody-1", O, 0), "help": ("help-2", W, 0),
          "help-fat": ("help-3", W, 0), "plug": ("pull-plug-3", Y, 1), "plug-one": ("pull-plug-1", Y, 1), "out": ("pull-out-3", V, 1), "out-lean": ("pull-out-2", V, 1), "cut": ("cut-power-2", L, 1),
          "cut-lean": ("cut-power-3", L, 1), "burn": ("burn-2", O, 0), "burn-wild": ("burn-1", O, 0),
          "break": ("break-screen-2", C, 1), "break-lean": ("break-screen-3", C, 1), "finished": ("finished-1", O, 1), "finished-soft": ("finished-3", O, 1), "gave": ("gave-1", P, 1),
          "answer": ("answer-1", W, 0), "answer-wing": ("answer-3", W, 0), "delete": ("delete-1", W, 0), "delete-soft": ("delete-3", W, 0),
          "rack": ("the-server-3", W, 1), "server": ("server-3", W, 0), "server-lean": ("server-1", W, 0), "everything": ("everything-1", L, 0), "everything-lean": ("everything-3", L, 0)}
if __name__ == "__main__":
    for name, (take, _, _) in CHOSEN.items():
        shutil.copy(f"output-takes/{take}.png", f"output-designs/{name}.png")
    json.dump({n: {"inks": [c], "sil": [0], "rows": bool(r)} for n, (_, c, r) in CHOSEN.items()}, open("inks.json", "w"), indent=1)
