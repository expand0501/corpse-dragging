"""Corpse Dragging: build the drag motion cdr_drag_pull_0 (crouch walk forward, torso turned to the right,
right arm reaching back-down toward the corpse, left arm free in front).

Legs and pelvis: vanilla cr_walk_fwd_0 (crouch walk, legs part). Every torso-part bone (spine, neck, head,
clavicles, arms, hands) is set per frame to an absolute orientation computed from the rest pose (upright, facing
+Y), so the angles below are exact. Fingers keep the vanilla keys (the rifle grip = a closed hand).

Limits (Expand 2026-12-10): torso <= 90 deg from the feet (less is better), head <= 90 deg from the torso,
the reaching arm <= 15 deg behind the torso's side plane. The script prints the measured values per frame.

Run (portable Blender in F:\\Claude Code\\external):
  blender.exe --background --python cdr_build_drag.py            -> preview PNGs in external\\out\\drag2
  blender.exe --background --python cdr_build_drag.py -- export  -> external\\out\\drag2\\stalker_bandit1a.omf
  add "left" (e.g. "-- left export", "-- left speeds export"): the whole finished motion mirrored, legs included (left
  hand reaching back), motion names cdr_dragl_*: the second dragger of a two-NPC team (2026-12-12); output in
  external\\out\\drag2_left / drag_speeds_left. Only the upper body mirrored put the torso 104-108 deg from the
  vanilla crouch legs (they are turned right; limit 90).
"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector, Quaternion

EXT = r"F:\Claude Code\external"
ACTORS = os.path.join(EXT, "unpacked", "meshes", "actors")
SPEEDS = "speeds" in sys.argv
LEFT = "left" in sys.argv
OUT = os.path.join(EXT, "out", ("drag_speeds" if SPEEDS else "drag2") + ("_left" if LEFT else ""))
os.makedirs(OUT, exist_ok=True)

NAME = "cdr_dragl_pull_0" if LEFT else "cdr_drag_pull_0"
BASE = "cr_walk_fwd_0"
SPEED = 0.55          # motion playback speed: the cycle covers ~1.8 m in 1.83 s at 1.0; the dragger moved ~0.5 m/s with a script motion (run 022415)

# Speed copies (Expand 2026-12-10): a script motion plays at its own fixed rate, so each NPC speed needs its own copy or
# the feet slide. Rate = target m/s / the leg cycle's ground speed at rate 1 (planted foot, measured below and printed).
# Crouch-walk legs up to 1.25 m/s, crouch-run legs (cr_run_fwd_0) from 1.5 m/s (Expand: walk legs step too fast above
# ~1.5). Name = <motion>_s<cm/s>; cdr_scheme picks the copy nearest to the NPC's state speed (0.5 = cdr_drag_pull_0).
SPEED_COPIES = [
    ("cdr_dragl_pull_0" if LEFT else "cdr_drag_pull_0", "cr_walk_fwd_0", (0.75, 1.0, 1.25)),
    ("cdr_dragl_run_0" if LEFT else "cdr_drag_run_0", "cr_run_fwd_0", (1.5, 1.75, 2.0, 2.5, 3.0, 3.5, 4.0)),
]

TORSO_YAW = 45.0      # deg, chest turned to the right of the walking direction (limit 90 from the feet)
TORSO_LEAN = 46.0     # deg, forward bend of the chest
TORSO_SIDE = 14.0     # deg, right shoulder lowered toward the reaching side
SPINE_SHARE = (0.30, 0.65, 1.0)  # share of yaw/lean/side reached at spine, spine1, spine2
NECK_YAW, HEAD_YAW = 0.80, 0.60  # share of TORSO_YAW for neck and head: head turns 20 deg back toward the path
NECK_LEAN, HEAD_LEAN = 0.5, 0.0  # share of TORSO_LEAN: the head looks level

R_DROP = 58.0         # deg, reaching arm below horizontal (world): sets the hand height
R_BACK = 12.0         # deg, reaching arm (upper arm) behind the torso's side plane (limit 15)
R_ELBOW = 8.0         # deg, elbow bend of the reaching arm (toward the torso's front)
R_CLAV_BACK = 8.0     # deg, right shoulder blade pulled back
L_ABDUCT = 30.0       # deg, free arm away from hanging
L_FORWARD = 35.0      # deg, free arm direction measured from straight forward toward the left
L_ELBOW = 45.0        # deg, free arm elbow bend
SWAY_YAW = 3.0        # deg, chest yaw sway with the steps (two steps per cycle)
GROUND_Z = 0.18       # m, a foot below this counts as planted (armature space)
SWAY_ARM = 3.0        # deg, reaching arm sway with the steps

# Try-outs without editing the file: "-- lean=60 drop=75 noprev" (noprev: print the measurements, render nothing)
for _a in sys.argv:
    if _a.startswith("lean="): TORSO_LEAN = float(_a[5:])
    elif _a.startswith("drop="): R_DROP = float(_a[5:])
    elif _a.startswith("elbow="): R_ELBOW = float(_a[6:])
NOPREV = "noprev" in sys.argv

D = math.radians


def rx(a): return Matrix.Rotation(D(a), 3, "X")
def ry(a): return Matrix.Rotation(D(a), 3, "Y")
def rz(a): return Matrix.Rotation(D(a), 3, "Z")


bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.xray_import.ogf(directory=os.path.join(ACTORS, "stalker_bandit") + os.sep, files=[{"name": "stalker_bandit1a.ogf"}], import_motions=False)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.xray_import.omf(directory=ACTORS + os.sep, files=[{"name": "stalker_animation.omf"}], import_motions=True, import_bone_parts=True)
P = arm.pose.bones
REST = {b.name: b.matrix_local.to_3x3() for b in arm.data.bones}


def rest_dir(bone, child):
    return (arm.data.bones[child].head_local - arm.data.bones[bone].head_local).normalized()


def set_world(name, q):
    """Bone orientation = q applied to its rest orientation (armature space), head kept in place."""
    pb = P[name]
    m = (q @ REST[name]).to_4x4()
    m.translation = pb.head
    pb.matrix = m
    bpy.context.view_layer.update()


def aim(q_parent, bone, child, d):
    """Orientation that turns the rest direction bone->child (carried by q_parent) onto d, minimal roll change."""
    cur = q_parent @ rest_dir(bone, child)
    return cur.rotation_difference(d).to_matrix() @ q_parent


def toward(v, w, deg):
    """v turned by deg toward w (both unit), in their plane."""
    w2 = (w - v * v.dot(w)).normalized()
    return (v * math.cos(D(deg)) + w2 * math.sin(D(deg))).normalized()


def ground_speed(act):
    """m/s the planted foot slides back at playback rate 1 (an in-place cycle), motion fps from the action."""
    arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]
    fps = getattr(act.xray, "fps", 30.0) or 30.0
    f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
    prev, vs = None, []
    for f in range(f0, f1 + 1):
        bpy.context.scene.frame_set(f)
        cur = {s: P["bip01_%s_foot" % s].head.copy() for s in "lr"}
        if prev:
            low = min(cur["l"].z, cur["r"].z) + 0.01
            vs += [-(cur[s].y - prev[s].y) * fps for s in "lr" if cur[s].z <= low]
        prev = cur
    vs.sort()
    print("GROUND %s fps %.0f frames %d: %.3f m/s at rate 1" % (act.name, fps, f1 - f0, vs[len(vs) // 2]))
    return vs[len(vs) // 2]


def pose(act):
    """Key the torso pose on act (legs keep the base cycle's keys)."""
    arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]
    f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
    cycle = f1 - f0
    POSED = ["bip01_spine", "bip01_spine1", "bip01_spine2", "bip01_neck", "bip01_head",
             "bip01_r_clavicle", "bip01_r_upperarm", "bip01_r_forearm", "bip01_r_hand",
             "bip01_l_clavicle", "bip01_l_upperarm", "bip01_l_forearm", "bip01_l_hand"]
    frames = {}
    prev = {}
    worst = {"torso_feet": 0.0, "head_torso": 0.0, "arm_back": -99.0}
    hand_pts = []
    for f in range(f0, f1 + 1):
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        ph = 2 * math.pi * 2 * (f - f0) / cycle
        yaw = TORSO_YAW + SWAY_YAW * math.sin(ph)
        qs = None
        for name, k in zip(("bip01_spine", "bip01_spine1", "bip01_spine2"), SPINE_SHARE):
            qs = rz(-yaw * k) @ rx(-TORSO_LEAN * k) @ ry(TORSO_SIDE * k)
            set_world(name, qs)
        q_torso = qs
        set_world("bip01_neck", rz(-yaw * NECK_YAW) @ rx(-TORSO_LEAN * NECK_LEAN))
        set_world("bip01_head", rz(-yaw * HEAD_YAW) @ rx(-TORSO_LEAN * HEAD_LEAN))
        right, fwd, up = q_torso @ Vector((1, 0, 0)), q_torso @ Vector((0, 1, 0)), q_torso @ Vector((0, 0, 1))

        # reaching (right) arm
        q_rc = rz(-yaw) @ rx(-TORSO_LEAN) @ ry(TORSO_SIDE) @ rz(-R_CLAV_BACK)
        set_world("bip01_r_clavicle", q_rc)
        # world aim: R_DROP below horizontal; turned back from the torso's right side as far as R_BACK allows
        # (the torso leans forward, so a lowered arm counts as further forward relative to it)
        drop = R_DROP + SWAY_ARM * math.sin(ph)
        right_h = Vector((right.x, right.y, 0)).normalized()

        def arm_dir(beta):
            h = rz(-beta) @ right_h
            return (h * math.cos(D(drop)) - Vector((0, 0, 1)) * math.sin(D(drop))).normalized()

        lo = 0.0
        hi = math.degrees(right_h.to_2d().angle(Vector((0, -1))))  # never past straight back (world)
        hi = max(0.0, min(hi, 90.0))
        for _ in range(30):
            mid = (lo + hi) / 2
            if math.degrees(math.asin(-arm_dir(mid).dot(fwd))) < R_BACK: lo = mid
            else: hi = mid
        d_up = arm_dir(lo)
        if (f - f0) % 11 == 0: print("ARM f%d world turn back from the chest side %.1f deg" % (f, lo))
        q_up = aim(q_rc, "bip01_r_upperarm", "bip01_r_forearm", d_up)
        set_world("bip01_r_upperarm", q_up)
        d_fo = toward(d_up, fwd, R_ELBOW)
        q_fo = aim(q_up, "bip01_r_forearm", "bip01_r_hand", d_fo)
        set_world("bip01_r_forearm", q_fo)
        set_world("bip01_r_hand", q_fo)

        # free (left) arm
        q_lc = q_torso
        set_world("bip01_l_clavicle", q_lc)
        out = (fwd * math.cos(D(L_FORWARD)) - right * math.sin(D(L_FORWARD))).normalized()
        d_lu = (out * math.sin(D(L_ABDUCT)) - up * math.cos(D(L_ABDUCT))).normalized()
        q_lu = aim(q_lc, "bip01_l_upperarm", "bip01_l_forearm", d_lu)
        set_world("bip01_l_upperarm", q_lu)
        d_lf = toward(d_lu, fwd, L_ELBOW)
        q_lf = aim(q_lu, "bip01_l_forearm", "bip01_l_hand", d_lf)
        set_world("bip01_l_forearm", q_lf)
        set_world("bip01_l_hand", q_lf)

        # limit checks (measured on the posed bones)
        feet = Vector((0, 0, 0))  # planted feet only (a lifted foot's toe points down)
        for s in ("l", "r"):
            if P["bip01_%s_foot" % s].head.z < GROUND_Z:
                t = P["bip01_%s_toe0" % s].head - P["bip01_%s_foot" % s].head
                t.z = 0; feet += t.normalized()
        if feet.length < 0.1: feet = Vector((0, 1, 0))
        chest = (P["bip01_r_upperarm"].head - P["bip01_l_upperarm"].head); chest.z = 0
        chest_fwd = Vector((0, 0, 1)).cross(chest).normalized()
        torso_feet = math.degrees(feet.to_2d().angle_signed(chest_fwd.to_2d()))
        torso_path = math.degrees(Vector((0, 1)).angle_signed(chest_fwd.to_2d()))
        head_fwd = P["bip01_head"].matrix.to_3x3() @ REST["bip01_head"].inverted() @ Vector((0, 1, 0)); head_fwd.z = 0
        head_torso = math.degrees(chest_fwd.to_2d().angle_signed(head_fwd.normalized().to_2d()))
        arm_v = (P["bip01_r_forearm"].head - P["bip01_r_upperarm"].head).normalized()
        arm_back = math.degrees(math.asin(max(-1, min(1, -arm_v.dot(fwd)))))  # + = behind the torso's side plane
        worst["torso_feet"] = max(worst["torso_feet"], abs(torso_feet))
        worst["head_torso"] = max(worst["head_torso"], abs(head_torso))
        worst["arm_back"] = max(worst["arm_back"], arm_back)
        hand_pts.append(P["bip01_r_hand"].head.copy())
        if (f - f0) % 11 == 0:
            print("POSE f%d torso_vs_path %.1f torso_vs_feet %.1f head_vs_torso %.1f arm_back %.1f rhand %s" % (
                f, torso_path, torso_feet, head_torso, arm_back, [round(v, 2) for v in P["bip01_r_hand"].head]))

        for name in POSED:
            pb = P[name]
            e = pb.rotation_euler.copy()
            if name in prev:
                e.make_compatible(prev[name])
            pb.rotation_euler = e
            prev[name] = e.copy()
            pb.keyframe_insert("rotation_euler", frame=f)

    hm = sum(hand_pts, Vector()) / len(hand_pts)
    print("LIMITS max |torso vs feet| %.1f, max |head vs torso| %.1f, max arm behind side plane %.1f" % (
        worst["torso_feet"], worst["head_torso"], worst["arm_back"]))
    print("HAND mean (right, forward, up) = %.2f %.2f %.2f m" % (hm.x, hm.y, hm.z))


def mirror_name(n):
    if "_l_" in n: return n.replace("_l_", "_r_")
    if "_r_" in n: return n.replace("_r_", "_l_")
    return n


def mirror(act):
    """Mirror every bone of act across the character's middle plane (x -> -x), left and right swapped. The rest
    skeleton is symmetric, so bone b gets M @ Q[mirror(b)] @ M on its own rest orientation (Q = pose x rest^-1)."""
    arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]
    f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
    M = Matrix.Diagonal((-1.0, 1.0, 1.0))
    order = sorted(P, key=lambda pb: len(pb.parent_recursive))
    src = {}
    for f in range(f0, f1 + 1):
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        src[f] = {pb.name: (pb.matrix.to_3x3() @ REST[pb.name].inverted(), pb.head.copy()) for pb in P}
    prev = {}
    for f in range(f0, f1 + 1):
        bpy.context.scene.frame_set(f)
        for pb in order:
            q, h = src[f][mirror_name(pb.name)]
            m = ((M @ q @ M) @ REST[pb.name]).to_4x4()
            m.translation = M @ h
            pb.matrix = m
            bpy.context.view_layer.update()
            e = pb.rotation_euler.copy()
            if pb.name in prev: e.make_compatible(prev[pb.name])
            pb.rotation_euler = e
            prev[pb.name] = e.copy()
            pb.keyframe_insert("rotation_euler", frame=f)
            pb.keyframe_insert("location", frame=f)
    hs = []
    for f in range(f0, f1 + 1):
        bpy.context.scene.frame_set(f); hs.append(P["bip01_l_hand"].head.copy())
    hm = sum(hs, Vector()) / len(hs)
    print("MIRRORED %s: left hand mean (right, forward, up) = %.2f %.2f %.2f m" % (act.name, hm.x, hm.y, hm.z))


arm.animation_data_create()
bases = [BASE] if not SPEEDS else [b for _, b, _ in SPEED_COPIES]
for a in list(bpy.data.actions):
    if a.name not in bases:
        bpy.data.actions.remove(a)
names = []
if not SPEEDS:
    act = bpy.data.actions[BASE]; act.name = NAME
    act.slots[0].name_display = "xray"
    act.xray.speed = SPEED
    pose(act)
    if LEFT: mirror(act)
    names.append(NAME)
else:
    for motion, base, targets in SPEED_COPIES:
        src = bpy.data.actions[base]
        g = ground_speed(src)
        src.slots[0].name_display = "xray"
        pose(src)
        if LEFT: mirror(src)
        for i, v in enumerate(targets):
            act = src if i == len(targets) - 1 else src.copy()
            act.name = "%s_s%03d" % (motion, round(v * 100))
            act.slots[0].name_display = "xray"
            act.xray.speed = round(v / g, 3)
            names.append(act.name)
            print("COPY %s legs %s rate %.3f -> %.2f m/s" % (act.name, base, act.xray.speed, v))
act = bpy.data.actions[names[0]]
arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]
f0 = int(round(act.frame_range[0]))

mc = arm.xray.motions_collection
for i in reversed(range(len(mc))):
    mc.remove(i)
for n in names:
    mc.add().name = n

if "export" in sys.argv:
    bpy.ops.xray_export.omf(directory=OUT, processed=True)
    print("EXPORTED", os.listdir(OUT))
elif not NOPREV:
    scn = bpy.context.scene
    scn.render.engine = "BLENDER_WORKBENCH"
    scn.render.resolution_x, scn.render.resolution_y = 520, 520
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.2
    views = {
        "side": ((6, 0, 0.7), (math.pi / 2, 0, math.pi / 2)),      # from the right
        "back": ((0, -6, 0.7), (math.pi / 2, 0, 0)),               # from behind (corpse side)
        "top": ((0, 0, 6), (0, 0, 0)),
        "persp": ((3.5, -3.5, 2.2), (D(70), 0, D(45))),
    }
    for frame in (f0, f0 + 14, f0 + 28):
        scn.frame_set(frame)
        for v, (loc, rot) in views.items():
            cam.location = loc; cam.rotation_euler = rot; cam.data.ortho_scale = 2.6 if v == "persp" else 2.2
            scn.render.filepath = os.path.join(OUT, "%s_%d.png" % (v, frame))
            bpy.ops.render.render(write_still=True)
    print("PREVIEWS", OUT)
