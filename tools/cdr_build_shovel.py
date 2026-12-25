"""Corpse Dragging: build cdr_take_0 and cdr_stow_0. The NPC takes the shovel out before it digs and puts it away after the pats, as vanilla does with the
guitar and as cdr_cross_0 does with the cross: the right hand goes behind the hip and brings the shovel round the right side to the front (it grows there around
the hand), the left hand takes the shaft, the feet turn to the digging stance. The last pose is the first one of cdr_dig_0 (= last of cdr_pat_0).
cdr_stow_0 is the same way back, at its own pace. Expand 2026-12-24.

Rig, arms and grips: cdr_build_dig.py (everything above its "SETS = ("): the hands sit on the shaft exactly as in frame 0 of the dig.
Prints the numbers for cdr_bury.script.

Run: blender.exe --background --python cdr_build_shovel.py [-- export] [-- movie] [-- nopics]   -> external\\out\\shovel (stalker_bandit1a.omf)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src_ = open(os.path.join(HERE, "cdr_build_dig.py"), encoding="utf-8").read().replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)).replace("os.path.abspath(__file__)", repr(os.path.join(HERE, "cdr_build_dig.py")))
exec(compile(src_.split("\nSETS = (")[0], "cdr_build_dig", "exec"))

OUT = os.path.join(EXT, "out", "shovel"); os.makedirs(OUT, exist_ok=True)
IDLE = "norm_torso_0_idle_1"           # how a calm NPC without a weapon stands
GRAB, GROWN, SMALL = 21, 37, 0.15      # frames: the hand has closed behind the hip, the shovel has its full size; its size at first
LEFT_ON = (43, 64)                     # the left hand comes to the shaft
FEET_ON = {"r": (24, 40), "l": (42, 58)}   # the feet turn to the stance of the dig
FACING = (14, 60)                      # the body turns with them
READY, TAIL = 72, 20                   # the stance of the dig; the script starts the next motion here, the tail is never seen to run out
IN, LAND = 20, (60, 72)                # out of the standing pose, into the first pose of the dig
STOW = [(0, 72), (8, 68), (28, 44), (44, 26), (50, 21), (56, 20), (76, 0), (96, 0)]   # frame of cdr_stow_0, the same moment in cdr_take_0
STOWED = 76

# frame, hips (right, forward, down), hips yaw, lean, chest yaw (+ = left), head yaw, head down
KEYS = [
    (0,  (0.00, 0.00, 0.00), 0,   3, 0,   0,   0),
    (12, (0.02, 0.00, 0.02), -5,  4, -13, -22, 8),
    (21, (0.04, -0.01, 0.04), -9, 6, -25, -32, 14),
    (30, (0.02, -0.01, 0.05), -7, 5, -22, -26, 14),
    (40, (0.05, 0.00, 0.05), 0,   5, -10, -10, 12),
    (50, (0.06, 0.00, 0.04), 2,   6, -4,  0,   14),
    (62, (0.04, 0.00, 0.03), 0,   9, -6,  2,   18),
    (72, (0.03, 0.00, 0.03), 0,   9, -6,  2,   18),
    (92, (0.03, 0.00, 0.03), 0,   9, -6,  2,   18),
]
# the shovel: frame, right hand (digger's frame), degrees off its place in the first pose of the dig: top toward the front, top toward the right, turn (+ = left)
WAY = [
    (0,  (0.24, -0.30, 1.00), 84, -10, -22),
    (21, (0.24, -0.30, 1.00), 84, -10, -22),
    (28, (0.36, -0.16, 1.05), 74, -14, -12),
    (36, (0.43, 0.05, 1.19), 50, -18, 0),
    (44, (0.42, 0.21, 1.38), 14, -18, 0),
    (52, (0.34, 0.28, 1.43), -13, -12, 0),
    (62, (0.24, 0.29, 1.41), -6, -3, 0),
    (72, None, 0, 0, 0),
    (92, None, 0, 0, 0),
]
exec(next((a_[4:] for a_ in sys.argv if a_.startswith("try=")), ""))
ELBOW = [(0, 0), (21, 5), (36, 25), (48, 40), (72, None), (92, None)]      # right elbow out from "back and down", degrees

BONES = ["bip01_" + n for n in ("spine", "spine1", "spine2", "neck", "head")] + ["bip01_%s_%s" % (s, x) for s in "rl" for x in ("thigh", "calf", "foot")]
ARMB = {s: ["bip01_%s_%s" % (s, x) for x in ("clavicle", "upperarm", "forearm", "hand")] + [j % s for row in JOINTS for j in row] for s in "rl"}
PARENT = lambda n: "bip01_spine2" if "clavicle" in n else P[n].parent.name
REL = lambda n: (delta(PARENT(n)).transposed() @ delta(n)).to_quaternion()
ALL = BONES + ARMB["r"] + ARMB["l"]
smooth_in = lambda f, a, b: smooth((f - a) / (b - a))


def snap():
    return {n: REL(n) for n in ALL}, P["bip01_pelvis"].matrix.copy(), {s: (P["bip01_%s_foot" % s].head.copy(), delta("bip01_%s_foot" % s)) for s in "rl"}


poser("cdr_dig_0", DIG_KEYS, DIG_GRIPS)(0)             # turned by FACE: the motion's frame
DIG_REL, DIG_PELVIS, DIG_FEET = snap()
A0 = {s: ARMS["cdr_dig_0"][s, 0] for s in "rl"}
fr0 = lambda t: np.stack((np.cross(t[1], t[2]), t[1], t[2]), -1)
TIP0, U0, N0 = shovel(0, DIG_KEYS); R0 = fr0((TIP0, U0, N0)); H0 = TIP0 + U0 * TOP
HANDS = {s: (R0.T @ A0[s]["Q"], R0.T @ (A0[s]["w"] - TIP0)) for s in "rl"}      # hand and wrist on the shovel
use(bpy.data.actions[IDLE]); bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
DIG_LOC = {n: v[1].copy() for n, v in STAND.items()}     # the motions of the dig keep the bone offsets of another idle: they slide over while the body moves
STAND.update({pb.name: (pb.rotation_euler.copy(), pb.location.copy()) for pb in P})
print("bone offsets differ:", {n: round((v[1] - DIG_LOC[n]).length, 3) for n, v in STAND.items() if (v[1] - DIG_LOC[n]).length > 0.002})
IDLE_REL, IDLE_PELVIS, IDLE_FEET = snap()
WAY = [k if k[1] else (k[0], tuple(H0), *k[2:]) for k in WAY]
ELBOW = [k if k[1] is not None else (k[0], float(A0["r"]["psi"])) for k in ELBOW]
ry = lambda a: Matrix.Rotation(D(a), 3, "Y")


def turned(f): return FACE * smooth_in(f, *FACING)


def spade(f):
    """The shovel in the digger's frame: its axes (columns, model y = shaft), its tip."""
    g = max(f, GRAB)
    h, front, right, turn_ = (curve(i, g, WAY) for i in (1, 2, 3, 4))
    r = np.array(rz(float(turn_)) @ ry(float(right)) @ rx(-float(front))) @ R0
    return r, V3(h) - r[:, 1] * TOP


def toward(names, goal, k):
    """These bones go from their pose toward goal, each joint against its parent."""
    if k <= 0: return
    now = {n: REL(n) for n in names}
    for n in names:
        b = goal[n] if now[n].dot(goal[n]) > 0 else -goal[n]
        set_world(n, delta(PARENT(n)) @ now[n].slerp(b, k).to_matrix())


def size(f): return SMALL + (1 - SMALL) * smooth_in(f, GRAB, GROWN)


rows_ = {}


def moment(f, name, frame):
    for pb in P: pb.rotation_euler, pb.location = STAND[pb.name][0], STAND[pb.name][1].lerp(DIG_LOC[pb.name], smooth_in(f, 0, IN))
    bpy.context.view_layer.update()
    hips, hyaw, lean, cyaw, hdyaw, down = (curve(i, f, KEYS) for i in range(1, 7))
    hyaw, lean, cyaw, hdyaw, down = (float(x) for x in (hyaw, lean, cyaw, hdyaw, down))
    face = turned(f); back_ = rz(-face)
    # hips: from where they stand into the poses of the keys
    q = rz(hyaw) @ rx(-lean * HIP); at = HEAD["bip01_pelvis"] + Vector((hips[0], hips[1], -hips[2]))
    k = smooth_in(f, 0, IN)
    q0 = (back_ @ IDLE_PELVIS.to_3x3() @ REST["bip01_pelvis"].transposed()).to_quaternion()
    q_hips = q0.slerp(q.to_quaternion(), k).to_matrix(); at = (back_ @ IDLE_PELVIS.translation).lerp(at, k)
    m = (q_hips @ REST["bip01_pelvis"]).to_4x4(); m.translation = at
    P["bip01_pelvis"].matrix = m; bpy.context.view_layer.update()
    miss = 0
    for s in "rl":                                     # planted feet turn the other way in the turned frame
        t = (f - FEET_ON[s][0]) / (FEET_ON[s][1] - FEET_ON[s][0])
        p, qf = walk(IDLE_FEET[s], DIG_FEET[s], t, 0.05)
        miss = max(miss, leg_to(s, back_ @ p, q_hips, back_ @ qf, 0.2))
    toward(BONES[5:], IDLE_REL, 1 - smooth_in(f, 0, 10))
    q = back(lean, hyaw, cyaw)
    set_world("bip01_neck", rz((cyaw + hdyaw) / 2) @ rx(-lean * 0.8 - 4 - down * 0.4))
    set_world("bip01_head", rz(hdyaw) @ rx(-lean * 0.6 - 7 - down))
    toward(BONES[:5], IDLE_REL, 1 - k)
    toward(BONES[:5], DIG_REL, smooth_in(f, *LAND))
    q = V3(delta("bip01_spine2")); r, tip = spade(f)
    for s in "rl":
        on = smooth_in(f, 3, GRAB - 3) if s == "r" else smooth_in(f, *LEFT_ON)
        if on > 0:
            Q, w = r @ HANDS[s][0], tip + r @ HANDS[s][1]
            psi = float(curve(1, f, ELBOW)) if s == "r" else float(A0["l"]["psi"])
            qc, U, F, _, far, _ = reach(s, V3(P["bip01_%s_clavicle" % s].head), q, w, np.radians(psi))
            for bone, x in (("clavicle", qc), ("upperarm", U), ("forearm", F), ("hand", Q)): set_world("bip01_%s_%s" % (s, bone), Matrix(x.tolist()))
            close(s, Matrix(Q.tolist()), 1 - smooth_in(f, GRAB - 5, GRAB) if s == "r" else 1 - smooth_in(f, LEFT_ON[1] - 6, LEFT_ON[1]))
            if on == 1:
                miss = max(miss, float(far)); rows_.setdefault((name, s), []).append((frame, *(float(x) for x in wrist(s, F, Q)), float(far)))
        toward(ARMB[s], IDLE_REL, 1 - on)
        toward(ARMB[s], DIG_REL, smooth_in(f, *LAND))
    R = rz(face); P["bip01_pelvis"].matrix = R.to_4x4() @ P["bip01_pelvis"].matrix; bpy.context.view_layer.update()
    R = np.array(R)
    held[name, frame] = (R @ tip, R @ r[:, 1], R @ r[:, 2]); GROWTH[name, frame] = 0 if f < GRAB else size(f)
    if frame % 3 == 0 and f >= GRAB:
        deep = in_body(Vector(R @ tip), Vector(R @ r[:, 1]), 0.1) if size(f) > 0.6 else 0
        low = (tip + (r[:, 1] * TOP) * (1 - size(f)))[2]
        if deep > 0.01 or low < -0.01: print("  %s %d: shaft %.2f m in the body, tip at %.2f m" % (name, frame, deep, low))
    return miss


GROWTH = {}
LAST = {"cdr_take_0": READY + TAIL, "cdr_stow_0": STOW[-1][0]}


def when(f):
    a, b = next((a, b) for a, b in zip(STOW, STOW[1:]) if a[0] <= f <= b[0])
    return float(np.interp(f, [k[0] for k in STOW], [k[1] for k in STOW])) if a[1] == b[1] else float(curve(1, f, STOW))


acts = [build("cdr_take_0", [(0,), (LAST["cdr_take_0"],)], lambda f: moment(f, "cdr_take_0", f)),
        build("cdr_stow_0", [(0,), (LAST["cdr_stow_0"],)], lambda f: moment(when(f), "cdr_stow_0", f))]
for (n, s), rows in rows_.items():
    x = np.array(rows)
    print("WRIST %s %s: whole max %d (frame %d), flexion %d..%d, sideways %d..%d, forearm turn %d..%d, miss %.3f" % (n, s, x[:, 1].max(), x[x[:, 1].argmax(), 0], x[:, 2].min(), x[:, 2].max(), x[:, 3].min(), x[:, 3].max(), x[:, 4].min(), x[:, 4].max(), x[:, 5].max()))
# does the end fit the dig, and the start the standing pose?
for name, f, goal, pel in (("cdr_take_0", READY, DIG_REL, DIG_PELVIS), ("cdr_stow_0", 0, DIG_REL, DIG_PELVIS), ("cdr_take_0", 0, IDLE_REL, IDLE_PELVIS), ("cdr_stow_0", STOWED, IDLE_REL, IDLE_PELVIS)):
    use(bpy.data.actions[name]); bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    off = {n: math.degrees(REL(n).rotation_difference(goal[n]).angle) for n in ALL}; off = {n: min(v, 360 - v) for n, v in off.items()}
    print("FIT %s %d: worst joints %s, hips %.3f m" % (name, f, ", ".join("%s %.1f" % (n, off[n]) for n in sorted(off, key=off.get)[:-5:-1]), (P["bip01_pelvis"].matrix.translation - pel.translation).length))
BIND = engine_bind()
for name, f in (("cdr_take_0", READY), ("cdr_take_0", GRAB), ("cdr_take_0", GROWN), ("cdr_stow_0", 0)):
    p, a = offset(name, f, "r"); print("SHOVEL %s %d: position %s rotation %s (cdr_bury SHOVEL_POS, SHOVEL_ROT)" % (name, f, np.round(p, 4), np.round(a, 2)))
m, t = shovel_matrix("cdr_take_0", READY); pb = P["bip01_r_hand"]
use(bpy.data.actions["cdr_take_0"]); bpy.context.scene.frame_set(READY); bpy.context.view_layer.update()
hand = S @ np.array(delta(pb.name)) @ S @ BIND["bip01_r_hand"][0]
print("SHOVEL_HAND", np.round(hand.T @ (t + m[:, 1] * TOP - S @ np.array(pb.head)), 4))
ms = lambda f: round(f / 30 * 1000)
at_ = lambda g: next(f for f in range(STOWED + 1) if when(f) <= g)
print("TAKE grab %d grown %d length %d; STOW shrink %d gone %d length %d ms" % (ms(GRAB), ms(GROWN), ms(READY), ms(at_(GROWN)), ms(at_(GRAB)), ms(STOWED)))
keep_only(acts)
if "export" in sys.argv: export(acts, OUT)
if "nopics" in sys.argv: sys.exit()

tail_ = src_.split("# ---- pictures ----")[1].split("FRONT, SIDE = ")[0]
exec(compile(tail_.replace("(S @ (m * SCALE))", "(S @ (m * SCALE * max(GROWTH[name, f], 1e-3)))").replace("Vector((S @ t).tolist())", "Vector((S @ (t + m[:, 1] * TOP * (1 - GROWTH[name, f]))).tolist())")
             .replace("R = rz(FACE); a, b", "R = rz(0); sho.hide_render = GROWTH[name, f] == 0; a, b"), "pictures", "exec"))
body.location = (0, 1.4, 0.12)
VIEWS = (((1.2, 5, 1.5), (0.05, 0.1, 0.9)), ((5, -0.6, 1.5), (0.05, 0.1, 0.9)), ((2.4, -4, 2.0), (0.05, 0.1, 0.9)))
which = os.environ.get("MO", "cdr_take_0")
if "movie" in sys.argv:                                # every second frame, for a GIF (python cdr_shovel_gif.py)
    i, n = (int(x) for x in os.environ.get("PART", "0/1").split("/"))
    for f in range(0, (READY if which == "cdr_take_0" else STOWED) + 1, 2)[i::n]:
        np.save(os.path.join(OUT, "%s_%03d.npy" % (which, f)), (np.concatenate([shot(which, f, *v, 2.3, (420, 480)) for v in VIEWS], 1)[::-1, :, :3] * 255).astype(np.uint8))
else:
    fr = [int(x) for x in os.environ.get("FR", "0,10,21,28,34,40,46,52,60,72").split(",")]
    for k in range(0, len(fr), 5): sheet("%s_%d" % (which, k // 5), [[shot(which, f, *v, 2.3, (400, 420)) for f in fr[k:k + 5]] for v in VIEWS])
