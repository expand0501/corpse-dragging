# Part of cdr_build_cig.py (option clip): FDDA Redone's last frames, then ours, over a plain ground with a body 3.2 m ahead.
smoke = motion(ASNEN + HUD, "asnen_cigarette.omf", arm)[0]
START = 592 - round(0.55 * 60)      # its frame at which ours begins (it runs at 60 frames a second)
A = poses(arm, smoke, range(START - 24, 593))
fd, fm = item("cigarettes.ogf", FDDA + CIG)
B = poses(fd, next(n for n in motion(ASNEN + CIG, "cigar1.omf", fd) if n.startswith("cigarette")), range(START - 24, 593))
for o in sm.users_collection[0].objects:
    if o.type == "MESH": o.hide_render = o.parent == stick or stick in [m.object for m in o.modifiers if m.type == "ARMATURE"]


def mat(name, color, tex=None, glow=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = 0.85
    if glow: b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = glow
    if tex:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    return m


hands = [o for o in bpy.data.objects if o.type == "MESH" and arm in [m.object for m in o.modifiers if m.type == "ARMATURE"]]
for o in hands: o.data.materials[0] = mat("skin", (1, 1, 1), os.path.join(EXT, "unpacked", "anomaly", "textures", "act", "act_arm_1.dds"))
for o in fm:
    if len(o.data.materials): o.data.materials[0] = mat("fdda", (0.85, 0.83, 0.8))
me = cigarette()
for m in (mat("filter", (0.62, 0.3, 0.08)), mat("paper", (0.85, 0.83, 0.8)), mat("lit", (0.9, 0.2, 0.03), glow=2)): me.materials.append(m)
for p in me.polygons: y = p.center.y / LONG; p.material_index = 0 if y < 0.27 else 1 if y < 0.93 else 2
cig = bpy.data.objects.new("cig", me); scn.collection.objects.link(cig)
HANDS = hands + fm + [cig]
W = Matrix.Rotation(pitch, 4, "X")
g = bpy.data.meshes.new("g"); g.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); g.materials.append(mat("ground", (0.1, 0.09, 0.05)))
go = bpy.data.objects.new("g", g); go.matrix_world = W @ Matrix.Translation((0, 0, -EYE)); world = [go]
nt = g.materials[0].node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30; rp = nt.nodes.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].color = (0.05, 0.045, 0.025, 1); rp.color_ramp.elements[1].color = (0.17, 0.15, 0.08, 1)
nt.links.new(nz.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
for (x, y, s) in ((0, 0, (0.45, 0.17, 0.11)), (-0.62, 0, (0.13, 0.11, 0.12)), (0.75, 0.09, (0.42, 0.08, 0.08)), (0.75, -0.09, (0.42, 0.08, 0.08))):
    bpy.ops.mesh.primitive_uv_sphere_add(); o = bpy.context.object; o.matrix_world = W @ Matrix.Translation((x, BODY + y, -EYE + s[2])) @ Matrix.Diagonal((*s, 1))
    o.data.materials.append(mat("body", (0.03, 0.045, 0.03))); world.append(o)
ember = bpy.data.objects.new("ember", bpy.data.meshes.new("e")); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012); ember = bpy.context.object
ember.data.materials.append(mat("ember", (1, 0.35, 0.05), glow=6)); world.append(ember)
if go.name not in scn.collection.objects: scn.collection.objects.link(go)
s = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); s.data.energy = 3.5; s.matrix_world = W @ Matrix.Rotation(0.6, 4, "X"); scn.collection.objects.link(s)
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.56, 0.62, 1)


def camera(deg):
    c = bpy.data.cameras.new("c"); c.sensor_fit = "VERTICAL"; c.angle_y = math.radians(deg); c.clip_start = 0.02
    o = bpy.data.objects.new("c", c); o.rotation_euler = (math.pi / 2, 0, 0); scn.collection.objects.link(o); return o


near, wide = camera(HUD_FOV * 83), camera(WORLD_FOV)
scn.render.engine = "BLENDER_EEVEE"; scn.eevee.taa_render_samples = 8; scn.view_settings.view_transform = "Standard"
scn.render.resolution_x, scn.render.resolution_y = 960, 540; scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_mode = "RGBA"
stick.hide_render = True


def shot(path, cam, show, hide, clear):
    for o in show: o.hide_render = False
    for o in hide: o.hide_render = True
    scn.render.film_transparent = clear; scn.camera = cam; scn.render.filepath = path; bpy.ops.render.render(write_still=True)


n = 0
for i in range(-12, TO - FROM + 1):
    f = FROM + i
    k = 0 if i < 0 else min(i / 30 / BLEND, 1)
    a = A[min(START + 2 * i, 592)]
    if k == 0: pose = a
    else: pose = {b: (lambda p, q: Matrix.LocRotScale(p[0].lerp(q[0], k), p[1].slerp(q[1], k), None))(a[b].decompose(), HAND[f][b].decompose()) for b in a}
    put(arm, pose)
    if i < 0:
        hang(fd, B[START + 2 * i], (0, 0, 0))
        show, hide = hands + fm, [cig]
    else:
        cig.matrix_world = arm.matrix_world @ P["lead_gun"].matrix @ MATRIX_BONE.inverted() @ LOCAL[f]; show, hide = hands + [cig], fm
    ember.hide_render = f < LEAVE
    t = min(max(f - LEAVE, 0) / 30 / secs, 1); p = start.lerp(end, t); p.y += GRAVITY / 2 * secs * secs * t * (1 - t); r = p - Vector((0, EYE))
    ember.location = (tip.x * K * (1 - t), r.dot(fw), r.dot(up)); update()
    shot(os.path.join(OUT, "h_%03d.png" % n), near, show, hide + world, True)
    lit = ember.hide_render = f < LEAVE
    shot(os.path.join(OUT, "w_%03d.png" % n), wide, [o for o in world if o != ember or f >= LEAVE], HANDS, False)
    n += 1
