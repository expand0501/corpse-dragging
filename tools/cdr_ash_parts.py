"""Corpse Dragging: burnt bones and equipment for the ash piles, built from formulas (runs inside Blender: openvdb, bpy).

Every part function returns a list of (verts, faces, tile): metres, z up, a skull looks along +x. `tile` is a name of
cdr_ash_parts_texture.TILES, or a list with one name per face. Shapes with hollows (skulls, mask, pelvis) are distance fields
turned into a mesh and reduced; everything else is a tube, a turned profile or an extruded outline.
"""
import math

import bmesh
import bpy
import numpy as np
import openvdb

# ---------------------------------------------------------------- distance fields (p = three coordinate arrays)


def ell(c, r):
    def f(p):
        q = [(p[i] - c[i]) / r[i] for i in range(3)]
        k = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2)
        return (k - 1) * min(r)
    return f


def cap(a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float)
    rb = ra if rb is None else rb
    d = b - a

    def f(p):
        t = np.clip(sum((p[i] - a[i]) * d[i] for i in range(3)) / (d @ d), 0, 1)
        return np.sqrt(sum((p[i] - a[i] - d[i] * t) ** 2 for i in range(3))) - (ra + (rb - ra) * t)
    return f


def box(c, half, rnd):
    def f(p):
        q = [np.abs(p[i] - c[i]) - half[i] + rnd for i in range(3)]
        out = np.sqrt(sum(np.maximum(x, 0) ** 2 for x in q))
        return out + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - rnd
    return f


def both(make, *args):
    """The same shape left and right of the middle plane."""
    flip = lambda v: (v[0], -v[1], v[2])
    return [make(*args), make(*[flip(a) if i < (2 if make is cap else 1) else a for i, a in enumerate(args)])]


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def solid(add, cut, lo, hi, tris, k=0.018, res=64, tile="bone_brown", dark="bone_black", hard=(), scale=1.0):
    """Union of `add` (blended over k m) and `hard` (not blended) minus `cut`; faces on the cut surfaces get the tile `dark`."""
    lo, hi = np.array(lo, float), np.array(hi, float)
    h = float((hi - lo).max()) / res
    n = np.ceil((hi - lo) / h).astype(int) + 1
    p = np.meshgrid(*[lo[i] + np.arange(n[i]) * h for i in range(3)], indexing="ij")
    d = add[0](p)
    for f in add[1:]: d = smin(d, f(p), k)
    for f in hard: d = np.minimum(d, f(p))
    for f in cut: d = np.maximum(d, -f(p))
    grid = openvdb.FloatGrid(1.0)
    grid.copyFromArray(d / h)
    pts, tri, quad = grid.convertToPolygons(isovalue=0.0)
    me = bpy.data.meshes.new("part")
    me.from_pydata(pts.tolist(), [], tri.tolist() + quad.tolist())
    ob = bpy.data.objects.new("part", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, tris / max(1, 2 * len(quad) + len(tri)))
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mm = ev.to_mesh()
    verts = np.array([v.co[:] for v in mm.vertices]) * h + lo
    faces = [tuple(f.vertices) for f in mm.polygons]
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob)
    cen = np.array([verts[list(f)].mean(0) for f in faces]).T
    inside = np.zeros(len(faces), bool)
    for f in cut: inside |= np.abs(f(cen)) < h * 0.9
    return [(verts * scale, faces, [dark if i else tile for i in inside])]


# ---------------------------------------------------------------- tubes, turned and extruded shapes


def tube(points, radii, sides=6, flat=1.0, tile="bone_brown"):
    """Sweep along points; flat < 1 squeezes the section across the curve's own plane."""
    pts = np.array(points, float)
    n = len(pts)
    radii = np.broadcast_to(radii, (n,))
    tan = np.gradient(pts, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    bend = np.cross(pts[n // 2] - pts[0], pts[-1] - pts[0])
    up = bend / np.linalg.norm(bend) if np.linalg.norm(bend) > 1e-7 else np.array([0, 0, 1.0])
    if abs(up @ tan[0]) > 0.9: up = np.array([1.0, 0, 0])
    verts, faces = [], []
    for i in range(n):
        side = np.cross(tan[i], up)
        side /= np.linalg.norm(side)
        v = np.cross(side, tan[i])
        for s in range(sides):
            t = 2 * math.pi * s / sides
            verts.append(pts[i] + radii[i] * (math.cos(t) * side * flat + math.sin(t) * v))
    for i in range(n - 1):
        for s in range(sides):
            a, b = i * sides + s, i * sides + (s + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces += [tuple(range(sides)), tuple((n - 1) * sides + s for s in range(sides))]
    return [(np.array(verts), faces, tile)]


def lathe(profile, seg=12, tile="steel", squash=1.0):
    """Turned around z: profile = (radius, z) from one end to the other; open where a radius is above 0 at the end."""
    verts, faces = [], []
    for r, z in profile:
        for s in range(seg):
            t = 2 * math.pi * s / seg
            verts.append((r * math.cos(t), r * math.sin(t) * squash, z))
    for i in range(len(profile) - 1):
        for s in range(seg):
            a, b = i * seg + s, i * seg + (s + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    return [(np.array(verts), faces, tile)]


def slab(outline, thick, tile="steel", bevel=0.0):
    """Outline in x-z, extruded along y, the two sides a little smaller (bevel)."""
    o = np.array(outline, float)
    c = o.mean(0)
    small = c + (o - c) * (1 - bevel)
    rows = [(small, -thick / 2), (o, -thick / 2 + thick * 0.2), (o, thick / 2 - thick * 0.2), (small, thick / 2)]
    n = len(o)
    verts = [(x, y, z) for ring, y in rows for x, z in ring]
    faces = [(i * n + s, i * n + (s + 1) % n, (i + 1) * n + (s + 1) % n, (i + 1) * n + s) for i in range(3) for s in range(n)]
    faces += [tuple(range(n)), tuple(3 * n + s for s in range(n))]
    return [(np.array(verts), faces, tile)]


def moved(parts, at=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """rot = degrees around x, then y, then z."""
    a, b, c = (math.radians(v) for v in rot)
    rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    m = rz @ ry @ rx
    return [((v * scale) @ m.T + np.array(at), f, t) for v, f, t in parts]


def rough(parts, rng, amount):
    """Uneven burnt surface: every point moved a little."""
    return [(v + rng.normal(0, amount, v.shape), f, t) for v, f, t in parts]


# ---------------------------------------------------------------- bones


def long_bone(rng, l, r, tile="bone_brown", broken=False):
    """Thin shaft, thick ends; broken = one end snapped off to a point."""
    t = np.array([0, 0.03, 0.10, 0.2, 0.5, 0.8, 0.90, 0.97, 1.0])
    k = np.array([1.1, 1.75, 1.6, 1.05, 0.9, 1.05, 1.6, 1.8, 1.1])
    if broken:
        t, k = t[:6] * 0.8 / 0.8, np.array([1.1, 1.75, 1.6, 1.05, 0.9, 0.35])
    bow = rng.uniform(-0.05, 0.05) * l
    return rough(tube([((x - 0.5) * l, bow * math.sin(math.pi * x), 0) for x in t], k * r, 7, 0.85, tile), rng, r * 0.07)


def rib(rng, radius, r, tile="bone_brown", sweep=150, n=7):
    """Arc in the y-z plane, starting at the spine (0, 0, 0)."""
    a = np.radians(np.linspace(100, 100 - sweep, n))
    pts = [(0.12 * radius * i / n, radius * math.cos(x) * 0.9, radius * (math.sin(x) - 1) + 0.0) for i, x in enumerate(a)]
    return rough(tube(pts, np.linspace(1.0, 0.75, n) * r, 5, 0.5, tile), rng, r * 0.06)


def vertebra(rng, r, tile="bone_brown"):
    """Body with three spines, axis along x."""
    out = moved(lathe([(0.01 * r, -0.6 * r), (r, -0.6 * r), (0.8 * r, 0), (r, 0.6 * r), (0.01 * r, 0.6 * r)], 8, tile), rot=(0, 90, 0))
    for end in ((0, 0, 2.6), (-0.3, 1.9, 0.7), (-0.3, -1.9, 0.7)):
        out += tube([(0, 0, 0.3 * r), (end[0] * r, end[1] * r, end[2] * r)], [0.42 * r, 0.2 * r], 4, 0.6, tile)
    return out


def spine(rng, n, r, step, tile="bone_brown", bend=0.0):
    out = []
    for i in range(n):
        out += moved(vertebra(rng, r * rng.uniform(0.9, 1.05), tile), (i * step, bend * (i / n) ** 2, rng.uniform(-0.15, 0.15) * r),
                     (rng.uniform(-18, 18), rng.uniform(-8, 8), rng.uniform(-8, 8)))
    return out


def rib_cage(rng, pairs, radius, r, step, tiles=("bone_brown", "bone_white", "bone_black"), keep=0.8):
    """Ribs in pairs along x from the first, some missing, some broken short; the spine lies on top of the arcs."""
    out = []
    for i in range(pairs):
        size = radius * (0.75 + 0.35 * math.sin(math.pi * (i + 0.7) / pairs))
        for side in (1, -1):
            if rng.random() > keep: continue
            part = rib(rng, size, r, tiles[rng.integers(len(tiles))], rng.uniform(70, 165))
            out += moved([(v * np.array([1, side, 1]), f, t) for v, f, t in part], (i * step, 0, 0), (0, rng.uniform(-22, -8), rng.uniform(-7, 7)))
    return out


def claw(rng, l, tile="bone_black"):
    t = np.linspace(0, 1, 6)
    return tube([(l * x, 0, 0.28 * l * math.sin(math.pi * x * 0.8)) for x in t], l * 0.13 * (1 - t * 0.9), 6, 0.6, tile)


def paw(rng, size, claws=3, tile="bone_brown"):
    """Foot bones spread like a fan, each with a claw."""
    out = []
    for i in range(claws):
        a = (i - (claws - 1) / 2) * 17 + rng.uniform(-4, 4)
        finger = long_bone(rng, size, size * 0.075, tile) + moved(claw(rng, size * 0.55), (size * 0.56, 0, 0))
        out += moved(moved(finger, (size * 0.6, 0, 0)), rot=(0, 0, a))
    return out


def hoof(rng, size):
    out = []
    for side in (1, -1):
        out += moved(lathe([(0.01 * size, 0), (0.42 * size, 0), (0.30 * size, 0.6 * size), (0.2 * size, 0.75 * size), (0.01 * size, 0.75 * size)],
                           8, "soot", 0.6), (0, side * 0.27 * size, 0))
    return out + moved(long_bone(rng, size * 2.2, size * 0.16), (0, 0, 1.6 * size), (0, 90, 0))


def scapula(rng, l, tile="bone_brown"):
    blade = slab([(-0.5 * l, -0.05 * l), (-0.42 * l, 0.30 * l), (0.0, 0.22 * l), (0.45 * l, 0.07 * l), (0.5 * l, -0.06 * l), (0.1 * l, -0.16 * l)],
                 0.035 * l, tile, 0.06)
    return moved(blade + tube([(-0.4 * l, 0.02 * l, 0.1 * l), (0.45 * l, 0.09 * l, 0.02 * l)], 0.03 * l, 4, 1, tile), rot=(90, 0, 0))


def pelvis(tile="bone_brown", scale=1.0):
    add = [box((0, 0, 0.03), (0.02, 0.035, 0.035), 0.015)]                                     # sacrum
    add += both(ell, (0.0, 0.075, 0.055), (0.022, 0.055, 0.062))
    add += both(cap, (0.015, 0.085, 0.01), (0.06, 0.02, -0.055), 0.014, 0.011)
    add += both(cap, (0.0, 0.09, 0.005), (0.01, 0.06, -0.085), 0.016, 0.014)
    add += both(cap, (0.01, 0.06, -0.085), (0.06, 0.02, -0.06), 0.010)
    cut = both(ell, (0.028, 0.078, 0.065), (0.022, 0.05, 0.05)) + both(ell, (0.03, 0.105, 0.0), (0.02, 0.018, 0.018))
    return solid(add, cut, (-0.07, -0.15, -0.12), (0.09, 0.15, 0.13), 420, 0.015, 60, tile, tile, scale=scale)


# ---------------------------------------------------------------- skulls


def teeth(y_half, x, z, n, r, l, curve=8.0):
    out = []
    for i in range(n):
        y = -y_half + 2 * y_half * i / (n - 1)
        xx = x - curve * y * y
        out.append(cap((xx, y, z), (xx, y, z - l), r, r * 0.7))
    return out


def skull_human(tile="bone_white", hole=1, tris=900, scale=1.0):
    add = [ell((-0.015, 0, 0.020), (0.094, 0.072, 0.074)), box((0.052, 0, -0.035), (0.026, 0.040, 0.045), 0.02),
           box((0.064, 0, -0.070), (0.020, 0.027, 0.017), 0.014), cap((0.070, 0.044, 0.004), (0.077, 0, 0.0), 0.010), cap((0.070, -0.044, 0.004), (0.077, 0, 0.0), 0.010)]
    add += both(cap, (0.058, 0.050, -0.036), (-0.012, 0.068, -0.034), 0.0075)
    cut = both(ell, (0.084, 0.031, -0.020), (0.038, 0.0185, 0.0165)) + [ell((0.090, 0, -0.048), (0.030, 0.0105, 0.016))]
    cut += [ell((-0.04, 0.070 * hole, 0.055), (0.030, 0.026, 0.024))] if hole else []
    cut += both(ell, (0.022, 0.066, -0.018), (0.024, 0.016, 0.026))                              # temples
    return solid(add, cut, (-0.125, -0.085, -0.115), (0.105, 0.085, 0.105), tris, 0.02, 84, tile, hard=teeth(0.023, 0.083, -0.080, 8, 0.0042, 0.012, 18), scale=scale)


def jaw_human(tile="bone_brown", scale=1.0):
    add = both(cap, (-0.030, 0.050, 0.045), (-0.020, 0.046, 0.0), 0.0085) + both(cap, (-0.020, 0.046, 0.0), (0.048, 0.020, -0.006), 0.0105)
    add += [cap((0.048, 0.020, -0.006), (0.048, -0.020, -0.006), 0.012)]
    up = [cap((0.055 - 18 * y * y, y, 0.0), (0.055 - 18 * y * y, y, 0.015), 0.0042, 0.003) for y in np.linspace(-0.022, 0.022, 8)]
    return solid(add, [ell((0.2, 0, 0), (0.01, 0.01, 0.01))], (-0.05, -0.07, -0.03), (0.08, 0.07, 0.065), 320, 0.01, 64, tile, hard=up, scale=scale)


def skull_beast(tile="bone_white", snout=1.0, wide=1.0, fang=1.0, tris=900, scale=1.0, gnaw=False):
    """Dog, cat, chimera (short, wide, long fangs), rat (gnaw: front teeth)."""
    s, w = snout, wide
    add = [ell((-0.050, 0, 0.012), (0.056, 0.037 * w, 0.037)), cap((-0.010, 0, 0.002), (0.108 * s, 0, -0.014), 0.030 * w, 0.0175 * w), cap((-0.105, 0, 0.034), (-0.030, 0, 0.046), 0.005)]
    add += both(cap, (0.030 * s, 0.026 * w, -0.012), (-0.022, 0.056 * w, -0.013), 0.0065) + both(cap, (-0.022, 0.056 * w, -0.013), (-0.072, 0.036 * w, -0.008), 0.0065)
    cut = both(ell, (0.006, 0.036 * w, 0.013), (0.022, 0.016 * w, 0.016)) + both(ell, (-0.032, 0.041 * w, 0.0), (0.024, 0.009, 0.020))
    cut += [ell((0.124 * s, 0, -0.003), (0.020, 0.0095 * w, 0.010))]
    if gnaw:
        hard = both(cap, (0.112 * s, 0.005, -0.020), (0.116 * s, 0.005, -0.060), 0.0055, 0.004)
    else:
        hard = both(cap, (0.098 * s, 0.015 * w, -0.018), (0.104 * s, 0.017 * w, -0.030 - 0.026 * fang), 0.0062, 0.0015)
        for x in (0.022, 0.038, 0.054, 0.070): hard += both(cap, (x * s, 0.022 * w - 0.06 * (x - 0.02), -0.022), (x * s, 0.022 * w - 0.06 * (x - 0.02), -0.036), 0.0055, 0.002)
    return solid(add, cut, (-0.118, -0.072 * w, -0.075 - 0.02 * (fang - 1)), (0.135 * max(1, s), 0.072 * w, 0.06), tris, 0.012, 90, tile, hard=hard, scale=scale)


def jaw_beast(tile="bone_brown", snout=1.0, wide=1.0, fang=1.0, scale=1.0):
    s, w = snout, wide
    add = both(cap, (-0.055, 0.038 * w, 0.030), (-0.040, 0.036 * w, 0.0), 0.007) + both(cap, (-0.040, 0.036 * w, 0.0), (0.100 * s, 0.010 * w, 0.0), 0.009, 0.0075)
    hard = both(cap, (0.096 * s, 0.013 * w, 0.0), (0.104 * s, 0.015 * w, 0.014 + 0.022 * fang), 0.0055, 0.0015)
    for x in (0.0, 0.02, 0.04, 0.06): hard += both(cap, (x * s, 0.0295 * w - 0.17 * x * w, 0.004), (x * s, 0.0295 * w - 0.17 * x * w, 0.018), 0.005, 0.002)
    return solid(add, [ell((0.4, 0, 0), (0.01, 0.01, 0.01))], (-0.075, -0.06 * w, -0.02), (0.12 * max(1, s), 0.06 * w, 0.05 + 0.02 * (fang - 1)), 340, 0.008, 72, tile, hard=hard, scale=scale)


def skull_pig(tile="bone_white", tris=900, scale=1.0):
    add = [ell((-0.085, 0, 0.055), (0.060, 0.058, 0.070)), cap((-0.060, 0, 0.030), (0.170, 0, -0.030), 0.058, 0.027), box((0.06, 0, -0.045), (0.10, 0.026, 0.016), 0.012)]
    add += both(cap, (0.020, 0.045, -0.015), (-0.060, 0.078, 0.005), 0.012) + both(cap, (-0.060, 0.078, 0.005), (-0.115, 0.060, 0.030), 0.011)
    cut = both(ell, (-0.035, 0.062, 0.050), (0.026, 0.022, 0.022)) + [box((0.225, 0, -0.03), (0.03, 0.06, 0.06), 0.004)] + both(ell, (0.190, 0.011, -0.026), (0.030, 0.008, 0.012))
    cut += both(ell, (-0.080, 0.064, 0.030), (0.030, 0.012, 0.026))
    out = solid(add, cut, (-0.155, -0.10, -0.075), (0.205, 0.10, 0.135), tris, 0.02, 92, tile)
    for side in (1, -1):                                                                        # tusks
        pts = [(0.115 + 0.03 * math.sin(x * 2.0), side * (0.028 + 0.045 * x), -0.035 + 0.085 * x ** 1.6) for x in np.linspace(0, 1, 6)]
        out += tube(pts, 0.0115 * (1 - 0.85 * np.linspace(0, 1, 6)), 6, 0.8, "bone_white")
    return [(v * scale, f, t) for v, f, t in out]


def skull_sucker(tile="bone_white", tris=950, scale=1.2):
    """Long head, slanted sockets, an open round mouth without jaws."""
    add = [ell((-0.030, 0, 0.030), (0.105, 0.066, 0.070)), box((0.048, 0, -0.035), (0.030, 0.038, 0.060), 0.022)]
    add += both(cap, (0.060, 0.048, 0.016), (0.074, 0.006, -0.004), 0.012) + both(cap, (0.054, 0.046, -0.030), (-0.020, 0.064, -0.020), 0.009)
    add += both(cap, (0.050, 0.040, -0.050), (0.058, 0.026, -0.112), 0.011, 0.005)
    cut = both(ell, (0.080, 0.030, -0.014), (0.034, 0.020, 0.013)) + [ell((0.080, 0, -0.084), (0.052, 0.023, 0.034))] + both(ell, (0.018, 0.064, -0.006), (0.024, 0.016, 0.026))
    parts = solid(add, cut, (-0.145, -0.082, -0.125), (0.105, 0.082, 0.11), tris, 0.02, 88, tile)
    for a in np.linspace(0, 2 * math.pi, 10, endpoint=False):                                     # ring of hooked teeth
        parts += tube([(0.070, 0.024 * math.cos(a), -0.084 + 0.035 * math.sin(a)), (0.083, 0.012 * math.cos(a), -0.084 + 0.018 * math.sin(a))], [0.005, 0.001], 4, 1, "bone_white")
    return [(v * scale, f, t) for v, f, t in parts]


def skull_gigant(tile="bone_white", tris=1300, scale=1.0):
    add = [ell((-0.060, 0, 0.070), (0.200, 0.195, 0.150)), box((0.100, 0, -0.030), (0.070, 0.130, 0.095), 0.055), cap((0.150, -0.12, 0.060), (0.150, 0.12, 0.060), 0.036)]
    add += both(cap, (0.120, 0.135, -0.020), (-0.040, 0.185, 0.0), 0.026)
    cut = both(ell, (0.195, 0.070, 0.012), (0.080, 0.038, 0.030)) + [ell((0.190, 0, -0.045), (0.050, 0.030, 0.026))] + both(ell, (0.040, 0.180, 0.030), (0.055, 0.040, 0.055))
    return solid(add, cut, (-0.28, -0.23, -0.20), (0.22, 0.23, 0.25), tris, 0.05, 88, tile, hard=teeth(0.095, 0.168, -0.115, 7, 0.016, 0.045, 5), scale=scale)


# ---------------------------------------------------------------- equipment of stalkers


def helmet(rng):
    out = lathe([(0.004, 0.118), (0.055, 0.108), (0.093, 0.078), (0.113, 0.035), (0.120, 0.0), (0.126, -0.012), (0.118, -0.010), (0.106, 0.030),
                 (0.087, 0.070), (0.050, 0.098), (0.004, 0.107)], 18, "rust", 0.86)
    v, f, t = out[0]
    dent = np.exp(-((v[:, 0] - 0.07) ** 2 + (v[:, 1] - 0.05) ** 2 + (v[:, 2] - 0.08) ** 2) / 0.0012)
    t = ["soot" if 5 * 18 <= i else "rust" for i in range(len(f))]
    return rough([(v - dent[:, None] * np.array([0.5, 0.4, 0.6]) * 0.028, f, t)], rng, 0.0007)


def mask(rng):
    """Gas mask, face up: shrunken rubber, two eye rings, the filter on its side."""
    add = [ell((0, 0, 0), (0.075, 0.072, 0.105)), cap((0.05, 0, -0.050), (0.092, 0.0, -0.066), 0.032, 0.030)]
    cut = [ell((-0.012, 0, 0), (0.068, 0.062, 0.095)), box((-0.07, 0, 0), (0.06, 0.15, 0.15), 0.003)] + both(ell, (0.07, 0.033, 0.026), (0.04, 0.0235, 0.0235))
    out = solid(add, cut, (-0.03, -0.085, -0.12), (0.13, 0.085, 0.12), 750, 0.02, 84, "rubber", "soot")
    for side in (1, -1):
        a = np.linspace(0, 2 * math.pi, 15)[:-1]
        ring = [(0.066 - 0.012 * abs(math.cos(x)) + (0.004 if math.cos(x) * side < 0 else -0.006), side * 0.033 + 0.027 * math.cos(x), 0.026 + 0.027 * math.sin(x)) for x in a]
        out += loop(ring, 0.0045, "steel")
    can = lathe([(0.002, 0.0), (0.020, 0.0), (0.020, 0.012), (0.044, 0.016), (0.046, 0.026), (0.043, 0.030), (0.043, 0.050), (0.046, 0.054), (0.044, 0.066), (0.002, 0.064)], 16, "rust")
    return moved(out, rot=(0, -80, 0)), can


def loop(points, r, tile, sides=5):
    """Closed ring."""
    pts = np.array(points, float)
    n = len(pts)
    cen = pts.mean(0)
    ax = np.cross(pts[0] - cen, pts[n // 4] - cen)
    ax /= np.linalg.norm(ax)
    verts, faces = [], []
    for i in range(n):
        out = pts[i] - cen
        out /= np.linalg.norm(out)
        for s in range(sides):
            t = 2 * math.pi * s / sides
            verts.append(pts[i] + r * (math.cos(t) * out + math.sin(t) * ax))
    for i in range(n):
        for s in range(sides):
            a, b, j = i * sides + s, i * sides + (s + 1) % sides, ((i + 1) % n) * sides
            faces.append((a, b, j + (s + 1) % sides, j + s))
    return [(np.array(verts), faces, tile)]


def hose(rng, l=0.34, r=0.015):
    t = np.linspace(0, 1, 25)
    pts = [(l * (x - 0.5), 0.07 * math.sin(x * 5.0), 0.010 * math.sin(x * 9)) for x in t]
    return tube(pts, r * (1 + 0.22 * (np.arange(25) % 2)), 7, 1, "rubber")


def magazine():
    a = np.linspace(0, 0.75, 6)
    inner = [(0.20 * math.sin(x) - 0.0, 0.20 * (1 - math.cos(x))) for x in a]
    outer = [(0.26 * math.sin(x), -0.06 + 0.26 * (1 - math.cos(x))) for x in a]
    return slab(inner + outer[::-1], 0.026, "rust", 0.07)


def rifle(rng):
    """What fire leaves of an AK: the wood and plastic are gone. Lies on its side, muzzle to +x, about 0.8 m."""
    out = slab([(-0.14, -0.030), (-0.14, 0.018), (-0.12, 0.030), (0.10, 0.030), (0.13, 0.016), (0.13, -0.030)], 0.034, "steel", 0.06)
    out += tube([(0.12, 0, 0.004), (0.50, 0, 0.004)], 0.0085, 8, 1, "steel") + tube([(0.12, 0, 0.030), (0.33, 0, 0.030)], 0.0095, 7, 1, "rust")
    out += tube([(0.50, 0, 0.004), (0.54, 0, 0.004)], [0.0125, 0.0135], 8, 1, "steel")
    out += slab([(0.315, 0.0), (0.315, 0.040), (0.345, 0.036), (0.355, 0.0)], 0.022, "steel", 0.08)
    out += slab([(0.455, 0.0), (0.460, 0.060), (0.472, 0.060), (0.485, 0.0)], 0.014, "steel", 0.08)
    out += moved(magazine(), (0.045, 0, -0.030), (0, 62, 0))
    out += loop([(-0.085, 0, -0.032), (-0.085, 0, -0.058), (-0.030, 0, -0.058), (-0.022, 0, -0.032)], 0.0028, "steel", 4)
    out += tube([(-0.14, 0, 0.006), (-0.36, 0, -0.030)], 0.006, 6, 1, "rust") + tube([(-0.14, 0, -0.018), (-0.35, 0, -0.085)], 0.006, 6, 1, "rust")
    out += tube([(-0.36, 0, -0.018), (-0.352, 0, -0.105)], 0.010, 6, 0.8, "rust")
    return moved(out, rot=(90, 0, 0))


def knife():
    return moved(slab([(0.0, -0.013), (0.0, 0.013), (0.13, 0.013), (0.17, 0.0), (0.15, -0.010)], 0.005, "steel", 0.12)
                 + slab([(-0.10, -0.006), (-0.10, 0.006), (0.0, 0.007), (0.0, -0.007)], 0.005, "rust", 0.05) + slab([(-0.006, -0.024), (-0.006, 0.024), (0.006, 0.024), (0.006, -0.024)], 0.012, "rust", 0.05), rot=(90, 0, 0))


def flask(rng):
    return rough(lathe([(0.003, 0), (0.050, 0.002), (0.056, 0.012), (0.056, 0.125), (0.045, 0.150), (0.018, 0.162), (0.016, 0.180), (0.019, 0.181), (0.019, 0.196), (0.002, 0.197)], 14, "steel", 0.58), rng, 0.0010)


def tin(rng):
    return rough(lathe([(0.002, 0.006), (0.044, 0.005), (0.048, 0.0), (0.048, 0.010), (0.045, 0.012), (0.045, 0.060), (0.048, 0.062), (0.048, 0.070), (0.044, 0.070), (0.043, 0.020), (0.002, 0.018)], 14, "rust"), rng, 0.0010)


def cartridge(rng, fired=True):
    p = [(0.0005, 0), (0.0062, 0), (0.0062, 0.003), (0.0058, 0.004), (0.0055, 0.030), (0.0040, 0.034), (0.0040, 0.040)]
    return moved(lathe(p + ([(0.0030, 0.030)] if fired else [(0.0036, 0.046), (0.0005, 0.056)]), 7, "brass"), rot=(90, 0, 0))


def buckle():
    return loop([(-0.024, -0.030, 0), (-0.024, 0.030, 0), (0.024, 0.030, 0), (0.024, -0.030, 0)], 0.0032, "steel", 4) + tube([(0, -0.03, 0), (0, 0.03, 0)], 0.0028, 4, 1, "steel")


def plate(rng):
    """Armour plate, a little bent."""
    xs, out, n = np.linspace(-0.145, 0.145, 7), [], 7
    top = [(x, 0.012 - 1.1 * x * x * 0.8) for x in xs]
    verts, faces = [], []
    for y, cutc in ((-0.125, 0.0), (0.085, 0.0), (0.125, 0.045)):
        for dz in (0, -0.009):
            for x, z in top:
                verts.append((np.clip(x, -0.145 + cutc, 0.145 - cutc), y, z + dz))
    row = lambda i, d: (i * 2 + d) * n
    for i in range(2):
        for s in range(n - 1):
            for d in (0, 1): faces.append((row(i, d) + s, row(i, d) + s + 1, row(i + 1, d) + s + 1, row(i + 1, d) + s))
        for s in (0, n - 1): faces.append((row(i, 0) + s, row(i, 1) + s, row(i + 1, 1) + s, row(i + 1, 0) + s))
    for i in (0, 2):
        for s in range(n - 1): faces.append((row(i, 0) + s, row(i, 0) + s + 1, row(i, 1) + s + 1, row(i, 1) + s))
    return rough([(np.array(verts), faces, "rust")], rng, 0.0010)


def gadget():
    """Melted PDA: case, sunken screen, a stump of an antenna."""
    return slab([(-0.065, -0.040), (-0.065, 0.040), (0.062, 0.042), (0.066, -0.036)], 0.022, "rubber", 0.07) \
        + moved(slab([(-0.040, -0.027), (-0.040, 0.027), (0.036, 0.027), (0.036, -0.027)], 0.004, "steel", 0.02), (0, -0.0115, 0)) + tube([(0.064, 0, 0.03), (0.105, 0.004, 0.034)], 0.0035, 5, 1, "steel")
