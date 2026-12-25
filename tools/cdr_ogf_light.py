"""Corpse Dragging: gives the models of the burial that wait under the ground a tall bone box, so that the engine measures their light above it.

The engine lights an object by sky rays from one point: the middle of its bounding sphere + 0.3 radius. A new object starts with 5 of 26 rays and needs about 2 s
to reach its brightness (LightTrack.cpp: seen as a dark flash at every mound, run 20261224-152039). So cdr_bury makes the next model early, DOWN m under the ground
(cdr_bury.script), and lifts it when it is due. The sphere comes from the box of the first bone (chunk 0xD): with a tall box the point is in the open air
down there too. The box is for lighting, culling and the AI obstacle only (same outline as before); the shape for physics and bullets is another one (chunk 0x10).

Run after every export of mounds, pits or cross: python cdr_ogf_light.py <folder with the .ogf files>
"""
import os
import struct
import sys

import numpy as np

import cdr_ogf

MODELS = {"cdr_mound%d" % n: (1.0, 2.2) for n in range(1, 9)}   # name: DOWN in cdr_bury.script, top of the box (m above the model's origin)
MODELS.update({"cdr_pit1": (0.5, 1.6), "cdr_pit2": (0.5, 1.6), "cdr_cross": (2.2, 4.2)})
SINK = {"cdr_cross": 0.06}             # the origin lies this deep when it stands (CROSS_SINK)


def patch(path, down, top, sink):
    data = bytearray(open(path, "rb").read())
    v = np.concatenate([np.array(s["pos"]) for s in cdr_ogf.submeshes(path)])
    lo, hi = v.min(0), v.max(0)
    assert hi[1] - sink < down, "it would show above the ground"
    at = 0
    while at < len(data):
        kind, size = struct.unpack_from("<II", data, at)
        if kind == 0xD: break
        at += 8 + size
    else: raise SystemExit("no bones in " + path)
    p = at + 12                                                       # number of bones; first bone: name, parent, box (rotation, middle, half size)
    for _ in range(2): p = data.index(b"\0", p) + 1
    hi[1] = top
    half, mid = (hi - lo) / 2, (hi + lo) / 2
    struct.pack_into("<15f", data, p, 1, 0, 0, 0, 1, 0, 0, 0, 1, *mid, *half)
    open(path, "wb").write(data)
    point = mid[1] + 0.3 * float(np.linalg.norm(half)) - sink
    assert point - down > 0.25, "its light would be measured in the ground"
    print("%s: light measured %.2f m above the ground, %.2f m while it waits" % (os.path.basename(path), point, point - down))


for name, (down, top) in MODELS.items():
    f = os.path.join(sys.argv[1], name + ".ogf")
    if os.path.exists(f): patch(f, down, top, SINK.get(name, 0))
