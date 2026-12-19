"""Corpse Dragging: the flames of a burning body as default GAMMA has them, copied under our own names.
Reads damage_fx\\effects\\body_burn_01 and body_glow (the effects of damage_fx\\burn_creatures00) from GAMMA's particle library
(particles.xr of "76- Boomsticks and Sharpsticks"; read only) and writes them as text effects to src\\gamedata\\particles\\cdr:
cdr_body_burn.pe, cdr_body_glow.pe. Own names, because Particles Cinematic VFX replaces the effects with the original ones.
cdr_body_fire.pg (cdr_smoke_particle.py) plays both without a time limit. They use vanilla textures, none is shipped.

Run:  python cdr_body_fire_particle.py <particles.xr>
"""
import os
import struct
import sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "gamedata", "particles", "cdr")
EFFECTS = {"damage_fx\\effects\\body_burn_01": "cdr_body_burn", "damage_fx\\effects\\body_glow": "cdr_body_glow"}
# action type -> number of floats, vectors, domains, bools (ParticleEffectActions.cpp)
LAYOUT = {8: (0, 1, 0, 1), 10: (1, 0, 0, 1), 12: (0, 0, 0, 0), 21: (5, 0, 5, 2), 23: (4, 1, 0, 0), 24: (0, 2, 0, 0), 25: (1, 1, 0, 0)}


def chunks(b):
    o = 0
    while o + 8 <= len(b):
        t, n = struct.unpack_from("<II", b, o)
        yield t, b[o + 8:o + 8 + n]
        o += 8 + n


class Reader:
    def __init__(self, b):
        self.b, self.o = b, 0

    def get(self, fmt):
        v = struct.unpack_from("<" + fmt, self.b, self.o)
        self.o += struct.calcsize("<" + fmt)
        return v if len(v) > 1 else v[0]

    def text(self):
        e = self.b.index(0, self.o)
        s = self.b[self.o:e].decode("latin1")
        self.o = e + 1
        return s


def vec(v):
    return ", ".join("%g" % x for x in v)


def effect(c, name):
    flags = struct.unpack("<I", c[5])[0]
    assert flags & ~(1 | 1 << 10 | 1 << 11) == 0, "flag with a chunk that is not copied: %d" % flags
    r = Reader(c[0x24])
    n = r.get("I")
    t = ["; Corpse Dragging by Expand - copy of GAMMA's %s (tools\\cdr_body_fire_particle.py)" % name, "[_effect]", "version = 1",
         "max_particles = %d" % struct.unpack("<I", c[3])[0], "flags = %d" % flags, "action_count = %d" % n, ""]
    s = Reader(c[7])
    t += ["[sprite]", "shader = %s" % s.text(), "texture = %s" % s.text(), ""]
    if flags & 1 << 10:
        f = struct.unpack("<4fIIf" if len(c[6]) == 28 else "", c[6])
        t += ["[frame]", "tex_size = %s" % vec(f[0:2]), "reserved = %s" % vec(f[2:4]), "dim_x = %d" % f[4], "frame_count = %d" % f[5],
              "speed = %g" % f[6], ""]
    for i in range(n):
        kind = r.get("I")
        nf, nv, nd, nb = LAYOUT[kind]
        ver, title, fl = r.get("I"), r.text(), r.get("I")
        t += ["[action_%04d]" % i, "action_type = %d" % kind, "version = %d" % ver, "action_name = %s" % title, "flags = %d" % fl]
        t += ["flt_%04d = %g" % (k, r.get("f")) for k in range(nf)]
        t += ["vec_%04d = %s" % (k, vec(r.get("3f"))) for k in range(nv)]
        dom = []
        for k in range(nd):
            dom += ["[domain_action_%04d_%04d]" % (i, k), "type = %d" % r.get("I")]
            dom += ["v%d = %s" % (q, vec(r.get("3f"))) for q in range(3)] + [""]
        t += ["bool_%04d = %s" % (k, "on" if r.get("B") else "off") for k in range(nb)] + [""] + dom
    assert r.o == len(r.b), "layout: %d of %d bytes read" % (r.o, len(r.b))
    return t


def main():
    with open(sys.argv[1], "rb") as f:
        lib = f.read()
    for kind, data in chunks(lib):
        if kind != 3:
            continue
        for _, e in chunks(data):
            c = dict(chunks(e))
            name = Reader(c[2]).text()
            if name in EFFECTS:
                path = os.path.join(OUT, EFFECTS[name] + ".pe")
                with open(path, "w", newline="", encoding="ascii") as f:
                    f.write("\r\n".join(effect(c, name)))
                print(path)


main()
