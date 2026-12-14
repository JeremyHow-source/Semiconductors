#!/usr/bin/env python3
"""Headlessly generate wafer-fab/fab_workspace.blend pre-loaded & tagged from fab_master.usda.

Run with:
  blender -b --python scripts/build_blender_workspace.py
Then launch interactively with live two-way USD sync:
  ./launch_blender.sh
"""

import sys
from pathlib import Path
import bpy
from mathutils import Euler, Vector

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPTS_DIR.parent
sys.path.insert(0, str(SCRIPTS_DIR))

import blender_usd_sync

# Remove default Cube / Light / Camera while preserving Blender's full Layout UI
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

# Import & tag USD prim paths + initial transforms
blender_usd_sync.reload_usd_scene()

# Pre-create WaferFab_Drafts collection for any user-created additions
blender_usd_sync._get_or_create_drafts_collection()

# Ensure Walk Navigation defaults (Minecraft-style WASD + mouse-look)
inp = bpy.context.preferences.inputs
inp.navigation_mode = "WALK"
inp.walk_navigation.walk_speed = 3.5
inp.walk_navigation.walk_speed_factor = 3.0
inp.walk_navigation.view_height = 1.7
inp.walk_navigation.use_gravity = False

# Configure 3D Viewport inside central cleanroom aisle with N-sidebar open
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.type = "MATERIAL"
            space.shading.use_scene_lights = True
            space.shading.use_scene_world = False
            space.show_region_ui = True
            space.clip_start = 0.05
            space.clip_end = 500.0
            rv3d = space.region_3d
            rv3d.view_perspective = "PERSP"
            rv3d.view_location = Vector((0.0, -14.0, 1.75))
            rv3d.view_distance = 5.5
            rv3d.view_rotation = Euler((1.54, 0.0, 0.0), "XYZ").to_quaternion()

for obj in bpy.data.objects:
    if obj.type == "CAMERA" and "MainAisleCam" in obj.name:
        bpy.context.scene.camera = obj
        break

out_blend = ROOT_DIR / "fab_workspace.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
print(f"Saved clean pre-loaded Blender workspace: {out_blend} ({len(bpy.data.objects)} objects)")
