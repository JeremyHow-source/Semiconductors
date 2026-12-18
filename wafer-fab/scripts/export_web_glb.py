#!/usr/bin/env python3
"""Export wafer-fab/fab_master.usda -> wafer-fab/fab.glb for Three.js WebGL walkthroughs.

Runs headlessly in Blender 5.3+:
  blender -b --python wafer-fab/scripts/export_web_glb.py

Why this script exists:
  - Imports the full composed OpenUSD stage (including layers/overrides.usda and
    any per-instance additions!).
  - Materializes UsdGeom.PointInstancers (154 ceiling FFU tiles, 16 columns,
    26 rail hangers, 8 OHT shuttles) as real glTF-instanced mesh hierarchies
    sharing mesh datablocks (tiny GLB size, zero GeometryNodes pointcloud drops!).
  - Preserves exact USD prim names (Litho_EUV_L1, Etch_Cluster_L2, OHT_01..08,
    CeilingFFUGrid, etc.) and translucent YellowRoomGlass alpha for Three.js.
"""

from pathlib import Path
import bpy
from mathutils import Matrix, Quaternion, Vector
from pxr import Usd, UsdGeom

ROOT_DIR = Path(__file__).resolve().parent.parent
MASTER_USD = ROOT_DIR / "fab_master.usda"
OUT_GLB = ROOT_DIR / "fab.glb"


def materialize_point_instancers():
    """Replace Blender POINTCLOUD PointInstancers with real shared-mesh Empty/Mesh
    instances so glTF 2.0 exports every FFU tile, column, hanger, and OHT shuttle."""
    stage = Usd.Stage.Open(str(MASTER_USD))
    xc = UsdGeom.XformCache()

    # Map prototype collection names created by Blender's USD importer
    proto_root_col = bpy.data.collections.get("prototypes")
    if proto_root_col is None:
        return

    inst_col = bpy.data.collections.new("WebInstanced")
    bpy.context.scene.collection.children.link(inst_col)

    for prim in stage.Traverse():
        if not prim.IsA(UsdGeom.PointInstancer):
            continue
        pi = UsdGeom.PointInstancer(prim)
        pi_name = prim.GetName()
        positions = pi.GetPositionsAttr().Get() or []
        orientations = pi.GetOrientationsAttr().Get()
        scales = pi.GetScalesAttr().Get()
        proto_indices = pi.GetProtoIndicesAttr().Get() or []

        # Find the matching Blender prototype collection under `prototypes/<pi_name>`
        pi_proto_col = None
        for ch in proto_root_col.children:
            if ch.name.split(".")[0] == pi_name:
                pi_proto_col = ch
                break
        if pi_proto_col is None:
            print(f"[export_web_glb] Warning: no prototype collection for {pi_name}")
            continue

        proto_subcols = list(pi_proto_col.children)
        if not proto_subcols:
            continue

        # Create clean parent Empty for this instancer group (e.g. CeilingFFUGrid, Vehicles)
        group_empty = bpy.data.objects.new(f"PI_{pi_name}", None)
        inst_col.objects.link(group_empty)
        pi_xform = xc.GetLocalToWorldTransform(prim)
        # Convert Gf.Matrix4d (row-major vec*M) to Blender Matrix (col-major M*vec)
        pi_mat = Matrix([list(pi_xform.GetRow(r)) for r in range(4)]).transposed()
        group_empty.matrix_world = pi_mat

        for idx, pos in enumerate(positions):
            p_idx = proto_indices[idx] if idx < len(proto_indices) else 0
            if p_idx >= len(proto_subcols):
                p_idx = 0
            p_col = proto_subcols[p_idx]

            loc = Vector((float(pos[0]), float(pos[1]), float(pos[2])))
            if orientations and idx < len(orientations):
                q = orientations[idx]
                # GfQuath stores (real, (i, j, k)) -> Blender Quaternion((w, x, y, z))
                im = q.GetImaginary()
                rot = Quaternion((float(q.GetReal()), float(im[0]), float(im[1]), float(im[2])))
            else:
                rot = Quaternion((1.0, 0.0, 0.0, 0.0))
            if scales and idx < len(scales):
                sc = Vector((float(scales[idx][0]), float(scales[idx][1]), float(scales[idx][2])))
            else:
                sc = Vector((1.0, 1.0, 1.0))

            inst_mat = Matrix.LocRotScale(loc, rot, sc)

            if pi_name == "Vehicles":
                item_name = f"OHT_{idx + 1:02d}"
            elif pi_name == "ExpressVehicles":
                item_name = f"OHTExp_{idx + 1:02d}"
            elif pi_name == "CeilingFFUGrid":
                item_name = f"FFU_{idx + 1:03d}"
            elif pi_name == "StructuralColumns":
                item_name = f"Column_{idx + 1:02d}"
            elif pi_name == "RailHangers":
                item_name = f"Hanger_{idx + 1:02d}"
            else:
                item_name = f"{pi_name}_{idx + 1:03d}"

            item_empty = bpy.data.objects.new(item_name, None)
            inst_col.objects.link(item_empty)
            item_empty.parent = group_empty
            item_empty.matrix_local = inst_mat

            # Share mesh data-blocks (keeps GLB compact via glTF mesh reuse!)
            for src_obj in p_col.all_objects:
                if src_obj.type != "MESH" or src_obj.data is None:
                    continue
                dup = bpy.data.objects.new(f"{item_name}_{src_obj.name.split('.')[0]}", src_obj.data)
                inst_col.objects.link(dup)
                dup.parent = item_empty
                dup.matrix_local = src_obj.matrix_world.copy()

    # Remove the POINTCLOUD placeholders and prototype-only objects before glTF export
    for obj in list(bpy.data.objects):
        if obj.type == "POINTCLOUD":
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in list(proto_root_col.all_objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def main():
    # Start from a completely empty scene
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    bpy.ops.wm.usd_import(
        filepath=str(MASTER_USD),
        import_cameras=True,
        import_lights=False,
        import_materials=True,
        import_usd_preview=True,
        support_scene_instancing=True,
        set_material_blend=True,
        merge_parent_xform=True,
    )

    materialize_point_instancers()

    # Ensure crisp flat shading for CAD meshes and proper alpha blend for YellowRoomGlass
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
        if "YellowRoomGlass" in mat.name or "TSMC3DFabricGlass" in mat.name:
            if hasattr(mat, "blend_method"):
                mat.blend_method = "BLEND"
            bsdf.inputs["Alpha"].default_value = 0.28
            bsdf.inputs["Roughness"].default_value = 0.12
        elif "ProcessGlassMat" in mat.name or "SafetyGlassMat" in mat.name:
            if hasattr(mat, "blend_method"):
                mat.blend_method = "BLEND"
            bsdf.inputs["Alpha"].default_value = 0.22
            bsdf.inputs["Roughness"].default_value = 0.10

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format="GLB",
        export_yup=True,
        export_materials="EXPORT",
        export_lights=False,
        export_cameras=True,
        export_normals=True,
        export_apply=False,
        export_draco_mesh_compression_enable=False,
    )

    size_kb = OUT_GLB.stat().st_size / 1024.0
    print(f"[export_web_glb] Exported {OUT_GLB} ({size_kb:.1f} KB, {len(bpy.data.objects)} objects)")


if __name__ == "__main__":
    main()
