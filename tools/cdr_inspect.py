"""Inspect a vanilla stalker motion: frames, root keys, foot travel, facing. Run:
blender.exe --background --python cdr_inspect.py -- <motion> [<motion> ...]"""
import os, sys, math, bpy
from mathutils import Vector
ext = r"F:\Claude Code\external"
actors = os.path.join(ext, "unpacked", "meshes", "actors")
names = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.xray_import.ogf(directory=os.path.join(actors, "stalker_bandit") + os.sep, files=[{"name": "stalker_bandit1a.ogf"}], import_motions=False)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
for f in ("stalker_animation.omf", "stalker_scripts_animation.omf"):
    bpy.ops.xray_import.omf(directory=actors + os.sep, files=[{"name": f}], import_motions=True, import_bone_parts=True)
P = arm.pose.bones
print("PARTS", [(g.name, [b.name for b in arm.pose.bones if b.bone_group == g][:3]) for g in getattr(arm.pose, "bone_groups", [])][:8])
for n in names:
    a = bpy.data.actions.get(n)
    if not a: print("MISSING", n); continue
    arm.animation_data_create(); arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
    x = a.xray
    print("MOTION", n, "range", tuple(a.frame_range), "fps", getattr(x, "fps", None), "speed", getattr(x, "speed", None), "flags", getattr(x, "flags", None), "bonepart", getattr(x, "bonepart_name", None))
    cs = [c for l in a.layers for st in l.strips for bg in st.channelbags for c in bg.fcurves]
    loc = [c for c in cs if c.data_path.endswith("location") and ('"bip01"' in c.data_path or 'pelvis' in c.data_path)]
    for c in loc:
        vals = [k.co[1] for k in c.keyframe_points]
        print("  LOC", c.data_path, c.array_index, round(min(vals), 3), round(max(vals), 3))
    f0, f1 = int(a.frame_range[0]), int(a.frame_range[1])
    rows = []
    for f in range(f0, f1 + 1):
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        rows.append({b: P[b].head.copy() for b in ("bip01_pelvis", "bip01_l_foot", "bip01_r_foot", "bip01_l_thigh", "bip01_r_thigh", "bip01_head", "bip01_r_hand", "bip01_l_hand", "bip01_r_upperarm", "bip01_l_upperarm", "bip01_neck", "bip01_spine2")})
    hip = rows[0]["bip01_r_thigh"] - rows[0]["bip01_l_thigh"]
    print("  hip line f0", [round(v, 3) for v in hip], "pelvis z", round(rows[0]["bip01_pelvis"].z, 3), "head z", round(rows[0]["bip01_head"].z, 3))
    for foot in ("bip01_l_foot", "bip01_r_foot"):
        lo = [(r[foot] - r["bip01_pelvis"]) for r in rows]
        zmin = min(v.z for v in lo)
        st = [i for i, v in enumerate(lo) if v.z < zmin + 0.03]
        if st:
            d = lo[st[-1]] - lo[st[0]]
            print("  ", foot, "stance frames", st[0], "-", st[-1], "travel", [round(v, 3) for v in d], "len", round(d.length, 3))
    for i in range(0, len(rows), max(1, len(rows) // 6)):
        r = rows[i]
        print("  f%d" % (f0 + i), "pelvis", [round(v, 2) for v in r["bip01_pelvis"]], "lfoot", [round(v, 2) for v in r["bip01_l_foot"]], "rfoot", [round(v, 2) for v in r["bip01_r_foot"]], "rhand", [round(v, 2) for v in r["bip01_r_hand"]], "lhand", [round(v, 2) for v in r["bip01_l_hand"]], "sh", [round(v, 2) for v in (r["bip01_r_upperarm"] - r["bip01_l_upperarm"])])
