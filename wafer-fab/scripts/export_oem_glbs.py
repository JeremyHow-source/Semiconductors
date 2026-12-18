#!/usr/bin/env python3
"""Batch-export shared Sub-Fab Pit + all 7 OpenUSD OEM CMP assemblies to lightweight WebGL GLBs.

Runs headlessly in Blender 5.3+:
  blender -b --python wafer-fab/scripts/export_oem_glbs.py

Outputs:
  - wafer-fab/subfab_pit.glb
  - wafer-fab/oems/cmp_amat.glb
  - wafer-fab/oems/cmp_ebara.glb
  - wafer-fab/oems/cmp_hwatsing.glb
  - wafer-fab/oems/cmp_kctech.glb
  - wafer-fab/oems/cmp_acm.glb
  - wafer-fab/oems/cmp_accretech.glb
  - wafer-fab/oems/cmp_axus.glb
"""

from pathlib import Path
import bpy

ROOT_DIR = Path(__file__).resolve().parent.parent
OEM_USD_DIR = ROOT_DIR / "assets" / "oems"
OEM_GLB_DIR = ROOT_DIR / "oems"

OEM_KEYS = ["amat", "ebara", "hwatsing", "kctech", "acm", "accretech", "axus"]


def export_one(usd_path: Path, glb_path: Path) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)

    bpy.ops.wm.usd_import(
        filepath=str(usd_path),
        import_cameras=False,
        import_lights=False,
        import_materials=True,
        import_usd_preview=True,
        support_scene_instancing=True,
        set_material_blend=True,
        merge_parent_xform=True,
    )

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
        elif "ElectrolyteGlowMat" in mat.name:
            bsdf.inputs["Alpha"].default_value = 0.56
            bsdf.inputs["Roughness"].default_value = 0.10
        elif "SlurryActiveFluidMat" in mat.name:
            bsdf.inputs["Alpha"].default_value = 0.62
            bsdf.inputs["Roughness"].default_value = 0.12
        elif "PassiveInhibitorMat" in mat.name:
            bsdf.inputs["Alpha"].default_value = 0.68
            bsdf.inputs["Roughness"].default_value = 0.18
        elif "WaferSiCMat" in mat.name:
            bsdf.inputs["Alpha"].default_value = 0.82
        elif "Slurry" in mat.name and "Tank" not in mat.name and "Abrasive" not in mat.name:
            bsdf.inputs["Alpha"].default_value = 0.72

    glb_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        export_yup=True,
        export_materials="EXPORT",
        export_lights=False,
        export_cameras=False,
        export_normals=True,
        export_apply=False,
        export_draco_mesh_compression_enable=False,
    )
    print(f"[export_oem_glbs] {glb_path.relative_to(ROOT_DIR)} ({glb_path.stat().st_size / 1024:.1f} KB, {len(bpy.data.objects)} objs)")


def main() -> None:
    export_one(ROOT_DIR / "subfab_pit.usda", ROOT_DIR / "subfab_pit.glb")
    for key in OEM_KEYS:
        export_one(OEM_USD_DIR / f"cmp_{key}.usda", OEM_GLB_DIR / f"cmp_{key}.glb")
    print("[export_oem_glbs] Completed all 8 GLB exports cleanly.")


if __name__ == "__main__":
    main()
