#!/usr/bin/env python3
"""Build the CVD/PVD process-chamber teaching model and export dep_lab.usda + dep_lab.glb.

Run headlessly:
  blender -b --python wafer-fab/scripts/build_dep_lab.py
"""

import math
from pathlib import Path

import bpy

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_USD = ROOT_DIR / "dep_lab.usda"
OUT_GLB = ROOT_DIR / "dep_lab.glb"


def mat(name, color, metallic=0.0, rough=0.5, alpha=1.0, emission=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
    if emission > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


M_STEEL = M_DARK = M_COPPER = M_CERAMIC = M_GLASS = M_PLASMA = M_RUBBER = None


def make_materials():
    global M_STEEL, M_DARK, M_COPPER, M_CERAMIC, M_GLASS, M_PLASMA, M_RUBBER
    M_STEEL = mat("Steel_Brushed", (0.72, 0.76, 0.80), metallic=0.85, rough=0.38)
    M_DARK = mat("Steel_Dark", (0.16, 0.18, 0.20), metallic=0.80, rough=0.52)
    M_COPPER = mat("Copper_Target", (0.78, 0.46, 0.20), metallic=0.90, rough=0.30)
    M_CERAMIC = mat("Ceramic_Wafer", (0.90, 0.88, 0.82), rough=0.55)
    M_GLASS = mat("Viewport_Glass", (0.62, 0.78, 0.85), rough=0.08, alpha=0.22)
    M_PLASMA = mat("PlasmaGlow", (0.45, 0.25, 1.0), emission=3.0)
    M_RUBBER = mat("Seal_Rubber", (0.06, 0.06, 0.07), rough=0.9)


def prim(name, primitive, loc, rot=(0, 0, 0), scale=None, material=M_STEEL):
    if primitive == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.0, depth=1.0, location=loc)
    elif primitive == "torus":
        bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=12, location=loc)
    elif primitive == "cube":
        bpy.ops.mesh.primitive_cube_add(location=loc)
    elif primitive == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    if scale:
        obj.scale = scale
    if material:
        obj.data.materials.clear()
        obj.data.materials.append(material)
    return obj


def main():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for block in (bpy.data.meshes, bpy.data.materials):
        for b in list(block):
            if b.users == 0:
                block.remove(b)

    make_materials()

    root = bpy.data.objects.new("DepLab_Root", None)
    bpy.context.scene.collection.objects.link(root)

    def parent(obj):
        obj.parent = root
        return obj

    # --- Chamber shell with front cutaway (boolean bite toward -Y) ---
    shell = prim("Chamber_Shell", "cylinder", (0, 0, 0.31), scale=(0.46, 0.46, 0.62), material=M_STEEL)
    cutter = prim("Cutter", "cube", (0, -0.72, 0.55), scale=(0.75, 0.75, 0.75))
    mod = shell.modifiers.new("Cut", "BOOLEAN")
    mod.object = cutter
    mod.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = shell
    bpy.ops.object.modifier_apply(modifier="Cut")
    bpy.data.objects.remove(cutter, do_unlink=True)
    parent(shell)

    # --- Flanges & seals ---
    parent(prim("Flange_Top", "torus", (0, 0, 0.62), scale=(0.46, 0.46, 0.035), material=M_STEEL))
    parent(prim("Flange_Bottom", "torus", (0, 0, 0.005), scale=(0.46, 0.46, 0.035), material=M_STEEL))
    parent(prim("Seal_Top", "torus", (0, 0, 0.60), scale=(0.42, 0.42, 0.012), material=M_RUBBER))

    # --- Front viewport (glass + clamp ring) ---
    vp = prim("Viewport_Glass", "cylinder", (0, -0.475, 0.31), rot=(math.pi / 2, 0, 0), scale=(0.095, 0.095, 0.012), material=M_GLASS)
    parent(vp)
    ring = prim("Viewport_Clamp", "torus", (0, -0.485, 0.31), rot=(math.pi / 2, 0, 0), scale=(0.105, 0.105, 0.014), material=M_STEEL)
    parent(ring)

    # --- CVD assembly: showerhead plate + injector jet array ---
    parent(prim("Showerhead_Plate", "cylinder", (0, 0, 0.565), scale=(0.40, 0.40, 0.018), material=M_STEEL))
    jets = []
    pattern = [(0, 0)]
    for ring_i, (radius, count) in enumerate([(0.10, 6), (0.20, 10), (0.30, 14)]):
        for k in range(count):
            a = 2 * math.pi * k / count + ring_i * 0.3
            pattern.append((radius * math.cos(a), radius * math.sin(a)))
    for i, (x, y) in enumerate(pattern):
        jet = prim(f"Injector_{i:02d}", "cylinder", (x, y, 0.535), scale=(0.008, 0.008, 0.030), material=M_DARK)
        parent(jet)
        jets.append(jet)

    # --- PVD assembly: magnetron body + sputter target ---
    parent(prim("Magnetron_Body", "cube", (0, 0, 0.545), scale=(0.30, 0.30, 0.028), material=M_DARK))
    parent(prim("Target_PVD", "cylinder", (0, 0, 0.512), scale=(0.28, 0.28, 0.022), material=M_COPPER))
    parent(prim("Target_Rim", "torus", (0, 0, 0.512), scale=(0.28, 0.28, 0.014), material=M_STEEL))

    # --- Plasma volume (glow shell, overridden in three.js) ---
    parent(prim("Plasma_Volume", "cylinder", (0, 0, 0.40), scale=(0.41, 0.41, 0.17), material=M_PLASMA))

    # --- Wafer stage ---
    parent(prim("Plinth", "cylinder", (0, 0, 0.245), scale=(0.19, 0.19, 0.10), material=M_DARK))
    parent(prim("Heater_Ring", "torus", (0, 0, 0.298), scale=(0.20, 0.20, 0.014), material=M_COPPER))
    parent(prim("Wafer", "cylinder", (0, 0, 0.302), scale=(0.15, 0.15, 0.0022), material=M_CERAMIC))
    parent(prim("Film_Growth", "cylinder", (0, 0, 0.306), scale=(0.15, 0.15, 0.0015), material=M_COPPER))
    parent(prim("Spindle", "cylinder", (0, 0, 0.16), scale=(0.05, 0.05, 0.16), material=M_STEEL))

    # --- Gas delivery: line + MFC box entering +X side ---
    parent(prim("Gas_Line", "cylinder", (0.55, 0.10, 0.50), rot=(0, math.pi / 2, 0), scale=(0.028, 0.028, 0.42), material=M_STEEL))
    parent(prim("MFC_Box", "cube", (0.80, 0.10, 0.50), scale=(0.11, 0.07, 0.09), material=M_DARK))
    parent(prim("Gas_Port_Nipple", "cylinder", (0.335, 0.10, 0.50), rot=(0, math.pi / 2, 0), scale=(0.045, 0.045, 0.06), material=M_STEEL))

    # --- Pump port: big downline at rear with valve ---
    parent(prim("Pump_Port", "cylinder", (0, 0.42, 0.10), rot=(math.pi / 2.6, 0, 0), scale=(0.085, 0.085, 0.34), material=M_STEEL))
    parent(prim("Pump_Valve_Body", "cube", (0, 0.50, 0.045), scale=(0.16, 0.10, 0.09), material=M_DARK))
    parent(prim("Pump_Valve_Handwheel", "torus", (0, 0.50, 0.105), scale=(0.055, 0.055, 0.010), material=M_COPPER))

    # --- Ground plate ---
    parent(prim("Base_Plate", "cylinder", (0, 0, -0.012), scale=(0.62, 0.62, 0.012), material=M_DARK))

    # --- Export USD (source of truth) + GLB (web) ---
    bpy.ops.wm.usd_export(filepath=str(OUT_USD))
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format="GLB",
        export_apply=True,
        export_materials="EXPORT",
    )
    size_glb = OUT_GLB.stat().st_size / 1024
    size_usd = OUT_USD.stat().st_size / 1024
    print(f"DEP_LAB_OK glb={size_glb:.0f}KB usda={size_usd:.0f}KB objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    main()
