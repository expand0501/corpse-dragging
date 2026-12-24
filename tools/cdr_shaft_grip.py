"""Grip on a shaft as solved on 2026-12-22 (tools\\grip_fit): fist, hinge elbow, grip(). Used by cdr_build_cross.py and the grip_fit scripts.
The top of the old cdr_build_dig.py; the dig itself is built by the new cdr_build_dig.py, which solves its arms itself."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdr_rig import *

SHOVEL = os.path.join(EXT, "unpacked", "anomaly", "meshes", "dynamics", "workshop_room", "lopata.ogf")
OUT = os.path.join(EXT, "out", "dig")
os.makedirs(OUT, exist_ok=True)
SCALE = 0.67
GRIP_TOP = 1.03                          # m from the tip of the blade along the shaft
# Hands (2026-12-22, tools\grip_fit): the fingers are the game's own fist around a rifle's front grip, opened to fit this shaft; the shaft
# lies in it where no finger is off it by more than 2 mm. The elbow bends only around its hinge, the forearm does not twist (so in all
# vanilla motions). A grip = thumb toward the handle (1) or the blade (-1), degrees around the shaft from the
# earth side to where the fingers point. ELBOW: degrees the elbow swings from straight down to the outside, chosen so that wrist and shoulder
# stay near poses of vanilla motions and the wrist bends little (keys: solved for both wrists, under 40 degrees each way). The palm of UNDER faces up (Expand 2026-12-22: the lower hand carries the shaft from below).
FIST = ("norm_torso_10_idle_1", 40, 0.8)
SHAFT = (-0.046, -0.062, 0.084, 0.030)  # left hand: slant toward the fingers and the palm side, m along the fingers, m under the palm
HINGE = {"r": Vector((0.382, -0.001, 0.921)).normalized(), "l": Vector((0.251, 0.002, -0.967)).normalized()}
# Expand 2026-12-23: the LEFT hand is the lower one and carries the shaft from below, palm up, all the time (no change of grip: that turned the wrist by 180 degrees);
# the right one comes from the right side, its fingers go below the shaft too, thumb over it (thumb toward the blade: grip(..., -1)). Both wrists need the shaft slanted and its end well ahead of the right shoulder: less lean, deeper knees.
TURN_TOP, UNDER = 150, (-1, -88)
ELBOW_LOW = {
    "cdr_dig_0": [(0, 30), (9, 30), (18, 30), (27, 31), (36, 39), (45, 40), (54, 40), (63, 40), (72, 40), (81, 40), (90, 40), (99, 40), (108, 39), (117, 31), (126, 30)],
    "cdr_pat_0": [(0, 30), (9, 25), (18, 11), (27, 10), (36, 10), (45, 10), (54, 10), (63, 10), (66, 10)],
    "cdr_mourn_0": [(0, 10), (9, 10), (18, 10), (27, 10), (36, 10), (45, 10), (54, 10), (63, 10), (72, 10), (81, 10), (90, 10), (99, 10), (108, 10), (117, 10), (120, 10)],
}
ELBOW_TOP = {
    "cdr_dig_0": [(0, 66), (9, 77), (18, 69), (27, 52), (36, 49), (45, 41), (54, 46), (63, 51), (72, 70), (81, 96), (90, 102), (99, 101), (108, 108), (117, 74), (126, 66)],
    "cdr_pat_0": [(0, 66), (9, 85), (18, 67), (27, 102), (36, 110), (45, 110), (54, 110), (63, 110), (66, 110)],
    "cdr_mourn_0": [(0, 110), (9, 108), (18, 110), (27, 110), (36, 110), (45, 110), (54, 110), (63, 110), (72, 110), (81, 110), (90, 110), (99, 110), (108, 110), (117, 110), (120, 110)],
}
STANCE = {"l": (-0.19, 0.25), "r": (0.19, -0.20)}   # ankles: right, forward
REAR_OUT = 18                          # degrees the rear foot points further out: hips and chest are turned to the right
UP = Vector((0, 0.6, 1))               # the side of the blade that carries the earth

# frame, hips (right, forward, down), hips yaw, lean, yaw of the chest (+ = left), tip of the blade, shaft (tip to handle), roll of the blade,
# lower hand (m from the tip along the shaft). Technique (Expand 2026-12-23: real shovel work): feet apart, hands 30 cm apart for the push; the handle pulled back as a
# lever; the lower hand slides toward the blade for the lift; knees bent, bend in the hips, back straight; hips and chest turn together in the throw.
DIG_KEYS = [
    (0, (0.04, -0.01, 0.21), 20, 39, -18, (0.03, 0.79, 0.1), (0.254, -0.7, 0.667), 0, 0.86),
    (8, (0.01, -0.0, 0.24), 22, 41, -16, (0.0, 0.76, 0.12), (0.246, -0.644, 0.724), 0, 0.88),
    (14, (0.01, -0.0, 0.24), 22, 41, -16, (0.0, 0.76, 0.0), (0.246, -0.644, 0.724), 0, 0.88),
    (27, (0.01, -0.0, 0.24), 22, 41, -16, (0.0, 0.76, 0.0), (0.246, -0.644, 0.724), 0, 0.88),
    (39, (0.0, 0.02, 0.32), 24, 46, -14, (0.01, 0.76, -0.14), (0.231, -0.594, 0.771), 0, 0.9),
    (45, (0.0, 0.02, 0.32), 24, 46, -14, (0.01, 0.76, -0.14), (0.231, -0.594, 0.771), 0, 0.9),
    (57, (0.0, 0.01, 0.32), 18, 45, -21, (0.01, 0.77, -0.1), (0.234, -0.642, 0.73), 0, 0.89),
    (70, (-0.02, -0.02, 0.31), 12, 41, -28, (0.01, 0.83, 0.08), (0.231, -0.784, 0.576), 0, 0.82),
    (80, (0.01, -0.08, 0.27), 8, 39, -34, (0.03, 0.77, 0.2), (0.251, -0.815, 0.522), 0, 0.79),
    (93, (0.03, -0.15, 0.27), 6, 38, -36, (0.07, 0.68, 0.24), (0.234, -0.835, 0.497), 0, 0.75),
    (99, (-0.0, -0.04, 0.2), 8, 36, -34, (0.0, 0.88, 0.36), (0.254, -0.888, 0.384), -3, 0.75),
    (105, (-0.02, 0.1, 0.07), 18, 36, -21, (-0.02, 1.13, 0.6), (0.22, -0.93, 0.293), -10, 0.79),
    (111, (-0.02, 0.1, 0.01), 32, 18, -4, (-0.05, 1.21, 0.82), (0.222, -0.94, 0.258), -20, 0.79),
    (118, (-0.01, 0.04, 0.18), 15, 36, -25, (-0.03, 1.03, 0.42), (0.247, -0.914, 0.321), -10, 0.8),
    (126, (0.04, -0.01, 0.21), 20, 39, -18, (0.03, 0.79, 0.1), (0.254, -0.7, 0.667), 0, 0.86),
]
STAB, THROW = 33, 105                  # frames, 30 per second: the foot drives the blade in, the earth leaves it
STEP = (8, 27, 46, 63)                # the left foot: leaves the ground, stands on the blade, leaves it, is back
SHOULDER = (0.286, 0.069)              # m on the blade: its upper edge from the tip, middle of the boot beside the shaft
SOLE = Vector((0, 0.065, -0.133))      # from the ankle to the middle of the sole, foot straight
TOES_DOWN = 8
PAT_KEYS = [
    (0, (0.04, -0.01, 0.21), 20, 39, -18, (0.03, 0.79, 0.1), (0.254, -0.7, 0.667), 0, 0.86),
    (16, (0.0, 0.07, 0.15), 18, 34, -21, (-0.01, 1.04, 0.42), (0.243, -0.896, 0.373), 0, 0.8),
    (23, (0.02, 0.12, 0.23), 17, 37, -22, (0.01, 1.1, 0.3), (0.241, -0.88, 0.409), 0, 0.81),
    (36, (0.0, 0.07, 0.15), 18, 34, -21, (0.04, 1.04, 0.42), (0.243, -0.896, 0.373), 0, 0.8),
    (43, (0.02, 0.12, 0.23), 17, 37, -22, (0.06, 1.1, 0.3), (0.241, -0.88, 0.409), 0, 0.81),
    (66, (-0.01, -0.02, 0.14), 26, 32, -12, (-0.03, 0.79, 0.2), (0.246, -0.737, 0.63), 0, 0.88),
]
MOURN_KEYS = [
    (0, (-0.01, -0.02, 0.14), 26, 32, -12, (-0.03, 0.79, 0.2), (0.246, -0.737, 0.63), 0, 0.88),
    (24, (-0.01, -0.02, 0.1), 26, 24, -12, (-0.03, 0.79, 0.21), (0.246, -0.737, 0.63), 0, 0.88),
    (62, (-0.01, -0.02, 0.1), 26, 26, -12, (-0.03, 0.79, 0.2), (0.246, -0.737, 0.63), 0, 0.88),
    (105, (-0.01, -0.02, 0.1), 26, 25, -12, (-0.03, 0.79, 0.2), (0.246, -0.737, 0.63), 0, 0.88),
    (120, (-0.01, -0.02, 0.1), 26, 23, -12, (-0.03, 0.79, 0.22), (0.246, -0.737, 0.63), 0, 0.88),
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


def grip(s, at, u, n, turn, elbow, q_torso, thumb=1, pole=None, k=0):
    """Arm and closed hand on the shaft at this point, thumb toward the handle (-1: the blade). Returns the hand's rotation, the wrist it was meant to reach, the miss.
    pole, k: where the elbow points instead, and how much of it: for a hanging arm, whose `elbow` has no down to count from."""
    cl, up, fo, ha = ("bip01_%s_%s" % (s, x) for x in ("clavicle", "upperarm", "forearm", "hand"))
    gu, gp = hold(s)
    q_h = square(u * thumb, Matrix.Rotation(D(turn), 3, u) @ n) @ square(gu, gp - gu * gp.dot(gu)).transposed()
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
    out = down * math.cos(D(elbow)) + side * math.sin(D(elbow))
    if k: pole = Vector(pole); out = (out.lerp((pole - v * pole.dot(v)).normalized(), k)); out = (out - v * out.dot(v)).normalized()
    el = sh + v * a + out * math.sqrt(max(0.0, l1 * l1 - a * a))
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
    """Left leg of the dig: on the ground, or on the left shoulder of the blade, where it goes down with it."""
    k = smooth((f - STEP[0]) / (STEP[1] - STEP[0])) * (1 - smooth((f - STEP[2]) / (STEP[3] - STEP[2])))
    side = u.cross(n); side *= 1 if side.x < 0 else -1
    q_on = rx(-TOES_DOWN) @ rz(6)
    on = tip + u * SHOULDER[0] + side * SHOULDER[1] - q_on @ SOLE
    ankle = Vector((*STANCE["l"], FEET["l"][0].z)).lerp(on, k)
    ankle.z += 0.12 * math.sin(math.pi * k)                     # over the edge, not through it
    q = stand_foot("l").to_quaternion().slerp(q_on.to_quaternion(), k).to_matrix()
    return leg_to("l", ankle, q_hips, q, 0.2 + 0.4 * k)        # the knee stays clear of the forearm


TRUNK = {}


def in_body(tip, u, low):
    """How deep (m) the shaft from the lower hand to its end lies in the trunk."""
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
        c = tip + u * (low + k * (1.29 - low) / 11)
        at, normal, _, dist = tree.find_nearest(c)
        if (c - at).dot(normal) < 0 and all(tree.ray_cast(c, Vector(d))[0] for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))): deep = max(deep, dist)
    return deep


LEAD = 3
STAND_YAW = -35                        # the hips of the stance this is built on are turned right by this; hips yaw in the keys counts from there
HIP = 0.6                              # share of the lean that comes from the hips


def back(lean, hyaw, yaw):
    """A straight back: the rest of the lean and of the turn is spread over the spine."""
    q = None
    for name, k in zip(("bip01_spine", "bip01_spine1", "bip01_spine2"), (0.33, 0.67, 1.0)):
        q = rz(hyaw + (yaw - hyaw) * k) @ rx(-lean * (HIP + (1 - HIP) * k))
        set_world(name, q)
    return q


def poser(name, keys, bow=0):
    def pose(f):
        if not FEET: stand_feet()
        hips, hyaw, lean, yaw, tip, u, roll, low = (curve(i, f, keys) for i in range(1, 9))
        if name != "cdr_mourn_0":                              # the hips lead: they are LEAD frames ahead of trunk and hands
            ahead = min(f + LEAD, keys[-1][0]) if name == "cdr_pat_0" else (f + LEAD) % keys[-1][0]
            hips = curve(1, ahead, keys)
        hyaw, lean, yaw, roll, low = (float(v) for v in (hyaw, lean, yaw, roll, low))
        pb = P["bip01_pelvis"]
        q_hips = rz(hyaw) @ rx(-lean * HIP) @ FEET["hips"][1]
        mat = (q_hips @ REST["bip01_pelvis"]).to_4x4()
        mat.translation = FEET["hips"][0].translation + Vector((hips[0], hips[1], -hips[2]))
        pb.matrix = mat; bpy.context.view_layer.update()
        miss = 0
        for s in "r" if name == "cdr_dig_0" else "lr":
            at = Vector((*STANCE[s], FEET[s][0].z))
            if s == "l" and name == "cdr_mourn_0" and CLOSE:
                k = smooth((f - CLOSE[0]) / (CLOSE[1] - CLOSE[0]))
                at.y += (CLOSE[2] - at.y) * k
                at.z += 0.05 * math.sin(math.pi * k)
            miss = max(miss, leg_to(s, at, q_hips, rz(-REAR_OUT) @ stand_foot("r") if s == "r" else None, 0.2))
        q = back(lean, hyaw + STAND_YAW, yaw)
        b = bow * smooth(f / 24) * (1 - smooth((f - 100) / 18))
        set_world("bip01_neck", rz(yaw) @ rx(-lean * 0.8 - 6 - b * 0.5))
        set_world("bip01_head", rz(yaw * 1.2) @ rx(-lean * 0.7 - 14 - b))
        tip, u = Vector(tip), Vector(u).normalized()
        n = (UP - u * UP.dot(u)).normalized()
        n0, n = n, Matrix.Rotation(D(roll), 3, u) @ n              # n0: without the roll, for the lower hand, which turns on the shaft
        q_h, wr, m2 = grip("r", tip + u * GRIP_TOP, u, n, TURN_TOP, float(curve(1, f, ELBOW_TOP[name])), q, -1)
        wrist = P["bip01_r_hand"].head.copy()
        tip = tip + wrist - wr                                  # as reached: the shovel is there, the lower hand follows it
        m1 = grip("l", tip + u * low, u, n0, UNDER[1], float(curve(1, f, ELBOW_LOW[name])), q, UNDER[0])[2]
        held[name, f] = (tip, u, n, q_h, wrist)
        if f % 6 == 0:
            deep = in_body(tip, u, low)
            if deep > 0.02: print("  %s %d shaft %.2f m in the body" % (name, f, deep))
        if name == "cdr_dig_0": miss = max(miss, step_to(f, tip, u, n, q_hips))
        if name == "cdr_dig_0" and f in (*STEP, STAB, 39): print("  dig %d: tip of the blade %.2f m over the ground" % (f, tip.z))
        if max(m1, m2, miss) > 0.02 and f % 6 == 0: print("  %s %d missed: lower %.2f upper %.2f legs %.2f" % (name, f, m1, m2, miss))
        return max(miss, m1, m2)
    return pose


def shovel_matrix(name, f):
    """Engine axes: rotation (model y = shaft, z = earth side) and position of the tip, hand rotation, wrist."""
    tip, u, n, q_h, w = held[name, f]
    j, k = S @ np.array(u), S @ np.array(n)
    return np.array((np.cross(j, k), j, k)).T, S @ np.array(tip), q_h, S @ np.array(w)


SETS = (("cdr_dig_0", DIG_KEYS, 0, (0, 8, 14, 20, 27, 33, 39, 45, 52, 59, 68, 84, 105, 117)), ("cdr_pat_0", PAT_KEYS, 0, (0, 16, 23, 36, 43, 54, 66)),
        ("cdr_mourn_0", MOURN_KEYS, 32, (0, 12, 24, 60, 105, 120)))
