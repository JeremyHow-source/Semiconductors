#!/usr/bin/env python3
"""Blender 5.3.1 <-> OpenUSD Seamless Two-Way Sync for the Wafer Fab project.

Uses Blender 5.3's built-in `pxr` (OpenUSD) bindings to author clean,
usdchecker-valid USD layers without brittle text regexes.

Architecture:
  - fab_master.usda sublayers (strongest -> weakest):
      1. layers/overrides.usda   <- Per-instance transforms, visibility, mesh edits,
                                    and per-instance additions (refs layers/additions/...)
      2. layers/lighting.usda
      3. layers/materials.usda
      4. layers/layout.usda      <- Parametric tool placements (refs assets/*.usda)
      5. layers/architecture.usda

Features (3D Viewport -> N sidebar -> 'Wafer Fab' tab):
  - USD -> Blender Auto-Reload: watches fab_master.usda, layers/**/*.usd*,
    assets/*.usd* and hot-reloads WaferFab_USD while preserving camera/walk view
    AND rescuing any unsynced Blender additions so work is never lost.
  - Blender -> USD Auto-Sync on Save (Ctrl+S): automatically pushes pending
    instance moves/rotates/scales/hides and newly added parts to USD on save.
  - Per-Instance Additions: add/attach any Blender object(s) to ONE specific
    instance (e.g. /World/Equipment/Litho_EUV_L1/Additions/...) in instance-local
    coordinates so only that instance changes and the addition moves with it.
  - Clean Shared Asset Push: cleanly re-roots and strips Blender .001 suffixes
    with pxr before updating assets/<tool>.usda so all matching bays update.
  - One-click Revert Instance Overrides & Walk Navigation (Minecraft WASD).
"""

from __future__ import annotations

import math
import re
import shutil
import tempfile
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector
from pxr import Gf, Sdf, Usd, UsdGeom, Vt

ROOT_DIR = Path(__file__).resolve().parent.parent
MASTER_USD = ROOT_DIR / "fab_master.usda"
ASSETS_DIR = ROOT_DIR / "assets"
LAYERS_DIR = ROOT_DIR / "layers"
OVERRIDES_USD = LAYERS_DIR / "overrides.usda"
ADDITIONS_DIR = LAYERS_DIR / "additions"

USD_COLLECTION = "WaferFab_USD"
DRAFTS_COLLECTION = "WaferFab_Drafts"

PREFIX_TO_ASSET = {
    "Litho_EUV": "euv_scanner",
    "Etch_Cluster": "etch_cluster",
    "Dep_CVD": "deposition_tool",
    "CMP_Polisher": "cmp_polisher",
    "WetClean": "wet_clean",
    "Metrology_SEM": "metrology_station",
    "FOUP_Stocker": "foup_stocker",
}

_last_mtime = 0.0
_watch_running = False
_syncing_now = False


# ---------------------------------------------------------------------------
# Path & Identifier Helpers
# ---------------------------------------------------------------------------

def sanitize_usd_identifier(name: str, strip_blender_suffix: bool = False) -> str:
    """Return a valid USD prim identifier ([A-Za-z_][A-Za-z0-9_]*)."""
    s = name.strip()
    if strip_blender_suffix:
        s = re.sub(r"\.\d+$", "", s)
    s = re.sub(r"[^A-Za-z0-9_]", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    if not s:
        s = "Part"
    if s[0].isdigit():
        s = f"P_{s}"
    return s


def strip_blender_num_suffix(name: str) -> str:
    return re.sub(r"\.\d+$", "", name)


def strip_exported_num_suffix(name: str) -> str:
    """Clean Blender-exported `_001` / `_010` suffixes back to base prim names."""
    return re.sub(r"_\d{3}$", "", name)


def get_usd_tree_mtime() -> float:
    latest = 0.0
    candidates = [
        MASTER_USD,
        *LAYERS_DIR.glob("*.usd*"),
        *ASSETS_DIR.glob("*.usd*"),
    ]
    if ADDITIONS_DIR.exists():
        candidates.extend(ADDITIONS_DIR.rglob("*.usd*"))
    for p in candidates:
        if p.exists():
            mt = p.stat().st_mtime
            if mt > latest:
                latest = mt
    return latest


def is_usd_tracked(obj) -> bool:
    return obj is not None and bool(obj.get("waferfab_usd_path"))


def get_tracked_usd_path(obj) -> str | None:
    if obj is None:
        return None
    val = obj.get("waferfab_usd_path")
    return str(val) if val else None


def reconstruct_usd_path(obj) -> str:
    """Reconstruct candidate USD path from Blender parent hierarchy."""
    if obj is None:
        return ""
    parts = []
    cur = obj
    while cur is not None:
        parts.append(strip_blender_num_suffix(cur.name))
        cur = cur.parent
    parts.reverse()
    if parts and parts[0] != "World":
        parts.insert(0, "World")
    return "/" + "/".join(parts)


def find_equipment_root(obj):
    """Climb parent chain until reaching /World/Equipment/<Name>; fallback to obj."""
    cur = obj
    while cur is not None:
        p = get_tracked_usd_path(cur)
        if p and p.startswith("/World/Equipment/"):
            segs = p.strip("/").split("/")
            if len(segs) == 3:
                return cur
        if cur.parent and strip_blender_num_suffix(cur.parent.name) == "Equipment":
            return cur
        cur = cur.parent
    return obj


def find_instance_target(obj):
    """Find the best USD instance target for an object (equipment root if under Equipment,
    or nearest tracked USD ancestor)."""
    if obj is None:
        return None
    cur = obj
    while cur is not None and not is_usd_tracked(cur):
        cur = cur.parent
    if cur is None:
        return None
    p = get_tracked_usd_path(cur)
    if p and p.startswith("/World/Equipment/"):
        return find_equipment_root(cur)
    return cur


def infer_asset_type(obj_name: str) -> str | None:
    clean = strip_blender_num_suffix(obj_name)
    for prefix, asset_name in PREFIX_TO_ASSET.items():
        if clean.startswith(prefix):
            return asset_name
    return None


def instance_folder_key(target_usd_path: str | None) -> str:
    if not target_usd_path or target_usd_path == "/World":
        return "World"
    segs = target_usd_path.strip("/").split("/")
    if len(segs) == 3 and segs[0] == "World" and segs[1] == "Equipment":
        return sanitize_usd_identifier(segs[2])
    return sanitize_usd_identifier("__".join(segs[1:] if segs[0] == "World" else segs))


def get_parent_relative_matrix(obj) -> Matrix:
    """True local transform relative to parent, immune to matrix_parent_inverse
    and hidden-object matrix_world evaluation quirks."""
    if obj.parent is not None:
        return obj.matrix_parent_inverse @ obj.matrix_basis
    return obj.matrix_basis.copy()


def matrix_changed(mat_a: Matrix, flat_b, eps: float = 1e-4) -> bool:
    if not flat_b or len(flat_b) != 16:
        return False
    flat_a = [v for row in mat_a for v in row]
    return any(abs(a - b) > eps for a, b in zip(flat_a, flat_b))


def is_addition_prim_path(path: str | None) -> bool:
    if not path:
        return False
    return "/Additions/" in path or path.startswith("/World/UserAdditions/")


# ---------------------------------------------------------------------------
# USD Stage / Overrides Authoring (Native pxr)
# ---------------------------------------------------------------------------

def open_or_create_overrides_stage() -> Usd.Stage:
    LAYERS_DIR.mkdir(parents=True, exist_ok=True)
    if OVERRIDES_USD.exists():
        stage = Usd.Stage.Open(str(OVERRIDES_USD))
    else:
        stage = Usd.Stage.CreateNew(str(OVERRIDES_USD))
        UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
        UsdGeom.SetStageMetersPerUnit(stage, 1.0)
        root = UsdGeom.Xform.Define(stage, "/World")
        stage.SetDefaultPrim(root.GetPrim())
        stage.GetRootLayer().Save()
    return stage


def ensure_override_ancestors(stage: Usd.Stage, prim_path: str) -> None:
    """Create non-destructive `over` specs for all ancestors of prim_path."""
    segs = prim_path.strip("/").split("/")
    for i in range(1, len(segs)):
        anc = "/" + "/".join(segs[:i])
        if not stage.GetPrimAtPath(anc):
            stage.OverridePrim(Sdf.Path(anc))


def restore_over_ancestors(stage: Usd.Stage, def_prim_path: str) -> None:
    """Ensure every ancestor above a defined Additions prim stays a non-destructive `over`."""
    layer = stage.GetRootLayer()
    segs = def_prim_path.strip("/").split("/")
    for i in range(1, len(segs)):
        anc = "/" + "/".join(segs[:i])
        if anc.endswith("/Additions") or anc == "/World/UserAdditions":
            continue
        spec = layer.GetPrimAtPath(anc)
        if spec is not None:
            spec.specifier = Sdf.SpecifierOver


def author_xform_ops(prim: Usd.Prim, rel_mat: Matrix) -> None:
    """Author clean translate / rotateXYZ / (optional) scale xformOps on prim."""
    loc, rot_q, scale = rel_mat.decompose()
    rot_e = rot_q.to_euler("XYZ")
    rot_deg = (math.degrees(rot_e.x), math.degrees(rot_e.y), math.degrees(rot_e.z))

    xf = UsdGeom.Xformable(prim)
    xf.ClearXformOpOrder()

    t_op = xf.AddTranslateOp(UsdGeom.XformOp.PrecisionDouble)
    t_op.Set(Gf.Vec3d(round(loc.x, 5), round(loc.y, 5), round(loc.z, 5)))

    has_rot = any(abs(a) > 1e-3 for a in rot_deg)
    if has_rot:
        r_op = xf.AddRotateXYZOp(UsdGeom.XformOp.PrecisionFloat)
        r_op.Set(Gf.Vec3f(round(rot_deg[0], 3), round(rot_deg[1], 3), round(rot_deg[2], 3)))

    has_scale = any(abs(s - 1.0) > 1e-4 for s in (scale.x, scale.y, scale.z))
    if has_scale:
        s_op = xf.AddScaleOp(UsdGeom.XformOp.PrecisionFloat)
        s_op.Set(Gf.Vec3f(round(scale.x, 5), round(scale.y, 5), round(scale.z, 5)))


def write_transform_and_vis_override(
    stage: Usd.Stage,
    prim_path: str,
    rel_mat: Matrix | None = None,
    hidden: bool | None = None,
) -> None:
    """Write transform and/or visibility override for any USD prim into overrides.usda."""
    ensure_override_ancestors(stage, prim_path)
    prim = stage.GetPrimAtPath(prim_path)
    if not prim:
        prim = stage.OverridePrim(Sdf.Path(prim_path))

    if rel_mat is not None:
        author_xform_ops(prim, rel_mat)

    if hidden is not None:
        img = UsdGeom.Imageable(prim)
        if hidden:
            img.CreateVisibilityAttr(UsdGeom.Tokens.invisible)
        else:
            vis_attr = prim.GetAttribute("visibility")
            if vis_attr:
                vis_attr.Set(UsdGeom.Tokens.inherited)


def write_mesh_geometry_override(stage: Usd.Stage, prim_path: str, obj) -> bool:
    """Write a single-instance mesh override (points/faces/normals/extent) into overrides.usda."""
    if obj.type != "MESH" or not obj.data:
        return False

    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    try:
        if len(mesh.vertices) == 0 or len(mesh.polygons) == 0:
            return False

        pts = [Gf.Vec3f(v.co.x, v.co.y, v.co.z) for v in mesh.vertices]
        counts = [len(p.vertices) for p in mesh.polygons]
        indices = [vi for p in mesh.polygons for vi in p.vertices]
        normals = [Gf.Vec3f(p.normal.x, p.normal.y, p.normal.z) for p in mesh.polygons for _ in p.vertices]

        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        zs = [p[2] for p in pts]
        extent = [Gf.Vec3f(min(xs), min(ys), min(zs)), Gf.Vec3f(max(xs), max(ys), max(zs))]

        ensure_override_ancestors(stage, prim_path)
        prim = stage.GetPrimAtPath(prim_path) or stage.OverridePrim(Sdf.Path(prim_path))
        usd_mesh = UsdGeom.Mesh(prim)
        usd_mesh.CreatePointsAttr(Vt.Vec3fArray(pts))
        usd_mesh.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
        usd_mesh.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
        usd_mesh.CreateNormalsAttr(Vt.Vec3fArray(normals))
        usd_mesh.SetNormalsInterpolation(UsdGeom.Tokens.faceVarying)
        usd_mesh.CreateExtentAttr(Vt.Vec3fArray(extent))
        usd_mesh.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
        return True
    finally:
        eval_obj.to_mesh_clear()


def mesh_differs_from_usd(obj, master_stage: Usd.Stage) -> bool:
    """Fast check whether a Blender mesh's local geometry differs from its USD prim."""
    if obj.type != "MESH" or not obj.data:
        return False
    prim_path = get_tracked_usd_path(obj)
    if not prim_path:
        return False
    prim = master_stage.GetPrimAtPath(prim_path)
    if not prim or not prim.IsA(UsdGeom.Mesh):
        return False
    usd_pts = UsdGeom.Mesh(prim).GetPointsAttr().Get()
    if usd_pts is None:
        return False
    mesh = obj.data
    if len(mesh.vertices) != len(usd_pts):
        return True
    # Sample all vertices (CAD blockout meshes are small; very fast)
    for v, up in zip(mesh.vertices, usd_pts):
        if abs(v.co.x - up[0]) > 1e-4 or abs(v.co.y - up[1]) > 1e-4 or abs(v.co.z - up[2]) > 1e-4:
            return True
    return False


# ---------------------------------------------------------------------------
# Clean pxr-Normalized USD Export (Additions & Shared Assets)
# ---------------------------------------------------------------------------

def _select_subtree(root_obj, include_usd_children: bool = True) -> list:
    objs = []

    def walk(o):
        if not include_usd_children and o is not root_obj and is_usd_tracked(o):
            return
        objs.append(o)
        for ch in o.children:
            walk(ch)

    walk(root_obj)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root_obj
    return objs


def _reparent_keep_world(obj, new_parent, saved_world: Matrix):
    obj.parent = new_parent
    if new_parent is not None:
        obj.matrix_parent_inverse = new_parent.matrix_world.inverted()
    else:
        obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_world = saved_world


def _normalize_exported_stage(
    tmp_usd: Path,
    out_usd: Path,
    default_prim_name: str,
    unwrap_single_root: bool = True,
    clean_numeric_suffixes: bool = True,
) -> None:
    """Post-process Blender's USD export using native pxr so:
      - defaultPrim is cleanly `/Asset` or `/Addition`
      - No `/World/Equipment/Litho_EUV_L1` ancestor wrapper leaks in
      - `_008` / `_010` numeric Blender suffixes are cleaned safely when unique
      - All internal material binding paths remain 100% valid
      - upAxis = Z, metersPerUnit = 1.0, subdivisionScheme = none on CAD meshes
    """
    src_layer = Sdf.Layer.FindOrOpen(str(tmp_usd))
    if src_layer is None:
        raise RuntimeError(f"Failed to open temporary USD export: {tmp_usd}")

    root_spec = src_layer.GetPrimAtPath(f"/{default_prim_name}")
    if root_spec is None:
        raise RuntimeError(f"Expected root prim /{default_prim_name} in {tmp_usd}")

    # Build into an anonymous layer to avoid Sdf.Layer registry collisions on overwrite
    out_usd.parent.mkdir(parents=True, exist_ok=True)
    dst_layer = Sdf.Layer.CreateAnonymous(out_usd.name)
    Sdf.CreatePrimInLayer(dst_layer, f"/{default_prim_name}").specifier = Sdf.SpecifierDef
    dst_root = dst_layer.GetPrimAtPath(f"/{default_prim_name}")
    dst_root.typeName = "Xform"
    dst_layer.defaultPrim = default_prim_name

    # Copy `_materials` (or `Looks`) directly under /{default_prim_name}/
    path_remap = {}
    for child in list(root_spec.nameChildren):
        if child.name in ("_materials", "Looks"):
            dst_p = Sdf.Path(f"/{default_prim_name}/{child.name}")
            Sdf.CopySpec(src_layer, child.path, dst_layer, dst_p)

    # Find geometry source children (unwrap the exported root wrapper if requested)
    non_mat_children = [c for c in root_spec.nameChildren if c.name not in ("_materials", "Looks")]
    if unwrap_single_root and len(non_mat_children) == 1 and non_mat_children[0].typeName == "Xform":
        wrapper = non_mat_children[0]
        # Copy wrapper's children directly under /{default_prim_name}/
        geom_sources = list(wrapper.nameChildren)
        # If wrapper itself was a mesh-only single object with no children, keep wrapper
        if not geom_sources:
            geom_sources = non_mat_children
    else:
        geom_sources = non_mat_children

    def copy_clean_recursive(src_prim_spec, dst_parent_path: Sdf.Path, used_names: set[str]):
        base_name = strip_exported_num_suffix(src_prim_spec.name) if clean_numeric_suffixes else src_prim_spec.name
        base_name = sanitize_usd_identifier(base_name)
        new_name = base_name
        idx = 1
        while new_name in used_names:
            new_name = f"{base_name}_{idx}"
            idx += 1
        used_names.add(new_name)

        dst_path = dst_parent_path.AppendChild(new_name)
        path_remap[src_prim_spec.path] = dst_path

        # Copy spec shallowly by copying full spec then replacing children cleanly
        Sdf.CopySpec(src_layer, src_prim_spec.path, dst_layer, dst_path)
        dst_spec = dst_layer.GetPrimAtPath(dst_path)

        # Remove copied children so we can re-copy them with clean names
        for ch_name in list(dst_spec.nameChildren.keys()):
            del dst_spec.nameChildren[ch_name]

        child_used = set()
        for ch_spec in src_prim_spec.nameChildren:
            copy_clean_recursive(ch_spec, dst_path, child_used)

    top_used = {"_materials", "Looks"}
    for src_child in geom_sources:
        copy_clean_recursive(src_child, Sdf.Path(f"/{default_prim_name}"), top_used)

    # Author stage-level Z-up / meters metadata & CAD shading cleanly via Usd.Stage
    stage = Usd.Stage.Open(dst_layer)
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    stage.SetDefaultPrim(stage.GetPrimAtPath(f"/{default_prim_name}"))
    for prim in stage.Traverse():
        if prim.IsA(UsdGeom.Mesh):
            UsdGeom.Mesh(prim).CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)

    dst_layer.Export(str(out_usd))
    existing = Sdf.Layer.Find(str(out_usd))
    if existing is not None:
        existing.Reload(force=True)


def export_addition_to_instance(add_obj, target_obj) -> str:
    """Export an unsynced Blender object (or subtree) as a per-instance USD addition
    under target_obj's local frame, and reference it in layers/overrides.usda."""
    target_usd_path = get_tracked_usd_path(target_obj) if target_obj is not None else None
    inst_folder = instance_folder_key(target_usd_path)
    part_name = sanitize_usd_identifier(add_obj.name)

    if target_usd_path:
        rel_mat = target_obj.matrix_world.inverted() @ add_obj.matrix_world
        additions_parent = f"{target_usd_path}/Additions"
    else:
        rel_mat = add_obj.matrix_world.copy()
        additions_parent = "/World/UserAdditions"

    out_usd = ADDITIONS_DIR / inst_folder / f"{part_name}.usda"
    rel_ref = f"./additions/{inst_folder}/{part_name}.usda"

    # Detach add_obj to origin temporarily so export has ZERO parent/world pollution
    orig_parent = add_obj.parent
    orig_world = add_obj.matrix_world.copy()
    orig_pi = add_obj.matrix_parent_inverse.copy()

    with tempfile.TemporaryDirectory(prefix="waferfab_add_") as td:
        tmp_usd = Path(td) / f"{part_name}.usda"
        try:
            add_obj.parent = None
            add_obj.matrix_parent_inverse = Matrix.Identity(4)
            add_obj.matrix_world = Matrix.Identity(4)
            bpy.context.view_layer.update()

            _select_subtree(add_obj, include_usd_children=False)
            has_lights = any(o.type == "LIGHT" for o in bpy.context.selected_objects)
            has_cams = any(o.type == "CAMERA" for o in bpy.context.selected_objects)
            bpy.ops.wm.usd_export(
                filepath=str(tmp_usd),
                selected_objects_only=True,
                root_prim_path="/Addition",
                export_materials=True,
                generate_preview_surface=True,
                relative_paths=True,
                merge_parent_xform=True,
                convert_world_material=False,
                export_custom_properties=False,
                export_lights=has_lights,
                export_cameras=has_cams,
            )
            _normalize_exported_stage(
                tmp_usd=tmp_usd,
                out_usd=out_usd,
                default_prim_name="Addition",
                unwrap_single_root=False,
                clean_numeric_suffixes=False,
            )
        finally:
            add_obj.parent = orig_parent
            add_obj.matrix_parent_inverse = orig_pi
            add_obj.matrix_world = orig_world
            bpy.context.view_layer.update()

    # Author non-destructive reference + instance-local transform into layers/overrides.usda
    stage = open_or_create_overrides_stage()
    ensure_override_ancestors(stage, f"{additions_parent}/{part_name}")
    UsdGeom.Xform.Define(stage, additions_parent)
    part_xf = UsdGeom.Xform.Define(stage, f"{additions_parent}/{part_name}")
    restore_over_ancestors(stage, f"{additions_parent}/{part_name}")
    part_prim = part_xf.GetPrim()
    part_prim.GetReferences().ClearReferences()
    part_prim.GetReferences().AddReference(rel_ref)
    author_xform_ops(part_prim, rel_mat)
    stage.GetRootLayer().Save()

    return f"{additions_parent}/{part_name}"


def reexport_existing_addition(obj) -> bool:
    """If an existing USD addition object's geometry was edited in Blender, update its .usda file."""
    prim_path = get_tracked_usd_path(obj)
    if not is_addition_prim_path(prim_path):
        return False

    # Find the addition root prim (child directly under /Additions or /UserAdditions)
    cur = obj
    while cur.parent is not None:
        pp = get_tracked_usd_path(cur.parent) or ""
        if pp.endswith("/Additions") or pp == "/World/UserAdditions":
            break
        cur = cur.parent

    add_root_path = get_tracked_usd_path(cur)
    if not add_root_path:
        return False

    stage = open_or_create_overrides_stage()
    prim = stage.GetPrimAtPath(add_root_path)
    if not prim:
        return False

    # Resolve referenced addition .usda file
    ref_list = prim.GetMetadata("references")
    if not ref_list:
        return False
    refs = list(ref_list.GetAddedOrExplicitItems())
    if not refs:
        return False
    out_usd = (LAYERS_DIR / refs[0].assetPath).resolve()

    orig_parent = cur.parent
    orig_world = cur.matrix_world.copy()
    orig_pi = cur.matrix_parent_inverse.copy()

    with tempfile.TemporaryDirectory(prefix="waferfab_readd_") as td:
        tmp_usd = Path(td) / out_usd.name
        try:
            cur.parent = None
            cur.matrix_parent_inverse = Matrix.Identity(4)
            cur.matrix_world = Matrix.Identity(4)
            bpy.context.view_layer.update()

            _select_subtree(cur, include_usd_children=True)
            bpy.ops.wm.usd_export(
                filepath=str(tmp_usd),
                selected_objects_only=True,
                root_prim_path="/Addition",
                export_materials=True,
                generate_preview_surface=True,
                relative_paths=True,
                merge_parent_xform=True,
                convert_world_material=False,
                export_custom_properties=False,
                export_lights=False,
                export_cameras=False,
            )
            _normalize_exported_stage(
                tmp_usd=tmp_usd,
                out_usd=out_usd,
                default_prim_name="Addition",
                unwrap_single_root=True,
                clean_numeric_suffixes=True,
            )
        finally:
            cur.parent = orig_parent
            cur.matrix_parent_inverse = orig_pi
            cur.matrix_world = orig_world
            bpy.context.view_layer.update()

    # Also update transform in overrides.usda
    write_transform_and_vis_override(
        stage,
        add_root_path,
        rel_mat=get_parent_relative_matrix(cur),
        hidden=bool(cur.hide_viewport),
    )
    stage.GetRootLayer().Save()
    return True


def export_shared_equipment_asset(root_obj) -> Path:
    """Cleanly export an edited equipment root (including any new child additions!)
    back to assets/<tool>.usda without ancestor nesting or numeric suffix bloat."""
    asset_type = infer_asset_type(root_obj.name)
    if not asset_type:
        raise ValueError(f"Cannot infer shared asset for '{root_obj.name}'")

    out_path = ASSETS_DIR / f"{asset_type}.usda"

    orig_parent = root_obj.parent
    orig_world = root_obj.matrix_world.copy()
    orig_pi = root_obj.matrix_parent_inverse.copy()

    with tempfile.TemporaryDirectory(prefix="waferfab_asset_") as td:
        tmp_usd = Path(td) / f"{asset_type}.usda"
        try:
            root_obj.parent = None
            root_obj.matrix_parent_inverse = Matrix.Identity(4)
            root_obj.matrix_world = Matrix.Identity(4)
            bpy.context.view_layer.update()

            _select_subtree(root_obj, include_usd_children=True)
            bpy.ops.wm.usd_export(
                filepath=str(tmp_usd),
                selected_objects_only=True,
                root_prim_path="/Asset",
                export_materials=True,
                generate_preview_surface=True,
                relative_paths=True,
                merge_parent_xform=True,
                convert_world_material=False,
                export_custom_properties=False,
                export_lights=False,
                export_cameras=False,
            )
            _normalize_exported_stage(
                tmp_usd=tmp_usd,
                out_usd=out_path,
                default_prim_name="Asset",
                unwrap_single_root=True,
                clean_numeric_suffixes=True,
            )
        finally:
            root_obj.parent = orig_parent
            root_obj.matrix_parent_inverse = orig_pi
            root_obj.matrix_world = orig_world
            bpy.context.view_layer.update()

    return out_path


# ---------------------------------------------------------------------------
# Reload USD -> Blender (Preserving View AND Unsynced Additions!)
# ---------------------------------------------------------------------------

def post_import_polish():
    for mesh in bpy.data.meshes:
        if hasattr(mesh, "polygons") and len(mesh.polygons) > 0:
            mesh.polygons.foreach_set("use_smooth", [False] * len(mesh.polygons))
            mesh.update()

    for mat in bpy.data.materials:
        if "YellowRoomGlass" in mat.name and mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type == "BSDF_PRINCIPLED":
                    node.inputs["Alpha"].default_value = 0.28

    for obj in bpy.data.objects:
        if obj.type == "LIGHT":
            if obj.data.type == "AREA":
                obj.data.energy = 115.0 if any(t in obj.name for t in ("00", "01", "02")) else 145.0
            elif obj.data.type == "SUN":
                obj.hide_viewport = True


def _tag_imported_usd_objects(col) -> None:
    """Tag every object imported into WaferFab_USD with its exact verified USD prim path
    and its initial local transform so edits can be detected reliably."""
    stage = Usd.Stage.Open(str(MASTER_USD))
    for obj in col.all_objects:
        cand = reconstruct_usd_path(obj)
        prim = stage.GetPrimAtPath(cand)
        if not prim.IsValid():
            # Fallback: try stripping trailing numeric Blender suffix on parent chain more loosely
            segs = [sanitize_usd_identifier(s, strip_blender_suffix=True) for s in cand.strip("/").split("/")]
            alt = "/" + "/".join(segs)
            if stage.GetPrimAtPath(alt).IsValid():
                cand = alt
        obj["waferfab_usd_path"] = cand
        rel_mat = get_parent_relative_matrix(obj)
        obj["waferfab_usd_init_mat"] = [float(v) for row in rel_mat for v in row]
        obj["waferfab_usd_init_hide"] = bool(obj.hide_viewport)


def _get_or_create_drafts_collection():
    col = bpy.data.collections.get(DRAFTS_COLLECTION)
    if col is None:
        col = bpy.data.collections.new(DRAFTS_COLLECTION)
        bpy.context.scene.collection.children.link(col)
    return col


def _move_subtree_to_collection(root_obj, target_col):
    def walk(o):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        if o.name not in target_col.objects:
            target_col.objects.link(o)
        for ch in o.children:
            if not is_usd_tracked(ch):
                walk(ch)

    walk(root_obj)


def reload_usd_scene(context=None):
    """Hot-reload fab_master.usda into WaferFab_USD while:
      1. Keeping camera & walk viewport position untouched
      2. Rescuing any unsynced Blender additions (even if parented to a USD instance!)
      3. Avoiding collection leaks
    """
    global _last_mtime, _syncing_now
    if _syncing_now:
        return
    _syncing_now = True

    try:
        scene = bpy.context.scene
        active_usd_path = get_tracked_usd_path(bpy.context.view_layer.objects.active)

        # 1. Rescue any unsynced user-created objects (no waferfab_usd_path)
        rescued = []  # list of (obj, parent_usd_path, world_mat)
        for obj in list(bpy.data.objects):
            if is_usd_tracked(obj):
                continue
            # Only handle subtree roots of unsynced objects
            if obj.parent is not None and not is_usd_tracked(obj.parent):
                continue
            parent_path = get_tracked_usd_path(obj.parent) if obj.parent is not None else None
            world_mat = obj.matrix_world.copy()
            rescued.append((obj, parent_path, world_mat))

        if rescued:
            drafts_col = _get_or_create_drafts_collection()
            for obj, _pp, world_mat in rescued:
                obj.parent = None
                obj.matrix_parent_inverse = Matrix.Identity(4)
                obj.matrix_world = world_mat
                _move_subtree_to_collection(obj, drafts_col)

        # 2. Remove ONLY WaferFab_USD objects and collection
        old_col = bpy.data.collections.get(USD_COLLECTION)
        if old_col is not None:
            for obj in list(old_col.all_objects):
                bpy.data.objects.remove(obj, do_unlink=True)
            for sc in bpy.data.scenes:
                if old_col.name in sc.collection.children:
                    sc.collection.children.unlink(old_col)
            bpy.ops.outliner.orphans_purge(do_recursive=True)

        # 3. Create fresh WaferFab_USD collection & make active for import
        col = bpy.data.collections.new(USD_COLLECTION)
        scene.collection.children.link(col)
        layer_col = bpy.context.view_layer.layer_collection.children.get(USD_COLLECTION)
        if layer_col is not None:
            bpy.context.view_layer.active_layer_collection = layer_col

        import_kwargs = dict(
            filepath=str(MASTER_USD),
            import_cameras=True,
            import_lights=True,
            import_materials=True,
            import_usd_preview=True,
            support_scene_instancing=True,
            set_material_blend=True,
            merge_parent_xform=True,
        )
        win = bpy.context.window or (
            bpy.context.window_manager.windows[0] if bpy.context.window_manager.windows else None
        )
        if win is not None:
            with bpy.context.temp_override(window=win, screen=win.screen):
                bpy.ops.wm.usd_import(**import_kwargs)
        else:
            bpy.ops.wm.usd_import(**import_kwargs)

        bpy.context.view_layer.update()
        post_import_polish()
        bpy.context.view_layer.update()
        _tag_imported_usd_objects(col)

        # 4. Re-attach rescued unsynced additions onto their reloaded parent instances
        path_to_obj = {
            get_tracked_usd_path(o): o for o in col.all_objects if is_usd_tracked(o)
        }
        for obj, parent_path, world_mat in rescued:
            if obj.name not in bpy.data.objects:
                continue
            new_parent = path_to_obj.get(parent_path) if parent_path else None
            _reparent_keep_world(obj, new_parent, world_mat)

        # 5. Restore active object selection if it still exists
        if active_usd_path and active_usd_path in path_to_obj:
            restored = path_to_obj[active_usd_path]
            bpy.context.view_layer.objects.active = restored
            restored.select_set(True)

        # Restore scene camera reference if needed
        if scene.camera is None:
            for o in col.all_objects:
                if o.type == "CAMERA" and "MainAisleCam" in o.name:
                    scene.camera = o
                    break

        _last_mtime = get_usd_tree_mtime()
        scene["waferfab_usd_loaded_mtime"] = float(_last_mtime)
    finally:
        _syncing_now = False


# ---------------------------------------------------------------------------
# Pending Change Detection & Unified Sync Engine
# ---------------------------------------------------------------------------

def scan_pending_changes() -> dict:
    """Fast scan of Blender objects for unsynced transforms, visibility, and new additions."""
    moved = []       # list of tracked USD objects with changed transform or visibility
    additions = []   # list of (unsynced_root_obj, target_usd_obj_or_None)

    for obj in bpy.data.objects:
        if is_usd_tracked(obj):
            init_mat = obj.get("waferfab_usd_init_mat")
            rel_mat = get_parent_relative_matrix(obj)
            tf_dirty = matrix_changed(rel_mat, init_mat)
            vis_dirty = (
                not bool(obj.get("waferfab_cutaway_hidden", False))
                and bool(obj.hide_viewport) != bool(obj.get("waferfab_usd_init_hide", False))
            )
            if tf_dirty or vis_dirty:
                moved.append((obj, tf_dirty, vis_dirty))
        else:
            # Only top-level unsynced roots
            if obj.parent is None or is_usd_tracked(obj.parent):
                target = find_instance_target(obj.parent) if obj.parent is not None else None
                additions.append((obj, target))

    return {"moved": moved, "additions": additions}


def _remove_unsynced_subtree(root_obj):
    to_del = []

    def walk(o):
        if is_usd_tracked(o):
            return
        for ch in list(o.children):
            walk(ch)
        to_del.append(o)

    walk(root_obj)
    for o in to_del:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)


def sync_all_pending_to_usd(reload_after: bool = True) -> tuple[int, int, int]:
    """Push all pending instance transforms/hides, mesh edits, and new additions into USD.
    Returns (num_transforms, num_additions, num_mesh_edits)."""
    global _last_mtime

    pending = scan_pending_changes()
    moved = pending["moved"]
    additions = pending["additions"]

    n_tf = 0
    n_add = 0
    n_mesh = 0

    if moved:
        stage = open_or_create_overrides_stage()
        for obj, tf_dirty, vis_dirty in moved:
            prim_path = get_tracked_usd_path(obj)
            if not prim_path:
                continue
            write_transform_and_vis_override(
                stage,
                prim_path,
                rel_mat=get_parent_relative_matrix(obj) if tf_dirty else None,
                hidden=bool(obj.hide_viewport) if vis_dirty else None,
            )
            obj["waferfab_usd_init_mat"] = [
                float(v) for row in get_parent_relative_matrix(obj) for v in row
            ]
            obj["waferfab_usd_init_hide"] = bool(obj.hide_viewport)
            n_tf += 1
        stage.GetRootLayer().Save()

    for add_obj, target_obj in additions:
        export_addition_to_instance(add_obj, target_obj)
        _remove_unsynced_subtree(add_obj)
        n_add += 1

    # Check if any existing USD meshes in selection or scene had vertex edits
    master_stage = Usd.Stage.Open(str(MASTER_USD))
    edited_meshes = [
        o for o in bpy.data.objects
        if is_usd_tracked(o) and o.type == "MESH" and mesh_differs_from_usd(o, master_stage)
    ]
    if edited_meshes:
        ov_stage = open_or_create_overrides_stage()
        for obj in edited_meshes:
            p = get_tracked_usd_path(obj)
            if is_addition_prim_path(p):
                if reexport_existing_addition(obj):
                    n_mesh += 1
            else:
                if write_mesh_geometry_override(ov_stage, p, obj):
                    n_mesh += 1
        ov_stage.GetRootLayer().Save()

    _last_mtime = get_usd_tree_mtime()

    if reload_after and (n_add > 0 or n_mesh > 0):
        reload_usd_scene()

    return n_tf, n_add, n_mesh


# ---------------------------------------------------------------------------
# Blender Operators
# ---------------------------------------------------------------------------

class WAFERFAB_OT_ReloadUSD(bpy.types.Operator):
    bl_idname = "waferfab.reload_usd"
    bl_label = "Reload from USD"
    bl_description = "Hot-reload fab_master.usda while preserving camera view and unsynced draft parts"

    def execute(self, context):
        reload_usd_scene(context)
        self.report({"INFO"}, "Reloaded Wafer Fab from USD (unsynced drafts preserved)")
        return {"FINISHED"}


class WAFERFAB_OT_AddPartToInstance(bpy.types.Operator):
    bl_idname = "waferfab.add_part_to_instance"
    bl_label = "Add Part to Selected Instance"
    bl_description = (
        "Spawn a new editable part attached to the selected USD instance "
        "(only affects this instance when synced)"
    )

    def execute(self, context):
        active = context.active_object
        target = find_instance_target(active) if active else None

        drafts_col = _get_or_create_drafts_collection()

        # Place new part cleanly near the target instance's front-top or at 3D cursor
        if target is not None:
            # Compute local offset slightly forward (+X) at accessible waist height
            world_pos = target.matrix_world @ Vector((1.5, 0.0, 1.0))
            base_label = f"{strip_blender_num_suffix(target.name)}_Add"
        else:
            world_pos = context.scene.cursor.location.copy()
            if world_pos.length < 1e-4:
                world_pos = Vector((0.0, -10.0, 0.5))
            base_label = "Fab_Addition"

        mesh = bpy.data.meshes.new(f"{base_label}_Mesh")
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.6)
        bm.to_mesh(mesh)
        bm.free()

        # Distinct highlight material so user sees newly added draft parts immediately
        mat = bpy.data.materials.get("WaferFab_NewAdditionMat")
        if mat is None:
            mat = bpy.data.materials.new("WaferFab_NewAdditionMat")
            if mat.node_tree is None:
                mat.use_nodes = True
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.95, 0.42, 0.12, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.35
        mesh.materials.append(mat)

        new_obj = bpy.data.objects.new(base_label, mesh)
        drafts_col.objects.link(new_obj)
        world_mat = Matrix.Translation(world_pos)
        _reparent_keep_world(new_obj, target, world_mat)

        bpy.ops.object.select_all(action="DESELECT")
        new_obj.select_set(True)
        context.view_layer.objects.active = new_obj

        if target is not None:
            self.report(
                {"INFO"},
                f"Added '{new_obj.name}' onto {get_tracked_usd_path(target)} — position/edit it, then Sync or Ctrl+S",
            )
        else:
            self.report(
                {"INFO"},
                f"Added standalone '{new_obj.name}' (/World/UserAdditions) — position/edit it, then Sync or Ctrl+S",
            )
        return {"FINISHED"}


class WAFERFAB_OT_SyncSelectionToInstance(bpy.types.Operator):
    bl_idname = "waferfab.sync_selection_instance"
    bl_label = "Sync Selection -> This Instance Only"
    bl_description = (
        "Sync selected instance transform/hide/mesh edits AND any new object(s) "
        "(parented to it, or selected together with the target instance active) to layers/overrides.usda"
    )

    def execute(self, context):
        global _last_mtime
        sel = list(context.selected_objects)
        active = context.active_object
        if not sel and active is not None:
            sel = [active]
        if not sel:
            self.report({"WARNING"}, "Select an instance or newly added object(s) first")
            return {"CANCELLED"}

        unsynced_sel = [o for o in sel if not is_usd_tracked(o)]
        tracked_sel = [o for o in sel if is_usd_tracked(o)]

        # Determine target USD instance if user selected new object(s) + shift-clicked a target instance
        explicit_target = find_instance_target(active) if is_usd_tracked(active) else None
        if explicit_target is None and tracked_sel:
            explicit_target = find_instance_target(tracked_sel[-1])

        n_add = 0
        n_tf = 0
        n_mesh = 0
        synced_paths = []

        # 1. Sync any newly added objects (either selected directly OR children of selected instance)
        candidate_additions = []
        seen_ids = set()

        for u in unsynced_sel:
            # Climb to root of unsynced subtree
            root_u = u
            while root_u.parent is not None and not is_usd_tracked(root_u.parent):
                root_u = root_u.parent
            if id(root_u) in seen_ids:
                continue
            seen_ids.add(id(root_u))
            target = find_instance_target(root_u.parent) if root_u.parent is not None else explicit_target
            candidate_additions.append((root_u, target))

        # Also pick up any unsynced children already parented under a selected USD instance!
        for t in tracked_sel:
            inst_root = find_instance_target(t) or t
            for ch in list(inst_root.children_recursive):
                if not is_usd_tracked(ch) and (ch.parent is None or is_usd_tracked(ch.parent)):
                    if id(ch) not in seen_ids:
                        seen_ids.add(id(ch))
                        candidate_additions.append((ch, inst_root))

        for add_obj, target_obj in candidate_additions:
            p = export_addition_to_instance(add_obj, target_obj)
            _remove_unsynced_subtree(add_obj)
            synced_paths.append(p)
            n_add += 1

        # 2. Sync transform / visibility / single-instance mesh edits for tracked selected prims
        if tracked_sel:
            ov_stage = open_or_create_overrides_stage()
            master_stage = Usd.Stage.Open(str(MASTER_USD))
            touched_roots = set()
            for obj in tracked_sel:
                # Prefer equipment root if the equipment root itself moved; otherwise exact prim
                inst_root = find_instance_target(obj) or obj
                targets_to_check = [inst_root]
                if obj is not inst_root:
                    targets_to_check.append(obj)

                for cand in targets_to_check:
                    p = get_tracked_usd_path(cand)
                    if not p or p in touched_roots:
                        continue
                    rel_mat = get_parent_relative_matrix(cand)
                    tf_dirty = matrix_changed(rel_mat, cand.get("waferfab_usd_init_mat"))
                    vis_dirty = bool(cand.hide_viewport) != bool(cand.get("waferfab_usd_init_hide", False))
                    # Always write if user explicitly clicked sync on the root instance
                    if tf_dirty or vis_dirty or (cand is inst_root and not unsynced_sel):
                        write_transform_and_vis_override(
                            ov_stage,
                            p,
                            rel_mat=rel_mat,
                            hidden=bool(cand.hide_viewport),
                        )
                        cand["waferfab_usd_init_mat"] = [float(v) for row in rel_mat for v in row]
                        cand["waferfab_usd_init_hide"] = bool(cand.hide_viewport)
                        touched_roots.add(p)
                        synced_paths.append(p)
                        n_tf += 1

                    if cand.type == "MESH" and mesh_differs_from_usd(cand, master_stage):
                        if is_addition_prim_path(p):
                            if reexport_existing_addition(cand):
                                n_mesh += 1
                        else:
                            if write_mesh_geometry_override(ov_stage, p, cand):
                                n_mesh += 1

            ov_stage.GetRootLayer().Save()

        _last_mtime = get_usd_tree_mtime()
        if n_add > 0 or n_mesh > 0:
            reload_usd_scene(context)

        summary = ", ".join(synced_paths[:2]) + (" ..." if len(synced_paths) > 2 else "")
        self.report(
            {"INFO"},
            f"Synced to USD ({n_add} addition(s), {n_tf} transform(s), {n_mesh} mesh edit(s)): {summary}",
        )
        return {"FINISHED"}


class WAFERFAB_OT_SyncAllPending(bpy.types.Operator):
    bl_idname = "waferfab.sync_all_pending"
    bl_label = "Sync All Pending Changes -> USD"
    bl_description = "Push every moved instance, hide override, mesh edit, and new addition into USD"

    def execute(self, context):
        n_tf, n_add, n_mesh = sync_all_pending_to_usd(reload_after=True)
        if n_tf == 0 and n_add == 0 and n_mesh == 0:
            self.report({"INFO"}, "Already in sync with USD")
        else:
            self.report(
                {"INFO"},
                f"Synced all to USD: {n_add} addition(s), {n_tf} transform/hide(s), {n_mesh} mesh edit(s)",
            )
        return {"FINISHED"}


class WAFERFAB_OT_PushAssetUSD(bpy.types.Operator):
    bl_idname = "waferfab.push_asset_usd"
    bl_label = "Push to Shared Asset (All Bays)"
    bl_description = (
        "Cleanly export this equipment tool (including any new child parts) back to "
        "assets/<tool>.usda so EVERY bay referencing it updates"
    )

    def execute(self, context):
        global _last_mtime
        obj = context.active_object
        if obj is None:
            self.report({"WARNING"}, "Select a piece of equipment first")
            return {"CANCELLED"}
        root = find_equipment_root(find_instance_target(obj) or obj)
        asset_type = infer_asset_type(root.name)
        if not asset_type:
            self.report({"WARNING"}, f"'{root.name}' is not a shared equipment asset")
            return {"CANCELLED"}

        out_path = export_shared_equipment_asset(root)

        # Remove any now-promoted unsynced children under root so they don't duplicate
        for ch in list(root.children_recursive):
            if not is_usd_tracked(ch):
                _remove_unsynced_subtree(ch)

        _last_mtime = get_usd_tree_mtime()
        reload_usd_scene(context)
        self.report({"INFO"}, f"Updated shared asset {out_path.name} and synced all matching bays")
        return {"FINISHED"}


class WAFERFAB_OT_RevertInstanceOverrides(bpy.types.Operator):
    bl_idname = "waferfab.revert_instance"
    bl_label = "Revert Selected Instance Overrides"
    bl_description = "Remove per-instance overrides and additions for this instance from layers/overrides.usda"

    def execute(self, context):
        global _last_mtime
        obj = context.active_object
        target = find_instance_target(obj) if obj else None
        if target is None:
            self.report({"WARNING"}, "Select a USD instance to revert")
            return {"CANCELLED"}

        prim_path = get_tracked_usd_path(target)
        stage = open_or_create_overrides_stage()
        layer = stage.GetRootLayer()
        spec = layer.GetPrimAtPath(prim_path)
        removed = False
        if spec is not None:
            parent_spec = spec.nameParent
            if parent_spec is not None and spec.name in parent_spec.nameChildren:
                del parent_spec.nameChildren[spec.name]
                removed = True
        layer.Save()

        inst_dir = ADDITIONS_DIR / instance_folder_key(prim_path)
        if inst_dir.exists():
            shutil.rmtree(inst_dir)
            removed = True

        _last_mtime = get_usd_tree_mtime()
        reload_usd_scene(context)
        if removed:
            self.report({"INFO"}, f"Reverted overrides & additions for {prim_path}")
        else:
            self.report({"INFO"}, f"No overrides found for {prim_path}")
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Traversal & Walkthrough Navigation Helpers / Operators
# ---------------------------------------------------------------------------

ZONE_VIEWPOINTS = {
    "main_aisle": ("Main Aisle", (0.0, -19.2, 1.72), (0.0, 5.0, 1.72), 2.5),
    "litho": ("Zone 1: Litho", (0.8, -13.2, 1.72), (-4.65, -13.2, 1.60), 3.0),
    "etch_dep": ("Zone 2: Etch/Dep", (0.0, -4.8, 1.72), (0.0, 4.0, 1.72), 3.0),
    "cmp_clean": ("Zone 3: CMP/Clean", (0.0, 6.2, 1.72), (0.0, 13.0, 1.72), 3.0),
    "metrology": ("Zone 4: Metrology", (-0.4, 14.2, 1.72), (2.2, 17.6, 1.72), 3.0),
    "oht_rail": ("OHT Monorail", (0.0, -16.5, 3.20), (0.0, 10.0, 3.55), 3.0),
    "overview": ("Overview", (-20.0, -30.0, 22.0), (0.0, 0.0, 1.0), 36.0),
}

_addon_keymaps = []


def _get_view3d_area_and_window_region(context):
    area = context.area if (context.area and context.area.type == "VIEW_3D") else None
    if area is None and context.screen:
        for a in context.screen.areas:
            if a.type == "VIEW_3D":
                area = a
                break
    if area is None:
        return None, None
    win_region = next((r for r in area.regions if r.type == "WINDOW"), None)
    return area, win_region


def _get_viewport_eye(rv3d) -> Vector:
    return rv3d.view_location + (rv3d.view_rotation @ Vector((0.0, 0.0, rv3d.view_distance)))


def _set_viewport_eye_look_at(area, rv3d, eye_xyz, target_xyz, orbit_dist: float = 2.5):
    eye = Vector(eye_xyz)
    target = Vector(target_xyz)
    diff = target - eye
    if diff.length < 1e-4:
        diff = Vector((0.0, 1.0, 0.0))
    forward = diff.normalized()
    dist = min(max(float(orbit_dist), 0.5), diff.length)
    rv3d.view_perspective = "PERSP"
    rv3d.view_rotation = forward.to_track_quat("-Z", "Y")
    rv3d.view_distance = dist
    rv3d.view_location = eye + forward * dist
    if area is not None:
        area.tag_redraw()


class WAFERFAB_OT_WalkMode(bpy.types.Operator):
    bl_idname = "waferfab.walk_mode"
    bl_label = "Walk / Fly (WASD)"
    bl_description = (
        "Traverse the wafer fab with WASD + mouse-look "
        "(E/Q up/down, Shift sprint, Scroll speed, Tab toggle gravity, Left-click stop)"
    )

    gravity: bpy.props.BoolProperty(
        name="Walk on Floor (Gravity)",
        description="Lock feet to the cleanroom floor at 1.7m eye height (Space teleports, V jumps)",
        default=False,
    )

    def execute(self, context):
        area, win_region = _get_view3d_area_and_window_region(context)
        if area is None or win_region is None:
            self.report({"WARNING"}, "No 3D Viewport found")
            return {"CANCELLED"}

        rv3d = area.spaces.active.region_3d
        walk_nav = context.preferences.inputs.walk_navigation
        walk_nav.use_gravity = bool(self.gravity)
        walk_nav.view_height = 1.7

        # Ensure perspective mode (camera lock or ortho can block free traversal)
        if rv3d.view_perspective != "PERSP":
            rv3d.view_perspective = "PERSP"

        # If entering floor-walk mode from outside/above the fab, drop cleanly into the aisle
        if self.gravity:
            eye = _get_viewport_eye(rv3d)
            if abs(eye.x) > 10.2 or abs(eye.y) > 20.2 or eye.z > 4.2 or eye.z < 0.2:
                _set_viewport_eye_look_at(area, rv3d, (0.0, -14.0, 1.72), (0.0, 4.0, 1.72), 2.5)

        # Center cursor inside the 3D viewport so mouse-look starts dead-level
        if context.window is not None:
            cx = win_region.x + win_region.width // 2
            cy = win_region.y + win_region.height // 2
            context.window.cursor_warp(cx, cy)

        with context.temp_override(window=context.window, area=area, region=win_region):
            bpy.ops.view3d.walk("INVOKE_DEFAULT")
        return {"FINISHED"}


class WAFERFAB_OT_TeleportZone(bpy.types.Operator):
    bl_idname = "waferfab.teleport_zone"
    bl_label = "Jump to Zone"
    bl_description = "Instantly move the 3D viewport camera into this wafer fab zone"

    zone: bpy.props.StringProperty(default="main_aisle")

    def execute(self, context):
        if self.zone not in ZONE_VIEWPOINTS:
            self.report({"WARNING"}, f"Unknown zone: {self.zone}")
            return {"CANCELLED"}
        area, _ = _get_view3d_area_and_window_region(context)
        if area is None:
            self.report({"WARNING"}, "No 3D Viewport found")
            return {"CANCELLED"}
        label, eye, target, dist = ZONE_VIEWPOINTS[self.zone]
        _set_viewport_eye_look_at(area, area.spaces.active.region_3d, eye, target, dist)
        self.report({"INFO"}, f"Moved to {label}")
        return {"FINISHED"}


class WAFERFAB_OT_WalkToSelected(bpy.types.Operator):
    bl_idname = "waferfab.walk_to_selected"
    bl_label = "Step Up to Selected Tool"
    bl_description = "Teleport to eye-level right in front of the selected tool or object"

    def execute(self, context):
        obj = context.active_object
        if obj is None:
            self.report({"WARNING"}, "Click any tool or object first")
            return {"CANCELLED"}
        area, _ = _get_view3d_area_and_window_region(context)
        if area is None:
            self.report({"WARNING"}, "No 3D Viewport found")
            return {"CANCELLED"}

        target_obj = find_instance_target(obj) or obj
        pos = target_obj.matrix_world.translation.copy()
        # Stand in the aisle side facing the tool (+X in local tool coords is EFEM front)
        local_front = (target_obj.matrix_world.to_3x3() @ Vector((1.0, 0.0, 0.0))).normalized()
        if abs(pos.x) > 1.8:
            # Equipment bay: stand in the central spine facing the bay
            eye = Vector((0.0 if abs(pos.x) > 3.0 else pos.x + local_front.x * 3.2, pos.y, 1.72))
        else:
            eye = Vector((pos.x, pos.y - 3.2, max(1.72, pos.z + 0.3)))
        look_target = Vector((pos.x, pos.y, max(1.35, pos.z + 1.1)))
        _set_viewport_eye_look_at(area, area.spaces.active.region_3d, eye, look_target, 2.8)
        self.report({"INFO"}, f"Stepped up to {target_obj.name}")
        return {"FINISHED"}


class WAFERFAB_OT_ToggleCutaway(bpy.types.Operator):
    bl_idname = "waferfab.toggle_cutaway"
    bl_label = "Toggle Ceiling / Cutaway"
    bl_description = "Temporarily hide/show ceiling FFU grid & side walls for bird's-eye inspection (viewport only)"

    def execute(self, context):
        scene = context.scene
        new_state = not bool(scene.get("waferfab_cutaway_on", False))
        scene["waferfab_cutaway_on"] = new_state

        cutaway_names = ("CeilingFFUGrid", "Wall_Left", "Wall_Right")
        toggled = 0
        for obj in bpy.data.objects:
            base = strip_blender_num_suffix(obj.name)
            if base in cutaway_names or base.startswith("CeilingStrip_"):
                obj["waferfab_cutaway_hidden"] = new_state
                obj.hide_viewport = new_state
                toggled += 1
        self.report({"INFO"}, f"Cutaway {'ON (ceiling hidden)' if new_state else 'OFF (ceiling visible)'} ({toggled} items)")
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Sidebar Panel (N -> 'Wafer Fab')
# ---------------------------------------------------------------------------

class WAFERFAB_PT_Panel(bpy.types.Panel):
    bl_label = "Wafer Fab USD Sync"
    bl_idname = "WAFERFAB_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Wafer Fab"

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        walk_nav = context.preferences.inputs.walk_navigation

        # 1. Traversal & Navigation
        nav = layout.box()
        nav.label(text="Traverse Fab (WASD + Mouse)", icon="VIEW3D")
        row = nav.row(align=True)
        op_walk = row.operator("waferfab.walk_mode", text="Walk Floor", icon="ARMATURE_DATA")
        op_walk.gravity = True
        op_fly = row.operator("waferfab.walk_mode", text="Free Fly", icon="ORIENTATION_VIEW")
        op_fly.gravity = False
        nav.prop(walk_nav, "walk_speed", text="Speed (m/s)")
        nav.label(text="F5 Fly | Shift+F5 Walk | WASD + E/Q")
        nav.label(text="Tab gravity | Space teleport | LMB stop")

        nav.separator(factor=0.5)
        nav.label(text="Jump to Zone", icon="BOOKMARKS")
        grid = nav.grid_flow(row_major=True, columns=2, even_columns=True, align=True)
        for zkey, (zlabel, _, _, _) in ZONE_VIEWPOINTS.items():
            op = grid.operator("waferfab.teleport_zone", text=zlabel)
            op.zone = zkey

        row2 = nav.row(align=True)
        row2.operator("waferfab.walk_to_selected", text="Step to Tool", icon="ZOOM_SELECTED")
        cut_on = bool(scene.get("waferfab_cutaway_on", False))
        row2.operator(
            "waferfab.toggle_cutaway",
            text="Show Ceiling" if cut_on else "Cutaway Top",
            icon="HIDE_OFF" if cut_on else "HIDE_ON",
        )

        # 2. Live Sync Status & Toggles
        sync_box = layout.box()
        sync_box.label(text="Live Sync", icon="FILE_REFRESH")
        sync_box.prop(scene, "waferfab_auto_sync", text="Auto-Reload on USD Change")
        sync_box.prop(scene, "waferfab_auto_push_on_save", text="Auto-Sync Edits on Ctrl+S")

        pending = scan_pending_changes()
        n_mv = len(pending["moved"])
        n_ad = len(pending["additions"])
        if n_mv or n_ad:
            sync_box.label(text=f"Pending: {n_ad} addition(s), {n_mv} moved/hidden", icon="ERROR")
            sync_box.operator("waferfab.sync_all_pending", icon="EXPORT")
        else:
            sync_box.label(text="Status: In sync with USD", icon="CHECKMARK")
        sync_box.operator("waferfab.reload_usd", icon="FILE_REFRESH")

        # 3. Instance-Targeted Editing & Additions
        inst = layout.box()
        inst.label(text="Instance-Targeted Edits", icon="OBJECT_DATA")
        obj = context.active_object
        if obj is not None:
            if is_usd_tracked(obj):
                target = find_instance_target(obj) or obj
                t_path = get_tracked_usd_path(target)
                e_path = get_tracked_usd_path(obj)
                inst.label(text=f"Instance: {t_path}")
                if e_path != t_path:
                    inst.label(text=f"Part: {e_path.split('/')[-1]}")
                asset_type = infer_asset_type(target.name)
                if asset_type:
                    inst.label(text=f"Shared asset: assets/{asset_type}.usda")
            else:
                parent_target = find_instance_target(obj.parent) if obj.parent else None
                inst.label(text=f"Unsynced Addition: {obj.name}", icon="PLUS")
                if parent_target:
                    inst.label(text=f"Target: {get_tracked_usd_path(parent_target)}")
                else:
                    inst.label(text="Target: /World/UserAdditions")
                    inst.label(text="(Shift-click a tool to attach to it)")
        else:
            inst.label(text="Click any tool or bay to target it")

        inst.operator("waferfab.add_part_to_instance", icon="ADD")
        inst.operator("waferfab.sync_selection_instance", icon="OBJECT_ORIGIN")
        inst.operator("waferfab.push_asset_usd", icon="ASSET_MANAGER")
        inst.operator("waferfab.revert_instance", icon="LOOP_BACK")


# ---------------------------------------------------------------------------
# Timers & Handlers
# ---------------------------------------------------------------------------

def _auto_sync_timer():
    global _last_mtime
    try:
        scene = bpy.context.scene
        if (
            not _syncing_now
            and getattr(scene, "waferfab_auto_sync", False)
            and getattr(bpy.context, "mode", "OBJECT") == "OBJECT"
        ):
            cur = get_usd_tree_mtime()
            if cur > _last_mtime + 0.05:
                reload_usd_scene()
    except Exception as exc:
        print(f"[WaferFab USD Sync] timer note: {exc}", flush=True)
    return 1.0


@bpy.app.handlers.persistent
def _on_save_post(_dummy):
    try:
        scene = bpy.context.scene
        if not _syncing_now and getattr(scene, "waferfab_auto_push_on_save", True):
            pending = scan_pending_changes()
            if pending["moved"] or pending["additions"]:
                n_tf, n_add, n_mesh = sync_all_pending_to_usd(reload_after=True)
                print(
                    f"[WaferFab USD Sync] Auto-synced on save: "
                    f"{n_add} addition(s), {n_tf} transform/hide(s), {n_mesh} mesh edit(s)",
                    flush=True,
                )
    except Exception as exc:
        print(f"[WaferFab USD Sync] save_post note: {exc}", flush=True)


CLASSES = (
    WAFERFAB_OT_ReloadUSD,
    WAFERFAB_OT_AddPartToInstance,
    WAFERFAB_OT_SyncSelectionToInstance,
    WAFERFAB_OT_SyncAllPending,
    WAFERFAB_OT_PushAssetUSD,
    WAFERFAB_OT_RevertInstanceOverrides,
    WAFERFAB_OT_WalkMode,
    WAFERFAB_OT_TeleportZone,
    WAFERFAB_OT_WalkToSelected,
    WAFERFAB_OT_ToggleCutaway,
    WAFERFAB_PT_Panel,
)


def _register_keymaps():
    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon
    if kc is None:
        return
    # Clear prior entries on re-register
    for km, kmi in _addon_keymaps:
        try:
            km.keymap_items.remove(kmi)
        except Exception:
            pass
    _addon_keymaps.clear()

    km = kc.keymaps.new(name="3D View", space_type="VIEW_3D")
    kmi_fly = km.keymap_items.new("waferfab.walk_mode", type="F5", value="PRESS")
    kmi_fly.properties.gravity = False
    _addon_keymaps.append((km, kmi_fly))

    kmi_walk = km.keymap_items.new("waferfab.walk_mode", type="F5", value="PRESS", shift=True)
    kmi_walk.properties.gravity = True
    _addon_keymaps.append((km, kmi_walk))


def register():
    global _last_mtime, _watch_running
    bpy.types.Scene.waferfab_auto_sync = bpy.props.BoolProperty(
        name="Auto-Reload USD",
        description="Automatically reload fab_master.usda when any .usda file changes on disk",
        default=True,
    )
    bpy.types.Scene.waferfab_auto_push_on_save = bpy.props.BoolProperty(
        name="Auto-Sync on Ctrl+S",
        description="Automatically sync moved instances and new additions into USD whenever you press Ctrl+S",
        default=True,
    )
    for cls in CLASSES:
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass
        bpy.utils.register_class(cls)

    if _on_save_post not in bpy.app.handlers.save_post:
        bpy.app.handlers.save_post.append(_on_save_post)

    # Ensure existing WaferFab_USD objects are tagged, and auto-refresh if USD changed while closed
    usd_col = bpy.data.collections.get(USD_COLLECTION)
    disk_mtime = get_usd_tree_mtime()
    loaded_mtime = float(bpy.context.scene.get("waferfab_usd_loaded_mtime", 0.0))

    if usd_col is None or len(usd_col.all_objects) == 0 or disk_mtime > loaded_mtime + 0.05:
        def _init_import():
            reload_usd_scene()
            return None
        bpy.app.timers.register(_init_import, first_interval=0.2)
    elif not any(is_usd_tracked(o) for o in usd_col.all_objects):
        _tag_imported_usd_objects(usd_col)

    _last_mtime = disk_mtime
    if not _watch_running:
        _watch_running = True
        bpy.app.timers.register(_auto_sync_timer, first_interval=1.5, persistent=True)

    inp = bpy.context.preferences.inputs
    inp.navigation_mode = "WALK"
    inp.walk_navigation.walk_speed = 3.5
    inp.walk_navigation.walk_speed_factor = 3.0
    inp.walk_navigation.view_height = 1.7
    inp.walk_navigation.use_gravity = False
    _register_keymaps()


if __name__ == "__main__":
    register()
    print("[WaferFab USD Sync] Panel, pxr Instance Sync & Auto-Sync registered.", flush=True)
