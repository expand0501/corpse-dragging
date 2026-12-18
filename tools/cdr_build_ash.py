"""Corpse Dragging: build the ash pile model meshes\\dynamics\\cdr\\cdr_ash.ogf (section cdr_ash, cdr_burn.script).

A low mound 1.2 x 0.7 m on a grid: highest (MOUND m) in the middle, charcoal lumps raised where the texture is
charcoal, the rim sunk below the ground so the outline never floats on uneven terrain. Planar UV over the grid
(texture from cdr_ash_texture.py, run it first). One bone `link` with a thin box shape: an O_PHYS_S object needs a
skeleton visual (engine PhysicObject.cpp asserts IKinematics); `fixed_bones = link` in the section keeps it still.

Run (portable Blender in F:\\Claude Code\\external, blender-xray enabled):
  blender.exe --background --python cdr_build_ash.py                -> preview render reports\\cdr-ash\\preview_*.png
  blender.exe --background --python cdr_build_ash.py -- export      -> also src\\gamedata\\meshes\\dynamics\\cdr\\cdr_ash.ogf
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(HERE)
WS = os.path.dirname(os.path.dirname(MOD))
OUT_DIR = os.path.join(WS, "reports", "cdr-ash")
TEX_PNG = os.path.join(OUT_DIR, "cdr_ash.png")
OGF = os.path.join(MOD, "src", "gamedata", "meshes", "dynamics", "cdr", "cdr_ash.ogf")
TEX_NAME = "cdr\\cdr_ash"           # game texture path (textures\cdr\cdr_ash.dds)
EXPORT = "export" in sys.argv

LEN, WID = 1.2, 0.7                 # m, X = long axis
NX, NY = 72, 42                     # grid cells
MOUND = 0.05                        # m, height in the middle
LUMP = 0.014                        # m, extra height of charcoal lumps
SINK = 0.04                         # m, the rim goes this far below the ground
CHAR_LUM = 0.16                     # texture luminance below this = charcoal
BOX_H = 0.02                        # m, height of the physics box (thin: walked over)
MASS = 10.0                         # kg


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not bpy.context.preferences.addons.get("io_scene_xray"):
        bpy.ops.preferences.addon_enable(module="io_scene_xray")
    # the exporter writes the owner into the file; without this it is \\<PC name>\<Windows user>
    bpy.context.preferences.addons["io_scene_xray"].preferences.custom_owner_name = "Expand"


def load_lum():
    img = bpy.data.images.load(TEX_PNG)
    w, h = img.size
    px = np.array(img.pixels[:]).reshape(h, w, 4)
    lum = px[..., 0] * 0.3 + px[..., 1] * 0.59 + px[..., 2] * 0.11
    return img, lum, w, h


def blur(a, n=2):
    for _ in range(n):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def build_mesh(lum, w, h):
    char = blur((lum < CHAR_LUM).astype(np.float64), 14)
    char = char / max(1e-6, char.max())
    verts, uvs, faces = [], [], []
    for j in range(NY + 1):
        for i in range(NX + 1):
            u, v = i / NX, j / NY
            xn, yn = u * 2 - 1, v * 2 - 1
            th = math.atan2(yn, xn)
            # uneven outline, not a clean ellipse
            r = math.sqrt(xn * xn + yn * yn * 1.15) * (1 + 0.07 * math.sin(3 * th + 1.0) + 0.05 * math.sin(5 * th + 2.3))
            mound = MOUND * max(0.0, 1 - (r / 0.85) ** 2) ** 1.2
            c = char[min(h - 1, int(v * (h - 1))), min(w - 1, int(u * (w - 1)))]
            z = mound + LUMP * c * (1 - smoothstep(0.6, 0.85, r)) - SINK * smoothstep(0.86, 1.0, r)
            verts.append(((u - 0.5) * LEN, (v - 0.5) * WID, z))
            uvs.append((u, v))
    for j in range(NY):
        for i in range(NX):
            a = j * (NX + 1) + i
            faces.append((a, a + 1, a + NX + 2, a + NX + 1))
    me = bpy.data.meshes.new("cdr_ash")
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name="Texture")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uv.data[li].uv = uvs[me.loops[li].vertex_index]
    me.shade_smooth()
    # the exporter writes triangles; split quads here so the result is deterministic
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    return me


def build_material(img):
    mat = bpy.data.materials.new("cdr_ash")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = TEX_NAME
    tex.label = TEX_NAME
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    # mark the props as initialised: else the add-on's first-use hook resets eshader to "default" at export
    # (props/material.py _during_creation, root object counted as static)
    mat.xray.version = 1
    mat.xray.eshader = "models\\model"
    mat.xray.cshader = "default"
    mat.xray.gamemtl = "default_object"
    return mat


def build_object(me, mat):
    arm_data = bpy.data.armatures.new("cdr_ash")
    arm = bpy.data.objects.new("cdr_ash", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones.new("link")
    eb.head = (0, 0, 0)
    eb.tail = (0, 0, 0.1)
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.xray.isroot = True
    bone = arm_data.bones["link"]
    bx = bone.xray
    bx.gamemtl = "default_object"
    bx.mass.value = MASS
    sh = bx.shape
    sh.type = "1"
    # box in bone space (bone points up = +Y in bone space, X-Ray axes are taken care of by the exporter)
    sh.box_rot = (1, 0, 0, 0, 1, 0, 0, 0, 1)
    sh.box_trn = (0, BOX_H / 2, 0)
    sh.box_hsz = (LEN * 0.4, BOX_H / 2, WID * 0.4)

    me.materials.append(mat)
    ob = bpy.data.objects.new("cdr_ash_mesh", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = arm
    vg = ob.vertex_groups.new(name="link")
    vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    return arm, ob


def render(ob):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = False     # memory: denoiser off (renders crashed with it)
    sc.render.resolution_x, sc.render.resolution_y = 960, 600
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.35, 0.38, 0.42, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    sc.world = world
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    ground = bpy.context.active_object
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.13, 0.11, 0.07, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
    ground.data.materials.append(gm)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, loc in (("oblique", (1.3, -1.5, 1.1)), ("low", (1.6, -0.6, 0.35))):
        cam.location = loc
        d = Vector((0, 0, 0.02)) - Vector(loc)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT_DIR, "preview_%s.png" % name)
        bpy.ops.render.render(write_still=True)
        print("render", sc.render.filepath)


def export(arm):
    os.makedirs(os.path.dirname(OGF), exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(o.name in ("cdr_ash", "cdr_ash_mesh"))
    bpy.context.view_layer.objects.active = arm
    res = bpy.ops.xray_export.ogf_file(filepath=OGF, texture_name_from_image_path=False, export_motions=False)
    print("export", res, OGF, os.path.getsize(OGF) if os.path.exists(OGF) else "missing")


def main():
    clear()
    img, lum, w, h = load_lum()
    me = build_mesh(lum, w, h)
    mat = build_material(img)
    arm, ob = build_object(me, mat)
    print("mesh: %d verts, %d tris" % (len(me.vertices), len(me.polygons)))
    if EXPORT:
        export(arm)
    render(ob)


main()
