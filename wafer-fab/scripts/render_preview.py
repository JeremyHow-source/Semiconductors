#!/usr/bin/env python3
"""Render Stage 1 verification frames via Storm (Vulkan) and Blender Cycles."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RENDERS_DIR = ROOT / "renders"
MASTER_USD = ROOT / "fab_master.usda"
USD_VENV = Path.home() / ".venvs" / "usd"


def usd_env():
    env = os.environ.copy()
    env["PATH"] = f"{USD_VENV / 'bin'}:{env.get('PATH', '')}"
    env["PYTHONPATH"] = f"{USD_VENV / 'lib/python'}:{env.get('PYTHONPATH', '')}"
    env["LD_LIBRARY_PATH"] = f"{USD_VENV / 'lib'}:{env.get('LD_LIBRARY_PATH', '')}"
    env["HGI_ENABLE_VULKAN"] = "1"
    return env


def render_storm(camera_path: str, out_path: Path, width: int = 1280):
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(USD_VENV / "bin" / "usdrecord"),
        "--renderer", "GL",
        "--camera", camera_path,
        "--imageWidth", str(width),
        str(MASTER_USD),
        str(out_path),
    ]
    print(f"[Storm] Rendering {camera_path} -> {out_path.name}")
    subprocess.run(cmd, env=usd_env(), check=True)


BLENDER_RENDER_SCRIPT = r"""
import bpy
import sys

argv = sys.argv[sys.argv.index("--") + 1:]
usd_path, out_aisle, out_overview, device_mode = argv[0], argv[1], argv[2], argv[3]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.usd_import(
    filepath=usd_path,
    import_cameras=True,
    import_lights=True,
    import_materials=True,
    import_usd_preview=True,
    support_scene_instancing=True,
    set_material_blend=True,
)

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.cycles.transmission_bounces = 4
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = 'PNG'

# Color management: crisp AgX look
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scene.view_settings.exposure = -0.35

# Keep hard-surface CAD crispness on all imported meshes
for mesh in bpy.data.meshes:
    if hasattr(mesh, 'polygons'):
        mesh.polygons.foreach_set('use_smooth', [False] * len(mesh.polygons))
        mesh.update()

# Configure CUDA device (default 1050ti to avoid local LLM P100 VRAM contention; pass 'p100' when LLM is unloaded)
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'CUDA'
prefs.get_devices()
enabled = []
for d in prefs.devices:
    if device_mode == 'p100':
        d.use = (d.type == 'CUDA' and 'P100' in d.name)
    elif device_mode == 'cpu':
        d.use = False
    else:
        d.use = (d.type == 'CUDA' and '1050' in d.name)
    if d.use:
        enabled.append(d.name)

scene.cycles.device = 'CPU' if (device_mode == 'cpu' or not enabled) else 'GPU'
print("Cycles device:", scene.cycles.device, enabled)

# Tune imported lights for Cycles physical wattage
for obj in bpy.data.objects:
    if obj.type == 'LIGHT':
        if obj.data.type == 'AREA':
            obj.data.energy = 115.0 if any(t in obj.name for t in ('00', '01', '02')) else 145.0
        elif obj.data.type == 'SUN':
            obj.data.energy = 2.2

# Subtle cleanroom world ambient
if scene.world is None:
    scene.world = bpy.data.worlds.new("World")
bg = scene.world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.76, 0.82, 0.88, 1.0)
    bg.inputs[1].default_value = 0.25

# Make yellow glass partition actually translucent in Cycles
for mat in bpy.data.materials:
    if 'YellowRoomGlass' in mat.name and mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                node.inputs['Alpha'].default_value = 0.26
                if 'Roughness' in node.inputs:
                    node.inputs['Roughness'].default_value = 0.10

# Helper to find camera by substring
def get_cam(sub):
    for o in bpy.data.objects:
        if o.type == 'CAMERA' and sub in o.name:
            return o
    return None

# 1) Main Aisle Perspective (full ceiling intact, disable sun so interior cleanroom lighting shines)
sun_objs = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
for s in sun_objs:
    s.hide_render = True

cam_aisle = get_cam('MainAisleCam')
if cam_aisle:
    scene.camera = cam_aisle
    scene.render.filepath = out_aisle
    bpy.ops.render.render(write_still=True)

# 2) Elevated Cutaway Overview (hide ceiling & left wall so all 4 zones are clearly visible)
for s in sun_objs:
    s.hide_render = False
for o in bpy.data.objects:
    if any(k in o.name for k in ('CeilingFFUGrid', 'FFUTile', 'Frame', 'FilterCore', 'Wall_Left')):
        # Only hide ceiling FFU hierarchy and left wall
        if 'Wall_Left' in o.name or 'CeilingFFUGrid' in o.name:
            o.hide_render = True
        else:
            # Check parent chain for CeilingFFUGrid
            p = o.parent
            while p:
                if 'CeilingFFUGrid' in p.name:
                    o.hide_render = True
                    break
                p = p.parent

cam_over = get_cam('OverviewCam')
if cam_over:
    scene.camera = cam_over
    scene.render.filepath = out_overview
    bpy.ops.render.render(write_still=True)
"""


def render_cycles(device_mode: str = "1050ti"):
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    tmp_script = RENDERS_DIR / "_blender_render_tmp.py"
    tmp_script.write_text(BLENDER_RENDER_SCRIPT)
    try:
        cmd = [
            "blender", "-b", "--python", str(tmp_script), "--",
            str(MASTER_USD),
            str(RENDERS_DIR / "stage1_aisle.png"),
            str(RENDERS_DIR / "stage1_overview.png"),
            device_mode,
        ]
        print(f"[Cycles:{device_mode}] Rendering aisle & cutaway overview...")
        subprocess.run(cmd, check=True)
    finally:
        if tmp_script.exists():
            tmp_script.unlink()


def main():
    device_mode = sys.argv[1] if len(sys.argv) > 1 else "1050ti"
    render_storm("/World/Cameras/MainAisleCam", RENDERS_DIR / "stage1_storm.png", width=1280)
    render_cycles(device_mode=device_mode)
    print("Stage 1 renders complete.")


if __name__ == "__main__":
    main()
