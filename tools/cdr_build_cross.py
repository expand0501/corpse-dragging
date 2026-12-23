"""Corpse Dragging: build cdr_cross_0. The NPC stands at the head end of a finished grave (+Y = toward the mound), sets the cross into the
ground, presses it down three times by its crossbar, lets go and bows its head. 30 frames per second.

The cross is the model dynamics\\decor\\grave1 of "Even More Hideout Furnitures" (facelessez), read here for the preview only, not shipped. It is
rigid on the right hand until it stands. The script prints its attachment offset for cdr_bury.script.
Rig, grip and fist: cdr_shaft_grip.py (everything above its "acts = [build(" line).

Run: blender.exe --background --python cdr_build_cross.py [-- export]   -> external\\out\\cross (sheet, stalker_bandit1a.omf)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "cdr_shaft_grip.py"), encoding="utf-8").read().replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE))
exec(compile(src.split("acts = [build(")[0], "cdr_shaft_grip", "exec"))

CROSS = r"F:\GAMMA\mods\385- Even More Hideout Furnitures - facelessez\gamedata\meshes\dynamics\Decor\grave1.ogf"
OUT = os.path.join(EXT, "out", "cross"); os.makedirs(OUT, exist_ok=True)
NAME = "cdr_cross_0"
REACH, SINK = 0.54, 0.40               # m from the NPC's feet to the cross; its origin so deep in the ground at last (CROSS_REACH, CROSS_SINK in cdr_bury)
MID = 0.12                             # model x of the post's middle
HANDS = {"r": -0.20, "l": 0.44}        # model x where each hand holds the crossbar
TURN = {"r": 240, "l": 130}            # with ELBOW: wrists nearly straight, forearms half turned (grip_fit\6_wrist_check.py)
ELBOW = {"r": 24, "l": 8}
DROP = -25                             # degrees the thumb of a hanging hand points down (- = up)
OPEN = 0.75                            # the fist, opened for a plank
PRESS = (34, 56, 78)                   # frames: the pushes
LET_GO = (100, 124)                    # the arms go down between these frames
BACK = (120, 142, -0.08)               # the left foot steps back beside the right one (m forward)
BOW = (118, 142, 214, 238)             # the head goes down, stays, comes up
for j in FINGERS:
    if "finger0" not in j:
        ax, an = FINGERS[j].to_quaternion().to_axis_angle(); FINGERS[j] = Matrix.Rotation(an * OPEN, 3, ax)

# frame, hips (right, forward, down), lean, the cross above its last place, its top toward the NPC (degrees)
KEYS = [
    (0,   (0.00, -0.02, 0.05), 8,  0.26, 7),
    (22,  (0.00, -0.01, 0.03), 6,  0.31, 4),
    (34,  (0.00, 0.02, 0.10),  22, 0.20, 0),
    (44,  (0.00, -0.01, 0.07), 19, 0.20, 0),
    (56,  (0.00, 0.04, 0.14),  28, 0.10, 0),
    (66,  (0.00, 0.00, 0.10),  24, 0.10, 0),
    (78,  (0.00, 0.05, 0.19),  35, 0.00, 0),
    (92,  (0.00, 0.03, 0.15),  30, 0.00, 0),
    (124, (0.00, -0.03, 0.04), 7,  0.00, 0),
    (146, (0.00, -0.07, 0.02), 5,  0.00, 0),
    (240, (0.00, -0.07, 0.02), 4,  0.00, 0),
]
ARM = [n for s in "rl" for n in ["bip01_%s_%s" % (s, x) for x in ("clavicle", "upperarm", "forearm", "hand")] + [j % s for row in JOINTS for j in row]]
hung = {}


def cross_at(up, tilt):
    """Rotation (model axes as columns: x, y = up, z; the mask faces away from the NPC) and origin."""
    r = rx(tilt) @ Matrix(((-1, 0, 0), (0, 0, -1), (0, 1, 0)))     # model x -> left, y -> up, z -> toward the NPC
    foot = Vector((0, REACH, up - SINK))
    return r, foot - r @ Vector((MID, 0, 0))


def bar(x):
    """A point 2.5 cm under the upper edge of the crossbar (model)."""
    k = (x + 0.516) / 1.176
    return Vector((x, 1.660 - 0.2075 * k + 0.044, -0.135 + 0.126 * k))


def pose(f):
    if not FEET: stand_feet()
    hips, lean, up, tilt = (curve(i, f, KEYS) for i in range(1, 5))
    lean, up, tilt = float(lean), float(up), float(tilt)
    q_hips = rx(-lean * 0.3) @ FEET["hips"][1]
    m = (q_hips @ REST["bip01_pelvis"]).to_4x4(); m.translation = FEET["hips"][0].translation + Vector((hips[0], hips[1], -hips[2]))
    P["bip01_pelvis"].matrix = m; bpy.context.view_layer.update()
    miss = 0
    for s in "lr":
        at = Vector((*STANCE[s], FEET[s][0].z))
        if s == "l":
            k = smooth((f - BACK[0]) / (BACK[1] - BACK[0]))
            at.y += (BACK[2] - at.y) * k; at.z += 0.05 * math.sin(math.pi * k)
        miss = max(miss, leg_to(s, at, q_hips, None, 0.2))
    q = spine(lean, 0)
    b = 26 * smooth((f - BOW[0]) / (BOW[1] - BOW[0])) * (1 - smooth((f - BOW[2]) / (BOW[3] - BOW[2])))
    set_world("bip01_neck", rx(-lean * 0.8 - 4 - b * 0.5)); set_world("bip01_head", rx(-lean * 0.7 - 10 - b))
    r, o = cross_at(up, tilt)
    k = smooth((f - LET_GO[0]) / (LET_GO[1] - LET_GO[0]))
    if k > 0:
        for s, side in (("r", 1), ("l", -1)):
            # hanging: a loose fist as if it carried a case, palm to the thigh, thumb forward
            set_world("bip01_%s_clavicle" % s, q); sh = P["bip01_%s_upperarm" % s].head.copy()
            u = Vector((0, math.cos(D(DROP)), -math.sin(D(DROP))))
            grip(s, sh + Vector((side * 0.03, 0.09, -0.64)), u, Vector((0, -u.z, u.y)) * -1, side * 15, 45, q)
        for n in ARM: hung[n] = delta(n).to_quaternion()
    axis = r @ (bar(HANDS["l"]) - bar(HANDS["r"])).normalized()       # to the left
    for s in "rl":
        u = axis if s == "r" else -axis                                 # thumbs away from the post (-1 below)
        n = r @ Vector((0, -1, 0)); n = (n - u * n.dot(u)).normalized()
        at = o + r @ bar(HANDS[s])
        q_h, _, m1 = grip(s, at, u, n, TURN[s], ELBOW[s], q, -1)
        if k == 0: miss = max(miss, m1)
        if s == "r": held[f] = (r, o, q_h.copy(), P["bip01_r_hand"].head.copy())
    if k > 0:
        now = {n: delta(n).to_quaternion() for n in ARM}
        for n in ARM: set_world(n, now[n].slerp(hung[n] if now[n].dot(hung[n]) > 0 else -hung[n], k).to_matrix())
    if f % 11 == 0 and miss > 0.02: print("  %d missed %.2f" % (f, miss))
    return miss


act = build(NAME, KEYS, pose)
bm = engine_bind()["bip01_r_hand"][0]
for f in (0, PRESS[0], PRESS[2]):
    r, o, q_h, w = held[f]
    m = S @ np.array(r)                                                # columns = model axes in the engine's frame
    hand = S @ np.array(q_h) @ S @ bm
    a, pos = hand.T @ m, hand.T @ (S @ np.array(o) - S @ np.array(w))
    ang = to_hpb(a); assert np.abs(hpb(*ang) - a).max() < 1e-4
    print("CROSS %d: position %s rotation %s" % (f, np.round(pos, 4), np.round(np.degrees(ang), 2)))
print("PRESS %s ms, LET_GO %d ms, BOW %d ms, length %d ms" % ([round(p / 30 * 1000) for p in PRESS], LET_GO[0] / 30 * 1000, BOW[1] / 30 * 1000, KEYS[-1][0] / 30 * 1000))
keep_only([act])
if "export" in sys.argv: export([act], OUT)

scn = bpy.context.scene
objs = []
for sm in cdr_ogf.submeshes(CROSS):
    me = bpy.data.meshes.new("c"); me.from_pydata([tuple(v) for v in sm["pos"].tolist()], [], sm["tri"].tolist())
    ob = bpy.data.objects.new("c", me); scn.collection.objects.link(ob); ob.color = (0.45, 0.3, 0.15, 1) if "wood" in sm["texture"] else (0.5, 0.5, 0.2, 1); objs.append(ob)
bpy.ops.mesh.primitive_plane_add(size=6); bpy.context.active_object.color = (0.12, 0.14, 0.11, 1)
scn.render.engine = "BLENDER_WORKBENCH"; scn.display.shading.color_type = "OBJECT"
W, H = 380, 440
scn.render.resolution_x, scn.render.resolution_y = W, H
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.3
FR = [int(x) for x in os.environ.get("FR", "0,22,34,56,78,96,112,130,180").split(",")]
use(act); rows = []
for loc in ((5, 0.3, 0.95), (2.6, 4.5, 1.6), (-3.4, -3.2, 2.6)):
    cam.location = loc; cam.rotation_euler = (Vector(loc) - Vector((0, 0.3, 0.95))).to_track_quat("Z", "Y").to_euler(); row = []
    for f in FR:
        scn.frame_set(f)
        r, o, _, _ = held[f]
        for ob in objs: ob.matrix_world = Matrix.Translation(o) @ r.to_4x4()
        path = os.path.join(OUT, "_f.png"); scn.render.filepath = path; bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path, check_existing=False); row.append(np.array(img.pixels[:]).reshape(H, W, 4)); bpy.data.images.remove(img)
    rows.insert(0, np.concatenate(row, 1))
a = np.concatenate(rows, 0)
sheet = bpy.data.images.new("s", a.shape[1], a.shape[0]); sheet.pixels = a.astype(np.float32).ravel()
sheet.filepath_raw = os.path.join(OUT, NAME + ".png"); sheet.file_format = "PNG"; sheet.save(); print("SHEET", sheet.filepath_raw)
