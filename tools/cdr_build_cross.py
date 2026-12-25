"""Corpse Dragging: build cdr_cross_0. The NPC stands at the head end of a finished grave (+Y = toward the mound), its right hand goes behind the hip and
brings the cross out from there (as vanilla does with the guitar), the left foot steps up, both hands set the cross upright, ram it in with three pushes, rock it to feel
that it sits tight, let go; the foot steps back, the NPC bows its head and ends in the pose it stands in anyway. 30 frames per second.

The cross is the model dynamics\\decor\\grave1 of "Even More Hideout Furnitures" (facelessez), shipped as dynamics\\cdr\\cdr_cross with permission. It is
rigid on the right hand from GRAB until it stands; behind the hip it grows to its size around the hand (GROW). The script prints the numbers for cdr_bury.script.
Rig, grip and fist: cdr_shaft_grip.py (everything above its "acts = [build(" line).

Run: blender.exe --background --python cdr_build_cross.py [-- export] [-- frames]   -> external\\out\\cross (stalker_bandit1a.omf; pictures: cdr_cross_sheet.py)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "cdr_shaft_grip.py"), encoding="utf-8").read().replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE))
exec(compile(src.split("acts = [build(")[0], "cdr_shaft_grip", "exec"))

CROSS = os.path.join(HERE, "..", "src", "gamedata", "meshes", "dynamics", "cdr", "cdr_cross.ogf")
OUT = os.path.join(EXT, "out", "cross"); os.makedirs(OUT, exist_ok=True)
NAME = "cdr_cross_0"
IDLE = "norm_torso_0_idle_1"           # how a calm NPC without a weapon stands: first and last pose, both feet included
REACH, SINK = 0.54, 0.06               # m from the NPC's feet to the cross; its origin so deep in the ground at last (CROSS_REACH, CROSS_SINK in cdr_bury)
MID = 0.12                             # model x that stands straight ahead of the NPC (CROSS_SIDE)
HANDS = {"r": 1.15, "l": 1.06}         # model y where each hand holds the edge of the post
EDGE = 0.085                           # m from the middle of the post to the middle of the fist
TURN = {"r": 50, "l": -45}             # degrees around the post: the palm lies on its edge, the fingers go around the far side
OPEN = 0.55                            # the fist, opened for a plank
GRAB, GROW, PLANT = 22, 35, 62         # frames: the hand closes behind the hip; the cross has its full size; it stands above its place
SMALL = 0.15                           # its size at GRAB
LEFT_ON = (44, 62)                     # the left hand comes to the post
PUSHES = (77, 106, 133)
STANDS = 204                           # it sits tight; the world object takes over
OFF = {"l": (210, 236), "r": (216, 244)}   # the hands let go
STEP, STEP_BACK = (36, 54), (236, 253) # the left foot
STEP_TO = (-0.13, 0.19)                # its ankle (right, forward)
BOW = (252, 272, 330, 354)             # the head goes down, stays, comes up
BLEND = (14, 350, 374)                 # out of the standing pose, back into it
LAST = 394                             # the script ends the motion at 374: the tail is never seen to run out

# frame, hips (right, forward, down), hips yaw, lean, chest yaw (+ = left), head yaw, head down
KEYS = [
    (0,   (0.00, 0.00, 0.00), 0,   3,  0,   0,   0),
    (12,  (0.02, 0.00, 0.02), -7,  4,  -14, -24, 6),
    (22,  (0.05, -0.01, 0.04), -11, 5,  -26, -34, 10),
    (34,  (0.08, 0.00, 0.05), -6,  3,  -14, -14, 6),
    (46,  (0.10, 0.01, 0.05), 2,   0,  2,   0,   2),
    (59,  (0.07, 0.06, 0.05), 2,   -2, 3,   2,   4),
    (69,  (0.05, 0.06, 0.03), 0,   -3, 0,   0,   8),
    (77,  (0.05, 0.06, 0.13), 0,   17, 0,   0,   10),
    (86,  (0.05, 0.05, 0.12), 0,   16, 1,   1,   10),
    (96,  (0.05, 0.04, 0.09), 0,   12, 1,   0,   8),
    (106,  (0.05, 0.09, 0.17), 0,   27, 0,   0,   8),
    (114, (0.05, 0.08, 0.16), 0,   25, -1,  -1,  8),
    (123, (0.05, 0.07, 0.12), 0,   20, -1,  0,   6),
    (133, (0.05, 0.10, 0.25), 0,   29, 0,   0,   4),
    (141, (0.05, 0.10, 0.22), 0,   27, 0,   0,   4),
    (152, (0.05, 0.16, 0.13), 0,   26, 1,   2,   8),
    (161, (0.05, 0.10, 0.13), 0,   24, 0,   0,   8),
    (170, (0.05, 0.15, 0.13), 0,   26, -1,  -2,  8),
    (179, (0.05, 0.11, 0.12), 0,   24, 0,   0,   8),
    (188, (0.08, 0.13, 0.12), 0,   24, -2,  -3,  8),
    (197, (0.04, 0.13, 0.12), 0,   24, 2,   2,   8),
    (208, (0.05, 0.13, 0.12), 0,   23, 0,   0,   8),
    (226, (0.08, 0.05, 0.06), 0,   10, 0,   0,   10),
    (238, (0.11, 0.00, 0.03), 0,   5,  0,   0,   10),
    (254, (0.03, 0.00, 0.01), 0,   4,  0,   0,   8),
    (276, (0.00, 0.00, 0.01), 0,   6,  0,   0,   6),
    (304, (0.01, 0.00, 0.013), 0,  7,  1,   1,   7),
    (332, (0.00, 0.00, 0.01), 0,   6,  0,   0,   6),
    (374, (0.00, 0.00, 0.00), 0,   3,  0,   0,   0),
    (394, (0.00, 0.00, 0.00), 0,   3,  0,   0,   0),
]
# the cross on its way from the hip: frame, right hand's place on it, its top toward the front, toward the right (degrees), turn (+ = left)
OUT_KEYS = [
    (22, (0.31, -0.26, 0.98), 80, 0, 0),
    (30, (0.42, -0.06, 1.06), 66, 0, 0),
    (39, (0.42, 0.14, 1.18), 41, 0, 0),
    (51, (0.27, 0.34, 1.34), 14, 0, 0),
    (62, None, 0, 0, 0),
]
# standing in its place: frame, m above it, its top toward the NPC, toward the NPC's right (degrees; it turns about the point where it enters the ground)
STAND_KEYS = [
    (62,  0.605, 0.0, 0.0), (69,  0.625, 1.0, 0.0), (77,  0.40, 0.0, 0.0), (86,  0.40, 1.5, 0.5), (96,  0.41, 1.0, 0.0),
    (106,  0.20, 0.0, 0.0), (114, 0.20, -1.5, -0.5), (123, 0.205, 0.0, 0.0), (133, 0.02, 0.0, 0.0), (142, 0.02, 0.0, 0.0),
    (152, 0.018, -3.5, 0.0), (161, 0.012, 3.5, 0.0), (170, 0.007, -2.5, 0.0), (179, 0.003, 1.5, 0.0), (188, 0.0, 0.0, 1.5), (197, 0.0, 0.0, -1.0), (204, 0.0, 0.0, 0.0), (394, 0.0, 0.0, 0.0),
]
PRESS = 0.45                           # share of the heights above: they were made for SINK 0.40, where the slanted lower bar was half in the ground
# degrees the elbow swings from straight down to the outside (grip_fit\8_cross_arms.py)
ELBOW = {"r": [(0, 60), (22, 130), (34, 120), (46, 100), (58, 100), (70, 90), (82, 80), (94, 80), (106, 60), (118, 60), (130, 40), (142, 40), (154, 40), (166, 40), (178, 40), (190, 40), (202, 40), (214, 40), (394, 30)],
         "l": [(0, 30), (62, 70), (74, 70), (86, 60), (98, 50), (110, 40), (122, 40), (134, 30), (146, 30), (158, 30), (170, 30), (182, 30), (194, 30), (206, 30), (394, 30)]}
ELBOW_BACK = (0.7, -1, 0.15)           # where the right elbow points while the hand is at the hip; ELBOW takes over on the way to the front

BASE = Matrix(((-1, 0, 0), (0, 0, -1), (0, 1, 0)))                      # model x -> left, y -> up, z -> toward the NPC: the mask faces away from it
AXIS = Vector((0.0537, 1, -0.0207)).normalized()                       # the post leans a little in its own model
CLOSED = dict(FINGERS)


def on_post(s):
    y = HANDS[s]
    return Vector(((y + 0.178) * 0.0537 + (-EDGE if s == "r" else EDGE), y, 0.0105 - (y + 0.178) * 0.0207))


def standing(f):
    up, back, right = (float(curve(i, f, STAND_KEYS)) for i in (1, 2, 3)); up *= PRESS
    r = Matrix.Rotation(D(right), 3, "Y") @ rx(back) @ BASE
    ground = Vector((MID, SINK - up, 0))                               # the point of the model in the ground
    return r, Vector((0, REACH, 0)) - r @ ground


def cross_at(f):
    if f >= PLANT: return standing(f)
    g = max(f, GRAB)
    r1, o1 = standing(PLANT)
    keys = [k if k[1] else (k[0], tuple(o1 + r1 @ on_post("r")), *k[2:]) for k in OUT_KEYS]
    at, front, right, turn = (curve(i, g, keys) for i in (1, 2, 3, 4))
    r = rz(float(turn)) @ Matrix.Rotation(D(float(right)), 3, "Y") @ rx(-float(front)) @ BASE
    return r, Vector(at) - r @ on_post("r")


def size(f): return SMALL + (1 - SMALL) * smooth((f - GRAB) / (GROW - GRAB))


def fingers(how_open):
    """The fist for the plank; 1 = nearly flat."""
    for j, m in CLOSED.items():
        k = 0.8 * how_open if "finger0" in j else 1 - OPEN * (1 - 0.8 * how_open)
        ax, an = m.to_quaternion().to_axis_angle()
        FINGERS[j] = Matrix.Rotation(an * ((1 - k) if "finger0" in j else (1 - k)), 3, ax)


BODY = ["bip01_" + n for n in ("spine", "spine1", "spine2", "neck", "head")]
LEGS = ["bip01_%s_%s" % (s, x) for s in "rl" for x in ("thigh", "calf")]
ARM = {s: ["bip01_%s_%s" % (s, x) for x in ("clavicle", "upperarm", "forearm", "hand")] + [j % s for row in JOINTS for j in row] for s in "rl"}
use(bpy.data.actions[IDLE]); bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
STAND.update({pb.name: (pb.rotation_euler.copy(), pb.location.copy()) for pb in P})
stand_feet()
PARENT = lambda n: "bip01_spine2" if "clavicle" in n else P[n].parent.name     # the rig hangs the collar bones on the neck: a bowed head would swing the arms
REL = lambda n: (delta(PARENT(n)).transposed() @ delta(n)).to_quaternion()     # off its parent
IDLE_REL = {n: REL(n) for n in BODY + LEGS + ARM["r"] + ARM["l"]}
worst, dump = {}, []                   # dump: what grip_fit\8_cross_arms.py reads


def toward(names, goal, k):
    """These bones go from their pose toward goal (joint by joint, each against its parent)."""
    if k <= 0: return
    now = {n: REL(n) for n in names}
    for n in names:
        b = goal[n] if now[n].dot(goal[n]) > 0 else -goal[n]
        set_world(n, delta(PARENT(n)) @ now[n].slerp(b, k).to_matrix())


def pose(f):
    hips, hyaw, lean, cyaw, hdyaw, down = (curve(i, f, KEYS) for i in range(1, 7))
    hyaw, lean, cyaw, hdyaw, down = (float(x) for x in (hyaw, lean, cyaw, hdyaw, down))
    breath = 0.8 * math.sin(2 * math.pi * f / 105)
    q_hips = rz(hyaw) @ rx(-lean * HIP) @ FEET["hips"][1]
    m = (q_hips @ REST["bip01_pelvis"]).to_4x4(); m.translation = FEET["hips"][0].translation + Vector((hips[0], hips[1], -hips[2]))
    P["bip01_pelvis"].matrix = m; bpy.context.view_layer.update()
    for s in "lr":
        at, q_foot = FEET[s][0].copy(), FEET[s][1]
        if s == "l":
            k = smooth((f - STEP[0]) / (STEP[1] - STEP[0])) - smooth((f - STEP_BACK[0]) / (STEP_BACK[1] - STEP_BACK[0]))
            t = max((f - STEP[0]) / (STEP[1] - STEP[0]) if f <= STEP[1] else 0, (f - STEP_BACK[0]) / (STEP_BACK[1] - STEP_BACK[0]) if STEP_BACK[0] <= f <= STEP_BACK[1] else 0)
            at += (Vector((*STEP_TO, at.z)) - at) * k; at.z += 0.06 * math.sin(math.pi * min(1, max(0, t)))
        else:                                                          # the heel comes up when the hips go far forward
            heel = max(0.0, hips[1] - 0.05) * 0.35; at.z += heel; at.y += heel * 0.3
            q_foot = rx(-heel * 230) @ q_foot
        miss = leg_to(s, at, q_hips, q_foot, 0.25)
        if miss > 0.01: worst["leg " + s] = max(worst.get("leg " + s, (0, 0)), (round(miss, 3), f))
    q = back(lean + breath, hyaw, cyaw)
    b = 26 * smooth((f - BOW[0]) / (BOW[1] - BOW[0])) * (1 - smooth((f - BOW[2]) / (BOW[3] - BOW[2])))
    set_world("bip01_neck", rz((cyaw + hdyaw) / 2) @ rx(-lean * 0.8 - 5 - down * 0.4 - b * 0.5))
    set_world("bip01_head", rz(hdyaw) @ rx(-lean * 0.6 - 9 - down - b - breath))
    w = max(1 - smooth(f / BLEND[0]), smooth((f - BLEND[1]) / (BLEND[2] - BLEND[1])))     # share of the standing pose
    toward(BODY + LEGS, IDLE_REL, w)
    q = delta("bip01_spine2")
    r, o = cross_at(f)
    u = r @ AXIS
    for s in "rl":
        on, off = ((2, GRAB) if s == "r" else LEFT_ON), OFF[s]
        k = smooth((f - on[0]) / (on[1] - on[0])) * (1 - smooth((f - off[0]) / (off[1] - off[0])))
        if k <= 0:
            for n in ARM[s]: set_world(n, delta(PARENT(n)) @ IDLE_REL[n].to_matrix())
            continue
        fingers(max(smooth(1 - (f - on[1] + 5) / 5) if f <= on[1] else 0, smooth((f - off[0] + 4) / 8) if f > off[0] - 4 else 0))
        n = r @ Vector((0, 0, -1)); n = (n - u * n.dot(u)).normalized()
        el = float(curve(1, f, ELBOW[s]))
        q_h, _, miss = grip(s, o + r @ on_post(s), u, n, TURN[s], el, q, 1, ELBOW_BACK, 1 - smooth((f - 33) / 14) if s == "r" else 0)
        if k == 1 and miss > 0.01: worst["hand " + s] = max(worst.get("hand " + s, (0, 0)), (round(miss, 3), f))
        if k == 1: dump.append(dict(s=s, f=f, at=list(o + r @ on_post(s)), u=list(u), n=list(n), sh=list(P["bip01_%s_upperarm" % s].head), sp=[list(x) for x in q]))
        if s == "r": held[f] = (q_h.copy(), P["bip01_r_hand"].head.copy())
        toward(ARM[s], IDLE_REL, 1 - k)
    return 0


act = build(NAME, KEYS, pose)
print("MISS", worst)
bm = engine_bind()["bip01_r_hand"][0]
for f in (GRAB, 40, PUSHES[2], STANDS):
    r, o = cross_at(f); q_h, w = held[f]
    m = S @ np.array(r)                                                # columns = model axes in the engine's frame
    hand = S @ np.array(q_h) @ S @ bm
    a, pos = hand.T @ m, hand.T @ (S @ np.array(o) - S @ np.array(w))
    ang = to_hpb(a); assert np.abs(hpb(*ang) - a).max() < 1e-4
    print("CROSS %d: position %s rotation %s, hand on it %s" % (f, np.round(pos, 4), np.round(np.degrees(ang), 2), np.round(hand.T @ (S @ np.array(o + r @ on_post("r")) - S @ np.array(w)), 4)))
ms = lambda f: round(f / 30 * 1000)
print("GRAB %d GROWN %d PUSHES %s STANDS %d BOWED %d length %d (played to %d) ms" % (ms(GRAB), ms(GROW), [ms(p) for p in PUSHES], ms(STANDS), ms(BOW[1]), ms(LAST), ms(BLEND[2])))
verts = np.concatenate([np.array(sm["pos"]) for sm in cdr_ogf.submeshes(CROSS)])
low = {}
for f in range(GRAB, PLANT + 1):
    r, o = cross_at(f); g = o + r @ on_post("r"); k = size(f)
    low[f] = round(float(((verts - np.array(on_post("r"))) @ np.array(r).T * k + np.array(g))[:, 2].min()), 2)
print("LOWEST point of the cross on its way (m):", low)
if "dump" in sys.argv:
    import json; json.dump(dump, open(os.path.join(OUT, "fit", "cross.json"), "w"))
keep_only([act])
if "export" in sys.argv: export([act], OUT)

if "frames" in sys.argv:                                               # pictures for cdr_cross_sheet.py; PART=i/n renders every n-th
    scn = bpy.context.scene
    objs = []
    for sm in cdr_ogf.submeshes(CROSS):
        me = bpy.data.meshes.new("c"); me.from_pydata([tuple(v) for v in sm["pos"].tolist()], [], sm["tri"].tolist())
        ob = bpy.data.objects.new("c", me); scn.collection.objects.link(ob); ob.color = (0.45, 0.3, 0.15, 1) if "wood" in sm["texture"] else (0.5, 0.5, 0.2, 1); objs.append(ob)
    bpy.ops.mesh.primitive_plane_add(size=8); bpy.context.active_object.color = (0.12, 0.14, 0.11, 1)
    scn.render.engine = "BLENDER_WORKBENCH"; scn.display.shading.color_type = "OBJECT"
    scn.render.resolution_x, scn.render.resolution_y = 380, 440
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
    cam.data.type = "ORTHO"
    VIEWS = {"side": ((5, 0.1, 1.0), (0, 0.1, 1.0), 2.4), "front": ((2.6, 4.5, 1.7), (0, 0.2, 1.0), 2.4), "back": ((3.2, -3.4, 2.4), (0, 0.2, 1.0), 2.4), "left": ((-1.7, -1.1, 1.9), (0, 0.45, 1.1), 1.0), "hands": ((1.6, -1.6, 2.2), (0, 0.45, 1.1), 1.0)}
    i, n = (int(x) for x in os.environ.get("PART", "0/1").split("/"))
    use(act)
    for f in range(0, 375, 3)[i::n]:
        scn.frame_set(f)
        r, o = cross_at(f); g = o + r @ on_post("r"); k = size(f) if f < PLANT else 1
        for ob in objs:
            ob.hide_render = f < GRAB
            ob.matrix_world = Matrix.Translation(g + (o - g) * k) @ (r * k).to_4x4()
        for v, (loc, at, zoom) in VIEWS.items():
            cam.location = loc; cam.data.ortho_scale = zoom; cam.rotation_euler = (Vector(loc) - Vector(at)).to_track_quat("Z", "Y").to_euler()
            scn.render.filepath = os.path.join(OUT, "f_%s_%03d.png" % (v, f)); bpy.ops.render.render(write_still=True)
