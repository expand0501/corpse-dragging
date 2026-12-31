"""Corpse Dragging: the cigarette thrown forward at the end of a smoke next to a soaked body (docs\\notes.md, "Cigarette animations to be remade").

The hand is the throw of the player's match (cdr_hud_hands_match.omf: Animated Campfire Ignition 2.1, used with permission), frames FROM to TO:
meshes\\anomaly_weapons\\hud_hands_animation\\cdr_hud_hands_cig.omf. It begins while FDDA Redone's hand, after the last puff, is down at the lower
edge and its cigarette out of the picture (BEFORE): there its cigarette goes for good. Ours, dynamics\\cdr\\cdr_cig.ogf, is flown to the body through
the world by cdr_player, from below the lower edge on (LAUNCH). A motion of the hands needs an item, else FDDA Redone's stays: cdr_cig_none.ogf, too
small to be seen. FDDA Redone's hand and cigarette are only shown in the preview.

Run:  blender.exe --background --python cdr_build_cig.py -- [clip] [long] [export] [out=<folder>]      (long: the preview after the long smoke)
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cdr_ogf
from io_scene_xray.formats.motions.const import MATRIX_BONE

HERE = os.path.dirname(os.path.abspath(__file__))
GD = os.path.join(os.path.dirname(HERE), "src", "gamedata")
EXT = r"F:\Claude Code\external"
H = os.path.join(EXT, "unpacked", "anomaly", "meshes", "anomaly_weapons")
HUD = os.path.join("meshes", "anomaly_weapons", "hud_hands_animation") + os.sep
CIG = os.path.join("meshes", "dynamics", "weapons", "wpn_eat", "injectors") + os.sep
FDDA = "F:\\GAMMA\\mods\\40- Food Drugs and Drinks Animations FDDA - Feel_Fried\\gamedata\\"
FDDA_R = "F:\\GAMMA\\mods\\447- FDDA Redone - lizzardman\\gamedata\\"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = next((a[4:] for a in ARGS if a.startswith("out=")), os.path.join(EXT, "out", "pov", "cig"))
os.makedirs(OUT, exist_ok=True)

FROM, TO = 82, 98               # frames of cdr_hmatch: first of ours, the hand is out of the picture again
LAUNCH = 5                      # frame of ours at which the cigarette starts
BEFORE = 0.82                   # s before the end of FDDA Redone's motion ours begins (= THROW in cdr_player)
HUD_FOV, WORLD_FOV = 0.45, 75   # FDDA Redone's hands view while smoking; the world's view the way is worked out for
SPEED, GRAVITY = 6, 9.8         # as FLY_SPEED and GRAVITY of cdr_player
EYE, BODY, TOP = 1.65, 3.2, 0.15  # m: eye above the ground, body ahead, its middle above the ground
LONG, THICK = 0.0405, 0.0043    # what is left of the cigarette, m: length, radius (as FDDA Redone's at the end of the smoke)
TURN = 620                      # degrees a second it turns over in flight (= TUMBLE in cdr_player)
BLEND = 0.125                   # s: from FDDA Redone's pose into ours
K = math.tan(math.radians(WORLD_FOV / 2)) / math.tan(math.radians(HUD_FOV * 83 / 2))

bpy.ops.wm.read_homefile(use_empty=True)
scn = bpy.context.scene
bpy.ops.xray_import.ogf(directory=os.path.join(H, "hands") + os.sep, files=[{"name": "wpn_hand_01.ogf"}], import_motions=False)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
P = arm.pose.bones


def update(): bpy.context.view_layer.update()


def motion(folder, name, onto, parts=False):
    """The first motion of an .omf, as an action of this armature."""
    bpy.context.view_layer.objects.active = onto; onto.select_set(True)
    old = set(bpy.data.actions.keys())
    bpy.ops.xray_import.omf(directory=folder, files=[{"name": name}], import_motions=True, import_bone_parts=parts)
    return sorted(set(bpy.data.actions.keys()) - old)


def play(o, name):
    o.animation_data_create(); a = bpy.data.actions[name]; o.animation_data.action = a; o.animation_data.action_slot = a.slots[0]


def poses(o, name, frames):
    play(o, name); r = {}
    for f in frames:
        scn.frame_set(f); update(); r[f] = {b.name: b.matrix_basis.copy() for b in o.pose.bones}
    o.animation_data.action = None
    return r


def put(o, pose):
    for n, m in pose.items(): o.pose.bones[n].matrix_basis = m
    update()


def item(name, folder):
    old = set(bpy.data.objects)
    bpy.ops.xray_import.ogf(directory=folder, files=[{"name": name}], import_motions="cdr" in name)
    new = [o for o in bpy.data.objects if o not in old]
    return next(o for o in new if o.type == "ARMATURE"), [o for o in new if o.type == "MESH"]


def hang(it, pose, offset):
    """What the engine does: the item's root bone on lead_gun."""
    it.matrix_world = arm.matrix_world @ P["lead_gun"].matrix @ MATRIX_BONE.inverted() @ Matrix.Translation(offset)
    put(it, pose); it.pose.bones["link" if "link" in it.pose.bones else it.pose.bones[0].name].matrix = MATRIX_BONE; update()


def frame(axis, side):
    y = axis.normalized(); x = side.cross(y).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


hand = motion(os.path.join(GD, HUD), "cdr_hud_hands_match.omf", arm, True)[0]
HAND = poses(arm, hand, range(FROM, TO + 1))
# FDDA Redone's last frames: its hand, and its cigarette in it
LONG_SMOKE = "long" in ARGS
SMOKE = motion(FDDA_R + HUD, "zzzzzzzzzzzzzzz_anens_cig.omf", arm)
print("HANDS MOTIONS", SMOKE)
fd, fm = item("cigarettes.ogf", FDDA + CIG)
ITEMS = motion(FDDA_R + CIG, "cigar1.omf", fd)
print("ITEM MOTIONS", ITEMS)


def fdda(long):
    hands, thing, last = ("hands_asnen_cigarette_long", "cigarette_long", 1342) if long else ("asnen_cigarette", "cigarette", 592)
    start = last - round(BEFORE * 60); fr = range(start - 24, last + 1)       # it runs at 60 frames a second
    pick = lambda names, n: next(x for x in names if x.split(".")[0] == n)
    return start, last, poses(arm, pick(SMOKE, hands), fr), poses(fd, pick(ITEMS, thing), fr)


def mixed(a, f, k):
    return {b: (lambda p, q: Matrix.LocRotScale(p[0].lerp(q[0], k), p[1].slerp(q[1], k), None))(a[b].decompose(), HAND[f][b].decompose()) for b in a}


EDGE = math.tan(math.radians(HUD_FOV * 83 / 2))
FD = {long: fdda(long) for long in (False, True)}
# the flight, as cdr_player flies it: START is BUTT of the script, the place in the hands' view; in the world it is K times nearer, so that it is
# seen at the same place in the same size
START = Vector((0.03, 0.26, -0.115))     # right, ahead, up
pitch = math.atan2(EYE - TOP, BODY)
fw, up = Vector((math.cos(pitch), -math.sin(pitch))), Vector((math.sin(pitch), math.cos(pitch)))
begin = Vector((0, EYE)) + fw * START.y / K + up * START.z
end = Vector((BODY, TOP)); secs = (BODY - begin.x) / SPEED
print("FLIGHT %.2f s, start at height %.2f" % (secs, START.z / START.y / EDGE))


def way(i):
    """Middle of the cigarette and its turn in the view, i frames after the start of our motion."""
    s = (i - LAUNCH) / 30; t = min(s / secs, 1)
    p = begin.lerp(end, t); p.y += GRAVITY / 2 * secs * secs * t * (1 - t); r = p - Vector((0, EYE))
    return Vector((START.x * (1 - t), r.dot(fw), r.dot(up))), Matrix.Rotation(math.radians(20 - TURN * s) + pitch, 3, "X")


def cigarette():
    """Tube along +Y. v of the texture runs from the filter's end (0) to the lit end (1)."""
    n = 14
    rows = [(0, 0, 0.0), (0, 1, 0.02), (0.54, 1, 0.54), (0.55, 1, 0.55), (0.9, 1, 0.9), (0.985, 0.93, 0.97), (1, 0.6, 0.99), (1.003, 0, 1.0)]
    V, UV = [], []
    for y, r, v in rows:
        for i in range(n + 1):
            a = 2 * math.pi * i / n
            V.append((THICK * r * math.cos(a), LONG * y, THICK * r * math.sin(a))); UV.append((i / n, v))
    T = []
    for j in range(len(rows) - 1):
        for i in range(n):
            a, b = j * (n + 1) + i, (j + 1) * (n + 1) + i
            if rows[j][1]: T.append((a, b + 1, a + 1))
            if rows[j + 1][1]: T.append((a, b, b + 1))
    me = bpy.data.meshes.new("cig"); me.from_pydata(V, [], T)
    uv = me.uv_layers.new(name="Texture")
    for l in me.loops: uv.data[l.index].uv = (UV[l.vertex_index][0], 1 - UV[l.vertex_index][1])
    for p in me.polygons: p.use_smooth = True
    return me


def bake(o, act, rows):
    """Every frame's pose matrices into the action."""
    o.animation_data_create(); o.animation_data.action = act
    if act.slots: o.animation_data.action_slot = act.slots[0]
    if len(act.layers):
        cv = act.layers[0].strips[0].channelbag(act.slots[0]).fcurves
        for c in list(cv): cv.remove(c)
    old = {}
    for f, row in enumerate(rows):
        for n, m in row.items():
            b = o.pose.bones[n]; e = m.to_euler(b.rotation_mode, old[n]) if n in old else m.to_euler(b.rotation_mode); old[n] = e
            b.rotation_euler, b.location = e, m.to_translation()
            b.keyframe_insert("rotation_euler", frame=f); b.keyframe_insert("location", frame=f)


def only(o, names):
    mc = o.xray.motions_collection
    for i in reversed(range(len(mc))): mc.remove(i)
    for n in names: mc.add().name = n
    for x in bpy.data.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o


def export_hand():
    path = os.path.join(GD, HUD, "cdr_hud_hands_cig.omf")
    act = bpy.data.actions[hand].copy(); act.name = "cdr_hcig"       # keeps the flags: it stops at its end
    act.xray.speed = 1.0; act.xray.accrue = act.xray.falloff = 8.0   # 1 / BLEND
    bake(arm, act, [HAND[f] for f in range(FROM, TO + 1)])
    only(arm, [act.name])
    bpy.ops.xray_export.omf_file(filepath=path, processed=True, fmt_ver="cscop", high_quality=True)
    got = motion(os.path.dirname(path) + os.sep, os.path.basename(path), arm)[0]
    R = poses(arm, got, range(TO - FROM + 1)); worst = 0
    for i in R:
        put(arm, HAND[FROM + i]); a = {b.name: b.matrix.translation.copy() for b in P}
        put(arm, R[i]); worst = max(worst, *((a[b.name] - b.matrix.translation).length for b in P))
    print("EXPORT hand: %d bytes, %d frames, accrue %.1f, largest difference after reading it back %.4f m"
          % (os.path.getsize(path), TO - FROM + 1, bpy.data.actions[got].xray.accrue, worst))


def export_cig(name, size):
    path = os.path.join(GD, "meshes", "dynamics", "cdr", name + ".ogf")
    me = cigarette(); me.transform(Matrix.Scale(size, 4) @ Matrix.Translation((0, -LONG / 2, 0)))     # its middle at the model's place
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage"); tex.name = "cdr\\cdr_cig"; tex.image = bpy.data.images.new(name, 8, 8)
    mat.node_tree.links.new(tex.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    mat.xray.version = 1; mat.xray.eshader = "models\\model"; mat.xray.cshader = "default"; mat.xray.gamemtl = "default_object"
    me.materials.append(mat)
    data = bpy.data.armatures.new(name); o = bpy.data.objects.new(name, data); scn.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    e = data.edit_bones.new("link"); e.head = (0, 0, 0); e.tail = (0, 0, 0.02); e.matrix = MATRIX_BONE
    bpy.ops.object.mode_set(mode="OBJECT")
    o.xray.isroot = True
    b = data.bones["link"].xray; b.gamemtl = "default_object"; b.mass.value = 0.01; b.shape.type = "0"     # no shape: nothing collides
    ob = bpy.data.objects.new(name + "_mesh", me); scn.collection.objects.link(ob); ob.parent = o
    ob.vertex_groups.new(name="link").add(list(range(len(me.vertices))), 1.0, "REPLACE")
    ob.modifiers.new("Armature", "ARMATURE").object = o
    data.collections.new("default").assign(data.bones["link"])
    o.pose.bones["link"].rotation_mode = "ZXY"
    if "idle" in bpy.data.actions: bpy.data.actions["idle"].name = "other_idle"
    a = bpy.data.actions.new("idle"); bake(o, a, [{"link": Matrix()}] * 3); a.xray.fps = 30; a.xray.speed = 1.0
    only(o, ["idle"]); ob.select_set(True)
    print("EXPORT", name, bpy.ops.xray_export.ogf_file(filepath=path, texture_name_from_image_path=False, export_motions=True, fmt_version="cscop", hq_export=True))
    for m in cdr_ogf.submeshes(path): print("  MESH", m["texture"], m["shader"], len(m["pos"]), "points", np.round(m["pos"].min(0), 5), np.round(m["pos"].max(0), 5))


if "export" in ARGS:
    export_hand(); export_cig("cdr_cig", 1); export_cig("cdr_cig_none", 0.001)
if "clip" in ARGS:
    exec(open(os.path.join(HERE, "cdr_cig_preview.py")).read())
print("DONE")
