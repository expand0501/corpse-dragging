import sys,os,json
sys.path.insert(0,r"F:\Claude Code\mods\corpse-dragging\tools")
from cdr_rig import *
stand_feet()
json.dump(dict(H={n:list(HEAD[n]) for n in HEAD if any(k in n for k in("pelvis","spine","clav","upperarm","neck"))},hip=list(FEET["hips"][0].translation),q=[list(r) for r in FEET["hips"][1]]),open(sys.argv[-1],"w"))
print({n:tuple(round(c,2) for c in HEAD[n]) for n in HEAD if "spine" in n or "clav" in n})
