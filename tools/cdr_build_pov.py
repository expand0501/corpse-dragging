"""Corpse Dragging: first-person pour motion of the player (plan: docs\\notes.md, "Player burns a body, first person"). Preview and the
motion file meshes\\anomaly_weapons\\hud_hands_animation\\cdr_hud_hands.omf (motion cdr_hud_pour).

Hands: vanilla wpn_hand_01 (every hand model has the same bones). Can: cdr_hud_can.ogf (cdr_build_can.py, run it first).
Poses are given in the player's level frame: eye = origin, +Y = ahead, +X = right, +Z = up, metres; the view looks PITCH degrees down.
The right fist is rigid on the middle bar of the handle, the left palm on the side of the can that turns to the ground.

Run:  blender.exe --background --python cdr_build_pov.py -- [sheet] [clip] [export] [out=<folder>]
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cdr_ogf

EXT = r"F:\Claude Code\external"
U = os.path.join(EXT, "unpacked", "anomaly")
H = os.path.join(U, "meshes", "anomaly_weapons")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = next((a[4:] for a in ARGS if a.startswith("out=")), os.path.join(EXT, "out", "pov"))
os.makedirs(OUT, exist_ok=True)
D = math.radians

PITCH = 45                              # degrees: how far the player looks down at the body (1.6 m away)
EYE = 1.65                              # m above the ground
HUD_FOV = 0.58                          # hud_fov of the preview; the engine multiplies by 83 = vertical degrees
WORLD_FOV = 55
CAN_SCALE = 0.58                        # 0.35 m tall: a 10 litre can; the full 20 litre one hides the body
BAR = Vector((0.0, 0.03, 0.585))        # can's own axes (x across, -y spout side, z up), unscaled: middle of the middle bar
SPOUT = Vector((0.039, -0.176, 0.518))  # the lip the fuel runs over (cdr_build_can.py prints it)
LEFT_AT = Vector((0.0, -0.165, 0.030))  # left palm: cups the lower edge of the bottom
LEFT_N = Vector((0, 0.75, 0.66))         # into the can there
PALM_L = (0.085, 0.030)                 # m, left hand: wrist to palm centre, palm centre to skin
ELBOW_R = Vector((0.75, -0.5, -0.35))    # right elbow out to the side: the falling fuel stays in sight between can and arm
SHOULDER = {"r": Vector((0.24, -0.05, -0.33)), "l": Vector((-0.21, -0.01, -0.29))}

# frame, grip point, tilt (0 = upright, 90 = lying, spout down), yaw of the pour (+ = right), roll, both shoulders moved (ahead, up)
KEYS = [
    (0,   (0.06, 0.16, -0.92),  56, 66, 0, (-0.08, -0.42)),
    (20,  (0.00, 0.39, -0.48),  65, 70, 0, (0.02, 0.01)),
    (30,  (0.00, 0.395, -0.50), 66, 71, 0, (0.03, 0.00)),
    (46,  (-0.03, 0.42, -0.49), 80, 75, -3, (0.04, 0.00)),
    (64,  (0.02, 0.415, -0.495), 83, 82, -2, (0.03, 0.00)),
    (90,  (-0.045, 0.43, -0.49), 87, 68, -4, (0.05, 0.00)),
    (116, (0.01, 0.415, -0.49), 92, 81, -2, (0.03, 0.00)),
    (136, (-0.04, 0.42, -0.475), 100, 74, -3, (0.04, 0.01)),
    (152, (0.00, 0.395, -0.50), 67, 71, 0, (0.03, 0.00)),
    (159, (0.00, 0.39, -0.505), 65, 70, 0, (0.02, 0.00)),
    (180, (0.06, 0.14, -0.96),  56, 66, 0, (-0.10, -0.46)),
]
STREAM_ON, STREAM_OFF = 42, 143
LOOK = 55                               # preview only: how far the player really looks down, standing right at the body. The hands hang on
                                        # the view, so they stay as built for PITCH; ground, body and falling fuel follow LOOK
BODY_AT = (0.88, 0.46)                  # preview only: the body, right and ahead of the player
FLOW = 0.40                             # m/s: the fuel only runs over the lip, then it falls (Expand 2026-12-31: almost straight down)
LAST = KEYS[-1][0]
MESHES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "gamedata", "meshes")
CAN = os.path.join(MESHES, "dynamics", "cdr", "cdr_hud_can.ogf")

bpy.ops.wm.read_homefile(use_empty=True)
bpy.context.preferences.addons["io_scene_xray"].preferences.custom_owner_name = "Expand"
bpy.ops.xray_import.ogf(directory=os.path.join(H, "hands") + os.sep, files=[{"name": "wpn_hand_01.ogf"}], import_motions=False)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
skin = next(o for o in bpy.data.objects if o.type == "MESH")
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.xray_import.omf(directory=os.path.join(H, "hud_hands_animation") + os.sep,
                        files=[{"name": "wpn_hand_knife_hud_animation.omf"}], import_motions=True, import_bone_parts=True)
P = arm.pose.bones
REST = {b.name: b.matrix_local.to_3x3() for b in arm.data.bones}
HEAD = {b.name: b.head_local.copy() for b in arm.data.bones}
arm.animation_data_create()
scn = bpy.context.scene


def update(): bpy.context.view_layer.update()


def fingers(s):
    return [b.name for b in P if ("%s_finger" % s) in b.name]


knife = bpy.data.actions["knife_idle"]
arm.animation_data.action = knife; arm.animation_data.action_slot = knife.slots[0]
scn.frame_set(0); update()
FIST = {n: P[n].matrix_basis.to_3x3().copy() for n in fingers("r")}
arm.animation_data.action = None
for b in P: b.matrix_basis = Matrix.Identity(4)
update()

# level frame -> view frame (the armature's: view = +Y)
VIEW = Matrix.Rotation(D(PITCH), 3, "X")


def set_world(name, q, at=None):
    m = (q @ REST[name]).to_4x4()
    m.translation = P[name].head if at is None else at
    P[name].matrix = m
    update()


def frame3(d, t):
    d = Vector(d).normalized(); t = Vector(t); t = (t - d * t.dot(d)).normalized()
    return Matrix((d, t, d.cross(t))).transposed()


def fist_geometry():
    """Right fist of the knife pose, in the hand's rest axes: middle of the loop of the fingers, direction little finger -> index."""
    for n in fingers("r"): P[n].matrix_basis = FIST[n].to_4x4()
    update()
    w, loops = HEAD["r_hand"], []
    for k in "1234":
        a, b, c = (P["bip01_r_finger%s%s" % (k, j)].head for j in ("", "1", "2"))
        loops.append((a, b, c))
    mid = lambda t: (t[0] + t[1] + t[2]) / 3
    axis = (mid(loops[0]) - mid(loops[3])).normalized()
    centre = sum((mid(t) for t in loops), Vector()) / 4
    return centre - w, axis, ((loops[1][0] + loops[2][0]) / 2 - w).normalized()


GRIP_C, GRIP_AXIS, GRIP_D = fist_geometry()
print("FIST centre %s axis %s along %s" % tuple(tuple(round(x, 3) for x in v) for v in (GRIP_C, GRIP_AXIS, GRIP_D)))


def curve(i, f):
    n = next(k for k in range(len(KEYS) - 1) if KEYS[k][0] <= f <= KEYS[k + 1][0])
    val = lambda k: np.array(KEYS[k][i], float)
    def slope(k):
        if k in (0, len(KEYS) - 1): return val(k) * 0
        a, b = val(k) - val(k - 1), val(k + 1) - val(k)
        s = (val(k + 1) - val(k - 1)) / (KEYS[k + 1][0] - KEYS[k - 1][0])
        return np.where(a * b > 0, s, 0)
    h = KEYS[n + 1][0] - KEYS[n][0]; t = (f - KEYS[n][0]) / h
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * val(n) + (t ** 3 - 2 * t ** 2 + t) * h * slope(n)
            + (3 * t ** 2 - 2 * t ** 3) * val(n + 1) + (t ** 3 - t ** 2) * h * slope(n + 1))


def can_pose(f):
    """Rotation and origin of the can in the level frame."""
    grip, tilt, yaw, roll = Vector(curve(1, f)), float(curve(2, f)), float(curve(3, f)), float(curve(4, f))
    if STREAM_ON < f < STREAM_OFF:       # the can gulps air
        tilt += 0.9 * math.sin(f * 0.95); grip.z += 0.0015 * math.sin(f * 0.95 + 1)
    r = Matrix.Rotation(D(-yaw), 3, "Z") @ Matrix.Rotation(D(-tilt), 3, "X") @ Matrix.Rotation(D(roll), 3, "Y") @ Matrix.Rotation(math.pi, 3, "Z")
    return r, grip - r @ BAR * CAN_SCALE


def two_bone(s, sh, w, pole):
    up, fo, ha = s + "_upperarm", s + "_forearm", s + "_hand"
    l1, l2 = (HEAD[fo] - HEAD[up]).length, (HEAD[ha] - HEAD[fo]).length
    v = w - sh; n = min(v.length, (l1 + l2) * 0.99); miss = v.length - n; v.normalize()
    a = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    pole = (pole - v * pole.dot(v)).normalized()
    return sh + v * a + pole * math.sqrt(max(0.0, l1 * l1 - a * a)), sh + v * n, miss


def twist_about(q, axis):
    """Angle of the turn of rotation q about the unit axis (swing-twist)."""
    q = q.to_quaternion()
    a = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(axis), q.w)
    return (a + math.pi) % (2 * math.pi) - math.pi


def arm_to(s, sh, wrist, q_h, pole):
    """Shoulder and wrist in the view frame; q_h: rotation of the hand off its rest pose. Returns miss, wrist bend, forearm turn (degrees)."""
    up, fo, ha, tw = (s + n for n in ("_upperarm", "_forearm", "_hand", "_forearm_twist"))
    el, w, miss = two_bone(s, sh, wrist, pole)
    set_world(s + "_clavicle", Matrix.Identity(3), sh - (HEAD[up] - HEAD[s + "_clavicle"]))
    q = Matrix.Identity(3)
    rot = {}
    for bone, child, a, b in ((up, fo, sh, el), (fo, ha, el, w)):
        cur = q @ (HEAD[child] - HEAD[bone]).normalized()
        q = cur.rotation_difference((b - a).normalized()).to_matrix() @ q
        rot[bone] = q
    ax = (w - el).normalized()
    turn = twist_about(q_h @ rot[fo].transposed(), ax)
    set_world(up, rot[up])
    set_world(fo, Matrix.Rotation(turn * 0.35, 3, ax) @ rot[fo])
    set_world(tw, Matrix.Rotation(turn * 0.8, 3, ax) @ rot[fo])
    set_world(ha, q_h)
    along = q_h @ (GRIP_D if s == "r" else Vector((-GRIP_D.x, GRIP_D.y, GRIP_D.z)))
    return miss, math.degrees(along.angle(ax)), math.degrees(turn)


HAND_L = (HEAD["bip01_l_finger2"] - HEAD["l_hand"]).normalized()
ACROSS_L = (HEAD["bip01_l_finger1"] - HEAD["bip01_l_finger4"]).normalized()
REST_L = frame3(HAND_L, ACROSS_L)       # fingers, thumb side, their cross product
CURL_L = (HEAD["bip01_l_finger21"] - HEAD["bip01_l_finger2"]).cross(HEAD["bip01_l_finger22"] - HEAD["bip01_l_finger21"]).normalized()
PALM_DIR_L = CURL_L.cross(HAND_L).normalized()   # out of the palm (fingers close toward it)
TURN_R = 0.0                            # degrees, right fist about the bar: solved below
SPREAD_L = 0.0                          # degrees, left fingers in the plane of the can's side: solved below


def right_hand(rc, turn):
    """Rotation of the right hand (level frame) that puts the loop of the fist on the bar, index finger toward the back of the can."""
    b = rc @ Vector((0, 1, 0))
    q = GRIP_AXIS.rotation_difference(b).to_matrix()
    return Matrix.Rotation(D(turn), 3, b) @ q


def left_hand(rc, turn):
    n = rc @ LEFT_N
    q = PALM_DIR_L.rotation_difference(n).to_matrix()
    return Matrix.Rotation(D(turn), 3, n) @ q


def pose(f, turn_r=None, turn_l=None):
    rc, o = can_pose(f)
    ahead = Vector((0, *curve(5, f)))
    out = {}
    q = right_hand(rc, TURN_R if turn_r is None else turn_r)
    bar = o + rc @ BAR * CAN_SCALE
    out["r"] = arm_to("r", VIEW @ (SHOULDER["r"] + ahead), VIEW @ (bar - q @ GRIP_C), VIEW @ q, VIEW @ ELBOW_R)
    q = left_hand(rc, SPREAD_L if turn_l is None else turn_l)
    at = o + rc @ LEFT_AT * CAN_SCALE
    w = at - q @ (HAND_L * PALM_L[0] + PALM_DIR_L * PALM_L[1])
    out["l"] = arm_to("l", VIEW @ (SHOULDER["l"] + ahead), VIEW @ w, VIEW @ q, VIEW @ Vector((-0.35, -0.7, -0.7)))
    return out


def solve(side):
    """One fixed turn of the hand on the can for the whole motion: least bend and forearm turn while it pours."""
    best = None
    for t in range(-180, 180, 6):
        cost = 0
        for f in (30, 62, 88, 114, 134):
            miss, bend, turn = pose(f, **{"turn_" + side: t})[side]
            cost += max(0, bend - 12) ** 2 + (max(0, abs(turn) - 40) * 0.8) ** 2 + (miss * 4000) ** 2
            rc, o = can_pose(f)
            # wrist and forearm outside the can
            for bone in (side + "_hand", side + "_forearm_twist"):
                c = rc.transposed() @ (VIEW.transposed() @ P[bone].head - o) / CAN_SCALE
                over = min(0.13 - abs(c.x), 0.24 - abs(c.y), 0.62 - c.z, c.z + 0.04)
                if over > 0: cost += (over * 3000) ** 2
        if best is None or cost < best[0]: best = (cost, t)
    return best


CURL_LEFT = {"1": (4, 2, 0), "2": (4, 4, 0), "3": (6, 6, 2), "4": (10, 8, 4)}      # degrees more than the rest pose
for k, c in CURL_LEFT.items():
    for j, a in zip(("", "1", "2"), c):
        n = "bip01_l_finger%s%s" % (k, j)
        ax = REST[n].transposed() @ CURL_L
        P[n].matrix_basis = Matrix.Rotation(D(a), 4, ax)
THUMB_L = 28                            # degrees: the left thumb lies along the can's edge, away from the palm
P["l_finger0"].matrix_basis = Matrix.Rotation(D(THUMB_L), 4, REST["l_finger0"].transposed() @ -CURL_L.cross(ACROSS_L).cross(HAND_L).normalized())
for n in fingers("r"): P[n].matrix_basis = FIST[n].to_4x4()
update()

cost, TURN_R = solve("r"); print("SOLVED right %d cost %.0f" % (TURN_R, cost))
cost, SPREAD_L = solve("l"); print("SOLVED left %d cost %.0f" % (SPREAD_L, cost))
from mathutils.bvhtree import BVHTree
src = cdr_ogf.submeshes(os.path.join(U, "meshes", "dynamics", "balon", "kanistra.ogf"))[0]
tree = BVHTree.FromPolygons([(v[0], v[2], v[1]) for v in src["pos"].tolist()], src["tri"].tolist())
RAYS = [Vector(v).normalized() for v in ((1, .13, .21), (-.3, 1, .17), (.11, -.23, 1), (-1, -.2, .3), (.2, -1, -.1))]


def inside(f, baked=True):
    """Skin vertices inside the can: bone -> (count, deepest in cm)."""
    if baked: show(f)
    else: pose(f)
    rc, o = can_pose(f); found = {}
    e = skin.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh()
    for v, rest in zip(me.vertices, skin.data.vertices):
        c = rc.transposed() @ (VIEW.transposed() @ (e.matrix_world @ v.co) - o) / CAN_SCALE
        if abs(c.x) > 0.09 or abs(c.y) > 0.2 or not 0 < c.z < 0.6: continue
        n = 0
        for d in RAYS:
            p, k = c.copy(), 0
            while k < 50:
                hit = tree.ray_cast(p, d)
                if hit[0] is None: break
                k += 1; p = hit[0] + d * 1e-5
            n += k % 2
        if n < 3 or not rest.groups: continue
        g = skin.vertex_groups[max(rest.groups, key=lambda q: q.weight).group].name
        a, b = found.get(g, (0, 0)); found[g] = (a + 1, max(b, tree.find_nearest(c)[3] * CAN_SCALE * 100))
    e.to_mesh_clear()
    return found


def fit(joints, axes, start, name):
    """Opens one finger, joint by joint alike, until its skin is no longer in the can (0.3 cm is the glove)."""
    for a in range(0, 100, 5):
        for n, ax, b in zip(joints, axes, start):
            P[n].matrix_basis = b @ Matrix.Rotation(D(-a * (1.0 if n == joints[0] else 0.6)), 4, ax)
        update()
        deep = max([inside(64, False).get(n, (0, 0))[1] for n in joints])
        if deep < 0.3: break
    print("FIT %s opened %d, %.1f cm inside" % (name, a, deep))


for k in "1234":
    js = ["bip01_l_finger%s%s" % (k, j) for j in ("", "1", "2")]
    fit(js, [REST[n].transposed() @ CURL_L for n in js], [P[n].matrix_basis.copy() for n in js], "left " + k)
js = ["l_finger0", "l_finger01", "l_finger02"]
ax = (HEAD["l_finger01"] - HEAD["l_finger0"]).cross(PALM_DIR_L).normalized()
fit(js, [REST[n].transposed() @ ax for n in js], [P[n].matrix_basis.copy() for n in js], "left thumb")
js = ["r_finger0", "r_finger01", "r_finger02"]
best = None                              # right thumb: opened and turned aside until it lies on the handle, not in it
ax = (HEAD["r_finger01"] - HEAD["r_finger0"]).normalized()
ax1 = ax.cross(HEAD["r_finger02"] - HEAD["r_finger01"]).normalized()
start = [P[n].matrix_basis.copy() for n in js]
for a in range(-60, 61, 15):
    for b in range(-45, 46, 15):
        turn = Matrix.Rotation(D(a), 4, REST[js[0]].transposed() @ ax1) @ Matrix.Rotation(D(b), 4, REST[js[0]].transposed() @ ax1.cross(ax))
        P[js[0]].matrix_basis = start[0] @ turn; update()
        got = inside(64, False)
        cost = max(got.get(n, (0, 0))[1] for n in js) + 0.012 * (abs(a) + abs(b))
        if best is None or cost < best[0]: best = (cost, a, b, start[0] @ turn)
P[js[0]].matrix_basis = best[3]; update()
print("FIT right thumb %s, %.1f cm inside" % (best[1:3], max(inside(64, False).get(n, (0, 0))[1] for n in js)))

rows = []
POSES = {}
for f in range(LAST + 1):
    r = pose(f)
    rows.append((f, r))
    POSES[f] = {b.name: b.matrix_basis.copy() for b in P}
for f in (0, 22, 30, 44, 62, 88, 114, 134, 150, 180):
    r = rows[f][1]
    print("F %3d  right miss %.3f bend %3.0f turn %4.0f | left miss %.3f bend %3.0f turn %4.0f" % (f, *r["r"], *r["l"]))
print("WORST miss %.3f" % max(max(r["r"][0], r["l"][0]) for _, r in rows))
jumps = [(math.degrees(POSES[f][n].to_quaternion().rotation_difference(POSES[f - 1][n].to_quaternion()).angle), n, f) for f in range(1, LAST + 1) for n in POSES[0]]
print("WORST turn in one frame: %s" % ", ".join("%.0f deg %s frame %d" % j for j in sorted(jumps, key=lambda j: -min(j[0], 360 - j[0]))[:4]))

if "export" in ARGS:
    # the can hangs on the bone lead_gun: in the game its place is the can's own place (bone axes of the add-on: MATRIX_BONE), item_position = 0
    from io_scene_xray.formats.motions.const import MATRIX_BONE
    act = bpy.data.actions["knife_draw"].copy(); act.name = "cdr_hud_pour"       # flags and bone part of a hands motion that stops at its end
    act.xray.speed = 1.0
    for s in act.slots: s.name_display = "xray"
    arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]
    scn.frame_set(0)
    old = {b.name: b.rotation_euler.copy() for b in P}
    arm.animation_data.action = None      # else the base motion comes back on frame 0
    rows_e = {}
    for f in range(LAST + 1):
        for n, m in POSES[f].items(): P[n].matrix_basis = m
        rc, o = can_pose(f); m = (VIEW @ rc).to_4x4(); m.translation = VIEW @ o
        update(); P["lead_gun"].matrix = m @ MATRIX_BONE; update()
        rows_e[f] = {b.name: (b.matrix_basis.to_euler(b.rotation_mode, old[b.name]), b.matrix_basis.to_translation()) for b in P}
        old = {n: e for n, (e, _) in rows_e[f].items()}
    arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]
    if hasattr(act, "fcurves"): curves = act.fcurves
    else: curves = act.layers[0].strips[0].channelbag(act.slots[0]).fcurves
    for c in list(curves): curves.remove(c)
    for f, row in rows_e.items():
        for n, (e, l) in row.items():
            P[n].rotation_euler, P[n].location = e, l
            P[n].keyframe_insert("rotation_euler", frame=f); P[n].keyframe_insert("location", frame=f)
    mc = arm.xray.motions_collection
    for i in reversed(range(len(mc))): mc.remove(i)
    mc.add().name = act.name
    OMF = os.path.join(MESHES, "anomaly_weapons", "hud_hands_animation"); os.makedirs(OMF, exist_ok=True)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.xray_export.omf_file(filepath=os.path.join(OMF, "cdr_hud_hands.omf"), processed=True, fmt_ver="cscop", high_quality=True)
    # read back: the file must give the same poses
    bpy.ops.xray_import.omf(directory=OMF + os.sep, files=[{"name": "cdr_hud_hands.omf"}], import_motions=True, import_bone_parts=False)
    back = [a for a in bpy.data.actions if a.name.startswith("cdr_hud_pour") and a != act][0]
    arm.animation_data.action = back; arm.animation_data.action_slot = back.slots[0]
    far = {}
    for f in range(0, LAST + 1, 6):
        scn.frame_set(f); update()
        got = {b.name: b.matrix.copy() for b in P if b.name != "lead_gun"}; gun = P["lead_gun"].matrix.copy()
        rc, o = can_pose(f); far["lead_gun", f] = (gun.translation - VIEW @ o).length
        arm.animation_data.action = None
        for n, m in POSES[f].items(): P[n].matrix_basis = m
        update()
        for n in got: far[n, f] = (got[n].translation - P[n].matrix.translation).length
        arm.animation_data.action = back; arm.animation_data.action_slot = back.slots[0]
    arm.animation_data.action = None
    print("EXPORT cdr_hud_hands.omf %d bytes, range %s, largest differences after reading it back: %s" % (os.path.getsize(os.path.join(OMF, "cdr_hud_hands.omf")), tuple(act.frame_range),
          ", ".join("%s frame %d %.4f m" % (*k, v) for k, v in sorted(far.items(), key=lambda x: -x[1])[:8])))

    # for the script: spout and the can's long axis in the view (right, up, ahead), one row every 0.2 s from STREAM_ON
    rows = []
    for f in range(STREAM_ON, STREAM_OFF + 6, 6):
        rc, o = can_pose(min(f, STREAM_OFF)); a, d = VIEW @ (o + rc @ SPOUT * CAN_SCALE), VIEW @ rc @ Vector((0, 0, 1))
        rows.append("{ %.3f, %.3f, %.3f, %.3f, %.3f, %.3f }" % (a.x, a.z, a.y, d.x, d.z, d.y))
    print("SPOUT " + ", ".join(rows))

# --- preview scene: everything in the view frame ---------------------------------------------------------------------------
def textured(name, path, dds, shift=None):
    objs = []
    for src in cdr_ogf.submeshes(path):
        if "pos" not in src: continue
        me = bpy.data.meshes.new(name)
        me.from_pydata([(v[0], v[2], v[1]) for v in src["pos"].tolist()], [], src["tri"][:, ::-1].tolist())
        uv = me.uv_layers.new(name="uv")
        for l in me.loops: u = src["uv"][l.vertex_index]; uv.data[l.index].uv = (float(u[0]), 1 - float(u[1]))
        me.shade_smooth()
        ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob)
        t = os.path.join(U, "textures", (dds or src["texture"]) + ".dds")
        me.materials.append(material(name, t if os.path.isfile(t) else None)); objs.append(ob)
    return objs


def material(name, tex=None, color=(0.3, 0.3, 0.3, 1), rough=0.75):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    b.inputs["Base Color"].default_value = color
    if tex:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex, check_existing=True)
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    return m


skin.data.materials[0] = material("skin", os.path.join(U, "textures", "act", "act_arm_1.dds"), rough=0.8)
can = textured("can", CAN, None)[0]
V4 = VIEW.to_4x4()
W4 = Matrix.Rotation(D(LOOK), 4, "X")     # the world as the player sees it
ground = bpy.data.meshes.new("g"); ground.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)])
go = bpy.data.objects.new("g", ground); scn.collection.objects.link(go); go.matrix_world = W4 @ Matrix.Translation((0, 0, -EYE))
gm = material("g", None, rough=1); ground.materials.append(gm)
nz = gm.node_tree.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9; nz.inputs["Detail"].default_value = 12
ramp = gm.node_tree.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.05, 0.045, 0.03, 1); ramp.color_ramp.elements[1].color = (0.2, 0.17, 0.11, 1)
gm.node_tree.links.new(nz.outputs[0], ramp.inputs[0]); gm.node_tree.links.new(ramp.outputs[0], gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
BODY = os.path.join(EXT, "unpacked", "meshes", "actors", "stalker_bandit", "stalker_bandit1a.ogf")
lie = W4 @ Matrix.Translation((*BODY_AT, -EYE + 0.13)) @ Matrix.Rotation(D(-90), 4, "Z") @ Matrix.Rotation(D(-90), 4, "X") @ Matrix.Rotation(D(180), 4, "Y")
body = []
if os.path.isfile(BODY):
    body = textured("body", BODY, None)
    for o in body: o.matrix_world = lie
stream_mat = material("fuel", None, (0.55, 0.42, 0.12, 1), 0.15)
cu = bpy.data.curves.new("s", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0065; cu.materials.append(stream_mat)
stream = bpy.data.objects.new("s", cu); scn.collection.objects.link(stream); stream.matrix_world = W4
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 4.5; sun.data.angle = 0.15
sun.matrix_world = W4 @ Matrix.Rotation(D(38), 4, "X") @ Matrix.Rotation(D(-28), 4, "Y"); scn.collection.objects.link(sun)
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.56, 0.62, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.5


def camera(name, fov):
    c = bpy.data.cameras.new(name); c.sensor_fit = "VERTICAL"; c.angle_y = D(fov); c.clip_start = 0.02
    o = bpy.data.objects.new(name, c); scn.collection.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0)
    return o


cam = camera("hud", HUD_FOV * 83)
side = camera("side", 40)


def look(o, at, frm):
    o.location = VIEW @ Vector(frm); o.rotation_euler = (VIEW @ (Vector(frm) - Vector(at))).to_track_quat("Z", "Y").to_euler()


def lip(f):
    """Spout and speed of the fuel there, in the world's frame."""
    rc, o = can_pose(f); turn = W4.to_3x3().transposed() @ VIEW
    d = turn @ rc @ Vector((0, 0, 1)); d.z = min(d.z, 0)
    return turn @ (o + rc @ SPOUT * CAN_SCALE), d.normalized() * FLOW * (1 + 0.15 * math.sin(f * 0.9))


def show(f):
    for n, m in POSES[f].items(): P[n].matrix_basis = m
    rc, o = can_pose(f)
    m = rc.to_4x4(); m.translation = o   # the model is already scaled
    can.matrix_world = V4 @ m
    cu.splines.clear()
    # every drop leaves the lip slowly, the way the can points at that moment, and falls freely from there
    drops = []
    for age in np.linspace(0, 0.6, 37):
        left = f - age * 30
        if not STREAM_ON <= left <= STREAM_OFF: continue
        p0, v = lip(left)
        at = p0 + v * age + Vector((0, 0, -4.9 * age * age))
        if at.z < -EYE + 0.24: break                             # the body's top
        drops.append((at, max(0.45, 1.25 / (1 + 9.8 * age / FLOW) ** 0.25)))
    if len(drops) > 1:
        sp = cu.splines.new("POLY"); sp.points.add(len(drops) - 1)
        for a, (b, w) in zip(sp.points, drops): a.co = (*b, 1); a.radius = w
    update()


def render(path, c, w, h):
    scn.camera = c; scn.render.resolution_x, scn.render.resolution_y = w, h
    scn.render.filepath = path; bpy.ops.render.render(write_still=True)


for f in (20, 30, 64, 90, 136, 152):
    print("INSIDE %d: %s" % (f, ", ".join("%s %d %.1f" % (k, *v) for k, v in sorted(inside(f).items()))))

scn.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in {i.identifier for i in scn.render.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE_NEXT"
scn.render.image_settings.file_format = "JPEG"
scn.view_settings.view_transform = "Standard"
if hasattr(scn.eevee, "taa_render_samples"): scn.eevee.taa_render_samples = 16
if "sheet" in ARGS:
    for f in (6, 14, 22, 36, 44, 62, 88, 114, 134, 150, 166, 174):
        show(f); render(os.path.join(OUT, "pov_%03d.jpg" % f), cam, 800, 450)
    near = camera("near", 17)
    for f in (30, 64, 90, 136):
        show(f); rc, o = can_pose(f)
        for tag, at in (("r", o + rc @ BAR * CAN_SCALE), ("l", o + rc @ LEFT_AT * CAN_SCALE)):
            near.rotation_euler = (-(VIEW @ at)).to_track_quat("Z", "Y").to_euler()
            render(os.path.join(OUT, "near_%03d_%s.jpg" % (f, tag)), near, 640, 480)
    for f in (30, 64):
        show(f)
        look(side, (0.05, 0.4, -0.42), (0.75, 0.85, 0.05)); render(os.path.join(OUT, "side_%03d_a.jpg" % f), side, 800, 450)
        look(side, (-0.12, 0.4, -0.47), (-0.55, 0.9, -0.75)); render(os.path.join(OUT, "side_%03d_b.jpg" % f), side, 800, 450)
    for f in (64, 90):                   # the whole fall, from the player's right and from the front
        show(f)
        for tag, frm in (("fall_a", (2.6, 0.2, -0.5)), ("fall_b", (0.7, 2.9, -0.6))):
            side.location = W4 @ Vector(frm); side.rotation_euler = (W4.to_3x3() @ (Vector(frm) - Vector((0.2, 0.3, -0.9))).to_track_quat("Z", "Y").to_matrix()).to_euler()
            render(os.path.join(OUT, "side_%03d_%s.jpg" % (f, tag)), side, 800, 450)
    low = camera("low", 0.45 * 83)       # the engine's default hud_fov
    for f in (30, 64, 90):
        show(f); render(os.path.join(OUT, "fov45_%03d.jpg" % f), low, 800, 450)
if "clip" in ARGS:
    for f in range(0, LAST + 1, 2):
        show(f); render(os.path.join(OUT, "clip_%03d.jpg" % f), cam, 960, 540)
for f in (STREAM_ON, 64, 90, 116, 136):
    p0, v = lip(f); t = math.sqrt((p0.z + EYE - 0.24) / 4.9)
    print("FALL %d: lip %.2f right %.2f ahead, falls %.2f m, lands %.2f m sideways" % (f, p0.x, p0.y, p0.z + EYE - 0.24, (v * t).to_2d().length))
print("DONE")
