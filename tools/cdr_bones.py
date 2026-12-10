"""Print the stalker skeleton: parent of each bone, bone collections (bone parts), rest heads. Run with blender --background --python."""
import os, bpy
ext = r"F:\Claude Code\external"
actors = os.path.join(ext, "unpacked", "meshes", "actors")
bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.xray_import.ogf(directory=os.path.join(actors, "stalker_bandit") + os.sep, files=[{"name": "stalker_bandit1a.ogf"}], import_motions=False)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.xray_import.omf(directory=actors + os.sep, files=[{"name": "stalker_animation.omf"}], import_motions=True, import_bone_parts=True)
for b in arm.data.bones:
    print("BONE", b.name, "<-", b.parent.name if b.parent else "-", [c.name for c in b.collections], [round(v, 2) for v in b.head_local])
print("COLL", [c.name for c in arm.data.collections_all])
for a in ("head_idle_0", "norm_head_idle_0"):
    print("HEADMOT", a, a in bpy.data.actions)
print("HEADNAMES", [a.name for a in bpy.data.actions if "head" in a.name][:30])
