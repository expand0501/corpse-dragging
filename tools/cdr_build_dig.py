"""Corpse Dragging: build the burial motions cdr_dig_0 (one stroke with the shovel: stab, lift, throw forward; first pose = last), cdr_pat_0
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
SCALE = 0.80
GRIP_R, GRIP_L = 0.92, 1.30            # m from the tip of the blade along the shaft
PALM, PALM_OUT = 0.085, 0.030
STANCE = {"l": (-0.17, 0.12), "r": (0.19, -0.10)}   # ankles: right, forward
UP = Vector((0, 0.6, 1))               # the side of the blade that carries the earth

# frame, hips (right, forward, down), hips yaw, lean, yaw of the chest (+ = left), tip of the blade, shaft (tip to handle), roll of the blade,
# left hand on the shaft 0..1
DIG_KEYS = [
    (0,  (0.00, -0.05, 0.07),  0, 24,  -6, (0.24, 0.86, 0.04), (-0.12, -0.38, 0.90), 0, 1),
    (13, (0.00, -0.04, 0.07), -2, 20,  -8, (0.26, 0.88, 0.18), (-0.12, -0.36, 0.92), 0, 1),
    (21, (0.02, 0.05, 0.22),  -3, 40, -10, (0.26, 0.92, -0.26), (-0.12, -0.42, 0.90), 0, 1),
    (34, (0.00, -0.10, 0.26), -2, 42,  -8, (0.26, 0.95, -0.18), (-0.14, -0.55, 0.82), 0, 1),
    (50, (0.00, -0.08, 0.09), -4, 22, -12, (0.30, 1.20, 0.42), (-0.32, -0.80, 0.42), 0, 1),
    (60, (0.01, -0.09, 0.08), -6, 20, -18, (0.38, 1.16, 0.46), (-0.40, -0.78, 0.42), 0, 1),
    (69, (-0.02, 0.05, 0.07), 6, 17,   8, (0.16, 1.40, 0.75), (-0.24, -0.90, 0.25), 15, 1),
    (75, (-0.02, 0.06, 0.07), 7, 18,  12, (0.12, 1.42, 0.82), (-0.22, -0.92, 0.20), 75, 1),
    (85, (-0.01, 0.00, 0.07), 3, 21,   2, (0.20, 1.15, 0.40), (-0.20, -0.65, 0.70), 25, 1),
    (96, (0.00, -0.05, 0.07),  0, 24,  -6, (0.24, 0.86, 0.04), (-0.12, -0.38, 0.90), 0, 1),
]
STAB, THROW = 21, 72                   # frames, 30 per second: the blade goes in, the earth leaves it
PAT_KEYS = [
    (0,  (0.00, -0.05, 0.07),  0, 24,  -6, (0.24, 0.86, 0.04), (-0.12, -0.38, 0.90), 0, 1),
    (16, (0.00, -0.04, 0.05),  0, 16,   0, (0.18, 1.36, 0.64), (-0.20, -0.87, 0.33), 0, 1),
    (23, (0.00, 0.02, 0.14),   0, 30,   0, (0.18, 1.36, 0.30), (-0.20, -0.80, 0.50), 0, 1),
    (36, (0.00, -0.04, 0.05),  0, 16,   4, (0.08, 1.36, 0.66), (-0.18, -0.87, 0.33), 0, 1),
    (43, (0.00, 0.02, 0.14),   0, 30,   4, (0.08, 1.36, 0.30), (-0.18, -0.80, 0.50), 0, 1),
    (66, (0.00, -0.02, 0.03),  0, 10,   0, (0.30, 0.42, 0.02), (-0.06, -0.10, 0.99), 0, 1),
]
MOURN_KEYS = [
    (0,   (0.00, -0.02, 0.03), 0, 10,   0, (0.30, 0.42, 0.02), (-0.06, -0.10, 0.99), 0, 1),
    (24,  (0.00, 0.00, 0.01),  0, 6,    0, (0.36, 0.26, 0.01), (0.00, -0.06, 0.99), 0, 0),
    (105, (0.00, 0.00, 0.01),  0, 8,    0, (0.36, 0.26, 0.01), (0.00, -0.06, 0.99), 0, 0),
    (120, (0.00, 0.00, 0.00),  0, 0,    0, (0.36, 0.20, 0.06), (0.00, -0.04, 0.99), 0, 0),
]
held = {}


def poser(name, keys, bow=0):
    def pose(f):
        if not FEET: stand_feet()
        hips, hyaw, lean, yaw, tip, u, roll, left = (curve(i, f, keys) for i in range(1, 9))
        hyaw, lean, yaw, roll, left = (float(v) for v in (hyaw, lean, yaw, roll, left))
        left = max(0.0, min(1.0, left))
        pb = P["bip01_pelvis"]
        q_hips = rz(hyaw) @ rx(-lean * 0.3) @ FEET["hips"][1]
        mat = (q_hips @ REST["bip01_pelvis"]).to_4x4()
        mat.translation = FEET["hips"][0].translation + Vector((hips[0], hips[1], -hips[2]))
        pb.matrix = mat; bpy.context.view_layer.update()
        miss = 0
        for s in "lr":
            miss = max(miss, leg_to(s, Vector((*STANCE[s], FEET[s][0].z)), q_hips))
        q = spine(lean, yaw)
        b = bow * smooth(f / 24) * (1 - smooth((f - 100) / 18))
        set_world("bip01_neck", rz(yaw) @ rx(-lean * 0.8 - 6 - b * 0.5))
        set_world("bip01_head", rz(yaw * 1.2) @ rx(-lean * 0.7 - 14 - b))
        tip, u = Vector(tip), Vector(u).normalized()
        n = (UP - u * UP.dot(u)).normalized()
        n = Matrix.Rotation(D(roll), 3, u) @ n
        t = -u                                                  # thumbs toward the blade
        dr = n.cross(t)                                         # right palm under the shaft: faces where the earth lies
        wr = tip + u * GRIP_R - dr * PALM - n * PALM_OUT
        q_h, m1 = arm_to("r", tuple(wr), tuple(dr), tuple(t), 1, q, (0.8, -0.8, -0.6), 1)
        wrist = P["bip01_r_hand"].head.copy()
        tip = wrist + dr * PALM + n * PALM_OUT - u * GRIP_R     # as reached: the shovel is there, the left hand follows it
        dl = t.cross(-n)                                        # left palm over it
        wl = tip + u * GRIP_L - dl * PALM + n * PALM_OUT
        h = lerp(mirrored(HANG_R), (tuple(wl), tuple(dl), tuple(t)), left)
        _, m2 = arm_to("l", *h, 0.5 + 0.5 * left, q, (1.0, -0.7, -0.4))
        held[name, f] = (tip, u, n, q_h, wrist)
        if max(m1, m2, miss) > 0.02 and f % 6 == 0: print("  %s %d missed: right %.2f left %.2f legs %.2f" % (name, f, m1, m2, miss))
        return max(miss, m1, m2)
    return pose


def shovel_matrix(name, f):
    """Engine axes: rotation (model y = shaft, z = earth side) and position of the tip, hand rotation, wrist."""
    tip, u, n, q_h, w = held[name, f]
    j, k = S @ np.array(u), S @ np.array(n)
    return np.array((np.cross(j, k), j, k)).T, S @ np.array(tip), q_h, S @ np.array(w)


SETS = (("cdr_dig_0", DIG_KEYS, 0, (0, 13, 21, 34, 50, 60, 69, 75, 85, 96)), ("cdr_pat_0", PAT_KEYS, 0, (0, 16, 23, 36, 43, 54, 66)),
        ("cdr_mourn_0", MOURN_KEYS, 32, (0, 12, 24, 60, 105, 120)))
acts = [build(n, k, poser(n, k, bow)) for n, k, bow, _ in SETS]
bm = engine_bind()["bip01_r_hand"][0]
for name, f in (("cdr_dig_0", 21), ("cdr_dig_0", 75), ("cdr_pat_0", 23), ("cdr_mourn_0", 60)):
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
