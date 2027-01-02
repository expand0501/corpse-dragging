"""Corpse Dragging: upright flame tongues on a burning body, those of Gasoline Trails (its tools\\gt_flames.py makes the picture).
cdr_body_fire = glow + the round flames of cdr_flame_particle.py + tongues between them, a few of them blue and low (Expand, 2027-01-02).
Local z is up (cdr_burn turns the effect), a tongue stands along its way.

Run:  python cdr_tongue_particle.py   after gt_flames.py   -> src\\gamedata: particles\\cdr\\cdr_tongue*.pe, cdr_body_fire*.pg, textures\\cdr\\cdr_tongue*.dds
"""
import os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GD = os.path.join(ROOT, "src", "gamedata")
P = os.path.join(GD, "particles", "cdr")
TEX = os.path.join(os.path.dirname(ROOT), "gasoline-trails", "src", "gamedata", "textures", "gt")
N, ROW = 64, 16                          # pictures in the texture, in a row
FLAGS = 1 | 1 << 10 | 1 << 11 | 1 << 12 | 1 << 15   # sprite, framed, animated, random frame, along its way
SIZES = {"": 1.0, "_s": 0.8, "_l": 1.6}  # as cdr_flame_particle.py
# one of about 13 places on a body: tongues at most, a second, seconds each lives, half side of their square (m), width and height (m)
TONGUES = {
    "cdr_tongue": dict(tex="cdr_tongue", most=9, rate=7, life=1.0, wide=0.18, size=(0.36, 0.72)),
    "cdr_tongue_blue": dict(tex="cdr_tongue_blue", most=4, rate=3, life=0.7, wide=0.22, size=(0.24, 0.30)),
}
LIGHT = 0.65                             # how bright a tongue is: in full they add up to a white lump over the chest (game run 2027-01-02)
PARTS = ("cdr_body_glow", "cdr_body_burn", "cdr_tongue_blue", "cdr_tongue")


def v(*a): return ", ".join("%.4f" % x for x in a)


def write(name, text):
    open(os.path.join(P, name), "w", encoding="ascii", newline="").write(text.replace("\n", "\r\n"))


def action(i, name, kind, rows, domains=()):
    t = "\n[action_%04d]\naction_name = %s\naction_type = %d\nflags = 1\nversion = 1\n%s\n" % (i, name, kind, "\n".join("%s = %s" % r for r in rows))
    for k, (kind, a, b) in enumerate(domains):
        t += "\n[domain_action_%04d_%04d]\ntype = %d\nv0 = %s\nv1 = %s\nv2 = 0, 0, 0\n" % (i, k, kind, v(*a), v(*b))
    return t


POINT, LINE, BOX = 0, 1, 4
O = (0, 0, 0)
for sfx, k in SIZES.items():
    for name, d in TONGUES.items():
        (w, h), b = (k * x for x in d["size"]), k * d["wide"]
        write(name + sfx + ".pe", "; Corpse Dragging by Expand - flame tongues on a burning body (tools\\cdr_tongue_particle.py)\n[_effect]\nversion = 1\nmax_particles = %d\nflags = %d\naction_count = 5\n"
              "\n[sprite]\nshader = cdr_flame\ntexture = cdr\\%s\n\n[frame]\ntex_size = %s\nreserved = 0, 0\ndim_x = %d\nframe_count = %d\nspeed = 30\n\n[align_to_path]\ndefault_rotation = -1.5708, 0, 0\n"
              % (d["most"], FLAGS, d["tex"], v(1 / ROW, ROW / N), ROW, N)
              + action(0, "killold", 10, [("flt_0000", d["life"]), ("bool_0000", "off")])
              + action(1, "source", 21, [("flt_0000", 0), ("flt_0001", 1), ("flt_0002", 0), ("flt_0003", d["rate"]), ("flt_0004", 0), ("bool_0000", "on"), ("bool_0001", "off")],
                       ((LINE, tuple(LIGHT * x for x in (1, 0.82, 0.68)), (LIGHT,) * 3), (BOX, (-b, -b, 0.12 * h), (b, b, 0.30 * h)), (POINT, O, O), (LINE, (0.45 * w, 0.40 * h, 0), (0.75 * w, 0.68 * h, 0)),
                        (LINE, (0, 0, 0.13 * h), (0, 0, 0.21 * h))))
              + action(2, "targetcolor", 23, [("flt_0000", 0), ("flt_0001", 6), ("flt_0002", 0.5), ("flt_0003", 1), ("vec_0000", v(1, 0.6, 0.4))])
              + action(3, "move", 12, [])
              + action(4, "targetsize", 24, [("vec_0000", v(w, h, 1)), ("vec_0001", v(2.6, 2.6, 0.001))]))
    write("cdr_body_fire" + sfx + ".pg", "; Corpse Dragging by Expand - one flame on a bone of a burning body (tools\\cdr_tongue_particle.py)\n[_group]\nversion = 3\nflags = 0\neffects_count = %d\ntimelimit = 0\n" % len(PARTS)
          + "".join("\n[effect_%04d]\neffect_name = cdr\\%s%s\non_play_child =\non_birth_child =\non_death_child =\ntime0 = 0\ntime1 = 0\nflags = 5\n" % (i, p, sfx) for i, p in enumerate(PARTS)))
for n in ("tongue", "tongue_blue"):
    shutil.copy(os.path.join(TEX, "gt_%s.dds" % n), os.path.join(GD, "textures", "cdr", "cdr_%s.dds" % n))
print("ok")
