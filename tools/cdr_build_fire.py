"""Corpse Dragging: build the burning motions cdr_pour_0 (pours fuel from a jerry can held level in both hands), cdr_light_0
(strikes a match in front of the chest, throws it underhand) and cdr_warm_0 (warms the hands at the fire; one cycle, first pose = last).

Legs and pelvis: frame 0 of vanilla norm_idle_0 (standing). Spine, head, arms, hands and fingers are computed per frame
from key poses (POUR_KEYS, LIGHT_KEYS, WARM_KEYS): wrist targets solved with a two-bone arm, exact orientations. +Y = forward, +X = right.
The can (vanilla dynamics\\balon\\kanistra) is rigid on the right hand: the script prints its attachment offset for
cdr_fuel.script (position, rotation as the engine's setHPB in degrees), computed from the engine's bind matrix of the hand.

Run (portable Blender in F:\\Claude Code\\external):
  blender.exe --background --python cdr_build_fire.py            -> preview sheets in external\\out\\fire
  blender.exe --background --python cdr_build_fire.py -- export  -> also external\\out\\fire\\stalker_bandit1a.omf
"""
import math, os, struct, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cdr_ogf
from cdr_rig import *

CAN = os.path.join(EXT, "unpacked", "anomaly", "meshes", "dynamics", "balon", "kanistra.ogf")
OUT = os.path.join(EXT, "out", "fire")
os.makedirs(OUT, exist_ok=True)

CAN_SCALE = 0.75                       # the vanilla model is 0.6 m tall, a real 20 l can about 0.47 m
CAN_GRIP = (0.0, 0.585, 0.01)          # middle bar of the handle in the can's own (engine) axes: y = up, z = AWAY from the spout
CAN_SPOUT = (0.04, 0.55, -0.16)        # mouth: on the -z side (seen on the model), beside the middle
PALM = 0.085                           # m, wrist to the middle of the closed fist
PALM_OUT = 0.030                       # m, hand bone line to the bar inside the fist, on the palm side
HOOK = 0                               # degrees, right hand turned from "across the handle" to "hanging on it"
AIM = 55                               # degrees, the can's top points this far to the right of the chest's front
CAN_HALF = 0.195                       # half of the can's long side (z)
LEFT_AT, LEFT_OUT = 0.37, 0.038        # m, left palm under the can: from the handle toward the bottom; hand bone line to the can's side

# The can lies level across the front: right fist on the handle from outside (thumb up), left palm under its lower side at the bottom end.
# frame, lean, yaw of everything above the hips (+ = left), can pitch (top end above horizontal), grip point (chest's axes),
# right hand 0..1 (1 = can held), left hand 0..1
POUR_KEYS = [
    (0,   0,   0,  30, (0.30, 0.30, 1.00), 0, 0),
    (14,  14, 14,   4, (0.27, 0.52, 1.12), 1, 1),
    (30,  18, 22,   3, (0.27, 0.54, 1.12), 1, 1),
    (48,  20, 32,   0, (0.27, 0.54, 1.11), 1, 1),
    (72,  20, 12,  -3, (0.27, 0.54, 1.11), 1, 1),
    (96,  20, 30,  -7, (0.27, 0.54, 1.10), 1, 1),
    (112, 18, 22,  -9, (0.27, 0.54, 1.10), 1, 1),
    # put away (like the guitar's put-away in xAGNA's guitar_0_sit_1_0: the right hand takes the instrument back to the body, the head and the
    # shoulders follow it, the other hand is let go first): the can is brought upright, the left hand lets go, the right hand carries it to the
    # hip and a little behind it, the torso turns after it; the can goes out of sight there (cdr_fuel shrinks it), the fist opens and the arm
    # comes back to rest.
    (124, 14, 14,   6, (0.27, 0.52, 1.12), 1, 1),
    (138, 10,  4,  25, (0.31, 0.38, 1.06), 1, 0.3),
    (152,  8, -14, 40, (0.42, 0.02, 1.00), 1, 0),
    (160,  6, -16, 50, (0.43, -0.06, 0.98), 1, 0),
    (168,  4, -8,  50, (0.38, 0.08, 0.98), 0.4, 0),
    (180,  0,  0,  30, (0.30, 0.30, 1.00), 0, 0),
]
CAN_ON, STREAM_ON, STREAM_OFF, CAN_OFF = 14, 30, 114, 160   # frames, 30 per second

CHEST_L = ((-0.07, 0.30, 1.20), (0.75, 0.55, 0.15), (0, 0.1, 1))
# frame, lean, yaw, right wrist (position, finger direction, thumb direction), left wrist, right fist 0..1
LIGHT_KEYS = [
    (0,  0,  0,  HANG_R, None, 0.5),
    (14, 8,  0,  ((0.05, 0.30, 1.22), (-0.75, 0.55, 0.1), (0, 0.2, 1)), CHEST_L, 1),
    (18, 8,  0,  ((0.02, 0.30, 1.22), (-0.75, 0.55, 0.1), (0, 0.2, 1)), CHEST_L, 1),
    (22, 8,  0,  ((0.15, 0.36, 1.25), (-0.55, 0.75, 0.2), (0, 0, 1)), CHEST_L, 1),
    (38, 10, 0,  ((0.11, 0.33, 1.23), (-0.55, 0.75, 0.2), (0, 0, 1)), CHEST_L, 1),
    (50, 10, -14, ((0.33, -0.12, 1.02), (0.05, -0.15, -1), (-0.3, 1, 0)), None, 1),
    (58, 16, 12, ((0.20, 0.42, 1.12), (0, 1, 0.25), (-0.3, 0, 1)), None, 0.1),
    (64, 14, 12, ((0.19, 0.42, 1.28), (0, 1, 0.5), (-0.3, 0, 1)), None, 0),
    (82, 0,  0,  HANG_R, None, 0.5),
]
RELEASE = 58


def palms(x, y, z, up=0.7):
    """Right hand held out to the fire: palm forward and down, thumb inward."""
    return (x, y, z), (-0.10, 1.0 - up * 0.5, up), (-1, 0, 0.1)


def rub(slide):
    """Right hand of a pair pressed palm to palm in front of the belly, slid along its fingers."""
    return (0.036, 0.26 + slide, 1.18 + slide * 0.3), (0, 1, 0.3), (0, -0.3, 1)


# frame, lean, yaw, right wrist (position, finger direction, thumb direction), left one mirrored (None = same pose as the right), fists 0..1
WARM_KEYS = [
    (0,   8,  0, palms(0.16, 0.34, 1.22), None, 0.10),
    (40,  10, 3, palms(0.18, 0.37, 1.20), palms(0.15, 0.35, 1.23), 0.05),
    (80,  9, -3, palms(0.15, 0.35, 1.23), palms(0.18, 0.37, 1.20), 0.10),
    (104, 6,  0, rub(0.0), None, 0.05),
] + [(104 + 9 * i, 6 + i % 2, 0, rub(0.035 if i % 2 else -0.035), rub(-0.035 if i % 2 else 0.035), 0.05) for i in range(1, 8)] + [
    (176, 6,  0, rub(0.0), None, 0.05),
    (200, 10, 0, palms(0.17, 0.38, 1.18, 0.5), None, 0.0),
    (244, 11, -2, palms(0.19, 0.39, 1.17, 0.5), palms(0.16, 0.37, 1.20, 0.5), 0.05),
    (300, 8,  0, palms(0.16, 0.34, 1.22), None, 0.10),
]

can_pose = {}
POLE, POLE_R, POLE_L = (0.55, -0.55, -1.0), (1.0, -0.4, -0.5), (0.7, -1.0, -0.6)      # elbows: out, forward, up


def pose_pour(f):
    a, b, t = between(POUR_KEYS, f)
    lean, yaw, pitch, grip, hold, hold_l = (lerp(a[i], b[i], t) for i in range(1, 7))
    q = spine(lean, yaw)
    turn = rz(yaw) @ rz(-AIM)
    top = turn @ Vector((0, math.cos(D(pitch)), math.sin(D(pitch))))       # the can's up axis: away from the body while pouring
    spout = turn @ Vector((0, math.sin(D(pitch)), -math.cos(D(pitch))))    # its spout side: down, at the little finger
    g = rz(yaw) @ Vector(grip)
    across = turn @ Vector((-1, 0, 0))
    d = across * math.cos(D(HOOK)) - top * math.sin(D(HOOK))               # fingers: over the bar, then into the slot
    palm = (-spout).cross(d)                                               # toward the can
    hr = lerp(HANG_R, (tuple(g - d * PALM - palm * PALM_OUT), tuple(d), tuple(-spout)), hold)
    q_h, m1 = arm_to("r", *hr, 0.5 + 0.5 * hold, q, lerp(POLE, POLE_R, hold), hold)
    g = P["bip01_r_hand"].head + d * PALM + palm * PALM_OUT                  # as reached: the can is there
    dl = top * 0.85 + across * 0.53                                        # left fingers: from the bottom end toward the handle
    under = g - top * LEFT_AT + spout * (CAN_HALF * CAN_SCALE + LEFT_OUT) - dl * PALM
    hl = lerp(mirrored(HANG_R), (tuple(under), tuple(dl), tuple(dl.cross(spout))), hold_l)
    _, m2 = arm_to("l", *hl, 0.5 - 0.6 * hold_l, q, lerp(POLE, POLE_L, hold_l), hold_l)
    if hold > 0.99:
        w = P["bip01_r_hand"].head.copy()
        can_pose[f] = (g, top, spout, q_h, w)
    return max(m1, m2)


def pose_light(f):
    a, b, t = between(LIGHT_KEYS, f)
    q = spine(lerp(a[1], b[1], t), lerp(a[2], b[2], t))
    _, m1 = arm_to("r", *lerp(a[3], b[3], t), lerp(a[5], b[5], t), q)
    hang = mirrored(HANG_R)
    _, m2 = arm_to("l", *lerp(a[4] or hang, b[4] or hang, t), 0.8 if a[4] else 0.5, q)
    return max(m1, m2)


def pose_warm(f):
    a, b, t = between(WARM_KEYS, f)
    q = spine(lerp(a[1], b[1], t), lerp(a[2], b[2], t))
    fist = lerp(a[5], b[5], t)
    _, m1 = arm_to("r", *lerp(a[3], b[3], t), fist, q)
    _, m2 = arm_to("l", *lerp(mirrored(a[4] or a[3]), mirrored(b[4] or b[3]), t), fist, q)
    return max(m1, m2)


# --- can offset in the engine's axes -------------------------------------------------------------------------------------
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


def can_matrix(f):
    g, top, spout, q_h, wrist = can_pose[f]
    j, k = S @ np.array(top), -(S @ np.array(spout))
    m = np.array((np.cross(j, k), j, k)).T
    return m, S @ np.array(g) - m @ (np.array(CAN_GRIP) * CAN_SCALE), q_h, S @ np.array(wrist)


acts = [build("cdr_pour_0", POUR_KEYS, pose_pour), build("cdr_light_0", LIGHT_KEYS, pose_light), build("cdr_warm_0", WARM_KEYS, pose_warm)]
bind = engine_bind()
bm, bt = bind["bip01_r_hand"]
print("BIND hand engine %s, Blender %s" % (np.round(S @ bt, 3), [round(v, 3) for v in HEAD["bip01_r_hand"]]))
seen = []
for f in (CAN_ON, 60, CAN_OFF):
    m, t, q_h, w = can_matrix(f)
    hand = S @ np.array(q_h) @ S @ bm
    o, pos = hand.T @ m, hand.T @ (t - w)
    r = to_hpb(o)
    assert np.abs(hpb(*r) - o).max() < 1e-4
    seen.append((pos, np.degrees(r)))
    print("CAN frame %d: position %s rotation %s" % (f, np.round(pos, 4), np.round(np.degrees(r), 2)))
print("SPOUT in the can's axes, scaled: %s" % (np.round(np.array(CAN_SPOUT) * CAN_SCALE, 4)))

keep_only(acts)
if "export" in sys.argv: export(acts, OUT)

# --- what is inside the can: skin vertices per bone, deepest one ----------------------------------------------------------
from mathutils.bvhtree import BVHTree
src = cdr_ogf.submeshes(CAN)[0]
tree = BVHTree.FromPolygons([tuple(v) for v in src["pos"].tolist()], src["tri"].tolist())
skins = [o for o in bpy.data.objects if o.type == "MESH"]
use(acts[0])
RAYS = [Vector(v).normalized() for v in ((1, .13, .21), (-.3, 1, .17), (.11, -.23, 1), (-1, -.2, .3), (.2, -1, -.1))]


def crossings(p, d):
    n = 0
    while n < 50:
        hit = tree.ray_cast(p, d)
        if hit[0] is None: break
        n += 1; p = hit[0] + d * 1e-5
    return n


for f in range(CAN_ON, CAN_OFF + 1, 10):
    bpy.context.scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    m, t, _, _ = can_matrix(f)
    found = {}
    for o in skins:
        e = o.evaluated_get(dg); me = e.to_mesh()
        for v, rest in zip(me.vertices, o.data.vertices):
            c = m.T @ (S @ np.array(e.matrix_world @ v.co) - t) / CAN_SCALE
            if abs(c[0]) > 0.09 or abs(c[2]) > 0.2 or not 0 < c[1] < 0.6: continue
            p = Vector(c)
            if sum(crossings(p, r) % 2 for r in RAYS) < 3: continue
            grp = o.vertex_groups[max(rest.groups, key=lambda g: g.weight).group].name
            n, dep = found.get(grp, (0, 0)); found[grp] = (n + 1, max(dep, tree.find_nearest(p)[3] * CAN_SCALE))
        e.to_mesh_clear()
    bend = [math.degrees((P["bip01_%s_hand" % s].head - P["bip01_%s_forearm" % s].head).angle(
        P["bip01_%s_hand" % s].matrix.to_3x3() @ REST["bip01_%s_hand" % s].transposed() @ hand_rest(s).col[0])) for s in "rl"]
    print("INSIDE %d wrist bend r %.0f l %.0f: %s" % (f, *bend, ", ".join("%s %d %.1fcm" % (k, n, d * 100) for k, (n, d) in found.items())))

# --- previews -------------------------------------------------------------------------------------------------------------
me = bpy.data.meshes.new("can"); me.from_pydata([tuple(v) for v in src["pos"].tolist()], [], src["tri"].tolist())
can = bpy.data.objects.new("can", me); bpy.context.scene.collection.objects.link(can)
can.color = (0.2, 0.45, 0.15, 1)
scn = bpy.context.scene
scn.render.engine = "BLENDER_WORKBENCH"
scn.display.shading.color_type = "OBJECT"
scn.render.resolution_x, scn.render.resolution_y = 420, 520
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.1
views = [((6, 0, 0.95), (math.pi / 2, 0, math.pi / 2)), ((0, 6, 0.95), (math.pi / 2, 0, math.pi)), ((3.5, 3.5, 3.0), (D(67), 0, D(135))), ((-3.5, 3.5, 2.2), (D(76), 0, D(225)))]
closeups = [((2.2, 2.6, 1.3), (0.25, 0.5, 1.05)), ((-2.2, 2.2, 0.3), (-0.1, 0.35, 0.95))]   # camera, looks at: right fist, left palm
for act, frames in zip(acts, ((0, 14, 72, 112, 124, 138, 146, 152, 160, 168, 180), (0, 14, 22, 38, 50, 54, 58, 64), (0, 40, 80, 92, 104, 113, 122, 188, 200, 244))):
    use(act)
    rows = []
    shots = [(loc, rot, 2.1) for loc, rot in views]
    if act.name == "cdr_pour_0":
        shots += [(a, (Vector(a) - Vector(b)).to_track_quat("Z", "Y").to_euler(), 0.7) for a, b in closeups]
    for loc, rot, scale in shots:
        cam.location, cam.rotation_euler, cam.data.ortho_scale, row = loc, rot, scale, []
        for f in frames:
            scn.frame_set(f)
            show = act.name == "cdr_pour_0" and CAN_ON <= f <= CAN_OFF
            can.hide_render = not show
            if show:
                m, t, _, _ = can_matrix(f)
                w = Matrix((S @ (m * CAN_SCALE)).tolist()).to_4x4(); w.translation = Vector((S @ t).tolist())
                can.matrix_world = w
            path = os.path.join(OUT, "_f.png"); scn.render.filepath = path
            bpy.ops.render.render(write_still=True)
            img = bpy.data.images.load(path, check_existing=False)
            row.append(np.array(img.pixels[:]).reshape(520, 420, 4)); bpy.data.images.remove(img)
        rows.insert(0, np.concatenate(row, 1))
    a = np.concatenate(rows, 0)
    sheet = bpy.data.images.new("s", a.shape[1], a.shape[0]); sheet.pixels = a.astype(np.float32).ravel()
    sheet.filepath_raw = os.path.join(OUT, act.name + ".png"); sheet.file_format = "PNG"; sheet.save()
    print("SHEET", sheet.filepath_raw)
