# see README.md
import sys, os
T = r"F:\Claude Code\mods\corpse-dragging\tools"
pu, yl, out = float(sys.argv[-3]), float(sys.argv[-2]), sys.argv[-1]
src = open(os.path.join(T, "cdr_shaft_grip.py"), encoding="utf-8").read()
src = src.replace("os.path.dirname(os.path.abspath(__file__))", repr(T))
src = src.split("acts = [build(")[0]
exec(compile(src, "dig", "exec"))
keys = DIG_KEYS
act = build("cdr_dig_0", keys, poser("cdr_dig_0", keys, 0))
s = cdr_ogf.submeshes(SHOVEL)[0]
me = bpy.data.meshes.new("shovel"); me.from_pydata([tuple(v) for v in s["pos"].tolist()], [], s["tri"].tolist())
sho = bpy.data.objects.new("shovel", me); bpy.context.scene.collection.objects.link(sho); sho.color = (0.7, 0.35, 0.1, 1)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0)); bpy.context.active_object.color = (0.25, 0.3, 0.2, 1)
scn = bpy.context.scene; scn.render.engine = "BLENDER_WORKBENCH"; scn.display.shading.color_type = "OBJECT"
W, H = 480, 560
scn.render.resolution_x, scn.render.resolution_y = W, H
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 0.8
FR = [int(x) for x in os.environ.get("FR", "0,14,27,39,58,84,102,108").split(",")]
print('ARM', (HEAD['bip01_r_forearm']-HEAD['bip01_r_upperarm']).length+(HEAD['bip01_r_hand']-HEAD['bip01_r_forearm']).length, 'LEG', HEAD['bip01_r_thigh'], HEAD['bip01_r_foot'])
for f in FR:
    use(act); scn.frame_set(f); print('F', f, 'shoulders', *[tuple(round(c,2) for c in P['bip01_%s_upperarm'%q].head) for q in 'rl'], 'wrists', *[tuple(round(c,2) for c in P['bip01_%s_hand'%q].head) for q in 'rl'], 'hip', tuple(round(c,2) for c in P['bip01_pelvis'].head))
rows = []
views = [((0.9, 4, 1.4), None), ((-4, 1.6, 1.4), None), ((4, 1.6, 1.8), None)]
HC = Vector((0,0,0))
for loc, _ in views:
    cam.location = loc
    row = []
    for f in FR:
        use(act); scn.frame_set(f); bpy.context.view_layer.update()
        pose = {b.name: b.matrix_basis.copy() for b in P}; arm.animation_data.action = None
        for b in P: b.matrix_basis = pose[b.name]
        bpy.context.view_layer.update()
        m, t, _, _ = shovel_matrix("cdr_dig_0", f)
        w = Matrix((S @ (m * SCALE)).tolist()).to_4x4(); w.translation = Vector((S @ t).tolist())
        h0 = P["bip01_r_hand"].matrix.copy()
        for b in ("bip01_spine1", "bip01_spine2"):
            pb = P[b]; q = rz(yl / 2) @ rx(pu / 2) if (pu or yl) else rz(0)
            mm = (q @ pb.matrix.to_3x3()).to_4x4(); mm.translation = pb.head; pb.matrix = mm; bpy.context.view_layer.update()
        sho.matrix_world = P["bip01_r_hand"].matrix @ h0.inverted() @ w
        HC = (P['bip01_r_hand'].head + P['bip01_l_hand'].head) / 2; L = Vector(loc); cam.location = HC + (L - Vector((0.1,0.3,1)));
        cam.rotation_euler = (cam.location - HC).to_track_quat('Z','Y').to_euler()
        for q in 'rl':
            fo=(P['bip01_%s_hand'%q].head-P['bip01_%s_forearm'%q].head).normalized(); mid=((P['bip01_%s_finger1'%q].head+P['bip01_%s_finger2'%q].head)/2-P['bip01_%s_hand'%q].head).normalized(); print('WR',f,q,round(math.degrees(fo.angle(mid))),'elbow',tuple(round(c,2) for c in P['bip01_%s_forearm'%q].head))
        p = os.path.join(os.path.dirname(out), "_f.png"); scn.render.filepath = p
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(p, check_existing=False)
        row.append(np.array(img.pixels[:]).reshape(H, W, 4)); bpy.data.images.remove(img)
    rows.insert(0, np.concatenate(row, 1))
a = np.concatenate(rows, 0)
im = bpy.data.images.new("s", a.shape[1], a.shape[0]); im.pixels = a.astype(np.float32).ravel()
im.filepath_raw = out; im.file_format = "PNG"; im.save()
