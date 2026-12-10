"""Re-import a src omf (default cdr_drag.omf; `-- cdr_drag_speeds.omf`) and print frames, curve count, speed and the right hand / head positions (armature space)."""
import os, sys, bpy
name = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "cdr_drag.omf"
ext = r"F:\Claude Code\external"
actors = os.path.join(ext, "unpacked", "meshes", "actors")
bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.xray_import.ogf(directory=os.path.join(actors, "stalker_bandit") + os.sep, files=[{"name": "stalker_bandit1a.ogf"}], import_motions=False)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
d = r"F:\Claude Code\mods\corpse-dragging\src\gamedata\meshes\actors\modded_stalker_animations" + os.sep
bpy.ops.xray_import.omf(directory=d, files=[{"name": name}], import_motions=True, import_bone_parts=True)
P = arm.pose.bones
for a in bpy.data.actions:
    cs = [c for l in a.layers for st in l.strips for bg in st.channelbags for c in bg.fcurves]
    print("VERIFY", a.name, tuple(a.frame_range), "curves", len(cs), "speed", a.xray.speed, "bonepart", a.xray.bonepart_name, "flags", a.xray.flags)
    arm.animation_data_create(); arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
    for f in (0, 14, 28, 42):
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        print("  f%d rhand %s head %s lfoot %s" % (f, [round(v, 2) for v in P["bip01_r_hand"].head], [round(v, 2) for v in P["bip01_head"].head], [round(v, 2) for v in P["bip01_l_foot"].head]))
