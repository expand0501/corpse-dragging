"""Corpse Dragging: the stalker rig shared by the motion builders that pose the body per frame (cdr_build_fire.py, cdr_build_toss.py, cdr_build_dig.py).

Importing it loads the actor model and the vanilla motions into an empty Blender scene. +Y = forward, +X = right, m.
"""
import math, os, struct, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cdr_ogf

EXT = r"F:\Claude Code\external"
ACTORS = os.path.join(EXT, "unpacked", "meshes", "actors")
MODEL = os.path.join(ACTORS, "stalker_bandit", "stalker_bandit1a.ogf")
HANG_R = ((0.31, 0.03, 0.97), (0.05, 0.10, -1.0), (0, 1, 0))
THUMB_OPEN = (-30, -15, -5)            # degrees per joint: the thumb lies along the handle, not in its slot

D = math.radians
def rx(a): return Matrix.Rotation(D(a), 3, "X")
def rz(a): return Matrix.Rotation(D(a), 3, "Z")


bpy.ops.wm.read_homefile(use_empty=True)
bpy.context.preferences.addons["io_scene_xray"].preferences.custom_owner_name = "Expand"  # else PC and user name go into the file
bpy.ops.xray_import.ogf(directory=os.path.dirname(MODEL) + os.sep, files=[{"name": os.path.basename(MODEL)}], import_motions=False)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.xray_import.omf(directory=ACTORS + os.sep, files=[{"name": "stalker_animation.omf"}], import_motions=True, import_bone_parts=True)
P = arm.pose.bones
REST = {b.name: b.matrix_local.to_3x3() for b in arm.data.bones}
HEAD = {b.name: b.head_local.copy() for b in arm.data.bones}
arm.animation_data_create()


def use(act):
    arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]


use(bpy.data.actions["norm_idle_0"])
bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
STAND = {pb.name: (pb.rotation_euler.copy(), pb.location.copy()) for pb in P}


def set_world(name, q):
    pb = P[name]
    m = (q @ REST[name]).to_4x4()
    m.translation = pb.head
    pb.matrix = m
    bpy.context.view_layer.update()


def frame3(d, t):
    """Columns: finger direction, thumb direction made square to it, their cross product."""
    d = Vector(d).normalized(); t = Vector(t); t = (t - d * t.dot(d)).normalized()
    return Matrix((d, t, d.cross(t))).transposed()


def hand_rest(s):
    h, a, b = (HEAD["bip01_%s_%s" % (s, n)] for n in ("hand", "finger1", "finger2"))
    return frame3((a + b) / 2 - h, a - b)


def arm_to(s, wrist, d, t, fist, q_torso, pole=(0.55, -0.55, -1.0), thumb=0):
    """Two-bone arm: shoulder -> elbow (down, out, back) -> wrist; hand oriented by finger and thumb direction."""
    up, fo, ha = ("bip01_%s_%s" % (s, n) for n in ("upperarm", "forearm", "hand"))
    set_world("bip01_%s_clavicle" % s, q_torso)
    sh, w = P[up].head.copy(), Vector(wrist)
    # the shoulder blade follows a far reach
    reach = (w - sh).normalized()
    cl = P["bip01_%s_clavicle" % s].head
    out = (sh - cl).normalized()
    far = max(0.0, min(1.0, ((w - sh).length - 0.40) / 0.12))
    q_cl = out.rotation_difference((out + reach * 0.35 * far).normalized()).to_matrix() @ q_torso
    set_world("bip01_%s_clavicle" % s, q_cl)
    sh = P[up].head.copy()
    l1, l2 = (HEAD[fo] - HEAD[up]).length, (HEAD[ha] - HEAD[fo]).length
    v = w - sh; n = min(v.length, (l1 + l2) * 0.985); miss = v.length - n; v.normalize()
    a = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    side = 1 if s == "r" else -1
    pole = Vector((pole[0] * side, pole[1], pole[2])); pole = (pole - v * pole.dot(v)).normalized()
    el = sh + v * a + pole * math.sqrt(max(0.0, l1 * l1 - a * a))
    for bone, child, tip, parent in ((up, fo, el, q_cl), (fo, ha, sh + v * n, None)):
        if parent is None: parent = q_up
        cur = parent @ (HEAD[child] - HEAD[bone]).normalized()
        q = cur.rotation_difference((tip - P[bone].head).normalized()).to_matrix() @ parent
        set_world(bone, q)
        if bone == up: q_up = q
    q_h = frame3(d, t) @ hand_rest(s).transposed()
    set_world(ha, q_h)
    axis = (frame3(d, t) @ Vector((0, 1, 0))) * side
    for fi, curl in (("finger0", (15, 45, 70)), ("finger1", (60, 130, 170)), ("finger2", (60, 130, 170))):
        for k, joint in enumerate(("", "1", "2")):
            c = 12 + (curl[k] - 12) * fist
            if fi == "finger0": c += (THUMB_OPEN[k] - c) * thumb
            set_world("bip01_%s_%s%s" % (s, fi, joint), Matrix.Rotation(D(c), 3, axis) @ q_h)
    return q_h, miss


def spine(lean, yaw):
    q = None
    for name, k in zip(("bip01_spine", "bip01_spine1", "bip01_spine2"), (0.35, 0.7, 1.0)):
        q = rz(yaw * k) @ rx(-lean * k)
        set_world(name, q)
    set_world("bip01_neck", rz(yaw) @ rx(-lean - 6))
    set_world("bip01_head", rz(yaw) @ rx(-lean - 14))      # looks down at the body
    return q


def between(keys, f):
    for a, b in zip(keys, keys[1:]):
        if a[0] <= f <= b[0]:
            t = (f - a[0]) / (b[0] - a[0])
            return a, b, t * t * (3 - 2 * t)


def lerp(a, b, t):
    if isinstance(a, tuple): return tuple(lerp(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def mirrored(h):
    return tuple((-p[0], p[1], p[2]) for p in h)


def build(name, keys, pose):
    act = bpy.data.actions["cr_walk_fwd_0"].copy()      # flags and bone part of the base the drag motion uses
    act.name = name
    act.slots[0].name_display = "xray"
    act.xray.speed = 1.0
    use(act)
    bpy.context.view_layer.update()      # else the first update of the loop puts the base pose over frame 0
    last = keys[-1][0]
    prev, rows, miss = {}, {}, 0
    for f in range(last + 1):
        for pb in P:
            pb.rotation_euler, pb.location = STAND[pb.name]
        bpy.context.view_layer.update()
        miss = max(miss, pose(f))
        rows[f] = {pb.name: (pb.rotation_euler.copy(), pb.location.copy()) for pb in P}
    for f, row in rows.items():
        for n, (e, l) in row.items():
            if n in prev: e.make_compatible(prev[n])
            prev[n] = e
            P[n].rotation_euler, P[n].location = e, l
            P[n].keyframe_insert("rotation_euler", frame=f)
            P[n].keyframe_insert("location", frame=f)
    print("MOTION %s %d frames, range %s, farthest missed wrist target %.3f m" % (name, last, tuple(act.frame_range), miss))
    return act


def keep_only(acts):
    """Only these motions stay in the file: what the .omf export writes."""
    mc = arm.xray.motions_collection
    for i in reversed(range(len(mc))): mc.remove(i)
    for a in acts: mc.add().name = a.name
    for a in list(bpy.data.actions):
        if a not in acts: bpy.data.actions.remove(a)


def export(acts, out):
    use(acts[0])
    bpy.ops.xray_export.omf(directory=out, processed=True)
    print("EXPORTED", os.listdir(out))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def curve(i, f, KEYS):
    """Column i of the keys at frame f: cubic through the keys with the slope of their neighbours, so a swing does not stop in its middle."""
    n = next(k for k in range(len(KEYS) - 1) if KEYS[k][0] <= f <= KEYS[k + 1][0])
    val = lambda k: np.array(KEYS[k][i], float)
    def slope(k):
        if k in (0, len(KEYS) - 1): return val(k) * 0
        a, b = val(k) - val(k - 1), val(k + 1) - val(k)
        s = (val(k + 1) - val(k - 1)) / (KEYS[k + 1][0] - KEYS[k - 1][0])
        return np.where(a * b > 0, s, 0)           # a turning point stays one: no overshoot
    h = KEYS[n + 1][0] - KEYS[n][0]
    t = (f - KEYS[n][0]) / h
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * val(n) + (t ** 3 - 2 * t ** 2 + t) * h * slope(n)
            + (3 * t ** 2 - 2 * t ** 3) * val(n + 1) + (t ** 3 - t ** 2) * h * slope(n + 1))


FEET = {}                              # standing pose of the legs, read once


def stand_feet():
    for s in "lr":
        ft = "bip01_%s_foot" % s
        FEET[s] = (P[ft].head.copy(), P[ft].matrix.to_3x3() @ REST[ft].transposed())
    FEET["hips"] = (P["bip01_pelvis"].matrix.copy(), P["bip01_pelvis"].matrix.to_3x3() @ REST["bip01_pelvis"].transposed())


def stand_foot(s):
    return rz(-12 if s == "r" else 12) @ FEET[s][1]


def leg_to(s, ankle, q_hips, q_foot=None, out=0.45):
    """q_foot: world rotation of the foot off its rest pose (toes ahead, sole flat), None = as it stands; out: how far the knee goes out."""
    th, ca, ft = ("bip01_%s_%s" % (s, n) for n in ("thigh", "calf", "foot"))
    hip = P[th].head.copy()
    l1, l2 = (HEAD[ca] - HEAD[th]).length, (HEAD[ft] - HEAD[ca]).length
    v = ankle - hip; n = min(v.length, (l1 + l2) * 0.998); miss = v.length - n; v.normalize()
    a = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    pole = Vector((out if s == "r" else -out, 1, 0)); pole = (pole - v * pole.dot(v)).normalized()     # knees forward and out
    kn = hip + v * a + pole * math.sqrt(max(0.0, l1 * l1 - a * a))
    q = q_hips
    for bone, child, tip in ((th, ca, kn), (ca, ft, hip + v * n)):
        cur = q @ (HEAD[child] - HEAD[bone]).normalized()
        q = cur.rotation_difference((tip - P[bone].head).normalized()).to_matrix() @ q
        set_world(bone, q)
    set_world(ft, q_foot or stand_foot(s))
    return miss


def engine_bind():
    """Bone -> (3x3 columns i j k, position) of the bind pose, from the model's IK data (engine setXYZi, parent * local)."""
    c = dict(cdr_ogf.chunks(open(MODEL, "rb").read()))
    b, p = c[13], 4
    names = []
    for _ in range(struct.unpack_from("<I", b, 0)[0]):
        s = []
        for _ in range(2):
            e = b.index(b"\0", p); s.append(b[p:e].decode("latin-1").lower()); p = e + 1
        p += 60
        names.append(s)
    b, p, out = c[16], 0, {}
    for n, parent in names:
        ver = struct.unpack_from("<I", b, p)[0]
        p = b.index(b"\0", p + 4) + 1 + 112 + 72 + (4 if ver > 0 else 0)
        v = struct.unpack_from("<6f", b, p); p += 24 + 16
        h, pi, bb = -v[1], -v[0], -v[2]
        m, t = hpb(h, pi, bb), np.array(v[3:6])
        if parent: pm, pt = out[parent]; m, t = pm @ m, pm @ t + pt
        out[n] = (m, t)
    return out


def hpb(h, p, b):
    sh, ch, sp, cp, sb, cb = math.sin(h), math.cos(h), math.sin(p), math.cos(p), math.sin(b), math.cos(b)
    i = (ch * cb - sp * sh * sb, -cp * sb, sp * ch * sb + sh * cb)
    j = (sp * sh * cb + ch * sb, cp * cb, sh * sb - sp * ch * cb)
    k = (-cp * sh, sp, cp * ch)
    return np.array((i, j, k)).T


def to_hpb(m):
    i, j, k = m.T
    return -math.atan2(k[0], k[2]), -math.atan2(-k[1], math.hypot(j[1], i[1])), -math.atan2(i[1], j[1])


S = np.array(((1, 0, 0), (0, 0, 1), (0, 1, 0)), float)      # Blender (right, forward, up) <-> engine (right, up, forward)
