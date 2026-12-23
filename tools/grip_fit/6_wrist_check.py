# see README.md: arms of a built omf against what a human arm can do. -- <dir> <folder of the omf> <file.omf>
import os, sys, bpy, numpy as np
d, folder, name = sys.argv[-3:]
here = os.path.dirname(os.path.abspath(__file__)); argv = sys.argv; sys.argv = ["opt", d]
exec(open(os.path.join(here, "opt.py")).read()); sys.argv = argv
bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.xray_import.ogf(directory=r"F:\Claude Code\external\unpacked\meshes\actors\stalker_bandit" + os.sep, files=[{"name": "stalker_bandit1a.ogf"}], import_motions=False)
arm_ = next(o for o in bpy.data.objects if o.type == "ARMATURE"); bpy.context.view_layer.objects.active = arm_; arm_.select_set(True)
bpy.ops.xray_import.omf(directory=folder + os.sep, files=[{"name": name}], import_motions=True, import_bone_parts=True)
P = arm_.pose.bones; RE = {b.name: b.bone.matrix_local.to_3x3() for b in P}
delta = lambda n: np.array(P[n].matrix.to_3x3() @ RE[n].transposed())
for a in bpy.data.actions:
    arm_.animation_data_create(); arm_.animation_data.action = a; arm_.animation_data.action_slot = a.slots[0]
    for s in "rl":
        rows = []
        for f in range(0, int(a.frame_range[1]) + 1, 2):
            bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
            F, Q = delta("bip01_%s_forearm" % s), delta("bip01_%s_hand" % s)
            sh, el, wr = [np.array(P["bip01_%s_%s" % (s, x)].head) for x in ("upperarm", "forearm", "hand")]
            al, fl, sd = bend(s, F, Q); tw = twist(s, F, Q); tw = tw + 360 if tw < -100 else tw
            rows.append((f, fl, sd, tw, np.degrees(np.arccos(np.clip(nz(el - sh) @ nz(wr - el), -1, 1))), al))
        r = np.array(rows)
        print("ARM", a.name, s, *["%s %d..%d" % (n, r[:, i].min(), r[:, i].max()) for i, n in ((1, "flexion"), (2, "sideways"), (3, "turn"), (4, "elbow"), (5, "whole"))],
              "| over (whole 65, flexion 60, sideways 30, turn -10..175):", [tuple(int(v) for v in x) for x in rows if x[5] > 65 or abs(x[1]) > 60 or abs(x[2]) > 30 or not -10 <= x[3] <= 175][::4][:12])
