#!/usr/bin/env python3
"""Stage 1: Build modular semiconductor wafer fab USD blockout and composed layers.

Generates:
  - assets/*.usda        Normalized equipment & infrastructure assets (Z-up, meters)
  - layers/architecture.usda  Raised floor, aisle strip, columns, zone partitions, FFU ceiling
  - layers/layout.usda        Tool placements via References + instanced OHT track/vehicles
  - layers/materials.usda     Zone-coded UsdPreviewSurface material overrides
  - layers/lighting.usda      Cleanroom zone lighting + hero/overview cameras
  - fab_master.usda           Master composed stage
"""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux, UsdShade, Vt
import config


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def init_stage(path: Path, default_prim_name: str = "World") -> Usd.Stage:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    stage = Usd.Stage.CreateNew(str(path))
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    root = UsdGeom.Xform.Define(stage, f"/{default_prim_name}")
    stage.SetDefaultPrim(root.GetPrim())
    return stage


def make_material(stage: Usd.Stage, path: str, color, metallic: float = 0.0,
                  roughness: float = 0.45, opacity: float = 1.0,
                  emissive=(0.0, 0.0, 0.0)) -> UsdShade.Material:
    mat = UsdShade.Material.Define(stage, path)
    shader = UsdShade.Shader.Define(stage, f"{path}/PBR")
    shader.CreateIdAttr("UsdPreviewSurface")
    shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*color))
    shader.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(float(metallic))
    shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(float(roughness))
    shader.CreateInput("opacity", Sdf.ValueTypeNames.Float).Set(float(opacity))
    if any(c > 0.0 for c in emissive):
        shader.CreateInput("emissiveColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*emissive))
    out = shader.CreateOutput("surface", Sdf.ValueTypeNames.Token)
    mat.CreateSurfaceOutput().ConnectToSource(out)
    return mat


def bind_material(prim: Usd.Prim, mat: UsdShade.Material) -> None:
    UsdShade.MaterialBindingAPI.Apply(prim).Bind(mat)


def add_box(stage: Usd.Stage, path: str, size_xyz, center_xyz,
            mat: UsdShade.Material | None = None) -> UsdGeom.Mesh:
    """Create an explicit triangulated/quad Mesh box so both Storm and Blender match 1:1."""
    sx, sy, sz = size_xyz
    cx, cy, cz = center_xyz
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5

    pts = [
        Gf.Vec3f(cx - hx, cy - hy, cz - hz),  # 0
        Gf.Vec3f(cx + hx, cy - hy, cz - hz),  # 1
        Gf.Vec3f(cx + hx, cy + hy, cz - hz),  # 2
        Gf.Vec3f(cx - hx, cy + hy, cz - hz),  # 3
        Gf.Vec3f(cx - hx, cy - hy, cz + hz),  # 4
        Gf.Vec3f(cx + hx, cy - hy, cz + hz),  # 5
        Gf.Vec3f(cx + hx, cy + hy, cz + hz),  # 6
        Gf.Vec3f(cx - hx, cy + hy, cz + hz),  # 7
    ]
    counts = [4, 4, 4, 4, 4, 4]
    indices = [
        0, 3, 2, 1,  # bottom (-Z)
        4, 5, 6, 7,  # top (+Z)
        0, 1, 5, 4,  # -Y
        2, 3, 7, 6,  # +Y
        0, 4, 7, 3,  # -X
        1, 2, 6, 5,  # +X
    ]

    mesh = UsdGeom.Mesh.Define(stage, path)
    mesh.CreatePointsAttr(Vt.Vec3fArray(pts))
    mesh.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
    mesh.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
    face_normals = [
        Gf.Vec3f(0, 0, -1), Gf.Vec3f(0, 0, 1),
        Gf.Vec3f(0, -1, 0), Gf.Vec3f(0, 1, 0),
        Gf.Vec3f(-1, 0, 0), Gf.Vec3f(1, 0, 0),
    ]
    normals = []
    for n in face_normals:
        normals.extend([n] * 4)
    mesh.CreateNormalsAttr(Vt.Vec3fArray(normals))
    mesh.SetNormalsInterpolation(UsdGeom.Tokens.faceVarying)
    mesh.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    mesh.CreateExtentAttr(Vt.Vec3fArray([
        Gf.Vec3f(cx - hx, cy - hy, cz - hz),
        Gf.Vec3f(cx + hx, cy + hy, cz + hz),
    ]))
    if mat is not None:
        bind_material(mesh.GetPrim(), mat)
    return mesh


def add_cylinder_mesh(stage: Usd.Stage, path: str, radius: float, height: float,
                      center_xyz, segments: int = 16,
                      mat: UsdShade.Material | None = None) -> UsdGeom.Mesh:
    """Explicit Z-aligned cylinder Mesh (avoids implicit-prim tessellation mismatches)."""
    cx, cy, cz = center_xyz
    hz = height * 0.5
    pts = []
    for i in range(segments):
        ang = 2.0 * math.pi * i / segments
        pts.append(Gf.Vec3f(cx + radius * math.cos(ang), cy + radius * math.sin(ang), cz - hz))
    for i in range(segments):
        ang = 2.0 * math.pi * i / segments
        pts.append(Gf.Vec3f(cx + radius * math.cos(ang), cy + radius * math.sin(ang), cz + hz))

    counts = []
    indices = []
    # Side quads
    for i in range(segments):
        ni = (i + 1) % segments
        counts.append(4)
        indices.extend([i, ni, segments + ni, segments + i])
    # Bottom cap
    counts.append(segments)
    indices.extend(list(reversed(range(segments))))
    # Top cap
    counts.append(segments)
    indices.extend(list(range(segments, 2 * segments)))

    mesh = UsdGeom.Mesh.Define(stage, path)
    mesh.CreatePointsAttr(Vt.Vec3fArray(pts))
    mesh.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
    mesh.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
    mesh.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    mesh.CreateExtentAttr(Vt.Vec3fArray([
        Gf.Vec3f(cx - radius, cy - radius, cz - hz),
        Gf.Vec3f(cx + radius, cy + radius, cz + hz),
    ]))
    if mat is not None:
        bind_material(mesh.GetPrim(), mat)
    return mesh


# ---------------------------------------------------------------------------
# 1. Modular Equipment Assets (Stage 1 Massing Blockouts)
# ---------------------------------------------------------------------------

def build_equipment_assets():
    """Each tool asset has origin (0,0,0) at floor center, +X facing the aisle."""
    for tool_type, spec in config.EQUIPMENT_SPECS.items():
        asset_path = config.ASSETS_DIR / f"{tool_type}.usda"
        stage = init_stage(asset_path, default_prim_name="Asset")

        dx = spec["depth_x"]
        wy = spec["width_y"]
        hz = spec["height_z"]

        # Base materials inside asset (overridable in layers/materials.usda)
        mat_body = make_material(stage, "/Asset/Looks/BodyMat", spec["color"], metallic=0.15, roughness=0.45)
        mat_efem = make_material(stage, "/Asset/Looks/EFEMMat", (0.88, 0.90, 0.92), metallic=0.1, roughness=0.35)
        mat_dark = make_material(stage, "/Asset/Looks/DarkTrimMat", (0.14, 0.16, 0.19), metallic=0.35, roughness=0.4)
        mat_foup = make_material(stage, "/Asset/Looks/FOUPMat", (0.94, 0.95, 0.96), metallic=0.05, roughness=0.25)
        mat_beacon = make_material(stage, "/Asset/Looks/StatusBeaconMat", (0.15, 0.85, 0.35),
                                   roughness=0.2, emissive=(0.15, 0.9, 0.35))

        geom = UsdGeom.Xform.Define(stage, "/Asset/Geom")

        if tool_type == "euv_scanner":
            # Large stepped lithography enclosure + optics tower + front EFEM & 3 load ports
            add_box(stage, "/Asset/Geom/MainChassis", (dx - 1.1, wy, hz * 0.82),
                    (-0.55, 0.0, hz * 0.41), mat_body)
            add_box(stage, "/Asset/Geom/OpticsTower", (2.2, 2.2, hz * 0.32),
                    (-0.3, 0.0, hz * 0.82 + hz * 0.16), mat_efem)
            add_box(stage, "/Asset/Geom/EFEM", (0.95, wy * 0.78, 2.35),
                    (dx * 0.5 - 0.55, 0.0, 1.175), mat_efem)
            add_box(stage, "/Asset/Geom/ControlPanel", (0.12, 0.75, 0.55),
                    (dx * 0.5 - 0.02, wy * 0.30, 1.45), mat_dark)
            # 3 FOUP load ports at front (+X)
            for idx, ly in enumerate([-0.95, -0.30, 0.35]):
                add_box(stage, f"/Asset/Geom/LoadPort_{idx+1}", (0.42, 0.42, 0.92),
                        (dx * 0.5 - 0.15, ly, 0.46), mat_dark)
                add_box(stage, f"/Asset/Geom/FOUP_{idx+1}", (0.34, 0.34, 0.36),
                        (dx * 0.5 - 0.15, ly, 1.10), mat_foup)
            # Signal tower
            add_cylinder_mesh(stage, "/Asset/Geom/SignalTower", 0.05, 0.45,
                              (dx * 0.5 - 0.4, wy * 0.34, 2.58), segments=10, mat=mat_beacon)

        elif tool_type in ("etch_cluster", "deposition_tool"):
            # Front EFEM + central octagonal vacuum transfer chamber + 4 radial process chambers
            add_box(stage, "/Asset/Geom/EFEM", (0.9, wy * 0.72, 2.25),
                    (dx * 0.5 - 0.45, 0.0, 1.125), mat_efem)
            # Central transfer chamber (8-sided cylinder)
            add_cylinder_mesh(stage, "/Asset/Geom/TransferChamber", 1.05, 1.35,
                              (-0.15, 0.0, 1.15), segments=8, mat=mat_dark)
            add_cylinder_mesh(stage, "/Asset/Geom/TransferPedestal", 0.75, 0.55,
                              (-0.15, 0.0, 0.275), segments=8, mat=mat_body)
            # 4 radial process chambers
            chamber_angles = [135, 225, 65, 295] if tool_type == "etch_cluster" else [125, 180, 235, 60]
            for i, deg in enumerate(chamber_angles):
                rad = math.radians(deg)
                cx = -0.15 + 1.45 * math.cos(rad)
                cy = 1.45 * math.sin(rad)
                add_cylinder_mesh(stage, f"/Asset/Geom/ProcessChamber_{i+1}", 0.58, 1.45,
                                  (cx, cy, 1.25), segments=12, mat=mat_body)
                add_cylinder_mesh(stage, f"/Asset/Geom/ExhaustPipe_{i+1}", 0.14, 0.85,
                                  (cx, cy, 2.35), segments=10, mat=mat_dark)
            # 3 Load ports on EFEM
            for idx, ly in enumerate([-0.68, 0.0, 0.68]):
                add_box(stage, f"/Asset/Geom/LoadPort_{idx+1}", (0.38, 0.38, 0.90),
                        (dx * 0.5 - 0.05, ly, 0.45), mat_dark)
                add_box(stage, f"/Asset/Geom/FOUP_{idx+1}", (0.32, 0.32, 0.34),
                        (dx * 0.5 - 0.05, ly, 1.07), mat_foup)
            add_cylinder_mesh(stage, "/Asset/Geom/SignalTower", 0.045, 0.4,
                              (dx * 0.5 - 0.35, wy * 0.32, 2.45), segments=10, mat=mat_beacon)

        elif tool_type == "foup_stocker":
            # High-bay automated FOUP storage rack with front OHT I/O port
            add_box(stage, "/Asset/Geom/MainTower", (dx - 0.6, wy, hz),
                    (-0.3, 0.0, hz * 0.5), mat_body)
            add_box(stage, "/Asset/Geom/FrontFrame", (0.45, wy * 0.92, hz * 0.92),
                    (dx * 0.5 - 0.25, 0.0, hz * 0.46), mat_dark)
            # Visible FOUP shelf bay blockout
            for row in range(4):
                for col in range(4):
                    add_box(stage, f"/Asset/Geom/StoredFOUP_{row}_{col}", (0.34, 0.36, 0.36),
                            (dx * 0.5 - 0.20, -1.35 + col * 0.9, 0.9 + row * 0.72), mat_foup)
            add_box(stage, "/Asset/Geom/OHT_IO_Port", (0.65, 1.1, 1.05),
                    (dx * 0.5 - 0.05, 0.0, 0.525), mat_efem)

        else:
            # CMP Polisher, Wet Clean, Metrology — clean modular enclosure + EFEM + load ports
            add_box(stage, "/Asset/Geom/MainChassis", (dx - 0.85, wy, hz),
                    (-0.425, 0.0, hz * 0.5), mat_body)
            add_box(stage, "/Asset/Geom/EFEM", (0.80, wy * 0.80, min(hz, 2.15)),
                    (dx * 0.5 - 0.40, 0.0, min(hz, 2.15) * 0.5), mat_efem)
            add_box(stage, "/Asset/Geom/TopPlenum", (dx - 1.2, wy * 0.72, 0.28),
                    (-0.45, 0.0, hz + 0.14), mat_dark)
            n_ports = 2 if tool_type == "metrology_station" else 3
            offsets = [-0.45, 0.45] if n_ports == 2 else [-0.72, 0.0, 0.72]
            for idx, ly in enumerate(offsets):
                add_box(stage, f"/Asset/Geom/LoadPort_{idx+1}", (0.38, 0.38, 0.90),
                        (dx * 0.5 - 0.05, ly, 0.45), mat_dark)
                add_box(stage, f"/Asset/Geom/FOUP_{idx+1}", (0.32, 0.32, 0.34),
                        (dx * 0.5 - 0.05, ly, 1.07), mat_foup)
            add_cylinder_mesh(stage, "/Asset/Geom/SignalTower", 0.045, 0.38,
                              (dx * 0.5 - 0.3, wy * 0.34, min(hz, 2.15) + 0.19), segments=10, mat=mat_beacon)

        stage.GetRootLayer().Save()

    # OHT Overhead Hoist Transport Shuttle Vehicle asset
    oht_path = config.ASSETS_DIR / "oht_vehicle.usda"
    stage = init_stage(oht_path, default_prim_name="Asset")
    mat_oht = make_material(stage, "/Asset/Looks/OHTBody", (0.93, 0.94, 0.96), metallic=0.15, roughness=0.3)
    mat_accent = make_material(stage, "/Asset/Looks/OHTAccent", (0.12, 0.42, 0.82), metallic=0.2, roughness=0.35)
    mat_foup = make_material(stage, "/Asset/Looks/FOUP", (0.95, 0.95, 0.92), metallic=0.05, roughness=0.25)
    mat_dark = make_material(stage, "/Asset/Looks/Dark", (0.18, 0.20, 0.23), metallic=0.4, roughness=0.4)
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    # Origin is at rail contact point (0,0,0); vehicle hangs BELOW the rail (-Z)
    add_box(stage, "/Asset/Geom/Bogie", (0.28, 0.75, 0.16), (0.0, 0.0, -0.08), mat_dark)
    add_box(stage, "/Asset/Geom/CFrameTop", (0.58, 0.88, 0.18), (0.0, 0.0, -0.26), mat_oht)
    add_box(stage, "/Asset/Geom/SideShieldL", (0.08, 0.78, 0.56), (-0.28, 0.0, -0.58), mat_accent)
    add_box(stage, "/Asset/Geom/SideShieldR", (0.08, 0.78, 0.56), ( 0.28, 0.0, -0.58), mat_accent)
    add_box(stage, "/Asset/Geom/CarriedFOUP", (0.34, 0.34, 0.36), (0.0, 0.0, -0.56), mat_foup)
    stage.GetRootLayer().Save()

    # Cleanroom Ceiling FFU + Light Strip Module (1.8m x 3.0m)
    ffu_path = config.ASSETS_DIR / "ceiling_ffu_tile.usda"
    stage = init_stage(ffu_path, default_prim_name="Asset")
    mat_frame = make_material(stage, "/Asset/Looks/GridFrame", (0.72, 0.75, 0.78), metallic=0.4, roughness=0.45)
    mat_filter = make_material(stage, "/Asset/Looks/HEPAFilter", (0.86, 0.88, 0.90), metallic=0.1, roughness=0.6)
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    add_box(stage, "/Asset/Geom/Frame", (1.76, 2.96, 0.12), (0.0, 0.0, 0.06), mat_frame)
    add_box(stage, "/Asset/Geom/FilterCore", (1.60, 2.75, 0.04), (0.0, 0.0, 0.01), mat_filter)
    stage.GetRootLayer().Save()


# ---------------------------------------------------------------------------
# 2. Architecture Layer (Floor, Columns, Walls, Glass Zone Dividers, Ceiling)
# ---------------------------------------------------------------------------

def build_architecture_layer():
    path = config.LAYERS_DIR / "architecture.usda"
    stage = init_stage(path, default_prim_name="World")

    UsdGeom.Xform.Define(stage, "/World/Architecture")

    mat_floor = make_material(stage, "/World/Looks/CleanroomFloor", (0.76, 0.79, 0.82), metallic=0.15, roughness=0.32)
    mat_aisle = make_material(stage, "/World/Looks/AisleFloor", (0.64, 0.68, 0.73), metallic=0.22, roughness=0.28)
    mat_stripe = make_material(stage, "/World/Looks/SafetyStripe", (0.92, 0.72, 0.10), metallic=0.0, roughness=0.4)
    mat_wall = make_material(stage, "/World/Looks/CleanroomWall", (0.88, 0.90, 0.92), metallic=0.05, roughness=0.45)
    mat_col = make_material(stage, "/World/Looks/ColumnMat", (0.78, 0.81, 0.85), metallic=0.25, roughness=0.35)
    mat_subfab = make_material(stage, "/World/Looks/SubfabPlinth", (0.28, 0.30, 0.34), metallic=0.1, roughness=0.75)
    mat_yellow_glass = make_material(stage, "/World/Looks/YellowRoomGlass", (0.96, 0.68, 0.08),
                                     metallic=0.0, roughness=0.12, opacity=0.38)
    mat_litho_floor = make_material(stage, "/World/Looks/LithoFloor", (0.78, 0.73, 0.58), metallic=0.15, roughness=0.35)

    # Raised floor slab + sub-fab plinth
    add_box(stage, "/World/Architecture/SubfabSlab",
            (config.FAB_WIDTH_X, config.FAB_LENGTH_Y, config.SUBFAB_DEPTH),
            (0.0, 0.0, -config.SUBFAB_DEPTH * 0.5 - 0.04), mat_subfab)
    add_box(stage, "/World/Architecture/RaisedFloorWhite",
            (config.FAB_WIDTH_X, 27.0, 0.04),
            (0.0, 7.5, -0.02), mat_floor)
    add_box(stage, "/World/Architecture/RaisedFloorLitho",
            (config.FAB_WIDTH_X, 15.0, 0.04),
            (0.0, -13.5, -0.02), mat_litho_floor)

    # Central cleanroom spine walkway + safety boundary lines
    add_box(stage, "/World/Architecture/CentralAisle",
            (config.AISLE_HALF_WIDTH * 2.0 - 0.16, config.FAB_LENGTH_Y - 1.0, 0.006),
            (0.0, 0.0, 0.003), mat_aisle)
    for sx, tag in [(-config.AISLE_HALF_WIDTH + 0.06, "L"), (config.AISLE_HALF_WIDTH - 0.06, "R")]:
        add_box(stage, f"/World/Architecture/AisleStripe_{tag}",
                (0.08, config.FAB_LENGTH_Y - 1.0, 0.008),
                (sx, 0.0, 0.004), mat_stripe)

    # Perimeter chase walls (left, right, far end +Y; near end -Y left open for camera/cutaway)
    wall_h = config.CEILING_Z
    add_box(stage, "/World/Architecture/Wall_Left",
            (0.25, config.FAB_LENGTH_Y, wall_h),
            (-config.FAB_WIDTH_X * 0.5, 0.0, wall_h * 0.5), mat_wall)
    add_box(stage, "/World/Architecture/Wall_Right",
            (0.25, config.FAB_LENGTH_Y, wall_h),
            (config.FAB_WIDTH_X * 0.5, 0.0, wall_h * 0.5), mat_wall)
    add_box(stage, "/World/Architecture/Wall_Back",
            (config.FAB_WIDTH_X, 0.25, wall_h),
            (0.0, config.FAB_LENGTH_Y * 0.5, wall_h * 0.5), mat_wall)

    # Yellow Room (Photolithography) amber UV-filtering partition walls at Y = -6.0
    # Leave central aisle open (portal frame over aisle)
    bay_span = (config.FAB_WIDTH_X * 0.5) - config.AISLE_HALF_WIDTH
    for sign, tag in [(-1.0, "L"), (1.0, "R")]:
        cx = sign * (config.AISLE_HALF_WIDTH + bay_span * 0.5)
        add_box(stage, f"/World/Architecture/LithoPartition_{tag}",
                (bay_span, 0.08, wall_h),
                (cx, -6.0, wall_h * 0.5), mat_yellow_glass)
    # Overhead transom above central aisle at Y = -6.0 (clears OHT track at Z = 3.65)
    add_box(stage, "/World/Architecture/LithoPortalHeader",
            (config.AISLE_HALF_WIDTH * 2.0, 0.14, 0.65),
            (0.0, -6.0, config.CEILING_Z - 0.325), mat_yellow_glass)

    # Structural cleanroom columns via PointInstancer — aligned to bay/zone dividers (zero tool clash)
    col_inst = UsdGeom.PointInstancer.Define(stage, "/World/Architecture/StructuralColumns")
    UsdGeom.Scope.Define(stage, "/World/Architecture/StructuralColumns/Prototypes")
    add_box(stage, "/World/Architecture/StructuralColumns/Prototypes/Column",
            (0.28, 0.28, wall_h), (0.0, 0.0, wall_h * 0.5), mat_col)
    col_inst.CreatePrototypesRel().AddTarget("/World/Architecture/StructuralColumns/Prototypes/Column")

    col_positions = []
    # Aisle framing columns sit strictly at zone & bay boundaries (never in front of an EFEM)
    aisle_col_ys = [-20.0, -13.5, -6.0, 6.0, 14.0, 20.0]
    for y in aisle_col_ys:
        for x in (-1.94, 1.94):
            col_positions.append(Gf.Vec3f(float(x), float(y), 0.0))
    # Outer chase structural columns every 6m
    for y in range(-18, 19, int(config.BAY_PITCH_Y)):
        for x in (-9.6, 9.6):
            col_positions.append(Gf.Vec3f(float(x), float(y), 0.0))
    col_inst.CreatePositionsAttr(Vt.Vec3fArray(col_positions))
    col_inst.CreateProtoIndicesAttr(Vt.IntArray([0] * len(col_positions)))

    # Ceiling FFU grid via PointInstancer referencing ceiling_ffu_tile.usda
    # Note: Keep ceiling at Z = 4.6m (can be toggled invisible for cutaway overview!)
    ffu_inst = UsdGeom.PointInstancer.Define(stage, "/World/Architecture/CeilingFFUGrid")
    ffu_proto = stage.DefinePrim("/World/Architecture/CeilingFFUGrid/Prototypes/FFUTile", "Xform")
    ffu_proto.GetReferences().AddReference("../assets/ceiling_ffu_tile.usda")
    ffu_inst.CreatePrototypesRel().AddTarget("/World/Architecture/CeilingFFUGrid/Prototypes/FFUTile")

    ffu_positions = []
    x_cols = [-9.0, -7.2, -5.4, -3.6, -1.8, 0.0, 1.8, 3.6, 5.4, 7.2, 9.0]
    y_rows = [y for y in range(-19, 21, 3)]
    for x in x_cols:
        for y in y_rows:
            ffu_positions.append(Gf.Vec3f(float(x), float(y), config.CEILING_Z))
    ffu_inst.CreatePositionsAttr(Vt.Vec3fArray(ffu_positions))
    ffu_inst.CreateProtoIndicesAttr(Vt.IntArray([0] * len(ffu_positions)))

    stage.GetRootLayer().Save()


# ---------------------------------------------------------------------------
# 3. Layout Layer (Referenced Equipment + OHT Overhead Monorail & Shuttles)
# ---------------------------------------------------------------------------

def build_layout_layer():
    path = config.LAYERS_DIR / "layout.usda"
    stage = init_stage(path, default_prim_name="World")

    UsdGeom.Xform.Define(stage, "/World/Equipment")
    UsdGeom.Xform.Define(stage, "/World/OHTSystem")

    # Place every equipment tool via USD Reference so Stage 2 asset upgrades propagate automatically
    for name, tool_type, side, y_pos in config.TOOL_PLACEMENTS:
        spec = config.EQUIPMENT_SPECS[tool_type]
        depth_x = spec["depth_x"]
        # Flush EFEM front (+X in local space) to aisle boundary X = +/- AISLE_HALF_WIDTH
        if side == "left":
            x_pos = -(config.AISLE_HALF_WIDTH + depth_x * 0.5 + 0.15)
            rot_z = 0.0
        else:
            x_pos = +(config.AISLE_HALF_WIDTH + depth_x * 0.5 + 0.15)
            rot_z = 180.0

        prim_path = f"/World/Equipment/{name}"
        xform = UsdGeom.Xform.Define(stage, prim_path)
        xform.GetPrim().GetReferences().AddReference(f"../assets/{tool_type}.usda")
        api = UsdGeom.XformCommonAPI(xform)
        api.SetTranslate(Gf.Vec3d(x_pos, y_pos, 0.0))
        if rot_z != 0.0:
            api.SetRotate(Gf.Vec3f(0.0, 0.0, rot_z))

    # OHT Overhead Monorail Track (dual spine rails + end turnaround crossbars + ceiling hangers)
    mat_rail = make_material(stage, "/World/Looks/OHTRailMat", (0.76, 0.79, 0.83), metallic=0.65, roughness=0.3)
    mat_rail_stripe = make_material(stage, "/World/Looks/OHTPowerBus", (0.16, 0.45, 0.85), metallic=0.3, roughness=0.35)

    rail_len = config.OHT_LOOP_Y_MAX - config.OHT_LOOP_Y_MIN
    rail_y_mid = 0.5 * (config.OHT_LOOP_Y_MAX + config.OHT_LOOP_Y_MIN)

    for rx, tag in [(-config.OHT_LANE_X, "Left"), (config.OHT_LANE_X, "Right")]:
        add_box(stage, f"/World/OHTSystem/SpineRail_{tag}",
                (0.16, rail_len, 0.18), (rx, rail_y_mid, config.OHT_RAIL_Z), mat_rail)
        add_box(stage, f"/World/OHTSystem/PowerBus_{tag}",
                (0.18, rail_len, 0.04), (rx, rail_y_mid, config.OHT_RAIL_Z + 0.05), mat_rail_stripe)

    # End turnaround crossover rails
    cross_w = config.OHT_LANE_X * 2.0 + 0.16
    for ry, tag in [(config.OHT_LOOP_Y_MIN, "South"), (config.OHT_LOOP_Y_MAX, "North")]:
        add_box(stage, f"/World/OHTSystem/Crossover_{tag}",
                (cross_w, 0.16, 0.18), (0.0, ry, config.OHT_RAIL_Z), mat_rail)

    # Suspension hangers from ceiling (Z = 4.6) down to OHT rail (Z = 3.65) via PointInstancer
    hanger_inst = UsdGeom.PointInstancer.Define(stage, "/World/OHTSystem/RailHangers")
    UsdGeom.Scope.Define(stage, "/World/OHTSystem/RailHangers/Prototypes")
    hanger_h = config.CEILING_Z - config.OHT_RAIL_Z
    add_box(stage, "/World/OHTSystem/RailHangers/Prototypes/Hanger",
            (0.05, 0.05, hanger_h), (0.0, 0.0, hanger_h * 0.5), mat_rail)
    hanger_inst.CreatePrototypesRel().AddTarget("/World/OHTSystem/RailHangers/Prototypes/Hanger")

    hanger_pts = []
    for y in range(-18, 19, 3):
        hanger_pts.append(Gf.Vec3f(-config.OHT_LANE_X, float(y), config.OHT_RAIL_Z))
        hanger_pts.append(Gf.Vec3f( config.OHT_LANE_X, float(y), config.OHT_RAIL_Z))
    hanger_inst.CreatePositionsAttr(Vt.Vec3fArray(hanger_pts))
    hanger_inst.CreateProtoIndicesAttr(Vt.IntArray([0] * len(hanger_pts)))

    # OHT Vehicles via PointInstancer referencing assets/oht_vehicle.usda
    oht_inst = UsdGeom.PointInstancer.Define(stage, "/World/OHTSystem/Vehicles")
    oht_proto = stage.DefinePrim("/World/OHTSystem/Vehicles/Prototypes/OHT", "Xform")
    oht_proto.GetReferences().AddReference("../assets/oht_vehicle.usda")
    oht_inst.CreatePrototypesRel().AddTarget("/World/OHTSystem/Vehicles/Prototypes/OHT")

    v_positions = []
    v_orients = []
    for vx, vy, rot_deg in config.OHT_VEHICLES:
        v_positions.append(Gf.Vec3f(float(vx), float(vy), config.OHT_RAIL_Z - 0.09))
        half = math.radians(rot_deg) * 0.5
        v_orients.append(Gf.Quath(math.cos(half), 0.0, 0.0, math.sin(half)))
    oht_inst.CreatePositionsAttr(Vt.Vec3fArray(v_positions))
    oht_inst.CreateOrientationsAttr(Vt.QuathArray(v_orients))
    oht_inst.CreateProtoIndicesAttr(Vt.IntArray([0] * len(v_positions)))

    stage.GetRootLayer().Save()


# ---------------------------------------------------------------------------
# 4. Materials Layer (Cleanroom Stage 1 Look Overrides — Ready for Stage 4)
# ---------------------------------------------------------------------------

def build_materials_layer():
    """Dedicated layer for non-destructive material/look-dev overrides."""
    path = config.LAYERS_DIR / "materials.usda"
    stage = init_stage(path, default_prim_name="World")
    # Stage 1 keeps the clean color-coded blockout materials from assets & architecture;
    # Stage 4 will override shaders here with brushed stainless, ESD tile textures, and glass.
    UsdGeom.Scope.Define(stage, "/World/Looks")
    stage.GetRootLayer().Save()


# ---------------------------------------------------------------------------
# 5. Lighting & Cameras Layer
# ---------------------------------------------------------------------------

def define_camera_look_at(stage: Usd.Stage, path: str, eye, target,
                          focal_length: float = 28.0) -> UsdGeom.Camera:
    """Create a USD Camera oriented from `eye` looking at `target` (Z-up)."""
    cam = UsdGeom.Camera.Define(stage, path)
    cam.CreateFocalLengthAttr(focal_length)
    cam.CreateHorizontalApertureAttr(36.0)
    cam.CreateVerticalApertureAttr(20.25)
    cam.CreateClippingRangeAttr(Gf.Vec2f(0.1, 200.0))

    eye_v = Gf.Vec3d(*eye)
    tgt_v = Gf.Vec3d(*target)
    up_v = Gf.Vec3d(0.0, 0.0, 1.0)
    # USD camera looks down local -Z with local +Y up
    forward = (tgt_v - eye_v).GetNormalized()
    right = Gf.Cross(forward, up_v).GetNormalized()
    true_up = Gf.Cross(right, forward).GetNormalized()

    # Row-vector matrix in USD (Gf.Matrix4d): rows are local X, Y, Z axes and translation
    m = Gf.Matrix4d(
        right[0],    right[1],    right[2],    0.0,
        true_up[0],  true_up[1],  true_up[2],  0.0,
        -forward[0], -forward[1], -forward[2], 0.0,
        eye_v[0],    eye_v[1],    eye_v[2],    1.0,
    )
    xform_op = cam.AddTransformOp()
    xform_op.Set(m)
    return cam


def build_lighting_layer():
    path = config.LAYERS_DIR / "lighting.usda"
    stage = init_stage(path, default_prim_name="World")

    UsdGeom.Xform.Define(stage, "/World/Lights")
    UsdGeom.Xform.Define(stage, "/World/Cameras")

    # Ambient cleanroom dome fill (balanced for Storm Vulkan linear viewport)
    dome = UsdLux.DomeLight.Define(stage, "/World/Lights/CleanroomDome")
    dome.CreateIntensityAttr(0.22)
    dome.CreateColorAttr(Gf.Vec3f(0.92, 0.96, 1.0))

    # Overhead cleanroom strip lights along central spine
    # Photolithography Yellow Room (amber safelight) vs White Cleanroom (6000K cool white)
    for idx, y in enumerate(range(-18, 20, 4)):
        is_litho = (y < -6)
        light = UsdLux.RectLight.Define(stage, f"/World/Lights/CeilingStrip_{idx:02d}")
        light.CreateWidthAttr(2.4)
        light.CreateHeightAttr(1.2)
        light.CreateIntensityAttr(1.35 if is_litho else 1.55)
        light.CreateColorAttr(
            Gf.Vec3f(1.0, 0.68, 0.14) if is_litho else Gf.Vec3f(0.88, 0.95, 1.0)
        )
        # RectLight emits along local -Z, which already points straight down in Z-up!
        UsdGeom.XformCommonAPI(light).SetTranslate(Gf.Vec3d(0.0, float(y), config.CEILING_Z - 0.15))

    # Directional key light for crisp cutaway overview shadows
    sun = UsdLux.DistantLight.Define(stage, "/World/Lights/OverviewKey")
    sun.CreateIntensityAttr(0.65)
    sun.CreateColorAttr(Gf.Vec3f(1.0, 0.98, 0.95))
    UsdGeom.XformCommonAPI(sun).SetRotate(Gf.Vec3f(35.0, 15.0, -30.0))

    # Cameras
    # 1. Hero Main Aisle Perspective (standing at litho entrance looking down the full 42m spine)
    define_camera_look_at(
        stage, "/World/Cameras/MainAisleCam",
        eye=(0.45, -20.2, 2.05),
        target=(0.0, 6.0, 1.85),
        focal_length=24.0,
    )

    # 2. Elevated Cutaway Overview (shows all 4 zones, bays, OHT spine, and aisle widths)
    define_camera_look_at(
        stage, "/World/Cameras/OverviewCam",
        eye=(-21.0, -32.0, 23.0),
        target=(0.0, 0.0, 1.0),
        focal_length=28.0,
    )

    # 3. Lithography Yellow Room Close-up
    define_camera_look_at(
        stage, "/World/Cameras/LithoBayCam",
        eye=(1.35, -19.5, 1.75),
        target=(-3.8, -11.5, 1.55),
        focal_length=28.0,
    )

    stage.GetRootLayer().Save()


# ---------------------------------------------------------------------------
# 6. Master Composed Stage (fab_master.usda)
# ---------------------------------------------------------------------------

def build_overrides_layer():
    """Non-destructive layer for single-instance edits pushed from Blender or user tweaks."""
    path = config.LAYERS_DIR / "overrides.usda"
    if path.exists():
        return  # Preserve user instance overrides across rebuilds
    stage = init_stage(path, default_prim_name="World")
    stage.GetRootLayer().Save()


def build_master_stage():
    path = config.ROOT_DIR / "fab_master.usda"
    stage = init_stage(path, default_prim_name="World")
    # Strongest-to-weakest sublayer stack:
    # overrides.usda sits on top so per-instance edits/additions from Blender always win.
    stage.GetRootLayer().subLayerPaths = [
        "./layers/overrides.usda",
        "./layers/lighting.usda",
        "./layers/materials.usda",
        "./layers/layout.usda",
        "./layers/architecture.usda",
    ]
    stage.GetRootLayer().Save()


def main():
    build_equipment_assets()
    build_architecture_layer()
    build_layout_layer()
    build_overrides_layer()
    build_materials_layer()
    build_lighting_layer()
    build_master_stage()
    print(f"Stage 1 USD wafer fab built successfully at: {config.ROOT_DIR / 'fab_master.usda'}")


if __name__ == "__main__":
    main()
