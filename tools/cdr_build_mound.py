"""Corpse Dragging: build the grave mounds meshes\\dynamics\\cdr\\cdr_mound1..8.ogf (sections cdr_mound1..8, cdr_bury.script).

Loose earth in eight stages of growth (Expand 2026-12-24: more gradual; before: three = 3, 6 and 8 of these): 1 = the first shovelfuls on the trunk, 3 = a heap on the trunk
(head and legs still free), 6 = covered down to the shins, 8 = the finished mound. Between the key shapes the numbers are interpolated.
Long axis = x (along the body, +x = toward the head, 0 = pelvis), clods around it. The sides go on down to DEEP below the ground and the sheet ends there in an
irregular outline: until 2026-12-24 a flat rectangular border 0.1 m down was left, which stood out as a straight edge where the ground dips (run 20261224-053148). Texture: cdr\\cdr_earth (cdr_earth_texture.py, run it first). Same skeleton as the
ash piles (cdr_build_ash.py): one bone `link`, thin box; here it lies BOX_Y below the ground: at the surface it threw the ragdoll out of the grave (run 20261222-154229).

Run (portable Blender in F:\\Claude Code\\external):
  blender.exe --background --python cdr_build_mound.py            -> previews reports\\cdr-mound\\pile_*.png (after `--`: only the mounds named)
  blender.exe --background --python cdr_build_mound.py -- export  -> src\\gamedata\\meshes\\dynamics\\cdr\\cdr_mound*.ogf
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import noise, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cdr_build_ash as A  # noqa: E402

A.OUT_DIR = os.path.join(A.WS, "reports", "cdr-mound")
TEX = "cdr\\cdr_earth"
TEX_DIR = os.path.join(A.WS, "reports", "cdr-earth")
TILE = 1.3                             # m of ground on one repeat of the texture
SINK = 0.12                            # m, the foot of the heap below the ground
DEEP = 0.35                            # m, the end of the sides below the ground
R_FOOT, R_END = 1.0, 1.32              # share of the half size: the sides go down from here, the sheet is cut here
NX, NY = 94, 50
BOX_Y = -0.6                           # m
# length, width, height (m), lumps 0..1 (separate heaps instead of one), clods, middle along x (m), power of the dome (small = full sides).
# A lying stalker with a vest is about 0.35 m high: a lower stage shows as a bed under the body, not as earth on it (run 20261222-154229).
KEYS = {
    1: (0.72, 0.60, 0.42, 0.45, 12, 0.24, 0.80),
    3: (1.25, 0.90, 0.46, 0.35, 26, 0.22, 0.85),
    6: (2.00, 1.10, 0.50, 0.25, 34, 0.04, 0.90),
    8: (2.45, 1.25, 0.54, 0.12, 40, 0.0, 1.0),
}



def between(n):
    lo, hi = max(k for k in KEYS if k <= n), min(k for k in KEYS if k >= n)
    t = 0 if lo == hi else (n - lo) / (hi - lo)
    v = [a + (b - a) * t for a, b in zip(KEYS[lo], KEYS[hi])]
    v[4] = round(v[4])
    return tuple(v)


STAGES = {"cdr_mound%d" % n: between(n) for n in range(1, 9)}


def fbm(x, y, f, seed):
    return noise.fractal(Vector((x * f, y * f, seed)), 0.6, 2.0, 4)


def reach(x, y, spec):
    """0 = middle, 1 = foot of the heap, uneven all around."""
    l, w, cx = spec[0], spec[1], spec[5]
    return math.hypot((x - cx) / (l / 2), y / (w / 2)) * (1 + 0.16 * fbm(x, y, 2.2, 3.1))


def height(x, y, spec):
    l, w, h, lumps, _, cx, power = spec
    r = reach(x, y, spec)
    dome = max(0.0, 1 - r * r) ** power
    low = 1 - lumps * (0.30 + 0.55 * fbm(x, y, 2.6, 8.7))              # the same lumps in every stage: it grows, it does not jump
    out = A.smoothstep(0.92, 1.12, r)
    return h * dome * min(1.1, max(0.25, low)) + 0.03 * fbm(x, y, 7, 5.5) * (1 - out) + 0.012 * fbm(x, y, 22, 1.5) * (1 - out) + 0.015 - SINK * out \
        - (DEEP - SINK) * min(1.0, max(0.0, (r - R_FOOT) / (R_END - R_FOOT)))


def build(spec):
    import bmesh
    l, w, _, _, clods, cx, _ = spec
    lx, ly = l * 1.6, w * 1.6
    bm = bmesh.new()
    grid = [[bm.verts.new((x, y, height(x, y, spec))) for x in np.linspace(cx - lx / 2, cx + lx / 2, NX + 1).tolist()] for y in np.linspace(-ly / 2, ly / 2, NY + 1).tolist()]
    for j in range(NY):
        for i in range(NX):
            q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
            if min(reach(v.co.x, v.co.y, spec) for v in q) < R_END: bm.faces.new(q)
    rng = np.random.default_rng(4)
    for _ in range(clods):
        a, k = rng.uniform(0, 2 * math.pi), rng.uniform(0.35, 1.12)
        x, y = cx + math.cos(a) * l / 2 * k, math.sin(a) * w / 2 * k
        s = rng.uniform(0.018, 0.055)
        if reach(x, y, spec) > 0.97: continue                          # past the foot it would hang in the air where the ground dips
        c = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)["verts"]
        z = max(0.0, height(x, y, spec)) + s * 0.25
        for v in c: v.co = Vector((x, y, z)) + Vector([v.co[i] * rng.uniform(0.7, 1.25) for i in range(3)])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    uv = bm.loops.layers.uv.new("Texture")
    for f in bm.faces:
        f.smooth = True
        for lo in f.loops:
            c = lo.vert.co
            k = 1 + max(0.0, -c.z) / max(0.1, math.hypot(c.x - cx, c.y))  # the steep sides get their own share of the texture, not a stretched one
            lo[uv].uv = ((cx + (c.x - cx) * k) / TILE + 0.5, c.y * k / TILE + 0.5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("cdr_mound")
    bm.to_mesh(me); bm.free()
    return me


def material():
    return A.build_material(TEX, os.path.join(TEX_DIR, "cdr_earth.png"), os.path.join(TEX_DIR, "cdr_earth_n.png"), "models\\model")


for name, spec in STAGES.items():
    if set(A.ARGS) & set(STAGES) and name not in A.ARGS: continue
    A.clear()
    me = build(spec)
    A.BOX, A.BOX_Y, A.BIG = (spec[0] * 0.42, spec[1] * 0.36), BOX_Y, 1
    arm = A.build_object(name, [(me, material())], (1, 1))
    top = max(v.co.z for v in me.vertices)
    print("MOUND %s: %d tris, top %.2f m" % (name, len(me.polygons), top))
    if A.EXPORT: A.export(name, arm)
    else:
        A.render(name, 1.8, (("oblique", (0.85, -1.15, 1.0), (0, 0, 0)),))
        # ground that drops 0.25 m toward the head: the place of run 20261224-053148
        A.render(name + "_uneven", 1.8, (("head", (1.75, -0.95, 0.65), (0.3, 0, 0.0)),), lambda x, y: -0.25 * A.smoothstep(0.3, 1.4, x) + 0.05 * fbm(x, y, 1.1, 2.0))
