"""Corpse Dragging: build the ash pile models meshes\\dynamics\\cdr\\cdr_ash*.ogf (sections cdr_ash*, cdr_burn.script).

Every pile is the same low heap (texture cdr_ash, heights and charcoal from cdr_ash_texture.py, run it first) in its own size and
mirrored its own way, with burnt bones and equipment of cdr_ash_parts.py in it (texture cdr_ash_parts, cdr_ash_parts_texture.py).
What lies in which pile: PILES below. Head end = +x. The rim is sunk below the ground, its outline is cut into crumbs by the
texture's alpha (shader models\\model_aref). One bone `link` with a thin box shape: an O_PHYS_S object needs a
skeleton visual (engine PhysicObject.cpp asserts IKinematics); `fixed_bones = link` in the section keeps it still.

Run (portable Blender in F:\\Claude Code\\external, blender-xray enabled):
  blender.exe --background --python cdr_build_ash.py [-- <pile> ...]       -> preview renders reports\\cdr-ash\\pile_<pile>_*.png
  blender.exe --background --python cdr_build_ash.py -- export [<pile> ...] -> no render, writes src\\gamedata\\meshes\\dynamics\\cdr\\<pile>.ogf
  blender.exe --background --python cdr_build_ash.py -- catalog            -> only reports\\cdr-ash\\catalog.png: every part by itself
"""
import json
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cdr_ash_parts as P  # noqa: E402

MOD = os.path.dirname(HERE)
WS = os.path.dirname(os.path.dirname(MOD))
OUT_DIR = os.path.join(WS, "reports", "cdr-ash")
TEX_PNG = os.path.join(OUT_DIR, "cdr_ash.png")
HEIGHT_PNG = os.path.join(OUT_DIR, "cdr_ash_h.png")
NORMAL_PNG = os.path.join(OUT_DIR, "cdr_ash_n.png")
PARTS_PNG = os.path.join(OUT_DIR, "cdr_ash_parts.png")
PARTS_N_PNG = os.path.join(OUT_DIR, "cdr_ash_parts_n.png")
OGF_DIR = os.environ.get("CDR_OGF_OUT") or os.path.join(MOD, "src", "gamedata", "meshes", "dynamics", "cdr")
TEX_NAME = "cdr\\cdr_ash"           # game texture paths (textures\cdr\cdr_ash.dds)
PARTS_TEX = "cdr\\cdr_ash_parts"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
EXPORT = "export" in ARGS

with open(os.path.join(OUT_DIR, "pieces.json")) as fh: DATA = json.load(fh)
LEN, WID, PIECES = DATA["len"], DATA["wid"], DATA["pieces"]     # m, X = long axis
NX, NY = 56, 34                     # grid cells
LIFT = 0.03                         # m, the whole pile: uneven ground hid half of it (run 20261219-021225)
SINK = 0.10                         # m, the rim goes this far below the ground
PIECE_MIN = 0.014                   # m, half length: smaller pieces are only in the texture
BOX = (0.48, 0.28)                  # m, half size of the physics box
BOX_H = 0.02                        # m, height of the physics box (thin: walked over)
BOX_Y = 0.0                         # m, its underside above the origin (the grave mounds sink it: cdr_build_mound.py)
BIG = 1.5                           # the finished pile in every direction (Expand 2026-12-19: all ashes 50% bigger); ASH_HALF in cdr_burn.script follows it
MASS = 10.0                         # kg
TILES = ("bone_black", "bone_white", "bone_brown", "soot", "rust", "steel", "rubber", "brass")   # cdr_ash_parts_texture.TILES
TILE_M = 0.20                       # m of a part on one tile; bigger parts are squeezed into it
BONES = ("bone_brown", "bone_brown", "bone_white", "bone_black")


# ---------------------------------------------------------------- what lies in each pile
# put(parts, x, y, depth, rot): x, y in metres from the middle, depth = how deep its lowest point is in the ash

def ribs(rng, put, x, y, pairs, radius, r, step, tilt=0):
    """What is left of the rib cage: sunk to half its height, half of the ribs gone, a few lying flat beside it."""
    put(P.rib_cage(rng, pairs, radius, r, step, keep=0.5), x, y, radius * 1.05, (tilt, 0, rng.uniform(-6, 6)))
    for _ in range(4):
        put(P.rib(rng, radius * rng.uniform(0.7, 1.0), r, BONES[rng.integers(4)], rng.uniform(60, 120)), x + rng.uniform(-1.2, 1.2) * radius * 1.4,
            y + rng.choice((-1, 1)) * radius * rng.uniform(0.6, 1.3), r * 0.7, (rng.uniform(-8, 8), 90 + rng.uniform(-8, 8), rng.uniform(0, 360)))


def limbs(rng, put, spots, l, r, depth=0.4):
    """Long bones lying flat at (x, y, heading)."""
    for x, y, a in spots:
        put(P.long_bone(rng, l * rng.uniform(0.85, 1.1), r, BONES[rng.integers(4)], rng.random() < 0.35), x, y, r * 2 * depth, (rng.uniform(0, 360), rng.uniform(-7, 7), a))


def bits(rng, put, n, sx, sy, size):
    """Splinters and small bones all over."""
    for _ in range(n):
        l = size * rng.uniform(0.5, 1.3)
        part = P.vertebra(rng, l * 0.28, BONES[rng.integers(4)]) if rng.random() < 0.3 else P.long_bone(rng, l, l * 0.085, BONES[rng.integers(4)], rng.random() < 0.6)
        put(part, float(np.clip(rng.normal(0, sx), -1.9 * sx, 1.9 * sx)), float(np.clip(rng.normal(0, sy), -1.8 * sy, 1.8 * sy)), l * 0.05, (rng.uniform(0, 360), rng.uniform(-12, 12), rng.uniform(0, 360)))


def man(rng, put, skull=True, side=1):
    """Bones of a human body."""
    if skull:
        put(P.skull_human(hole=side), 0.45, 0.05 * side, 0.068, (14 * side, -8, 35 * side))
        put(P.jaw_human(), 0.39, -0.12 * side, 0.015, (0, 10, -70 * side))
    ribs(rng, put, 0.04, 0.0, 7, 0.125, 0.0075, 0.036, 8 * side)
    put(P.spine(rng, 5, 0.019, 0.036), 0.02, -0.15 * side, 0.02, (70, 0, 12 * side))
    put(P.pelvis(), -0.16, 0.02 * side, 0.105, (10, 62, 20 * side))
    put(P.scapula(rng, 0.14), 0.27, 0.15 * side, 0.004, (4, 8, 120 * side))
    limbs(rng, put, ((-0.36, 0.09, 12), (-0.40, -0.11, -20), (-0.52, 0.0, 70), (0.16, 0.20 * side, 24), (0.20, -0.21 * side, -38)), 0.34, 0.0125)
    bits(rng, put, 16, 0.26, 0.11, 0.07)


def shells(rng, put, n, x, y):
    for _ in range(n):
        put(P.cartridge(rng, rng.random() < 0.6), x + rng.normal(0, 0.07), y + rng.normal(0, 0.05), 0.003, (0, rng.uniform(-10, 10), rng.uniform(0, 360)))


def pile_man(rng, put):
    man(rng, put)


def pile_stalker_helmet(rng, put):
    man(rng, put)
    put(P.helmet(rng), 0.29, -0.20, 0.045, (148, 12, 30))
    put(P.magazine(), -0.10, 0.20, 0.006, (90, 0, 60))
    put(P.magazine(), -0.05, 0.235, 0.004, (90, 0, 35))
    put(P.plate(rng), 0.07, -0.03, 0.055, (14, -10, 100))
    put(P.buckle(), -0.22, -0.16, 0.002, (8, 0, 30))
    put(P.knife(), -0.30, -0.20, 0.002, (0, -3, 160))
    shells(rng, put, 10, -0.08, 0.17)


def pile_stalker_mask(rng, put):
    man(rng, put, skull=False, side=-1)
    mask, can = P.mask(rng)
    put(mask, 0.45, 0.02, 0.02, (12, 8, 25))
    put(can, 0.34, 0.17, 0.016, (84, 0, 40))
    put(P.hose(rng), 0.28, -0.12, 0.008, (0, 0, -30))
    put(P.flask(rng), -0.12, 0.21, 0.02, (90, 0, 115))
    put(P.gadget(), -0.16, -0.21, 0.004, (84, 0, 25))
    put(P.buckle(), -0.20, 0.10, 0.002, (0, 10, 70))
    put(P.tin(rng), -0.48, -0.16, 0.012, (72, 0, 20))


def pile_stalker_rifle(rng, put):
    man(rng, put, side=-1)
    put(P.rifle(rng), -0.06, 0.165, 0.012, (3, -1, 14))
    put(P.magazine(), 0.14, -0.23, 0.005, (90, 0, 200))
    put(P.tin(rng), -0.44, -0.18, 0.012, (80, 0, 130))
    put(P.buckle(), -0.16, -0.14, 0.002, (0, 8, 10))
    shells(rng, put, 14, 0.12, -0.14)


def beast(rng, put, l, skull_at, rib, leg, paws=0.0):
    """Four-legged body of length l (m): ribs, spine, four legs with their joints."""
    ribs(rng, put, -0.05 * l, 0, 8, rib, rib * 0.058, l * 0.036, -9)
    put(P.spine(rng, 8, rib * 0.14, rib * 0.29, bend=0.10 * l), -0.36 * l, 0.02 * l, rib * 0.1, (25, 0, 6))
    put(P.pelvis(scale=rib * 6.2), -0.27 * l, -0.05 * l, rib * 0.8, (0, 60, -15))
    limbs(rng, put, ((0.20 * l, 0.14 * l, 60), (0.15 * l, -0.14 * l, -70), (0.27 * l, 0.16 * l, 15), (-0.27 * l, 0.12 * l, 100), (-0.32 * l, -0.12 * l, 50), (-0.37 * l, 0.06 * l, 10)), leg, leg * 0.042)
    put(P.scapula(rng, leg * 0.75), 0.10 * l, 0.13 * l, 0.004, (6, 4, 60))
    if paws:
        for x, y, a in ((0.33 * l, 0.17 * l, 25), (0.24 * l, -0.18 * l, -35), (-0.42 * l, 0.12 * l, 150), (-0.42 * l, -0.11 * l, 200)):
            put(P.paw(rng, paws, 4), x, y, paws * 0.07, (0, 2, a))


def pile_dog(rng, put):
    beast(rng, put, 1.0, None, 0.085, 0.17, 0.045)
    put(P.skull_beast(), 0.37, 0.0, 0.032, (16, -2, 22))
    put(P.jaw_beast(), 0.33, -0.13, 0.008, (10, 0, -25))
    bits(rng, put, 14, 0.20, 0.08, 0.05)


def pile_tiny(rng, put):
    k = 0.36
    put(P.skull_beast(scale=0.36, gnaw=True, snout=0.8, tris=420), 0.135, 0.0, 0.011, (10, -2, 25))
    ribs(rng, put, -0.02, 0, 6, 0.028, 0.0020, 0.0125, 6)
    put(P.spine(rng, 9, 0.0055, 0.0115, bend=0.03), -0.135, 0.0, 0.004, (20, 0, 5))
    limbs(rng, put, ((0.06, 0.05, 60), (0.05, -0.05, -50), (-0.09, 0.05, 110), (-0.10, -0.045, 40)), 0.055, 0.0030)
    bits(rng, put, 9, 0.22 * k, 0.09 * k, 0.026)


def pile_hoof(rng, put):
    beast(rng, put, 1.45, None, 0.165, 0.25)
    put(P.skull_pig(scale=1.12), 0.53, 0.02, 0.075, (12, -4, 24))
    for x, y, r in ((0.36, 0.26, (70, 20, 10)), (0.28, -0.27, (95, 0, 50)), (-0.50, 0.20, (80, 10, 120)), (-0.56, -0.17, (100, -15, 220))):
        put(P.hoof(rng, 0.055), x, y, 0.02, r)
    bits(rng, put, 18, 0.30, 0.13, 0.085)


def pile_sucker(rng, put):
    put(P.skull_sucker(), 0.55, 0.03, 0.085, (10, -22, 28))
    ribs(rng, put, 0.05, 0.0, 8, 0.150, 0.0090, 0.046, 8)
    put(P.spine(rng, 8, 0.023, 0.045, bend=0.10), -0.02, -0.19, 0.02, (60, 0, 8))
    put(P.pelvis(scale=1.15), -0.24, 0.02, 0.125, (8, 62, -18))
    put(P.scapula(rng, 0.17), 0.33, 0.18, 0.004, (4, 8, 110))
    limbs(rng, put, ((-0.45, 0.10, 10), (-0.50, -0.12, -16), (-0.64, 0.03, 60), (0.20, 0.25, 18), (0.25, -0.26, -30), (0.02, 0.26, -8)), 0.42, 0.0145)
    for x, y, a in ((0.45, -0.24, -20), (0.02, -0.28, 200)): put(P.paw(rng, 0.085, 4), x, y, 0.006, (0, 3, a))
    for x, y, a in ((-0.28, 0.24, 40), (0.36, 0.05, -100), (-0.05, 0.10, 170)): put(P.claw(rng, 0.085), x, y, 0.004, (80, 0, a))
    bits(rng, put, 16, 0.30, 0.12, 0.08)


def pile_chimera(rng, put):
    beast(rng, put, 1.75, None, 0.185, 0.33, 0.085)
    put(P.skull_beast(snout=0.80, wide=1.35, fang=1.9, scale=1.55, tris=1000), 0.62, 0.15, 0.065, (12, -4, 30))
    put(P.skull_beast(tile="bone_brown", snout=0.75, wide=1.35, fang=1.7, scale=1.30, tris=800), 0.60, -0.17, 0.06, (-24, 4, -28))      # its second head
    put(P.jaw_beast(snout=0.80, wide=1.35, fang=1.8, scale=1.5), 0.42, 0.02, 0.015, (8, 0, 75))
    for x, y, a in ((0.20, 0.30, 80), (-0.20, -0.28, -60), (-0.48, 0.02, 10)): put(P.claw(rng, 0.10), x, y, 0.005, (80, 0, a))
    bits(rng, put, 18, 0.38, 0.15, 0.09)


def pile_gigant(rng, put):
    put(P.skull_gigant(), 0.50, 0.04, 0.17, (8, -10, 24))
    ribs(rng, put, -0.32, 0.0, 8, 0.29, 0.019, 0.085, 8)
    put(P.spine(rng, 8, 0.045, 0.090, bend=0.15), -0.72, -0.32, 0.05, (40, 0, 8))
    put(P.pelvis(scale=2.1), -0.62, 0.10, 0.24, (5, 60, 25))
    limbs(rng, put, ((-0.22, 0.42, 14), (-0.74, 0.34, -30), (0.10, -0.44, -12), (-0.86, -0.12, 75)), 0.52, 0.036)
    put(P.paw(rng, 0.17, 3), 0.30, 0.42, 0.02, (0, 3, 30))
    put(P.paw(rng, 0.17, 3), 0.50, -0.40, 0.02, (0, 3, -25))
    bits(rng, put, 20, 0.48, 0.22, 0.14)


# pile: seed, size of the heap (1 = 1.5 x 0.95 m) along and across, height of the heap, mirrored (x, y), contents
PILES = {
    "cdr_ash":         (21, 1.00, 1.00, 1.0, (1, 1), pile_man),                # human-like mutants, unknown types
    "cdr_ash_st1":     (22, 1.00, 1.00, 1.0, (1, -1), pile_stalker_helmet),
    "cdr_ash_st2":     (23, 1.00, 1.00, 1.0, (-1, 1), pile_stalker_mask),
    "cdr_ash_st3":     (24, 1.00, 1.00, 1.0, (-1, -1), pile_stalker_rifle),
    "cdr_ash_tiny":    (25, 0.34, 0.34, 0.5, (1, 1), pile_tiny),               # rat, tushkano
    "cdr_ash_dog":     (26, 0.80, 0.80, 0.8, (-1, 1), pile_dog),               # dogs, cat, lurker
    "cdr_ash_hoof":    (27, 1.15, 1.20, 1.2, (1, -1), pile_hoof),              # boar, flesh
    "cdr_ash_sucker":  (28, 1.15, 1.10, 1.0, (1, 1), pile_sucker),             # bloodsucker, psysucker
    "cdr_ash_chimera": (29, 1.30, 1.30, 1.2, (-1, -1), pile_chimera),
    "cdr_ash_gigant":  (30, 1.60, 1.70, 1.5, (1, -1), pile_gigant),
}


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not bpy.context.preferences.addons.get("io_scene_xray"):
        bpy.ops.preferences.addon_enable(module="io_scene_xray")
    # the exporter writes the owner into the file; without this it is \\<PC name>\<Windows user>
    bpy.context.preferences.addons["io_scene_xray"].preferences.custom_owner_name = "Expand"


def load_height():
    """Heap height (m) on the texture's pixels, first row = v 1, and the pieces."""
    him = bpy.data.images.load(HEIGHT_PNG)
    him.colorspace_settings.name = "Non-Color"
    w, h = him.size
    z = np.array(him.pixels[:]).reshape(h, w, -1)[..., 0] * 0.1       # blender rows start at the bottom
    for _ in range(6):
        z = (z + np.roll(z, 1, 0) + np.roll(z, -1, 0) + np.roll(z, 1, 1) + np.roll(z, -1, 1)) / 5
    return z


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def build_mesh(z, spec):
    """The heap with its charcoal, and ground(x, y) = its height there."""
    _, sx, sy, sz, (mx, my), _ = spec
    h, w = z.shape
    rng = np.random.default_rng(3)
    verts, faces, uvs = [], [], []
    lx, ly = LEN * sx, WID * sy
    nx, ny = (NX, NY) if sx > 0.5 else (30, 20)

    def ground(x, y):
        u, v = min(1, max(0, mx * x / lx + 0.5)), min(1, max(0, my * y / ly + 0.5))
        r = math.hypot(x / (lx / 2), y / (ly / 2))
        return z[int(v * (h - 1)), int(u * (w - 1))] * sz + LIFT * min(1, sz) - SINK * smoothstep(0.92, 1.2, r)

    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - 0.5) * lx, (j / ny - 0.5) * ly
            verts.append((x, y, ground(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    # the charcoal pieces stand out of the heap where the texture shows them (texture y points down, mesh y up)
    for p in PIECES:
        if p["l"] < PIECE_MIN: continue
        rings, sides = 3, 8
        ca, sa = math.cos(p["a"]), math.sin(p["a"])
        base = ground(mx * p["x"] * sx, -my * p["y"] * sy)
        tilt = rng.uniform(-0.25, 0.25)
        start = len(verts)
        for k in range(rings + 1):
            t = -1 + 2 * k / rings
            size = 0.62 if k in (0, rings) else 1.0
            for s in range(sides):
                th = 2 * math.pi * s / sides
                rough = rng.uniform(0.8, 1.12)
                u = t * p["l"] * 0.94
                v = math.cos(th) * p["w"] * 0.94 * size * rough
                up = math.sin(th) * p["h"] * 0.75 * size * rough
                x, y = p["x"] + u * ca - v * sa, p["y"] + u * sa + v * ca
                verts.append((mx * x * sx, -my * y * sy, base + (p["h"] * 0.3 + up + tilt * u) * min(1.2, (sx + sy) / 2)))
        for k in range(rings):
            for s in range(sides):
                a, b = start + k * sides + s, start + k * sides + (s + 1) % sides
                faces.append((a, b, b + sides, a + sides))
        faces.append(tuple(start + s for s in range(sides)))
        faces.append(tuple(start + rings * sides + s for s in range(sides)))
    me = bpy.data.meshes.new("cdr_ash")
    me.from_pydata(verts, [], faces)
    me.update()
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    grid = nx * ny
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.index >= grid])
    # planar UV from above; the walls of a piece take the colours just inside its outline
    uv = bm.loops.layers.uv.new("Texture")
    for f in bm.faces:
        for lo in f.loops:
            lo[uv].uv = (mx * lo.vert.co.x / lx + 0.5, my * lo.vert.co.y / ly + 0.5)
    # the exporter writes triangles; split here so the result is deterministic
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    return me, ground


def join(parts, rng):
    """One mesh of all placed parts, box-projected onto the tiles of cdr_ash_parts."""
    import bmesh
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("Texture")
    for verts, faces, tile in parts:
        vs = [bm.verts.new(v) for v in verts]
        mine = []
        for i, f in enumerate(faces):
            if len(set(f)) < 3: continue
            try: bf = bm.faces.new([vs[k] for k in f])
            except ValueError: continue
            mine.append((bf, tile if isinstance(tile, str) else tile[i]))
        bmesh.ops.recalc_face_normals(bm, faces=[f for f, _ in mine])
        lo, hi = verts.min(0), verts.max(0)
        ext = max(float((hi - lo).max()), 1e-4)
        k = min(1 / TILE_M, 0.94 / ext)
        free = 0.94 - ext * k
        off = rng.uniform(0, max(free, 0) + 1e-9, 2) + 0.03
        for f, t in mine:
            f.smooth = True
            ti = TILES.index(t)
            n = [abs(c) for c in f.normal]
            # from above wherever that works: a change of direction shows as a jagged seam
            a, b = (0, 1) if n[2] > 0.42 else (1, 2) if n[0] > n[1] else (0, 2)
            for l in f.loops:
                c = l.vert.co
                u, v = off[0] + (c[a] - lo[a]) * k, off[1] + (c[b] - lo[b]) * k
                l[uv].uv = ((ti % 4 + u) / 4, 1 - (ti // 4 + v) / 2)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    # hard edges where a part is really angular (metal), round bones stay smooth
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(52): e.smooth = False
    me = bpy.data.meshes.new("cdr_ash_parts")
    bm.to_mesh(me)
    bm.free()
    return me


def place_parts(spec, ground):
    """Runs the pile's list; each part sinks `depth` into the heap below its lowest point."""
    rng = np.random.default_rng(spec[0])
    out = []

    def put(parts, x, y, depth, rot):
        # turned around its own middle, so x, y is where its middle lies
        allv = np.vstack([v for v, _, _ in parts])
        mid = (allv.min(0) + allv.max(0)) / 2
        parts = P.moved([(v - mid, f, t) for v, f, t in parts], rot=rot)
        low = min(float(v[:, 2].min()) for v, _, _ in parts)
        out.extend(P.moved(parts, (x, y, ground(x, y) - low - depth)))

    spec[5](rng, put)
    return join(out, rng)


def build_material(name, png, normal_png, shader):
    img = bpy.data.images.load(png)
    mat = bpy.data.materials.new(name.split("\\")[-1])
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = name
    tex.label = name
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    cut = nt.nodes.new("ShaderNodeMath")     # preview only: the engine's alpha test
    cut.operation = "GREATER_THAN"
    cut.inputs[1].default_value = 0.78
    nt.links.new(tex.outputs["Alpha"], cut.inputs[0])
    nt.links.new(cut.outputs[0], bsdf.inputs["Alpha"])
    nor = nt.nodes.new("ShaderNodeTexImage")
    nor.image = bpy.data.images.load(normal_png)
    nor.image.colorspace_settings.name = "Non-Color"
    flip = nt.nodes.new("ShaderNodeVectorMath")        # Blender's green points up, the texture's down
    flip.operation = "MULTIPLY_ADD"
    flip.inputs[1].default_value, flip.inputs[2].default_value = (1, -1, 1), (0, 1, 0)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], flip.inputs[0])
    nt.links.new(flip.outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    # mark the props as initialised: else the add-on's first-use hook resets eshader to "default" at export
    # (props/material.py _during_creation, root object counted as static)
    mat.xray.version = 1
    mat.xray.eshader = shader
    mat.xray.cshader = "default"
    mat.xray.gamemtl = "default_object"
    return mat


def build_object(name, meshes, size):
    arm_data = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones.new("link")
    eb.head = (0, 0, 0)
    eb.tail = (0, 0, 0.1)
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.xray.isroot = True
    bone = arm_data.bones["link"]
    bx = bone.xray
    bx.gamemtl = "default_object"
    bx.mass.value = MASS
    sh = bx.shape
    sh.type = "1"
    # box in bone space (bone points up = +Y in bone space, X-Ray axes are taken care of by the exporter)
    sh.box_rot = (1, 0, 0, 0, 1, 0, 0, 0, 1)
    sh.box_trn = (0, BOX_Y + BOX_H / 2, 0)
    sh.box_hsz = (BOX[0] * size[0] * BIG, BOX_H / 2, BOX[1] * size[1] * BIG)

    for k, (me, mat) in enumerate(meshes):
        me.materials.append(mat)
        ob = bpy.data.objects.new("%s_mesh%d" % (name, k), me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = arm
        vg = ob.vertex_groups.new(name="link")
        vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
        mod = ob.modifiers.new("Armature", "ARMATURE")
        mod.object = arm
    return arm


def render(name, size, views, relief=None):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = False     # memory: denoiser off (renders crashed with it)
    sc.render.resolution_y = 1000 if name == "catalog" else 600
    sc.render.resolution_x = 1600 if name == "catalog" else 960
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.35, 0.38, 0.42, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    sc.world = world
    sc.view_settings.exposure = 0.9      # about as bright as the game shows it
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    ground = bpy.context.active_object
    if relief:                          # height of uneven ground at x, y (grave mounds)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=99); bpy.ops.object.mode_set(mode="OBJECT")
        for v in ground.data.vertices: v.co.z = relief(v.co.x, v.co.y)
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.13, 0.11, 0.07, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
    ground.data.materials.append(gm)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    os.makedirs(OUT_DIR, exist_ok=True)
    cam.data.clip_start = 0.01
    for view, loc, at in views:
        cam.location = Vector(loc) * size
        d = (Vector(at) - Vector(loc)) * size
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT_DIR, "pile_%s_%s.png" % (name, view))
        bpy.ops.render.render(write_still=True)
    for o in (ground, sun, cam): bpy.data.objects.remove(o)      # the next picture brings its own


def two_links(path):
    """Rewrites the vertices from one bone each to two (the same bone twice). The pile looks and lies the same, but the engine then draws it with its
    skinned shaders, and Atmospherics tags those pixels: the burnt ground (cdr_ground.ps) leaves them out. Does nothing to a file already done."""
    def chunks(b):
        o = 0
        while o < len(b):
            t, size = struct.unpack_from("<II", b, o)
            yield t, b[o + 8:o + 8 + size]
            o += 8 + size

    def pack(items):
        return b"".join(struct.pack("<II", t, len(d)) + d for t, d in items)

    def vertices(d):
        kind, n = struct.unpack_from("<II", d)
        if kind == 2 * 0x12071980: return d
        assert kind == 0x12071980 and len(d) == 8 + 60 * n, (path, hex(kind), n)
        v = np.frombuffer(d, np.uint8, offset=8).reshape(n, 60)
        bone = v[:, 56:58]      # low half of the u32 bone number
        return struct.pack("<II", 2 * 0x12071980, n) + np.hstack([bone, bone, v[:, :48], np.zeros((n, 4), np.uint8), v[:, 48:56]]).tobytes()

    data = open(path, "rb").read()
    out = pack((t, pack((i, pack((k, vertices(x) if k == 3 else x) for k, x in chunks(m))) for i, m in chunks(d)) if t == 9 else d) for t, d in chunks(data))
    open(path, "wb").write(out)


def export(name, arm):
    os.makedirs(OGF_DIR, exist_ok=True)
    path = os.path.join(OGF_DIR, name + ".ogf")
    for o in bpy.context.scene.objects:
        o.select_set(o == arm or o.parent == arm)
    bpy.context.view_layer.objects.active = arm
    res = bpy.ops.xray_export.ogf_file(filepath=path, texture_name_from_image_path=False, export_motions=False)
    two_links(path)
    print("export", res, path, os.path.getsize(path) if os.path.exists(path) else "missing")


VIEWS = (("oblique", (0.85, -1.15, 1.15), (0.0, 0, 0.0)), ("head", (0.95, -0.42, 0.42), (0.24, 0.0, 0.02)))


def catalog():
    """Every part by itself, for a look at the shapes."""
    clear()
    rng = np.random.default_rng(1)
    mask, can = P.mask(rng)
    rows = [[P.skull_human(), P.jaw_human(), P.skull_beast(), P.jaw_beast(), P.skull_pig(), P.skull_sucker(), P.moved(P.skull_gigant(), scale=0.5)],
            [P.skull_beast(snout=0.8, wide=1.35, fang=1.9), P.pelvis(), P.rib_cage(rng, 6, 0.1, 0.006, 0.03), P.vertebra(rng, 0.03), P.scapula(rng, 0.15), P.paw(rng, 0.08), P.hoof(rng, 0.06)],
            [P.helmet(rng), mask, can, P.hose(rng), P.magazine(), P.knife(), P.flask(rng)],
            [P.rifle(rng), [], [], P.tin(rng), P.buckle(), P.plate(rng), P.gadget(), P.cartridge(rng)]]
    out = []
    for r, row in enumerate(rows):
        for c, part in enumerate(row):
            if not part: continue
            low = min(float(v[:, 2].min()) for v, _, _ in part)
            out += P.moved(part, (c * 0.36 - 1.1 + (0.3 if r == 3 and c == 0 else 0), 0.6 - r * 0.40, -low), (0, 0, -60 if r < 2 else 0))
    me = join(out, rng)
    build_object("catalog", [(me, build_material(PARTS_TEX, PARTS_PNG, PARTS_N_PNG, "models\\model"))], (1, 1))
    render("catalog", 1.0, (("all", (0, -2.2, 3.0), (0, 0.0, 0)),))


def main():
    if "catalog" in ARGS: return catalog()
    for name in [a for a in ARGS if a in PILES] or PILES:
        spec = PILES[name]
        clear()
        me, ground = build_mesh(load_height(), spec)
        parts = place_parts(spec, ground)
        for m in (me, parts): m.transform(Matrix.Scale(BIG, 4))
        arm = build_object(name, [(me, build_material(TEX_NAME, TEX_PNG, NORMAL_PNG, "models\\model_aref")),
                                  (parts, build_material(PARTS_TEX, PARTS_PNG, PARTS_N_PNG, "models\\model"))], spec[1:3])
        print("PILE %s: heap %d tris, parts %d tris" % (name, len(me.polygons), len(parts.polygons)))
        if EXPORT: export(name, arm)        # apart from the renders: Cycles crashed now and then (embree4.dll, 2026-12-19)
        else: render(name, spec[1] * BIG, VIEWS)


if __name__ == "__main__": main()
