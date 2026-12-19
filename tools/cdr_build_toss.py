"""Corpse Dragging: build the two-man toss motions cdr_toss_r_0 (fire on the NPC's right) and cdr_toss_l_0 (mirrored, fire on its left).

After Expand's reference clip (2026-12-18): the two NPCs face each other over the body's ends, crouch and take it, lift it to the
hips, swing it twice toward the fire and back, throw with the third swing, the arms follow through. One NPC plays _r, the other _l:
same keys, so both swing to the same side at the same time. The game moves the body with the hands (cdr_toss.script), which needs
GRAB, LIFT and RELEASE below.

Also the two motions of one NPC throwing a light body (Expand 2026-12-19): cdr_heave_r_0 / _l_0 (a dog or cat: it stands beside the
body, takes it by the scruff and the rump, lifts it to the hips, swings it away from the fire and throws it sideways onto it) and
cdr_fling_0 (a tushkano or rat carried by the tail in the right hand: it faces the fire, swings the arm back and throws underarm). +Y = forward (along the body), +X = right (toward the fire in _r).

Run (portable Blender in F:\\Claude Code\\external):
  blender.exe --background --python cdr_build_toss.py            -> preview sheets in external\\out\\toss
  blender.exe --background --python cdr_build_toss.py -- export  -> also external\\out\\toss\\stalker_bandit1a.omf
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdr_rig import *

OUT = os.path.join(EXT, "out", "toss")
os.makedirs(OUT, exist_ok=True)

GRAB, LIFT, RELEASE = 18, 30, 150      # frames, 30 per second: hands closed, body starts to rise, hands open
APART = 0.13                           # m, half the distance between the fists
PALM, PALM_OUT = 0.085, 0.03           # m, wrist to the middle of the fist; hand bone line to the held limb

# frame, hips (right, forward, down), hips yaw, lean, yaw of the chest (+ = left), middle of the fists (x, y, z), hands 0 = hanging
# 1 = holding, fist 0..1, head turned to the fire 0..1
KEYS = [
    (0,   (0.00, 0.00, 0.00),  0,  0,   0, (0.00, 0.30, 0.95), 0, 0.5, 0),
    (14,  (0.00, -0.16, 0.48), 0, 66,   0, (0.00, 0.44, 0.24), 1, 0.2, 0),
    (18,  (0.00, -0.16, 0.50), 0, 69,   0, (0.00, 0.44, 0.20), 1, 1, 0),
    (30,  (0.00, -0.16, 0.50), 0, 68,   0, (0.00, 0.44, 0.21), 1, 1, 0),
    (48,  (0.00, -0.04, 0.08), 0, 14,   0, (0.00, 0.44, 0.74), 1, 1, 0),
    (59,  (0.09, -0.03, 0.08), -8, 12, -20, (0.42, 0.42, 0.92), 1, 1, 0.1),
    (71,  (0.00, -0.04, 0.10), 0, 15,   0, (0.00, 0.44, 0.74), 1, 1, 0),
    (84,  (-0.10, -0.03, 0.08), 8, 12, 24, (-0.48, 0.40, 0.94), 1, 1, 0),
    (95,  (0.00, -0.04, 0.10), 0, 15,   0, (0.00, 0.44, 0.74), 1, 1, 0),
    (106, (0.10, -0.03, 0.08), -8, 12, -24, (0.48, 0.40, 0.95), 1, 1, 0.1),
    (119, (0.00, -0.04, 0.10), 0, 15,   0, (0.00, 0.44, 0.74), 1, 1, 0),
    (132, (-0.12, -0.03, 0.10), 10, 12, 30, (-0.54, 0.38, 0.98), 1, 1, 0.3),
    (142, (0.00, -0.04, 0.11), 0, 14,   0, (0.00, 0.44, 0.76), 1, 1, 0.8),
    (150, (0.12, -0.02, 0.05), -14, 8, -36, (0.60, 0.38, 1.14), 1, 1, 1),
    (157, (0.14, 0.00, 0.03), -18, 4, -46, (0.68, 0.34, 1.42), 1, 0, 1),
    (168, (0.10, 0.00, 0.03), -10, 3, -24, (0.46, 0.38, 1.14), 0.7, 0.2, 1),
    (188, (0.00, 0.00, 0.00),  0,  0,   0, (0.00, 0.30, 0.95), 0, 0.5, 0.3),
]
STANCE = (0.25, 0.02)                  # m, ankle out and forward: wide, weight moves from foot to foot
STEPS = {"l": ((2, 8), (170, 178)), "r": ((7, 13), (177, 185))}    # frames of the step into the stance and back


# One NPC, light body: same columns. The fists are HEAVE_APART to each side of their middle, along the body.
HEAVE_GRAB, HEAVE_LIFT, HEAVE_RELEASE = 18, 24, 67
HEAVE_APART = 0.24
HEAVE_KEYS = [
    (0,   (0.00, 0.00, 0.00),   0,  0,   0, (0.00, 0.30, 0.95), 0, 0.5, 0),
    (14,  (0.00, -0.16, 0.48),  0, 66,   0, (0.00, 0.44, 0.25), 1, 0.2, 0),
    (18,  (0.00, -0.16, 0.50),  0, 69,   0, (0.00, 0.44, 0.21), 1, 1, 0),
    (24,  (0.00, -0.16, 0.49),  0, 67,   0, (0.00, 0.44, 0.23), 1, 1, 0),
    (40,  (0.00, -0.05, 0.09),  0, 16,   0, (0.00, 0.40, 0.86), 1, 1, 0.1),
    (54,  (-0.12, -0.04, 0.12), 12, 14, 34, (-0.44, 0.34, 0.90), 1, 1, 0.3),
    (61,  (0.00, -0.03, 0.10), -2, 13,  -4, (0.06, 0.44, 0.92), 1, 1, 0.8),
    (67,  (0.13, 0.00, 0.04), -18,  7, -42, (0.52, 0.38, 1.20), 1, 1, 1),
    (72,  (0.15, 0.01, 0.03), -22,  3, -52, (0.62, 0.32, 1.42), 1, 0, 1),
    (84,  (0.10, 0.00, 0.03), -10,  3, -24, (0.40, 0.36, 1.12), 0.7, 0.2, 1),
    (108, (0.00, 0.00, 0.00),   0,  0,   0, (0.00, 0.30, 0.95), 0, 0.5, 0.3),
]
HEAVE_STEPS = {"l": ((2, 8), (90, 98)), "r": ((7, 13), (97, 105))}

# One hand: frame, hips (right, forward, down), hips yaw, lean, yaw of the chest (+ = left), right wrist, its finger direction, fist 0..1,
# left wrist, left foot forward (m). Starts and ends in the standing pose of the walk with the body in the hand.
FLING_RELEASE = 27
FLING_KEYS = [
    (0,  (0.00, 0.00, 0.00),   0,  0,   0, (0.31, 0.03, 0.97), (0.05, 0.10, -1.0), 1, (-0.31, 0.03, 0.97), 0),
    (9,  (0.02, 0.02, 0.02),  -3,  2,   4, (0.33, 0.26, 1.02), (0.05, 0.45, -0.9), 1, (-0.31, -0.06, 0.98), 0.12),
    (20, (0.05, -0.02, 0.07), -12, 12, -26, (0.36, -0.40, 1.10), (0.05, -0.55, -0.8), 1, (-0.24, 0.30, 1.10), 0.30),
    (30, (-0.03, 0.14, 0.06),  8,  9,  20, (0.24, 0.62, 1.26), (0.00, 0.85, 0.25), 1, (-0.36, -0.10, 1.02), 0.32),
    (36, (-0.03, 0.16, 0.06), 12,  8,  28, (0.14, 0.62, 1.50), (-0.05, 0.70, 0.60), 0, (-0.37, -0.14, 1.04), 0.32),
    (47, (-0.01, 0.10, 0.04),  5,  4,  12, (0.26, 0.40, 1.12), (0.05, 0.60, -0.6), 0.2, (-0.33, -0.02, 0.99), 0.30),
    (64, (0.00, 0.00, 0.00),   0,  0,   0, (0.31, 0.03, 0.97), (0.05, 0.10, -1.0), 0.5, (-0.31, 0.03, 0.97), 0),
]
FLING_STEP = ((6, 17), (48, 60))       # the left foot steps forward and back


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def curve(i, f, KEYS=KEYS):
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


def leg_to(s, ankle, q_hips):
    th, ca, ft = ("bip01_%s_%s" % (s, n) for n in ("thigh", "calf", "foot"))
    hip = P[th].head.copy()
    l1, l2 = (HEAD[ca] - HEAD[th]).length, (HEAD[ft] - HEAD[ca]).length
    v = ankle - hip; n = min(v.length, (l1 + l2) * 0.998); miss = v.length - n; v.normalize()
    a = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    pole = Vector((0.45 if s == "r" else -0.45, 1, 0)); pole = (pole - v * pole.dot(v)).normalized()     # knees forward and out
    kn = hip + v * a + pole * math.sqrt(max(0.0, l1 * l1 - a * a))
    q = q_hips
    for bone, child, tip in ((th, ca, kn), (ca, ft, hip + v * n)):
        cur = q @ (HEAD[child] - HEAD[bone]).normalized()
        q = cur.rotation_difference((tip - P[bone].head).normalized()).to_matrix() @ q
        set_world(bone, q)
    set_world(ft, rz(-12 if s == "r" else 12) @ FEET[s][1])
    return miss


def poser(m, keys=KEYS, steps=STEPS, apart=APART, over=False):
    """m = 1: fire on the right; -1: everything mirrored. over: the fists lie on the body from above, knuckles up."""
    def pose(f):
        if not FEET: stand_feet()
        hips, hyaw, lean, yaw, fists, hold, fist, look = (curve(i, f, keys) for i in range(1, 9))
        hold, fist, look = (max(0.0, min(1.0, float(v))) for v in (hold, fist, look))
        hyaw, lean, yaw = float(hyaw) * m, float(lean), float(yaw) * m
        pb = P["bip01_pelvis"]
        q_hips = rz(hyaw) @ rx(-lean * 0.3) @ FEET["hips"][1]
        mat = (q_hips @ REST["bip01_pelvis"]).to_4x4()
        mat.translation = FEET["hips"][0].translation + Vector((hips[0] * m, hips[1], -hips[2]))
        pb.matrix = mat; bpy.context.view_layer.update()
        miss = 0
        for s in "lr":
            side = 1 if s == "r" else -1
            step = steps[s if m == 1 else ("l" if s == "r" else "r")]
            k = smooth((f - step[0][0]) / (step[0][1] - step[0][0])) - smooth((f - step[1][0]) / (step[1][1] - step[1][0]))
            at = FEET[s][0].lerp(Vector((side * STANCE[0], FEET[s][0].y + STANCE[1], FEET[s][0].z)), k)
            at.z += 0.07 * 4 * k * (1 - k)
            miss = max(miss, leg_to(s, at, q_hips))
        q = spine(lean, yaw)
        turn = yaw - m * look * 55
        set_world("bip01_neck", rz(yaw + (turn - yaw) * 0.5) @ rx(-lean * (1 - 0.5 * look) - 6))
        set_world("bip01_head", rz(turn) @ rx(-lean * (1 - look) - 14 * (1 - look)))
        g = Vector((fists[0] * m, fists[1], fists[2]))
        turned = rz(yaw * 0.5)
        for s in "lr":
            side = 1 if s == "r" else -1
            d = turned @ Vector((-0.35 * side, 0.75, -0.55)).normalized()      # fingers: forward, down and under the limb
            t = turned @ Vector((-0.2 * side, 0.45, 0.8))                      # thumb: over it
            palm = turned @ Vector((-side, 0, 0))
            if over:
                d = turned @ Vector((-0.1 * side, 0.55, -0.85)).normalized()
                t = turned @ Vector((-side, 0.1, 0.1))
                palm = turned @ Vector((0, -0.85, -0.55))
            w = g + turned @ Vector((apart * side, 0, 0)) - d * PALM - palm * PALM_OUT
            hang = HANG_R if s == "r" else mirrored(HANG_R)
            h = lerp(hang, (tuple(w), tuple(d), tuple(t)), hold)
            _, far = arm_to(s, *h, fist, q)
            miss = max(miss, far)
        return miss
    return pose


def fling(f):
    if not FEET: stand_feet()
    hips, hyaw, lean, yaw, wrist, d, fist, left, ahead = (curve(i, f, FLING_KEYS) for i in range(1, 10))
    hyaw, lean, yaw, ahead = float(hyaw), float(lean), float(yaw), float(ahead)
    fist = max(0.0, min(1.0, float(fist)))
    pb = P["bip01_pelvis"]
    q_hips = rz(hyaw) @ rx(-lean * 0.3) @ FEET["hips"][1]
    mat = (q_hips @ REST["bip01_pelvis"]).to_4x4()
    mat.translation = FEET["hips"][0].translation + Vector((hips[0], hips[1], -hips[2]))
    pb.matrix = mat; bpy.context.view_layer.update()
    miss = 0
    (a, b), (c, e) = FLING_STEP
    k = smooth((f - a) / (b - a)) - smooth((f - c) / (e - c))
    for s in "lr":
        at = FEET[s][0].copy()
        if s == "l":
            at.y += 0.32 * k
            at.z += 0.06 * 4 * k * (1 - k)
        miss = max(miss, leg_to(s, at, q_hips))
    q = spine(lean, yaw)
    set_world("bip01_neck", rz(yaw * 0.5) @ rx(-lean * 0.5 - 4))
    set_world("bip01_head", rz(yaw * 0.15) @ rx(-6))                      # looks at the fire
    d = Vector(d).normalized()
    up = Vector((0, 1, 0)) if abs(d.y) < 0.8 else Vector((0, 0, 1))
    _, far = arm_to("r", tuple(wrist), tuple(d), tuple(up), fist, q)
    miss = max(miss, far)
    hang = mirrored(HANG_R)
    _, far = arm_to("l", tuple(left), hang[1], hang[2], 0.5, q)
    return max(miss, far)


acts = [build("cdr_toss_r_0", KEYS, poser(1)), build("cdr_toss_l_0", KEYS, poser(-1)),
        build("cdr_heave_r_0", HEAVE_KEYS, poser(1, HEAVE_KEYS, HEAVE_STEPS, HEAVE_APART, True)),
        build("cdr_heave_l_0", HEAVE_KEYS, poser(-1, HEAVE_KEYS, HEAVE_STEPS, HEAVE_APART, True)),
        build("cdr_fling_0", FLING_KEYS, fling)]
PRINTED = {"cdr_toss": (GRAB, LIFT, 48, 59, 84, 106, 132, 142, RELEASE), "cdr_heav": (HEAVE_GRAB, HEAVE_LIFT, 40, 54, 61, HEAVE_RELEASE), "cdr_flin": (0, 9, 20, 25, FLING_RELEASE)}
keep_only(acts)
if "export" in sys.argv: export(acts, OUT)


def fists(act, f):
    use(act); bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    return (P["bip01_r_finger1"].head + P["bip01_l_finger1"].head) / 2


def right_fist(f):
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    return P["bip01_r_finger1"].head.copy()


for act in acts:
    for f in PRINTED[act.name[:8]]:
        a, b = fists(act, f), fists(act, f + 1)
        if act.name == "cdr_fling_0": use(act); a, b = (right_fist(f), right_fist(f + 1))
        print("FISTS %s %d at %s, %.1f m/s" % (act.name, f, [round(v, 2) for v in a], (b - a).length * 30))
    feet = [[(use(act), bpy.context.scene.frame_set(f), P["bip01_%s_foot" % s].head.copy())[2] for f in range(14, min(169, int(act.frame_range[1]) - 18), 7)] for s in "lr"]
    print("FEET slide %s: %s m" % (act.name, [round(max((v - r[0]).length for v in r), 3) for r in feet]))

# --- previews: both NPCs and a stick for the body -------------------------------------------------------------------------
if "nopreview" not in sys.argv:
    scn = bpy.context.scene
    scn.render.engine = "BLENDER_WORKBENCH"
    scn.render.resolution_x, scn.render.resolution_y = 400, 480
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.3
    views = [((6, 0, 0.95), (math.pi / 2, 0, math.pi / 2)), ((0, 6, 0.95), (math.pi / 2, 0, math.pi)), ((3.5, 3.5, 3.0), (D(67), 0, D(135)))]
    for act, frames in ((acts[0], (0, 8, 18, 30, 40, 48, 59, 71, 84, 106, 132, 142, 150, 157, 168, 180)), (acts[1], (18, 59, 84, 150)),
                        (acts[2], (0, 8, 14, 18, 24, 30, 35, 40, 48, 54, 58, 61, 64, 67, 72, 84)), (acts[3], (18, 54, 67)), (acts[4], (0, 9, 16, 20, 24, 27, 33, 47))):
        if "new" in sys.argv and act in acts[:2]: continue
        use(act); rows = []
        for loc, rot in views:
            cam.location, cam.rotation_euler, row = loc, rot, []
            for f in frames:
                scn.frame_set(f)
                path = os.path.join(OUT, "_f.png"); scn.render.filepath = path
                bpy.ops.render.render(write_still=True)
                img = bpy.data.images.load(path, check_existing=False)
                row.append(np.array(img.pixels[:]).reshape(480, 400, 4)); bpy.data.images.remove(img)
            if len(row) > 8: rows = [np.concatenate(row[8:], 1), np.concatenate(row[:8], 1)] + rows
            else: rows.insert(0, np.concatenate(row, 1))
        a = np.concatenate(rows, 0)
        sheet = bpy.data.images.new("s", a.shape[1], a.shape[0]); sheet.pixels = a.astype(np.float32).ravel()
        sheet.filepath_raw = os.path.join(OUT, act.name + ".png"); sheet.file_format = "PNG"; sheet.save()
        print("SHEET", sheet.filepath_raw)
