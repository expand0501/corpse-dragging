"""Corpse Dragging: the cigarette thrown forward at the end of a smoke next to a soaked body (plan: docs\\notes.md, "Cigarette animations to be remade").

The hand is the throw of the player's match (cdr_hud_hands_match.omf: Animated Campfire Ignition 2.1, used with permission), frames FROM to TO.
The cigarette is our own model; its motion holds it in that hand and lets it fly on to a body 3.2 m away, as cdr_player flies the ember.
FDDA Redone's hand and cigarette are only shown in the preview, for the passage from its motion to ours.

Run:  blender.exe --background --python cdr_build_cig.py -- [clip] [export] [out=<folder>]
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
ASNEN = "F:\\GAMMA\\mods\\Asnen's and Grok's Better Cigarettes Animations\\gamedata\\"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = next((a[4:] for a in ARGS if a.startswith("out=")), os.path.join(EXT, "out", "pov", "cig"))
os.makedirs(OUT, exist_ok=True)

FROM, LEAVE, TO = 82, 88, 103   # frames of cdr_hmatch: first of ours, the fingers let go, last of ours
HUD_FOV, WORLD_FOV = 0.45, 75   # FDDA Redone's hands view while smoking; the world's view the way is worked out for
SPEED, GRAVITY = 6, 9.8         # as FLY_SPEED and GRAVITY of cdr_player
EYE, BODY, TOP = 1.65, 3.2, 0.15  # m: eye above the ground, body ahead, its middle above the ground
LONG, THICK = 0.0816, 0.0043    # the cigarette, m: length, radius (as FDDA Redone's)
HOLD = 0.006                    # m from the filter's end to the fingers
AHEAD = 0.8                     # how far the lit end points ahead instead of along the match
TURN = 330                      # degrees it turns over in flight
BLEND = 0.125                   # s: from FDDA Redone's pose into ours
K = math.tan(math.radians(WORLD_FOV / 2)) / math.tan(math.radians(HUD_FOV * 83 / 2))

bpy.ops.wm.read_homefile(use_empty=True)
scn = bpy.context.scene
bpy.ops.xray_import.ogf(directory=os.path.join(H, "hands") + os.sep, files=[{"name": "wpn_hand_01.ogf"}], import_motions=False)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
P = arm.pose.bones


def update(): bpy.context.view_layer.update()


def motion(folder, name, onto):
    """The first motion of an .omf, as an action of this armature."""
    bpy.context.view_layer.objects.active = onto; onto.select_set(True)
    old = set(bpy.data.actions.keys())
    bpy.ops.xray_import.omf(directory=folder, files=[{"name": name}], import_motions=True, import_bone_parts=False)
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


hand = motion(os.path.join(GD, HUD), "cdr_hud_hands_match.omf", arm)[0]
HAND = poses(arm, hand, range(FROM, TO + 1))
stick, sm = item("cdr_hud_match.ogf", os.path.join(GD, "meshes", "dynamics", "cdr") + os.sep)
STICK = poses(stick, "itm_ignit", range(FROM, TO + 1))
sm = [o for o in sm if [g.name for g in o.vertex_groups] == ["match"]][0]

# the cigarette in the view frame (right, ahead, up), its own +Y from the filter to the lit end
AT = {}
for f in range(FROM, LEAVE + 1):
    put(arm, HAND[f]); hang(stick, STICK[f], (0, -0.005, 0))
    e = sm.evaluated_get(bpy.context.evaluated_depsgraph_get()); v = np.array([e.matrix_world @ x.co for x in e.data.vertices])
    c = v.mean(0); u = np.linalg.svd(v - c)[2][0]; t = (v - c) @ u
    ends = sorted((Vector(c + u * t.min()), Vector(c + u * t.max())), key=lambda p: p.x)   # the head is the left end
    along = (ends[0] - ends[1]).normalized()
    axis = (along + Vector((0, AHEAD, 0))).normalized()
    AT[f] = Matrix.Translation(ends[1] - axis * HOLD) @ frame(axis, Vector((0, 0, 1))).to_4x4()
# the flight: the way of the script's ember, seen through the narrower view of the hands. k moves it further off at the same place of the
# picture, so that it also gets the size it has in the world
mid = AT[LEAVE] @ Vector((0, LONG / 2, 0))
tip = AT[LEAVE] @ Vector((0, LONG, 0))
print("BUTT (cdr_player, right, up, ahead): %.3f, %.3f, %.3f" % (tip.x, tip.z, tip.y))
pitch = math.atan2(EYE - TOP, BODY)
fw, up = Vector((math.cos(pitch), -math.sin(pitch))), Vector((math.sin(pitch), math.cos(pitch)))
start = Vector((0, EYE)) + fw * mid.y + up * mid.z * K
end = Vector((BODY, TOP)); secs = (BODY - start.x) / SPEED
print("FLIGHT %.2f s, lands at frame %.1f" % (secs, LEAVE + secs * 30))
spin = AT[LEAVE].to_3x3()
for f in range(LEAVE + 1, TO + 1):
    t = min((f - LEAVE) / 30 / secs, 1)
    p = start.lerp(end, t); p.y += GRAVITY / 2 * secs * secs * t * (1 - t)
    r = p - Vector((0, EYE)); far = 1 + (K - 1) * min((f - LEAVE) / 4, 1)
    view = Vector((mid.x * (1 - t), r.dot(fw), r.dot(up) / K)) * far
    rot = Matrix.Rotation(math.radians(-TURN * t), 3, "X") @ spin
    AT[f] = Matrix.Translation(view - rot @ Vector((0, LONG / 2, 0))) @ rot.to_4x4()
# the same in the item's root, which hangs on lead_gun
LOCAL = {}
for f in AT:
    put(arm, HAND[f]); LOCAL[f] = (arm.matrix_world @ P["lead_gun"].matrix @ MATRIX_BONE.inverted()).inverted() @ AT[f]


def cigarette():
    """Tube along +Y. v of the texture runs from the filter's end (0) to the lit end (1)."""
    n = 14
    rows = [(0, 0, 0.0), (0, 1, 0.02), (0.27, 1, 0.27), (0.28, 1, 0.28), (0.93, 1, 0.92), (0.985, 0.93, 0.97), (1, 0.6, 0.99), (1.003, 0, 1.0)]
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


if "clip" in ARGS:
    exec(open(os.path.join(HERE, "cdr_cig_preview.py")).read())
print("DONE")
