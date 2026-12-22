"""Corpse Dragging: a shovelful of earth: particle particles\\cdr\\cdr_dirt.pe (text format, as cdr_pour_particle.py) and its sprite
textures\\cdr\\cdr_dirt.dds (one clod). Started at the blade with a speed, stopped after 0.2 s by cdr_bury.script.

Run:  python cdr_dirt_particle.py
"""
import os
import subprocess

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GD = os.path.join(os.path.dirname(HERE), "src", "gamedata")
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEXCONV = os.path.join(WS, "tools", "texmerge", "third_party", "atak", "bin", "texconv.exe")
OUT = os.path.join(WS, "reports", "cdr-dirt")

RATE = 420              # clods per second: ~90 in one throw
AGE = 0.75              # s
SIZE = (0.018, 0.018, 0.018), (0.065, 0.065, 0.065)     # m
COLOR = (0.20, 0.145, 0.10), (0.34, 0.26, 0.19)
ALPHA = 1.0
SPREAD = 0.55           # m/s, random speed in every direction


def vec(*v):
    return ", ".join("%g" % x for x in v)


def domain(sect, n, kind, *v):
    v = [x if isinstance(x, tuple) else (x, x, x) for x in v] + [(0, 0, 0)] * (3 - len(v))
    return ["[domain_%s_%04d]" % (sect, n), "type = %d" % kind] + ["v%d = %s" % (i, vec(*x)) for i, x in enumerate(v)] + [""]


def action(n, kind, name, keys):
    return ["[action_%04d]" % n, "action_type = %d" % kind, "version = 1", "action_name = %s" % name, "flags = 1"] + keys + [""]


def effect():
    point, sphere = 0, 5
    t = ["; Corpse Dragging by Expand - a shovelful of earth (tools\\cdr_dirt_particle.py)", "[_effect]", "version = 1",
         "max_particles = 160", "flags = 1", "action_count = 4", "",
         "[sprite]", "shader = particles\\blend", "texture = cdr\\cdr_dirt", ""]
    s = "action_0000"
    # floats: Age Sigma, Color\Alpha, Parent Motion, Rate, Starting Age; bools: Allow Rotate, Single Size
    t += action(0, 21, "Source", ["flt_0000 = 0.02", "flt_0001 = %g" % ALPHA, "flt_0002 = 1", "flt_0003 = %g" % RATE, "flt_0004 = 0",
                                  "bool_0000 = off", "bool_0001 = on"])
    t += domain(s, 0, 1, *COLOR) + domain(s, 1, sphere, 0, (0.09, 0, 0)) + domain(s, 2, point, 0)
    t += domain(s, 3, 1, *SIZE) + domain(s, 4, sphere, 0, (SPREAD, 0, 0))
    t += action(1, 10, "KillOld", ["flt_0000 = %g" % AGE, "bool_0000 = off"])
    t += action(2, 8, "Gravity", ["vec_0000 = 0, -9.8, 0", "bool_0000 = off"])
    t += action(3, 12, "Move", [])
    return "\r\n".join(t)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(GD, "particles", "cdr"), exist_ok=True)
    with open(os.path.join(GD, "particles", "cdr", "cdr_dirt.pe"), "w", newline="", encoding="ascii") as f:
        f.write(effect())
    rng = np.random.default_rng(5)
    y, x = np.mgrid[0:64, 0:64] / 31.5 - 1
    ang, rad = np.arctan2(y, x), np.hypot(x, y)
    edge = 0.66 + sum(rng.uniform(0.03, 0.09) * np.sin(k * ang + rng.uniform(0, 6.3)) for k in (2, 3, 5, 8))
    a = np.clip((edge - rad) * 9, 0, 1)
    grain = np.asarray(Image.fromarray((rng.random((16, 16)) * 255).astype(np.uint8)).resize((64, 64), Image.BICUBIC)) / 255.0
    light = np.clip(0.55 + 0.45 * grain - 0.25 * y, 0, 1)
    img = np.dstack([light] * 3 + [a])
    png = os.path.join(OUT, "cdr_dirt.png")
    Image.fromarray((img * 255 + 0.5).astype(np.uint8)).save(png)
    subprocess.run([TEXCONV, "-nologo", "-y", "-f", "BC3_UNORM", "-m", "0", "-o", os.path.join(GD, "textures", "cdr"), png], check=True)


main()
