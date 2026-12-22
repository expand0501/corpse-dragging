"""Corpse Dragging: build the grave mounds meshes\\dynamics\\cdr\\cdr_mound1..3.ogf (sections cdr_mound1..3, cdr_bury.script).

Loose earth in three stages of growth: 1 = a heap on the trunk (head and legs still free), 2 = covered down to the shins, 3 = the finished mound.
Long axis = x (along the body, +x = toward the head, 0 = pelvis), rim sunk below the ground, clods around it. Texture: vanilla grnd\\grnd_land_01 (nothing of ours to ship). Same skeleton as the
ash piles (cdr_build_ash.py): one bone `link`, thin box; here it lies BOX_Y below the ground: at the surface it threw the ragdoll out of the grave (run 20261222-154229).

Run (portable Blender in F:\\Claude Code\\external):
  blender.exe --background --python cdr_build_mound.py            -> previews reports\\cdr-mound\\pile_*.png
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
TEX = "grnd\\grnd_land_01"
TEX_FILE = os.path.join(A.WS, "external", "unpacked", "anomaly", "textures", "grnd", "grnd_land_01.dds")
TILE = 1.3                             # m of ground on one repeat of the texture
SINK = 0.12                            # m, the rim below the ground
NX, NY = 72, 40
BOX_Y = -0.6                           # m
# length, width, height (m), lumps 0..1 (separate heaps instead of one), clods, middle along x (m), power of the dome (small = full sides).
# A lying stalker with a vest is about 0.35 m high: a lower stage shows as a bed under the body, not as earth on it (run 20261222-154229).
STAGES = {
    "cdr_mound1": (1.25, 0.90, 0.46, 0.35, 26, 0.22, 0.85),
    "cdr_mound2": (2.00, 1.10, 0.50, 0.25, 34, 0.04, 0.90),
    "cdr_mound3": (2.45, 1.25, 0.54, 0.12, 40, 0.0, 1.0),
}


def fbm(x, y, f, seed):
    return noise.fractal(Vector((x * f, y * f, seed)), 0.6, 2.0, 4)


def height(x, y, spec):
    l, w, h, lumps, _, cx, power = spec
    r = math.hypot((x - cx) / (l / 2), y / (w / 2)) * (1 + 0.16 * fbm(x, y, 2.2, 3.1))
    dome = max(0.0, 1 - r * r) ** power
    low = 1 - lumps * (0.30 + 0.55 * fbm(x, y, 2.6, 8.7))              # the same lumps in every stage: it grows, it does not jump
    out = A.smoothstep(0.92, 1.12, r)
    return h * dome * min(1.1, max(0.25, low)) + 0.03 * fbm(x, y, 7, 5.5) * (1 - out) + 0.012 * fbm(x, y, 22, 1.5) * (1 - out) + 0.015 - SINK * out


def build(spec):
    import bmesh
    l, w, _, _, clods, cx, _ = spec
    lx, ly = l * 1.22, w * 1.26
    bm = bmesh.new()
    grid = [[bm.verts.new((x, y, height(x, y, spec))) for x in np.linspace(cx - lx / 2, cx + lx / 2, NX + 1).tolist()] for y in np.linspace(-ly / 2, ly / 2, NY + 1).tolist()]
    for j in range(NY):
        for i in range(NX):
            q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
            if max(v.co.z for v in q) > -SINK * 0.9: bm.faces.new(q)
    rng = np.random.default_rng(4)
    for _ in range(clods):
        a, k = rng.uniform(0, 2 * math.pi), rng.uniform(0.35, 1.12)
        x, y = cx + math.cos(a) * l / 2 * k, math.sin(a) * w / 2 * k
        s = rng.uniform(0.018, 0.055)
        c = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)["verts"]
        z = max(0.0, height(x, y, spec)) + s * 0.25
        for v in c: v.co = Vector((x, y, z)) + Vector([v.co[i] * rng.uniform(0.7, 1.25) for i in range(3)])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    uv = bm.loops.layers.uv.new("Texture")
    for f in bm.faces:
        f.smooth = True
        for lo in f.loops: lo[uv].uv = (lo.vert.co.x / TILE + 0.5, lo.vert.co.y / TILE + 0.5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("cdr_mound")
    bm.to_mesh(me); bm.free()
    return me


def material():
    mat = bpy.data.materials.new("cdr_mound"); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.name = tex.label = TEX
    tex.image = bpy.data.images.load(TEX_FILE)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 1
    x = mat.xray; x.version = 1; x.eshader = "models\\model"; x.cshader = "default"; x.gamemtl = "default_object"
    return mat


for name, spec in STAGES.items():
    A.clear()
    me = build(spec)
    A.BOX, A.BOX_Y, A.BIG = (spec[0] * 0.42, spec[1] * 0.36), BOX_Y, 1
    arm = A.build_object(name, [(me, material())], (1, 1))
    top = max(v.co.z for v in me.vertices)
    print("MOUND %s: %d tris, top %.2f m" % (name, len(me.polygons), top))
    if A.EXPORT: A.export(name, arm)
    else: A.render(name, 1.8, (("oblique", (0.85, -1.15, 1.0), (0, 0, 0)),))
