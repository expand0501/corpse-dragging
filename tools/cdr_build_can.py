"""Corpse Dragging: the jerry can in the player's hands (first-person pour): meshes\\dynamics\\cdr\\cdr_hud_can.ogf.

Vanilla dynamics\\balon\\kanistra (same texture, not copied), smaller, lid and clamp swung open, a dark mouth in the neck. A model in the player's
hands must be an animated one, so it has one bone and one motion `idle` that keeps still: the hands carry it (bone lead_gun, cdr_build_pov.py).

Run:  blender.exe --background --python cdr_build_can.py -- [out=<file.ogf>]
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cdr_ogf

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SRC = r"F:\Claude Code\external\unpacked\anomaly\meshes\dynamics\balon\kanistra.ogf"
OUT = next((a[4:] for a in ARGS if a.startswith("out=")), os.path.join(os.path.dirname(HERE), "src", "gamedata", "meshes", "dynamics", "cdr", "cdr_hud_can.ogf"))
SCALE = 0.58                            # = CAN_SCALE in cdr_build_pov.py
HINGE = Vector((0, -0.110, 0.560))      # model axes (x across, -y spout side, z up), unscaled: the lid turns about x here
LID_OPEN, CLAMP_OPEN = 105, 105         # degrees, up and back toward the handle
MOUTH = 0.005                           # m, the dark disc lies this deep in the neck
DARK_UV = (0.2109, 0.6016)              # darkest place of prop\prop_kanistra

src = cdr_ogf.submeshes(SRC)[0]
pos = src["pos"][:, [0, 2, 1]].astype(float); nrm = src["nrm"][:, [0, 2, 1]].astype(float); uv = src["uv"].astype(float)
tri = src["tri"][:, ::-1]
# the parts of the mesh: triangles joined over equal points
_, at = np.unique(np.round(pos, 4), axis=0, return_inverse=True); at = at.ravel()
up = list(range(at.max() + 1))
def root(a):
    while up[a] != a: a = up[a]
    return a
for t in tri:
    for k in t[1:]: up[root(at[k])] = root(at[t[0]])
part = np.array([root(at[t[0]]) for t in tri])
size = {p: (pos[np.unique(tri[part == p])].min(0), pos[np.unique(tri[part == p])].max(0), (part == p).sum()) for p in np.unique(part)}
by_count = {n: p for p, (_, _, n) in size.items()}
lid, clamp, neck = by_count[40], by_count[142], by_count[16]    # triangles of each part in the vanilla file
turned = {lid: LID_OPEN, clamp: CLAMP_OPEN}

V, N, UV, T = [], [], [], []
def add(points, normals, uvs, tris):
    n = len(V); V.extend(points); N.extend(normals); UV.extend(uvs); T.extend([[n + k for k in t] for t in tris])
for p in size:
    ids = np.unique(tri[part == p]); where = {k: i for i, k in enumerate(ids)}
    m = Matrix.Rotation(math.radians(-turned.get(p, 0)), 3, "X")
    add([m @ (Vector(pos[k]) - HINGE) + HINGE for k in ids], [m @ Vector(nrm[k]) for k in ids], [tuple(uv[k]) for k in ids],
        [[where[k] for k in t] for t in tri[part == p]])
# neck: inner wall (the neck seen from inside) and the dark disc
ids = np.unique(tri[part == neck]); P = {k: Vector(pos[k]) for k in ids}
mid = sum(P.values(), Vector()) / len(P)
axis = Vector((0, -0.52, 0.85)).normalized()
rim = sorted({tuple(round(x, 4) for x in v) for v in P.values() if (v - mid).dot(axis) > 0}, key=lambda v: math.atan2(v[0] - mid.x, (Vector(v) - mid).dot(axis.cross(Vector((1, 0, 0))))))
centre = sum((Vector(v) for v in rim), Vector()) / len(rim)
print("NECK rim %d points, centre %s, lowest lip %s" % (len(rim), tuple(round(x, 3) for x in centre), min(rim, key=lambda v: v[1])))
ring = [centre + (Vector(v) - centre) * 0.86 for v in rim]
deep = [v - axis * MOUTH for v in ring]
n = len(ring)
add([Vector(v) for v in rim] + ring, [axis] * 2 * n, [DARK_UV] * 2 * n, [t for i in range(n) for t in ([i, (i + 1) % n, n + (i + 1) % n], [i, n + (i + 1) % n, n + i])])
add(ring + deep, [(centre - v).normalized() for v in ring] * 2, [DARK_UV] * 2 * n, [t for i in range(n) for t in ([i, (i + 1) % n, n + (i + 1) % n], [i, n + (i + 1) % n, n + i])])
add(deep, [axis] * n, [DARK_UV] * n, [[0, i, i + 1] for i in range(1, n - 1)])
# every new triangle faces the way its normal points
for i, t in enumerate(T):
    a, b, c = (Vector(V[k]) for k in t)
    if (b - a).cross(c - a).dot(Vector(N[t[0]]) + Vector(N[t[1]]) + Vector(N[t[2]])) < 0 and i >= len(tri): T[i] = t[::-1]

bpy.ops.wm.read_homefile(use_empty=True)
bpy.context.preferences.addons["io_scene_xray"].preferences.custom_owner_name = "Expand"
scn = bpy.context.scene
me = bpy.data.meshes.new("can"); me.from_pydata([tuple(Vector(v) * SCALE) for v in V], [], T)
layer = me.uv_layers.new(name="Texture")
for l in me.loops: u = UV[l.vertex_index]; layer.data[l.index].uv = (u[0], 1 - u[1])
for p in me.polygons: p.use_smooth = True
me.normals_split_custom_set_from_vertices([tuple(Vector(v).normalized()) for v in N])
mat = bpy.data.materials.new("can"); mat.use_nodes = True
tex = mat.node_tree.nodes.new("ShaderNodeTexImage"); tex.name = "prop\\prop_kanistra"     # the exporter takes the node's name
tex.image = bpy.data.images.new("can", 8, 8)
mat.node_tree.links.new(tex.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
mat.xray.version = 1; mat.xray.eshader = "models\\model"; mat.xray.cshader = "default"; mat.xray.gamemtl = "default_object"
me.materials.append(mat)
data = bpy.data.armatures.new("cdr_hud_can"); arm = bpy.data.objects.new("cdr_hud_can", data); scn.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
e = data.edit_bones.new("link"); e.head = (0, 0, 0); e.tail = (0, 0, 0.1)
bpy.ops.object.mode_set(mode="OBJECT")
arm.xray.isroot = True
bx = data.bones["link"].xray; bx.gamemtl = "default_object"; bx.mass.value = 1
bx.shape.type = "1"; bx.shape.box_rot = (1, 0, 0, 0, 1, 0, 0, 0, 1); bx.shape.box_trn = (0, 0.17, 0); bx.shape.box_hsz = (0.05, 0.17, 0.11)
ob = bpy.data.objects.new("can", me); scn.collection.objects.link(ob); ob.parent = arm
ob.vertex_groups.new(name="link").add(list(range(len(me.vertices))), 1.0, "REPLACE")
ob.modifiers.new("Armature", "ARMATURE").object = arm
grp = data.collections.new("default"); grp.assign(data.bones["link"])
act = bpy.data.actions.new("idle"); arm.animation_data_create(); arm.animation_data.action = act
pb = arm.pose.bones["link"]; pb.rotation_mode = "ZXY"
for f in (0, 1, 2): pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_euler", frame=f)
arm.xray.motions_collection.add().name = "idle"
for o in (arm, ob): o.select_set(True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
print("EXPORT", bpy.ops.xray_export.ogf_file(filepath=OUT, texture_name_from_image_path=False, export_motions=True), len(V), "verts", len(T), "tris")
top = cdr_ogf.chunks(open(OUT, "rb").read())
print("CHUNKS", [(hex(c), len(d)) for c, d in top], "type", dict(top)[1][1])
for m in cdr_ogf.submeshes(OUT): print("MESH", m["texture"], m["shader"], len(m["pos"]), np.round(m["pos"].min(0), 3), np.round(m["pos"].max(0), 3))
