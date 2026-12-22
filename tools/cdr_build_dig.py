"""Corpse Dragging: build the burial motions cdr_dig_0 (one stroke with the shovel: set it down, press
the blade in with the right foot, lift, throw forward; first pose = last), cdr_pat_0
(two pats on the mound) and cdr_mourn_0 (stands with the shovel, head bowed). +Y = forward (to the body), +X = right.

The shovel (vanilla dynamics\\workshop_room\\lopata, 1.95 m, scaled) is rigid on the right hand, which holds the shaft low; the left one
holds it high. The script prints its attachment offset and the middle of the blade for cdr_bury.script.

Run (portable Blender in F:\\Claude Code\\external):
  blender.exe --background --python cdr_build_dig.py            -> preview sheets in external\\out\\dig
  blender.exe --background --python cdr_build_dig.py -- export  -> also external\\out\\dig\\stalker_bandit1a.omf
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdr_rig import *

SHOVEL = os.path.join(EXT, "unpacked", "anomaly", "meshes", "dynamics", "workshop_room", "lopata.ogf")
OUT = os.path.join(EXT, "out", "dig")
os.makedirs(OUT, exist_ok=True)
SCALE = 0.67
GRIP_R, GRIP_L = 0.92, 1.21            # m from the tip of the blade along the shaft
# Hands (2026-12-22, tools\grip_fit): the fingers are the game's own fist around a rifle's front grip, opened to fit this shaft; the shaft
# lies in it where no finger is off it by more than 2 mm. The elbow bends only around its hinge, the forearm does not twist (so in all
# vanilla motions). TURN: degrees around the shaft from the earth side to the palm; the right hand's is fixed (the shovel is rigid on it).
# ELBOW: degrees the elbow swings from straight down to the outside. Both chosen so that wrist and shoulder stay near poses of vanilla motions.
FIST = ("norm_torso_10_idle_1", 40, 0.8)
SHAFT = (-0.046, -0.062, 0.084, 0.030)  # left hand: slant toward the fingers and the palm side, m along the fingers, m under the palm
HINGE = {"r": Vector((0.382, -0.001, 0.921)).normalized(), "l": Vector((0.251, 0.002, -0.967)).normalized()}
TURN_R = 90
ELBOW_R = {
    "cdr_dig_0": [(0, 70), (9, 70), (18, 70), (27, 69), (36, 55), (45, 50), (54, 50), (63, 53), (72, 60), (81, 63), (90, 71), (99, 80), (108, 91), (117, 75), (126, 70)],
    "cdr_pat_0": [(0, 70), (9, 51), (18, 50), (27, 50), (36, 50), (45, 49), (54, 41), (63, 33), (66, 31)],
    "cdr_mourn_0": [(0, 31), (9, 27), (18, 20), (27, 20), (36, 20), (45, 20), (54, 20), (63, 20), (72, 20), (81, 20), (90, 20), (99, 20), (108, 20), (117, 20), (120, 20)],
}
TURN_L = {
    "cdr_dig_0": [(0, 297), (9, 285), (18, 285), (27, 285), (36, 285), (45, 285), (54, 285), (63, 302), (72, 343), (81, 365), (90, 375), (99, 375), (108, 373), (117, 344), (126, 297)],
    "cdr_pat_0": [(0, 297), (9, 323), (18, 330), (27, 332), (36, 343), (45, 333), (54, 300), (63, 262), (66, 257)],
    "cdr_mourn_0": [(0, 257), (9, 255), (18, 255), (27, 255), (36, 255), (45, 255), (54, 255), (63, 255), (72, 255), (81, 255), (90, 255), (99, 255), (108, 255), (117, 255), (120, 255)],
}
ELBOW_L = {
    "cdr_dig_0": [(0, 25), (9, 23), (18, 20), (27, 20), (36, 17), (45, 10), (54, 10), (63, 10), (72, 6), (81, -9), (90, -11), (99, -10), (108, -5), (117, 10), (126, 25)],
    "cdr_pat_0": [(0, 25), (9, 30), (18, 30), (27, 30), (36, 30), (45, 30), (54, 30), (63, 30), (66, 30)],
    "cdr_mourn_0": [(0, 30), (9, 56), (18, 69), (27, 70), (36, 70), (45, 70), (54, 70), (63, 70), (72, 70), (81, 70), (90, 70), (99, 70), (108, 70), (117, 70), (120, 70)],
}
STANCE = {"l": (-0.16, 0.20), "r": (0.17, -0.14)}   # ankles: right, forward
UP = Vector((0, 0.6, 1))               # the side of the blade that carries the earth

# frame, hips (right, forward, down), hips yaw, lean, yaw of the chest (+ = left), tip of the blade, shaft (tip to handle), roll of the blade
DIG_KEYS = [
    (0,   (0.00, -0.03, 0.09),   0, 34,   4, (0.18, 0.70, 0.10), (-0.14, -0.34, 0.93), 0),
    (8,   (-0.03, -0.01, 0.06), -2, 31,   2, (0.14, 0.64, 0.14), (-0.08, -0.24, 0.97), 0),
    (14,  (-0.05, 0.02, 0.10),  -2, 40,   0, (0.12, 0.62, -0.03), (-0.06, -0.20, 0.98), 0),
    (27,  (-0.06, 0.05, 0.08),  -4, 39,   0, (0.12, 0.62, -0.04), (-0.06, -0.20, 0.98), 0),
    (39,  (0.00, 0.08, 0.22),   -4, 51,  -2, (0.125, 0.63, -0.21), (-0.06, -0.20, 0.98), 0),
    (45,  (0.00, 0.08, 0.22),   -4, 51,  -2, (0.125, 0.63, -0.21), (-0.06, -0.20, 0.98), 0),
    (58,  (-0.03, 0.02, 0.21),  -4, 49,   0, (0.13, 0.66, -0.19), (-0.10, -0.26, 0.96), 0),
    (68,  (-0.01, -0.03, 0.18), -2, 45,   4, (0.17, 0.74, -0.06), (-0.18, -0.38, 0.91), 0),
    (76,  (0.00, -0.04, 0.12),  -2, 36,  10, (0.24, 0.90, 0.16), (-0.32, -0.55, 0.77), 0),
    (86,  (0.00, -0.05, 0.08),  -3, 27,  15, (0.33, 1.04, 0.40), (-0.45, -0.70, 0.55), 0),
    (94,  (0.01, -0.05, 0.07),  -5, 25,  11, (0.37, 1.02, 0.47), (-0.48, -0.70, 0.53), 0),
    (102, (-0.02, 0.05, 0.06),   6, 22,  26, (0.16, 1.26, 0.72), (-0.38, -0.85, 0.36), 15),
    (108, (-0.02, 0.06, 0.06),   7, 22,  29, (0.12, 1.29, 0.78), (-0.36, -0.87, 0.33), 75),
    (117, (-0.01, 0.00, 0.08),   3, 29,  15, (0.18, 1.00, 0.40), (-0.30, -0.58, 0.76), 25),
    (126, (0.00, -0.03, 0.09),   0, 34,   4, (0.18, 0.70, 0.10), (-0.14, -0.34, 0.93), 0),
]
STAB, THROW = 33, 105                  # frames, 30 per second: the foot drives the blade in, the earth leaves it
STEP = (13, 27, 45, 59)                # the right foot: leaves the ground, stands on the blade, leaves it, is back
SHOULDER = (0.286, 0.069)              # m on the blade: its upper edge from the tip, middle of the boot beside the shaft
SOLE = Vector((0, 0.065, -0.133))      # from the ankle to the middle of the sole, foot straight
TOES_DOWN = 8
PAT_KEYS = [
    (0,  (0.00, -0.03, 0.09),  0, 34,   4, (0.18, 0.70, 0.10), (-0.14, -0.34, 0.93), 0),
    (16, (0.00, 0.00, 0.08),  0, 34,  16, (0.26, 1.19, 0.52), (-0.40, -0.74, 0.54), 0),
    (23, (0.00, 0.02, 0.17),   0, 51,  14, (0.26, 1.22, 0.29), (-0.38, -0.69, 0.62), 0),
    (36, (0.00, 0.00, 0.08),  0, 34,  20, (0.17, 1.19, 0.53), (-0.38, -0.75, 0.54), 0),
    (43, (0.00, 0.02, 0.17),   0, 51,  18, (0.17, 1.22, 0.29), (-0.36, -0.70, 0.62), 0),
    (66, (0.00, -0.02, 0.06),  0, 18,  -8, (0.29, 0.24, 0.02), (-0.04, -0.09, 0.99), -75),
]
MOURN_KEYS = [
    (0,   (0.00, -0.02, 0.06), 0, 18,  -8, (0.29, 0.24, 0.02), (-0.04, -0.09, 0.99), -75),
    (24,  (0.00, -0.06, 0.03), 0, 14,  -8, (0.29, 0.24, 0.02), (-0.04, -0.09, 0.99), -75),
    (105, (0.00, -0.06, 0.03), 0, 15,  -8, (0.29, 0.24, 0.02), (-0.04, -0.09, 0.99), -75),
    (120, (0.00, -0.06, 0.03), 0, 12,  -6, (0.29, 0.24, 0.02), (-0.04, -0.09, 0.99), -75),
]
CLOSE = (4, 20, -0.06)                 # cdr_mourn_0: from and to this frame the left foot steps back beside the right one (m forward)
held = {}


def delta(name):
    return P[name].matrix.to_3x3() @ REST[name].transposed()


JOINTS = [["bip01_%%s_finger%d%s" % (k, e) for e in ("", "1", "2")] for k in range(3)]
MIRROR = Matrix.Diagonal((-1, 1, 1))
use(bpy.data.actions[FIST[0]]); bpy.context.scene.frame_set(FIST[1]); bpy.context.view_layer.update()
FINGERS = {}                           # joint -> rotation off the hand (left hand)
for row in JOINTS:
    before = delta("bip01_l_hand"); acc = Matrix.Identity(3)
    for k, j in enumerate(row):
        now = delta(j % "l")
        ax, an = (before.transposed() @ now).to_quaternion().to_axis_angle()
        an = an if an <= math.pi else an - 2 * math.pi
        acc = acc @ Matrix.Rotation(an * (1 if row is JOINTS[0] else FIST[2]), 3, ax)
        FINGERS[j], before = acc.copy(), now

def square(a, b):
    a = a.normalized(); c = a.cross(b).normalized()
    return Matrix((a, c.cross(a), c)).transposed()


def hold(s):
    """Direction of the shaft (toward the thumb) and its place from the wrist, in the hand's own frame."""
    w = HEAD["bip01_l_hand"]; a, b = HEAD["bip01_l_finger1"] - w, HEAD["bip01_l_finger2"] - w
    t = (a - b).normalized(); f = a + b; f = (f - t * f.dot(t)).normalized(); n = f.cross(t)
    u, p = (t + f * SHAFT[0] + n * SHAFT[1]).normalized(), f * SHAFT[2] + n * SHAFT[3]
    return (u, p) if s == "l" else (MIRROR @ u, MIRROR @ p)


def grip(s, at, u, n, turn, elbow, q_torso):
    """Arm and closed hand on the shaft at this point, thumb toward the handle. Returns the hand's rotation, the wrist it was meant to reach, the miss."""
    cl, up, fo, ha = ("bip01_%s_%s" % (s, x) for x in ("clavicle", "upperarm", "forearm", "hand"))
    gu, gp = hold(s)
    q_h = square(u, Matrix.Rotation(D(turn), 3, u) @ n) @ square(gu, gp - gu * gp.dot(gu)).transposed()
    w = at - q_h @ gp
    set_world(cl, q_torso)
    sh = P[up].head.copy(); out = (sh - P[cl].head).normalized()
    far = max(0.0, min(1.0, ((w - sh).length - 0.40) / 0.12))      # the shoulder blade follows a far reach
    set_world(cl, out.rotation_difference((out + (w - sh).normalized() * 0.35 * far).normalized()).to_matrix() @ q_torso)
    sh = P[up].head.copy()
    a0, f0 = HEAD[fo] - HEAD[up], HEAD[ha] - HEAD[fo]
    l1, l2 = a0.length, f0.length
    v = w - sh; r = min(v.length, (l1 + l2) * 0.985); miss = v.length - r; v.normalize()
    a = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
    down = Vector((0, 0, -1)); down = (down - v * down.dot(v)).normalized()
    side = v.cross(down); side = side if (side.x > 0) == (s == "r") else -side
    el = sh + v * a + (down * math.cos(D(elbow)) + side * math.sin(D(elbow))) * math.sqrt(max(0.0, l1 * l1 - a * a))
    A, B = el - sh, sh + v * r - el
    lo = min(range(-45, 46), key=lambda k: a0.angle(Matrix.Rotation(D(k), 3, HINGE[s]) @ f0))     # the straight arm
    hi = 150.0                                                      # bend of the hinge that opens the arm this far
    for _ in range(30):
        mid = (lo + hi) / 2
        if a0.angle(Matrix.Rotation(D(mid), 3, HINGE[s]) @ f0) < A.angle(B): lo = mid
        else: hi = mid
    bend = Matrix.Rotation(D(lo), 3, HINGE[s])
    q_up = square(A, B) @ square(a0, bend @ f0).transposed()
    set_world(up, q_up); set_world(fo, q_up @ bend); set_world(ha, q_h)
    for row in JOINTS:
        for j in row:
            m = FINGERS[j]
            set_world(j % s, q_h @ (m if s == "l" else MIRROR @ m @ MIRROR))
    miss = (P[ha].head - w).length                                  # as posed, not as planned
    return q_h, w, miss


def step_to(f, tip, u, n, q_hips):
    """Right leg of the dig: on the ground, or on the right shoulder of the blade, where it goes down with it."""
    k = smooth((f - STEP[0]) / (STEP[1] - STEP[0])) * (1 - smooth((f - STEP[2]) / (STEP[3] - STEP[2])))
    side = u.cross(n); side *= 1 if side.x > 0 else -1
    q_on = rx(-TOES_DOWN) @ rz(-6)
    on = tip + u * SHOULDER[0] + side * SHOULDER[1] - q_on @ SOLE
    ankle = Vector((*STANCE["r"], FEET["r"][0].z)).lerp(on, k)
    ankle.z += 0.12 * math.sin(math.pi * k)                     # over the edge, not through it
    q = stand_foot("r").to_quaternion().slerp(q_on.to_quaternion(), k).to_matrix()
    return leg_to("r", ankle, q_hips, q, 0.2 + 0.4 * k)        # the knee stays clear of the forearm


TRUNK = {}


def in_body(tip, u):
    """How deep (m) the shaft from the right hand to its end lies in the trunk."""
    from mathutils.bvhtree import BVHTree
    skin = next(o for o in bpy.data.objects if o.type == "MESH" and "bip01_spine1" in o.vertex_groups)
    if not TRUNK:
        ids = {g.index for g in skin.vertex_groups if any(k in g.name for k in ("spine", "pelvis", "thigh", "neck"))}
        main = [max(v.groups, key=lambda g: g.weight).group in ids for v in skin.data.vertices]
        TRUNK["f"] = [tuple(q.vertices) for q in skin.data.polygons if all(main[i] for i in q.vertices)]
    e = skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
    tree = BVHTree.FromPolygons([e.matrix_world @ v.co for v in e.data.vertices], TRUNK["f"])
    deep = 0
    for k in range(12):
        c = tip + u * (GRIP_R + 0.05 + k * (1.29 - GRIP_R - 0.05) / 11)
        at, normal, _, dist = tree.find_nearest(c)
        if (c - at).dot(normal) < 0: deep = max(deep, dist)
    return deep


def poser(name, keys, bow=0):
    def pose(f):
        if not FEET: stand_feet()
        hips, hyaw, lean, yaw, tip, u, roll = (curve(i, f, keys) for i in range(1, 8))
        hyaw, lean, yaw, roll = (float(v) for v in (hyaw, lean, yaw, roll))
        pb = P["bip01_pelvis"]
        q_hips = rz(hyaw) @ rx(-lean * 0.3) @ FEET["hips"][1]
        mat = (q_hips @ REST["bip01_pelvis"]).to_4x4()
        mat.translation = FEET["hips"][0].translation + Vector((hips[0], hips[1], -hips[2]))
        pb.matrix = mat; bpy.context.view_layer.update()
        miss = 0
        for s in "l" if name == "cdr_dig_0" else "lr":
            at = Vector((*STANCE[s], FEET[s][0].z))
            if s == "l" and name == "cdr_mourn_0":
                k = smooth((f - CLOSE[0]) / (CLOSE[1] - CLOSE[0]))
                at.y += (CLOSE[2] - at.y) * k
                at.z += 0.05 * math.sin(math.pi * k)
            miss = max(miss, leg_to(s, at, q_hips, None, 0.2))
        q = spine(lean, yaw)
        b = bow * smooth(f / 24) * (1 - smooth((f - 100) / 18))
        set_world("bip01_neck", rz(yaw) @ rx(-lean * 0.8 - 6 - b * 0.5))
        set_world("bip01_head", rz(yaw * 1.2) @ rx(-lean * 0.7 - 14 - b))
        tip, u = Vector(tip), Vector(u).normalized()
        n = (UP - u * UP.dot(u)).normalized()
        n0, n = n, Matrix.Rotation(D(roll), 3, u) @ n              # n0: without the roll, for the left hand, which may turn on the shaft
        q_h, wr, m1 = grip("r", tip + u * GRIP_R, u, n, TURN_R, float(curve(1, f, ELBOW_R[name])), q)
        wrist = P["bip01_r_hand"].head.copy()
        tip = tip + wrist - wr                                  # as reached: the shovel is there, the left hand follows it
        _, _, m2 = grip("l", tip + u * GRIP_L, u, n0, float(curve(1, f, TURN_L[name])), float(curve(1, f, ELBOW_L[name])), q)
        held[name, f] = (tip, u, n, q_h, wrist)
        if f % 6 == 0:
            deep = in_body(tip, u)
            if deep > 0.02: print("  %s %d shaft %.2f m in the body" % (name, f, deep))
        if name == "cdr_dig_0": miss = max(miss, step_to(f, tip, u, n, q_hips))
        if name == "cdr_dig_0" and f in (*STEP, STAB, 39): print("  dig %d: tip of the blade %.2f m over the ground" % (f, tip.z))
        if max(m1, m2, miss) > 0.02 and f % 6 == 0: print("  %s %d missed: right %.2f left %.2f legs %.2f" % (name, f, m1, m2, miss))
        return max(miss, m1, m2)
    return pose


def shovel_matrix(name, f):
    """Engine axes: rotation (model y = shaft, z = earth side) and position of the tip, hand rotation, wrist."""
    tip, u, n, q_h, w = held[name, f]
    j, k = S @ np.array(u), S @ np.array(n)
    return np.array((np.cross(j, k), j, k)).T, S @ np.array(tip), q_h, S @ np.array(w)


SETS = (("cdr_dig_0", DIG_KEYS, 0, (0, 8, 14, 20, 27, 33, 39, 45, 52, 59, 68, 84, 105, 117)), ("cdr_pat_0", PAT_KEYS, 0, (0, 16, 23, 36, 43, 54, 66)),
        ("cdr_mourn_0", MOURN_KEYS, 32, (0, 12, 24, 60, 105, 120)))
acts = [build(n, k, poser(n, k, bow)) for n, k, bow, _ in SETS]
bm = engine_bind()["bip01_r_hand"][0]
for name, f in (("cdr_dig_0", STAB), ("cdr_dig_0", THROW), ("cdr_pat_0", 23), ("cdr_mourn_0", 60)):
    m, t, q_h, w = shovel_matrix(name, f)
    hand = S @ np.array(q_h) @ S @ bm
    o, pos = hand.T @ m, hand.T @ (t - w)
    r = to_hpb(o)
    assert np.abs(hpb(*r) - o).max() < 1e-4
    print("SHOVEL %s %d: position %s rotation %s" % (name, f, np.round(pos, 4), np.round(np.degrees(r), 2)))
print("STAB %d ms, THROW %d ms, lengths %s" % (STAB / 30 * 1000, THROW / 30 * 1000, [round((k[-1][0]) / 30 * 1000) for _, k, _, _ in SETS]))
keep_only(acts)
if "export" in sys.argv: export(acts, OUT)

src = cdr_ogf.submeshes(SHOVEL)[0]
me = bpy.data.meshes.new("shovel"); me.from_pydata([tuple(v) for v in src["pos"].tolist()], [], src["tri"].tolist())
sho = bpy.data.objects.new("shovel", me); bpy.context.scene.collection.objects.link(sho); sho.color = (0.6, 0.3, 0.1, 1)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.35, 0.12)); body = bpy.context.active_object
body.scale = (1.8, 0.45, 0.24); body.color = (0.3, 0.4, 0.3, 1)
scn = bpy.context.scene
scn.render.engine = "BLENDER_WORKBENCH"
scn.display.shading.color_type = "OBJECT"
scn.render.resolution_x, scn.render.resolution_y = 380, 420
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.5
views = [((6, 0.5, 0.85), (math.pi / 2, 0, math.pi / 2)), ((4, 5, 3.2), None), ((-4, 5, 2.4), None)]
for act, (name, _, _, frames) in zip(acts, SETS):
    use(act)
    rows = []
    for loc, rot in views:
        cam.location = loc
        cam.rotation_euler = rot or (Vector(loc) - Vector((0, 0.5, 0.75))).to_track_quat("Z", "Y").to_euler()
        row = []
        for f in frames:
            scn.frame_set(f)
            m, t, _, _ = shovel_matrix(name, f)
            w = Matrix((S @ (m * SCALE)).tolist()).to_4x4(); w.translation = Vector((S @ t).tolist())
            sho.matrix_world = w
            path = os.path.join(OUT, "_f.png"); scn.render.filepath = path
            bpy.ops.render.render(write_still=True)
            img = bpy.data.images.load(path, check_existing=False)
            row.append(np.array(img.pixels[:]).reshape(420, 380, 4)); bpy.data.images.remove(img)
        rows.insert(0, np.concatenate(row, 1))
    a = np.concatenate(rows, 0)
    sheet = bpy.data.images.new("s", a.shape[1], a.shape[0]); sheet.pixels = a.astype(np.float32).ravel()
    sheet.filepath_raw = os.path.join(OUT, name + ".png"); sheet.file_format = "PNG"; sheet.save()
    print("SHEET", sheet.filepath_raw)
