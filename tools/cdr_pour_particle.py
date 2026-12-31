"""Corpse Dragging: the fuel stream from the jerry can: particle particles\\cdr\\cdr_pour.pe (text format, read by the modded exes,
PSLibrary.cpp) and its sprite textures\\cdr\\cdr_pour.dds (a soft drop). Played and moved by cdr_fuel.script.
cdr_pour_hand.pe: the same stream seen from the eyes of the player who pours: thin, its drops drawn out along their way.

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
HAND_RATE, HAND_SIZE, HAND_SPREAD, HAND_ALPHA = 320, 0.017, 0.012, 0.85
HAND_COLOR = (0.66, 0.55, 0.30)     # lighter than cdr_pour: it has to stand out against clothes in the shade (Expand's picture 2026-12-31)
FLAME_SIZE, FLAME_AGE, FLAME_RATE, FLAME_ALPHA = 0.055, 0.025, 300, 0.5   # cdr_match_hand.pe: the match's flame as a square that faces the player; the model's own
                        # flame is two crossed planes and vanishes when seen along the match, just as it falls. Many short-lived ones: fewer than one a frame
                        # flickers, longer-lived ones trail behind the match as separate flames (runs 20261231-152158, -152839)
EMBER_SIZE, EMBER_COLOR, EMBER_ALPHA = 0.035, (1, 0.35, 0.08), 0.9    # cdr_butt.pe: the glowing cigarette on its way to the body
HAND_AGE = 0.28         # s, about 0.4 m: drawn in the narrow view of the hands (set_hud_mode) the stream meets the body on the screen there;
                        # older drops came out again below it, at the lower edge of the picture (run 20261231-013029)
HAND_STRETCH = 0.009    # s: a drop is as long as the way it falls in twice this time, so there are no gaps down to 60 frames per second
SPREAD = 0.06           # m/s, random sideways speed; the stream's own speed comes from the script (parent motion)


def vec(*v):
    return ", ".join("%g" % x for x in v)


def domain(sect, n, kind, *v):
    v = [x if isinstance(x, tuple) else (x, x, x) for x in v] + [(0, 0, 0)] * (3 - len(v))
    return ["[domain_%s_%04d]" % (sect, n), "type = %d" % kind] + ["v%d = %s" % (i, vec(*x)) for i, x in enumerate(v)] + [""]


def action(n, kind, name, keys):
    return ["[action_%04d]" % n, "action_type = %d" % kind, "version = 1", "action_name = %s" % name, "flags = 1"] + keys + [""]


def effect(rate, size, spread, age, alpha, stretch=0, color=COLOR):
    point, sphere = 0, 5
    t = ["; Corpse Dragging by Expand - fuel stream (tools\\cdr_pour_particle.py)", "[_effect]", "version = 1",
         "max_particles = %d" % (rate * age * 1.3), "flags = %d" % (1 + (1 << 15) + (1 << 18) if stretch else 1), "action_count = 4", "",
         "[sprite]", "shader = particles\\blend", "texture = cdr\\cdr_pour", ""]
    if stretch: t += ["[align_to_path]", "default_rotation = 0, 0, 0", "", "[velocity_scale]", "value = 0, %g, 0" % stretch, ""]
    s = "action_0000"
    # floats: Age Sigma, Color\Alpha, Parent Motion, Rate, Starting Age; bools: Allow Rotate, Single Size
    t += action(0, 21, "Source", ["flt_0000 = 0.02", "flt_0001 = %g" % alpha, "flt_0002 = 1", "flt_0003 = %g" % rate, "flt_0004 = 0",
                                  "bool_0000 = off", "bool_0001 = on"])
    t += domain(s, 0, point, color) + domain(s, 1, sphere, 0, (0.006, 0, 0)) + domain(s, 2, point, 0)
    t += domain(s, 3, point, size) + domain(s, 4, sphere, 0, (spread, 0, 0))
    t += action(1, 10, "KillOld", ["flt_0000 = %g" % age, "bool_0000 = off"])
    t += action(2, 8, "Gravity", ["vec_0000 = 0, -9.8, 0", "bool_0000 = off"])
    t += action(3, 12, "Move", [])
    return "\r\n".join(t)


def flame():
    t = effect(FLAME_RATE, FLAME_SIZE, 0, FLAME_AGE, FLAME_ALPHA, color=(1, 0.8, 0.5)).replace("particles\\blend", "particles\\alpha_add").replace("texture = cdr\\cdr_pour", "texture = cdr\\cdr_match_flame1")
    t = t.replace("fuel stream (", "flame of the falling match (").replace("vec_0000 = 0, -9.8, 0", "vec_0000 = 0, 0, 0").replace("flt_0000 = 0.02\r\n", "flt_0000 = 0.001\r\n")
    return t


def ember():
    t = effect(FLAME_RATE, EMBER_SIZE, 0, FLAME_AGE, EMBER_ALPHA, color=EMBER_COLOR).replace("particles\\blend", "particles\\alpha_add").replace("texture = cdr\\cdr_pour", "texture = cdr\\cdr_flame_glow")
    return t.replace("fuel stream (", "glow of the dropped cigarette (").replace("vec_0000 = 0, -9.8, 0", "vec_0000 = 0, 0, 0").replace("flt_0000 = 0.02\r\n", "flt_0000 = 0.001\r\n")


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(GD, "particles", "cdr"), exist_ok=True)
    for name, text in (("cdr_pour", effect(RATE, SIZE, SPREAD, AGE, ALPHA)), ("cdr_pour_hand", effect(HAND_RATE, HAND_SIZE, HAND_SPREAD, HAND_AGE, HAND_ALPHA, HAND_STRETCH, HAND_COLOR)),
                       ("cdr_match_hand", flame()), ("cdr_butt", ember())):
        with open(os.path.join(GD, "particles", "cdr", name + ".pe"), "w", newline="", encoding="ascii") as f:
            f.write(text)
    y, x = np.mgrid[0:64, 0:64] / 31.5 - 1
    a = np.clip((1 - np.sqrt(x * x + y * y)) * 2.2, 0, 1)
    light = 0.75 + 0.25 * np.clip(1 - np.hypot(x + 0.3, y + 0.35) * 1.6, 0, 1)
    img = np.dstack([light] * 3 + [a])
    png = os.path.join(OUT, "cdr_pour.png")
    Image.fromarray((img * 255 + 0.5).astype(np.uint8)).save(png)
    subprocess.run([TEXCONV, "-nologo", "-y", "-f", "BC3_UNORM", "-m", "0", "-o", os.path.join(GD, "textures", "cdr"), png], check=True)


main()
