"""Corpse Dragging: build the earth on the blade, meshes\\dynamics\\cdr\\cdr_soil.ogf (cdr_bury.script: from the lever to the throw).

Made in the space of the shovel model (vanilla lopata.ogf, unscaled: x = across the blade, y = up the shaft from the tip, z = the side that carries the earth), so in game it takes
the shovel's own offset and scale. Texture as the mounds (cdr_build_mound.py): vanilla grnd\\grnd_land_01. Blender axes here: x, y = model z, z = model y.

Run: blender.exe --background --python cdr_build_soil.py -- export ; then cdr_build_dig.py shows it on the blade.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import noise, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cdr_build_ash as A  # noqa: E402

TEX = "grnd\\grnd_land_01"
TEX_FILE = os.path.join(A.WS, "external", "unpacked", "anomaly", "textures", "grnd", "grnd_land_01.dds")
TILE = 0.7                 # m on one repeat of the texture
HALF, LOW, HIGH = 0.142, 0.025, 0.43   # half width, lower and upper end on the blade
TOP = 0.095                # m, the heap above the blade
N, CLODS = 26, 34


def fbm(x, y, f, seed): return noise.fractal(Vector((x * f, y * f, seed)), 0.6, 2.0, 4)


def blade(x): return 0.001 + 0.65 * x * x     # its face, hollow across


def height(a, r):
    """a = angle, r = 0 middle .. 1 rim. Returns x, y (up the shaft), z."""
    mid, half = (LOW + HIGH) / 2, (HIGH - LOW) / 2
    c, s = math.cos(a), math.sin(a)
    k = (abs(c) ** 2.8 + abs(s) ** 2.8) ** (-1 / 2.8)                      # a rounded rectangle, narrower at the tip
    x, y = HALF * k * c * r, mid + half * k * s * r
    x *= 1 - 0.45 * max(0.0, (0.10 - y) / 0.10)
    dome = max(0.0, 1 - r ** 2.4) ** 0.75
    h = TOP * dome * (1 + 0.55 * fbm(x, y, 9, 3.3)) + 0.012 * fbm(x, y, 34, 7.1) * (1 - r ** 6)
    return x, y, blade(x) + max(h, -0.002) - 0.004 * r ** 8


def build():
    bm = bmesh.new()
    seg = N * 2
    mid = bm.verts.new((lambda p: (p[0], p[2], p[1]))(height(0, 0)))
    rings = []
    for i in range(1, N // 2 + 1):
        rings.append([bm.verts.new((lambda p: (p[0], p[2], p[1]))(height(2 * math.pi * j / seg, i / (N // 2)))) for j in range(seg)])
    for j in range(seg):
        bm.faces.new((mid, rings[0][j], rings[0][(j + 1) % seg]))
        for a, b in zip(rings, rings[1:]): bm.faces.new((a[j], b[j], b[(j + 1) % seg], a[(j + 1) % seg]))
    rng = np.random.default_rng(7)
    for _ in range(CLODS):
        x, y, z = height(rng.uniform(0, 2 * math.pi), rng.uniform(0.1, 0.93))
        s = rng.uniform(0.008, 0.024)
        for v in bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)["verts"]:
            v.co = Vector((x, z + s * 0.2, y)) + Vector([v.co[i] * rng.uniform(0.7, 1.3) for i in range(3)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    if mid.normal.y < 0: bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if mid in f.verts or any(v in r for r in rings for v in f.verts)])
    uv = bm.loops.layers.uv.new("Texture")
    for f in bm.faces:
        f.smooth = True
        for lo in f.loops: lo[uv].uv = (lo.vert.co.x / TILE + 0.5, (lo.vert.co.z + lo.vert.co.y) / TILE + 0.5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("cdr_soil"); bm.to_mesh(me); bm.free()
    return me


def material():
    mat = bpy.data.materials.new("cdr_soil"); mat.use_nodes = True
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.name = tex.label = TEX
    tex.image = bpy.data.images.load(TEX_FILE)
    nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    x = mat.xray; x.version = 1; x.eshader = "models\\model"; x.cshader = "default"; x.gamemtl = "default_object"
    return mat


A.clear()
me = build()
A.BOX, A.BIG = (0.1, 0.1), 1
arm = A.build_object("cdr_soil", [(me, material())], (1, 1))
c = [v.co for v in me.vertices]
print("SOIL %d tris, x %.3f..%.3f, up the shaft %.3f..%.3f, above the blade up to %.3f" % (len(me.polygons), min(v.x for v in c), max(v.x for v in c), min(v.z for v in c), max(v.z for v in c), max(v.y for v in c)))
if A.EXPORT: A.export("cdr_soil", arm)
