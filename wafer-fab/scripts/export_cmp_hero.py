#!/usr/bin/env python3
"""Export cmp_hero.usda -> cmp_hero.glb and render a Cycles hero cutaway studio frame.

Run headlessly:
  blender -b --python wafer-fab/scripts/export_cmp_hero.py [-- --render /abs/out.png]
"""

import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT_DIR = Path(__file__).resolve().parent.parent
HERO_USD = ROOT_DIR / "cmp_hero.usda"
OUT_GLB = ROOT_DIR / "cmp_hero.glb"

render_path = None
if "--" in sys.argv:
    extra = sys.argv[sys.argv.index("--") + 1:]
    if "--render" in extra:
        render_path = Path(extra[extra.index("--render") + 1])


def point_camera_at(cam_obj, eye_xyz, target_xyz):
    cam_obj.location = Vector(eye_xyz)
    direction = Vector(target_xyz) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def main():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    bpy.ops.wm.usd_import(
        filepath=str(HERO_USD),
        import_cameras=False,
        import_lights=False,
        import_materials=True,
        import_usd_preview=True,
        support_scene_instancing=True,
        set_material_blend=True,
        merge_parent_xform=True,
    )

    # Crisp flat CAD shading + proper glass/slurry alpha in glTF & Cycles
    for mesh in bpy.data.meshes:
        if hasattr(mesh, "polygons") and len(mesh.polygons) > 0:
            mesh.polygons.foreach_set("use_smooth", [False] * len(mesh.polygons))
            mesh.update()

    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        if "SafetyGlassMat" in mat.name:
            bsdf.inputs["Alpha"].default_value = 0.18
            bsdf.inputs["Roughness"].default_value = 0.08
        elif "MegasonicGlowMat" in mat.name:
            bsdf.inputs["Alpha"].default_value = 0.48
        elif "Slurry" in mat.name:
            bsdf.inputs["Alpha"].default_value = 0.72

    # 1. Export clean WebGL GLB for cmp-lab.html
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format="GLB",
        export_yup=True,
        export_materials="EXPORT",
        export_lights=False,
        export_cameras=False,
        export_normals=True,
        export_apply=False,
    )
    print(f"[export_cmp_hero] Exported {OUT_GLB} ({OUT_GLB.stat().st_size / 1024:.1f} KB, {len(bpy.data.objects)} objects)")

    # 2. Optional Cycles cutaway render (hiding front-south walkway slab slightly to reveal sub-fab pit!)
    if render_path:
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 48
        scene.cycles.use_denoising = True
        scene.render.resolution_x = 1280
        scene.render.resolution_y = 720

        # Hide south walkway & enclosure glass panels slightly for crystal-clear hero render
        for o in bpy.data.objects:
            base = o.name.split(".")[0]
            if base in ("Walkway_South", "GlassPanel_South"):
                o.hide_render = True

        # Clean dark studio background + 3-point cleanroom lighting
        world = bpy.data.worlds.new("StudioWorld")
        scene.world = world
        if world.node_tree:
            bg = world.node_tree.nodes.get("Background")
            if bg:
                bg.inputs[0].default_value = (0.025, 0.048, 0.085, 1.0)
                bg.inputs[1].default_value = 0.65

        for lname, ltype, energy, color, pos, target, size in [
            ("KeyArea", "AREA", 520.0, (0.94, 0.97, 1.0), (4.8, -5.2, 5.4), (-0.4, 0.0, 0.8), 4.0),
            ("FillArea", "AREA", 240.0, (0.76, 0.88, 1.0), (-5.5, -4.0, 3.2), (-0.6, 0.0, 0.6), 3.5),
            ("PitRim", "AREA", 180.0, (0.35, 0.95, 0.72), (0.0, -4.6, -0.35), (0.0, 0.0, -0.45), 3.0),
        ]:
            ld = bpy.data.lights.new(lname, type=ltype)
            ld.energy = energy
            ld.color = color
            if ltype == "AREA":
                ld.size = size
            lo = bpy.data.objects.new(lname, ld)
            scene.collection.objects.link(lo)
            point_camera_at(lo, pos, target)

        cd = bpy.data.cameras.new("HeroCam")
        cd.lens = 36.0
        co = bpy.data.objects.new("HeroCam", cd)
        scene.collection.objects.link(co)
        point_camera_at(co, (3.4, -6.4, 3.2), (-0.35, 0.0, 0.65))
        scene.camera = co

        render_path.parent.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(render_path)
        bpy.ops.render.render(write_still=True)
        print(f"[export_cmp_hero] Rendered Cycles studio preview: {render_path}")


if __name__ == "__main__":
    main()
