"""Corpse Dragging: the fuel stream from the jerry can: particle particles\\cdr\\cdr_pour.pe (text format, read by the modded exes,
PSLibrary.cpp) and its sprite textures\\cdr\\cdr_pour.dds (a soft drop). Played and moved by cdr_fuel.script.

Run:  python cdr_pour_particle.py
Keys of an action are numbered in the alphabetical order of their engine names (ParticleEffectActions.cpp, std::map).
"""
import os
import subprocess

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GD = os.path.join(os.path.dirname(HERE), "src", "gamedata")
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEXCONV = os.path.join(WS, "tools", "texmerge", "third_party", "atak", "bin", "texconv.exe")
OUT = os.path.join(WS, "reports", "cdr-pour")

RATE = 170              # drops per second: ~2 cm apart at the speed they hit the ground
AGE = 0.46              # s, about the fall from the spout to the ground
SIZE = 0.028            # m
COLOR = (0.42, 0.36, 0.22)
ALPHA = 0.55
SPREAD = 0.06           # m/s, random sideways speed; the stream's own speed comes from the script (parent motion)


def vec(*v):
    return ", ".join("%g" % x for x in v)


def domain(sect, n, kind, *v):
    v = [x if isinstance(x, tuple) else (x, x, x) for x in v] + [(0, 0, 0)] * (3 - len(v))
    return ["[domain_%s_%04d]" % (sect, n), "type = %d" % kind] + ["v%d = %s" % (i, vec(*x)) for i, x in enumerate(v)] + [""]


def action(n, kind, name, keys):
    return ["[action_%04d]" % n, "action_type = %d" % kind, "version = 1", "action_name = %s" % name, "flags = 1"] + keys + [""]


def effect():
    point, sphere = 0, 5
    t = ["; Corpse Dragging by Expand - fuel stream (tools\\cdr_pour_particle.py)", "[_effect]", "version = 1",
         "max_particles = %d" % (RATE * AGE * 1.3), "flags = 1", "action_count = 4", "",
         "[sprite]", "shader = particles\\blend", "texture = cdr\\cdr_pour", ""]
    s = "action_0000"
    # floats: Age Sigma, Color\Alpha, Parent Motion, Rate, Starting Age; bools: Allow Rotate, Single Size
    t += action(0, 21, "Source", ["flt_0000 = 0.02", "flt_0001 = %g" % ALPHA, "flt_0002 = 1", "flt_0003 = %g" % RATE, "flt_0004 = 0",
                                  "bool_0000 = off", "bool_0001 = on"])
    t += domain(s, 0, point, COLOR) + domain(s, 1, sphere, 0, (0.006, 0, 0)) + domain(s, 2, point, 0)
    t += domain(s, 3, point, SIZE) + domain(s, 4, sphere, 0, (SPREAD, 0, 0))
    t += action(1, 10, "KillOld", ["flt_0000 = %g" % AGE, "bool_0000 = off"])
    t += action(2, 8, "Gravity", ["vec_0000 = 0, -9.8, 0", "bool_0000 = off"])
    t += action(3, 12, "Move", [])
    return "\r\n".join(t)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(GD, "particles", "cdr"), exist_ok=True)
    with open(os.path.join(GD, "particles", "cdr", "cdr_pour.pe"), "w", newline="", encoding="ascii") as f:
        f.write(effect())
    y, x = np.mgrid[0:64, 0:64] / 31.5 - 1
    a = np.clip((1 - np.sqrt(x * x + y * y)) * 2.2, 0, 1)
    light = 0.75 + 0.25 * np.clip(1 - np.hypot(x + 0.3, y + 0.35) * 1.6, 0, 1)
    img = np.dstack([light] * 3 + [a])
    png = os.path.join(OUT, "cdr_pour.png")
    Image.fromarray((img * 255 + 0.5).astype(np.uint8)).save(png)
    subprocess.run([TEXCONV, "-nologo", "-y", "-f", "BC3_UNORM", "-m", "0", "-o", os.path.join(GD, "textures", "cdr"), png], check=True)


main()
