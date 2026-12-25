"""Corpse Dragging: build the place where the NPC digs, meshes\\dynamics\\cdr\\cdr_pit1.ogf (after the first stroke) and cdr_pit2.ogf (from half of the
strokes on). Sections cdr_pit1, cdr_pit2, cdr_bury.script. Relief and colour: cdr_earth_texture.py (run it first).

The engine cannot open the ground, so the hollow is a dark floor between low rims just above it (Expand 2026-12-24: low and wide, loose earth around it).
Tessellation would not change that (it only moves the surface of the model itself) and needs an entry in the game's one shaders.xr, which other mods replace.
So the relief is real: a dense mesh from the height map. Outside the rim the loose earth goes on down into the ground (SKIRT), so uneven ground shows no gap.

Run: blender.exe --background --python cdr_build_pit.py [-- export | -- uneven]     uneven: the pictures show it on bumpy ground
     CDR_PIT_FROM, CDR_PIT_OUT: other folders for the relief and the pictures (comparisons), CDR_PIT_UP: m above the ground (PIT_UP in cdr_bury.script)
"""
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cdr_build_ash as A  # noqa: E402

A.OUT_DIR = os.environ.get("CDR_PIT_OUT") or os.path.join(A.WS, "reports", "cdr-pit")
A.OGF_DIR = os.environ.get("CDR_PIT_OGF") or A.OGF_DIR
TEX_DIR = os.environ.get("CDR_PIT_FROM") or os.path.join(A.WS, "reports", "cdr-earth")
UP = float(os.environ.get("CDR_PIT_UP", 0.010))
SIZE, N = 1.60, 96                      # m (PIT in cdr_earth_texture.py), cells a side
PITS = {"cdr_pit1": (0.66, 0.85), "cdr_pit2": (1.0, 1.0)}     # share of the size, of the height


def ground(x, y):
    """Bumps of a few centimetres, as the ground of the levels has them beside the straight slope the model is tilted to."""
    return (0.045 * np.sin(3.1 * x + 0.4) * np.cos(2.7 * y - 0.3) - 0.03 * (x * x + y * y) if "uneven" in sys.argv else 0.0) - UP


def build(scale, high):
    import bmesh
    z, alpha = np.moveaxis(np.load(os.path.join(TEX_DIR, "cdr_pit.npy")), 2, 0); p = len(z)
    at = np.linspace(0, p - 1, N + 1).round().astype(int)
    bm = bmesh.new(); grid = []
    for j in at:
        grid.append([bm.verts.new(((i / (p - 1) - 0.5) * SIZE * scale, (0.5 - j / (p - 1)) * SIZE * scale, float(z[j, i]) * (high if z[j, i] > 0 else 1))) for i in at])
    uv = bm.loops.layers.uv.new("Texture")
    for a in range(N):
        for b in range(N):
            q = (grid[a][b], grid[a + 1][b], grid[a + 1][b + 1], grid[a][b + 1])
            if not alpha[at[a]:at[a + 1] + 1, at[b]:at[b + 1] + 1].any(): continue          # nothing to see there
            f = bm.faces.new(q); f.smooth = True
            for lo, (r, c) in zip(f.loops, ((a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1))): lo[uv].uv = (c / N, 1 - r / N)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("cdr_pit"); bm.to_mesh(me); bm.free()
    return me


for name, (scale, high) in PITS.items():
    A.clear()
    me = build(scale, high)
    A.BOX, A.BOX_Y, A.BIG = (0.10, 0.10), -0.6, 1               # physics far below the ground, as the mounds
    arm = A.build_object(name, [(me, A.build_material("cdr\\cdr_pit", os.path.join(TEX_DIR, "cdr_pit.png"), os.path.join(TEX_DIR, "cdr_pit_n.png"), "models\\model_aref"))], (1, 1))
    print("PIT %s: %d tris, %.2f m, z %.3f..%.3f" % (name, len(me.polygons), max(v.co.x for v in me.vertices) * 2, min(v.co.z for v in me.vertices), max(v.co.z for v in me.vertices)))
    if A.EXPORT: A.export(name, arm)
    else: A.render(name, 1.0, (("eye", (0.5, -1.5, 1.5), (0, 0, 0)), ("low", (0.9, -2.2, 0.9), (0, 0, 0)), ("near", (0.5, -1.25, 0.32), (0, -0.2, 0))), ground)
