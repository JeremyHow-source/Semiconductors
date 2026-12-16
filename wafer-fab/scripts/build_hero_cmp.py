#!/usr/bin/env python3
"""Stage 2 Hero OpenUSD Asset Builder: 300mm 3-Platen Rotary CMP Polisher with
Active Vibration Isolation & Decoupled Sub-Fab Waffle-Slab Pedestal.

Generates:
  1. assets/cmp_polisher.usda  — Drop-in Stage 2 hero upgrade (5.2m x 3.2m footprint,
     Z-up, meters, floor origin, +X EFEM front) referenced automatically by
     CMP_Polisher_L1 and CMP_Polisher_L2 in fab_master.usda.
  2. cmp_hero.usda             — Dedicated cutaway showcase stage adding the sub-fab
     reinforced concrete waffle slab, isolated inertia pedestal, decoupled raised
     cleanroom walkway trench, and sub-fab slurry/exhaust pump skids.

Run with:
  ~/.venvs/usd/bin/python3 wafer-fab/scripts/build_hero_cmp.py
"""

from __future__ import annotations

import math
from pathlib import Path
from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux, UsdShade, Vt

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"


# ---------------------------------------------------------------------------
# Mesh & Material Primitives (Explicit USD Meshes -> 1:1 Storm / Blender / glTF)
# ---------------------------------------------------------------------------

def init_stage(path: Path, default_prim: str = "Asset") -> Usd.Stage:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    stage = Usd.Stage.CreateNew(str(path))
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    root = UsdGeom.Xform.Define(stage, f"/{default_prim}")
    stage.SetDefaultPrim(root.GetPrim())
    return stage


def make_mat(stage: Usd.Stage, path: str, color, metallic: float = 0.0,
             roughness: float = 0.4, opacity: float = 1.0,
             emissive=(0.0, 0.0, 0.0)) -> UsdShade.Material:
    mat = UsdShade.Material.Define(stage, path)
    sh = UsdShade.Shader.Define(stage, f"{path}/PBR")
    sh.CreateIdAttr("UsdPreviewSurface")
    sh.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*color))
    sh.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(float(metallic))
    sh.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(float(roughness))
    sh.CreateInput("opacity", Sdf.ValueTypeNames.Float).Set(float(opacity))
    if any(c > 0.0 for c in emissive):
        sh.CreateInput("emissiveColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*emissive))
    out = sh.CreateOutput("surface", Sdf.ValueTypeNames.Token)
    mat.CreateSurfaceOutput().ConnectToSource(out)
    return mat


def bind(prim: Usd.Prim, mat: UsdShade.Material | None) -> None:
    if mat is not None:
        UsdShade.MaterialBindingAPI.Apply(prim).Bind(mat)


def add_box(stage: Usd.Stage, path: str, size_xyz, center_xyz,
            mat: UsdShade.Material | None = None) -> UsdGeom.Mesh:
    sx, sy, sz = size_xyz
    cx, cy, cz = center_xyz
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    pts = [
        Gf.Vec3f(cx - hx, cy - hy, cz - hz),
        Gf.Vec3f(cx + hx, cy - hy, cz - hz),
        Gf.Vec3f(cx + hx, cy + hy, cz - hz),
        Gf.Vec3f(cx - hx, cy + hy, cz - hz),
        Gf.Vec3f(cx - hx, cy - hy, cz + hz),
        Gf.Vec3f(cx + hx, cy - hy, cz + hz),
        Gf.Vec3f(cx + hx, cy + hy, cz + hz),
        Gf.Vec3f(cx - hx, cy + hy, cz + hz),
    ]
    counts = [4] * 6
    indices = [
        0, 3, 2, 1,
        4, 5, 6, 7,
        0, 1, 5, 4,
        2, 3, 7, 6,
        0, 4, 7, 3,
        1, 2, 6, 5,
    ]
    fnorms = [
        Gf.Vec3f(0, 0, -1), Gf.Vec3f(0, 0, 1),
        Gf.Vec3f(0, -1, 0), Gf.Vec3f(0, 1, 0),
        Gf.Vec3f(-1, 0, 0), Gf.Vec3f(1, 0, 0),
    ]
    normals = [n for n in fnorms for _ in range(4)]

    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(Vt.Vec3fArray(pts))
    m.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
    m.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
    m.CreateNormalsAttr(Vt.Vec3fArray(normals))
    m.SetNormalsInterpolation(UsdGeom.Tokens.faceVarying)
    m.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    m.CreateExtentAttr(Vt.Vec3fArray([
        Gf.Vec3f(cx - hx, cy - hy, cz - hz),
        Gf.Vec3f(cx + hx, cy + hy, cz + hz),
    ]))
    bind(m.GetPrim(), mat)
    return m


def add_cylinder(stage: Usd.Stage, path: str, radius: float, height: float,
                 center_xyz, segments: int = 28, axis: str = "Z",
                 mat: UsdShade.Material | None = None) -> UsdGeom.Mesh:
    cx, cy, cz = center_xyz
    hl = height * 0.5
    pts = []
    for end in (-hl, hl):
        for i in range(segments):
            a = 2.0 * math.pi * i / segments
            u = radius * math.cos(a)
            v = radius * math.sin(a)
            if axis == "Z":
                pts.append(Gf.Vec3f(cx + u, cy + v, cz + end))
            elif axis == "Y":
                pts.append(Gf.Vec3f(cx + u, cy + end, cz + v))
            else:  # X
                pts.append(Gf.Vec3f(cx + end, cy + u, cz + v))

    counts = []
    indices = []
    for i in range(segments):
        ni = (i + 1) % segments
        counts.append(4)
        indices.extend([i, ni, segments + ni, segments + i])
    counts.append(segments)
    indices.extend(list(reversed(range(segments))))
    counts.append(segments)
    indices.extend(list(range(segments, 2 * segments)))

    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    zs = [p[2] for p in pts]

    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(Vt.Vec3fArray(pts))
    m.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
    m.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
    m.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    m.CreateExtentAttr(Vt.Vec3fArray([
        Gf.Vec3f(min(xs), min(ys), min(zs)),
        Gf.Vec3f(max(xs), max(ys), max(zs)),
    ]))
    bind(m.GetPrim(), mat)
    return m


def add_ring(stage: Usd.Stage, path: str, r_outer: float, r_inner: float,
             height: float, center_xyz, segments: int = 32,
             mat: UsdShade.Material | None = None) -> UsdGeom.Mesh:
    """Annular ring mesh (retaining rings, isolator collars, optical bezels, grooved zones)."""
    cx, cy, cz = center_xyz
    hz = height * 0.5
    pts = []
    # 0..N-1 outer bottom, N..2N-1 outer top, 2N..3N-1 inner bottom, 3N..4N-1 inner top
    for r in (r_outer, r_inner):
        for dz in (-hz, hz):
            for i in range(segments):
                a = 2.0 * math.pi * i / segments
                pts.append(Gf.Vec3f(cx + r * math.cos(a), cy + r * math.sin(a), cz + dz))

    N = segments
    counts = []
    indices = []
    for i in range(N):
        ni = (i + 1) % N
        # Outer wall
        counts.append(4); indices.extend([i, ni, N + ni, N + i])
        # Inner wall (reversed winding)
        counts.append(4); indices.extend([2 * N + ni, 2 * N + i, 3 * N + i, 3 * N + ni])
        # Top cap
        counts.append(4); indices.extend([N + i, N + ni, 3 * N + ni, 3 * N + i])
        # Bottom cap
        counts.append(4); indices.extend([2 * N + i, 2 * N + ni, ni, i])

    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(Vt.Vec3fArray(pts))
    m.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
    m.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
    m.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    m.CreateExtentAttr(Vt.Vec3fArray([
        Gf.Vec3f(cx - r_outer, cy - r_outer, cz - hz),
        Gf.Vec3f(cx + r_outer, cy + r_outer, cz + hz),
    ]))
    bind(m.GetPrim(), mat)
    return m


def define_xform(stage: Usd.Stage, path: str, translate=(0.0, 0.0, 0.0), rot_z: float = 0.0) -> UsdGeom.Xform:
    xf = UsdGeom.Xform.Define(stage, path)
    if any(abs(v) > 1e-6 for v in translate):
        xf.AddTranslateOp(UsdGeom.XformOp.PrecisionDouble).Set(Gf.Vec3d(*translate))
    if abs(rot_z) > 1e-6:
        xf.AddRotateXYZOp(UsdGeom.XformOp.PrecisionFloat).Set(Gf.Vec3f(0.0, 0.0, float(rot_z)))
    return xf


# ---------------------------------------------------------------------------
# 1. Build Standalone Hero CMP Asset: assets/cmp_polisher.usda
# ---------------------------------------------------------------------------

def build_hero_cmp_asset() -> Path:
    out_path = ASSETS_DIR / "cmp_polisher.usda"
    stage = init_stage(out_path, default_prim="Asset")

    # Materials palette (cleanroom industrial realism + high visual clarity)
    M = {
        "granite":     make_mat(stage, "/Asset/Looks/MineralGraniteMat", (0.14, 0.16, 0.19), metallic=0.12, roughness=0.58),
        "steel":       make_mat(stage, "/Asset/Looks/MachinedSteelMat",  (0.76, 0.80, 0.85), metallic=0.82, roughness=0.26),
        "dark_metal":  make_mat(stage, "/Asset/Looks/DarkAnodizedMat",   (0.18, 0.21, 0.26), metallic=0.55, roughness=0.38),
        "clean_white": make_mat(stage, "/Asset/Looks/CleanroomWhiteMat", (0.90, 0.92, 0.94), metallic=0.08, roughness=0.32),
        "frame_alum":  make_mat(stage, "/Asset/Looks/ExtrudedAlumMat",   (0.68, 0.72, 0.78), metallic=0.72, roughness=0.30),
        "elastomer":   make_mat(stage, "/Asset/Looks/ElastomerPadMat",   (0.09, 0.10, 0.12), metallic=0.05, roughness=0.78),
        "iso_amber":   make_mat(stage, "/Asset/Looks/IsoSafetyMat",      (0.92, 0.68, 0.12), metallic=0.10, roughness=0.38),
        "iso_active":  make_mat(stage, "/Asset/Looks/ActiveIsoGlowMat",  (0.12, 0.82, 0.56), metallic=0.20, roughness=0.25, emissive=(0.06, 0.45, 0.30)),
        "bellows":     make_mat(stage, "/Asset/Looks/FlexBellowsMat",    (0.62, 0.66, 0.72), metallic=0.88, roughness=0.34),
        "basin":       make_mat(stage, "/Asset/Looks/WetBasinPVDFMat",   (0.82, 0.85, 0.89), metallic=0.08, roughness=0.22),
        "pad_p1":      make_mat(stage, "/Asset/Looks/IC1000PadBulkMat",  (0.14, 0.54, 0.68), metallic=0.0, roughness=0.62),
        "pad_p2":      make_mat(stage, "/Asset/Looks/IC1000PadBarrierMat",(0.28, 0.40, 0.68), metallic=0.0, roughness=0.58),
        "pad_p3":      make_mat(stage, "/Asset/Looks/PolitexBuffPadMat", (0.58, 0.62, 0.70), metallic=0.0, roughness=0.72),
        "endpoint":    make_mat(stage, "/Asset/Looks/EndpointWindowMat", (0.16, 0.84, 0.98), metallic=0.1, roughness=0.10, emissive=(0.10, 0.55, 0.75)),
        "wafer_cu":    make_mat(stage, "/Asset/Looks/WaferCopperMat",    (0.84, 0.48, 0.28), metallic=0.90, roughness=0.14),
        "wafer_si":    make_mat(stage, "/Asset/Looks/WaferSiliconMat",   (0.24, 0.32, 0.46), metallic=0.85, roughness=0.12),
        "peek_ring":   make_mat(stage, "/Asset/Looks/RetainingRingMat",  (0.76, 0.60, 0.34), metallic=0.05, roughness=0.36),
        "mem_z1":      make_mat(stage, "/Asset/Looks/MembraneZone1Mat",  (0.20, 0.74, 0.94), metallic=0.05, roughness=0.42),
        "mem_z2":      make_mat(stage, "/Asset/Looks/MembraneZone2Mat",  (0.45, 0.56, 0.94), metallic=0.05, roughness=0.42),
        "mem_z3":      make_mat(stage, "/Asset/Looks/MembraneZone3Mat",  (0.88, 0.52, 0.22), metallic=0.05, roughness=0.42),
        "diamond":     make_mat(stage, "/Asset/Looks/DiamondDiskMat",    (0.86, 0.70, 0.26), metallic=0.88, roughness=0.22),
        "slurry_cu":   make_mat(stage, "/Asset/Looks/SlurryCuMat",       (0.26, 0.78, 0.92), metallic=0.0, roughness=0.15, opacity=0.72),
        "slurry_bar":  make_mat(stage, "/Asset/Looks/SlurryBarrierMat",  (0.72, 0.56, 0.95), metallic=0.0, roughness=0.15, opacity=0.72),
        "slurry_buff": make_mat(stage, "/Asset/Looks/SlurryBuffMat",     (0.92, 0.95, 0.98), metallic=0.0, roughness=0.15, opacity=0.68),
        "mega_glow":   make_mat(stage, "/Asset/Looks/MegasonicGlowMat",  (0.18, 0.62, 0.96), metallic=0.05, roughness=0.12, opacity=0.52, emissive=(0.08, 0.32, 0.62)),
        "pva_brush":   make_mat(stage, "/Asset/Looks/PVABrushMat",       (0.94, 0.95, 0.97), metallic=0.0, roughness=0.78),
        "foup_body":   make_mat(stage, "/Asset/Looks/FOUPBodyMat",       (0.93, 0.95, 0.97), metallic=0.05, roughness=0.28),
        "glass_hood":  make_mat(stage, "/Asset/Looks/SafetyGlassMat",    (0.72, 0.86, 0.96), metallic=0.05, roughness=0.08, opacity=0.22),
        "hmi_screen":  make_mat(stage, "/Asset/Looks/HMIScreenMat",      (0.08, 0.20, 0.34), metallic=0.10, roughness=0.18, emissive=(0.08, 0.38, 0.62)),
        "tower_ok":    make_mat(stage, "/Asset/Looks/StatusGreenMat",    (0.16, 0.92, 0.45), metallic=0.0, roughness=0.2, emissive=(0.12, 0.85, 0.38)),
        "tower_amber": make_mat(stage, "/Asset/Looks/StatusAmberMat",    (0.98, 0.68, 0.12), metallic=0.0, roughness=0.2, emissive=(0.65, 0.42, 0.06)),
    }

    # Overall footprint: X in [-2.60, +2.60] (5.2m), Y in [-1.60, +1.60] (3.2m), +X = EFEM front

    # =====================================================================
    # 1. VIBRATION ISOLATION & MINERAL-GRANITE INERTIA BASE (Z = 0.0 .. 0.56)
    # =====================================================================
    iso_root = define_xform(stage, "/Asset/VibrationIsolation")

    # Perimeter neoprene/safety decoupling skirt collar around tool footprint at floor level
    for tag, size, pos in [
        ("GapCollar_N", (5.16, 0.06, 0.05), (0.0,  1.56, 0.025)),
        ("GapCollar_S", (5.16, 0.06, 0.05), (0.0, -1.56, 0.025)),
        ("GapCollar_W", (0.06, 3.06, 0.05), (-2.55, 0.0, 0.025)),
        ("GapCollar_E", (0.06, 3.06, 0.05), ( 2.55, 0.0, 0.025)),
    ]:
        add_box(stage, f"/Asset/VibrationIsolation/{tag}", size, pos, M["elastomer"])
    # Yellow floor decoupling stripes along outer edge
    for tag, size, pos in [
        ("DecoupleStripe_N", (5.20, 0.03, 0.012), (0.0,  1.59, 0.006)),
        ("DecoupleStripe_S", (5.20, 0.03, 0.012), (0.0, -1.59, 0.006)),
    ]:
        add_box(stage, f"/Asset/VibrationIsolation/{tag}", size, pos, M["iso_amber"])

    # 6 Active Pneumatic + Piezo Isolation Mounts (4 corners + 2 heavy platen-zone mid mounts)
    isolator_coords = [
        ("ActiveIsolator_RL", (-2.15, -1.20)),
        ("ActiveIsolator_RR", (-2.15,  1.20)),
        ("ActiveIsolator_ML", (-0.45, -1.20)),
        ("ActiveIsolator_MR", (-0.45,  1.20)),
        ("ActiveIsolator_FL", ( 1.45, -1.20)),
        ("ActiveIsolator_FR", ( 1.45,  1.20)),
    ]
    for iso_name, (ix, iy) in isolator_coords:
        base_p = f"/Asset/VibrationIsolation/{iso_name}"
        define_xform(stage, base_p, translate=(ix, iy, 0.0))
        # Steel anchor plate bolted to isolated sub-fab pedestal
        add_box(stage, f"{base_p}/AnchorPlate", (0.36, 0.36, 0.03), (0.0, 0.0, 0.015), M["steel"])
        # Lower elastomeric damping pad
        add_cylinder(stage, f"{base_p}/ElastomerPad", 0.145, 0.04, (0.0, 0.0, 0.05), 24, "Z", M["elastomer"])
        # Ribbed pneumatic air-spring bellows (3 stacked toroid-like rings)
        for ri, rz in enumerate((0.095, 0.135, 0.175), 1):
            add_cylinder(stage, f"{base_p}/AirBellows_{ri}", 0.142 if ri != 2 else 0.128, 0.036, (0.0, 0.0, rz), 24, "Z", M["elastomer"])
        # Active piezoelectric / voice-coil feedback actuator collar (illuminated emerald ring)
        add_ring(stage, f"{base_p}/ActiveActuatorCollar", 0.158, 0.135, 0.034, (0.0, 0.0, 0.215), 24, M["iso_active"])
        # Upper load plate + triaxial geophone sensor puck
        add_box(stage, f"{base_p}/TopLoadCap", (0.34, 0.34, 0.035), (0.0, 0.0, 0.252), M["steel"])
        add_box(stage, f"{base_p}/GeophoneSensor", (0.07, 0.07, 0.045), (0.18, 0.0, 0.22), M["iso_amber"])

    # Monolithic Mineral-Granite Inertia Machine Base (visibly floating atop the 6 active isolators!)
    add_box(stage, "/Asset/VibrationIsolation/MineralGraniteBase", (4.88, 2.86, 0.28), (-0.05, 0.0, 0.41), M["granite"])
    # Machined stainless steel precision datum rail frame on top of granite
    add_box(stage, "/Asset/VibrationIsolation/PrecisionSubframe", (4.76, 2.74, 0.05), (-0.05, 0.0, 0.575), M["steel"])

    # Flexible Corrugated Stainless/PTFE Utility Bellows (prevent rigid pipe vibration short-circuits!)
    bellows_specs = [
        ("SlurrySupply_Flex", (-2.38, -0.55), M["slurry_cu"]),
        ("BarrierSlurry_Flex", (-2.38, -0.18), M["slurry_bar"]),
        ("UPW_Supply_Flex",   (-2.38,  0.18), M["bellows"]),
        ("WasteExhaust_Flex", (-2.38,  0.58), M["bellows"]),
    ]
    define_xform(stage, "/Asset/VibrationIsolation/FlexUtilityBellows")
    for bname, (bx, by), bmat in bellows_specs:
        bp = f"/Asset/VibrationIsolation/FlexUtilityBellows/{bname}"
        define_xform(stage, bp, translate=(bx, by, 0.0))
        rad = 0.065 if "Waste" in bname else 0.042
        for k in range(6):
            r_k = rad * (1.14 if k % 2 == 0 else 0.92)
            add_cylinder(stage, f"{bp}/Rib_{k}", r_k, 0.042, (0.0, 0.0, 0.04 + k * 0.044), 18, "Z", bmat)
        add_cylinder(stage, f"{bp}/FlangeTop", rad * 1.4, 0.025, (0.0, 0.0, 0.31), 18, "Z", M["steel"])

    # =====================================================================
    # 2. 3-PLATEN ROTARY POLISHING DECK (X in [-2.42, +0.25], Z = 0.60 .. 1.92)
    # =====================================================================
    define_xform(stage, "/Asset/PolishingDeck")

    # Recessed chemical-resistant PVDF/stainless wet catch basin & lower spindle housing
    add_box(stage, "/Asset/PolishingDeck/SpindleCabinet", (2.62, 2.66, 0.44), (-1.10, 0.0, 0.82), M["dark_metal"])
    add_box(stage, "/Asset/PolishingDeck/WetDeckBasin",   (2.58, 2.62, 0.07), (-1.10, 0.0, 1.075), M["basin"])
    # Raised perimeter splash lip around wet deck
    for tag, size, pos in [
        ("SplashLip_N", (2.58, 0.05, 0.14), (-1.10,  1.285, 1.15)),
        ("SplashLip_S", (2.58, 0.05, 0.14), (-1.10, -1.285, 1.15)),
        ("SplashLip_W", (0.05, 2.52, 0.14), (-2.365, 0.0,   1.15)),
    ]:
        add_box(stage, f"/Asset/PolishingDeck/{tag}", size, pos, M["steel"])

    # 3 Rotary Platens arranged in classic high-throughput triangular layout:
    #   Platen 1 (Bulk Cu/W): rear-left (-1.75, -0.68)
    #   Platen 2 (Barrier/Planarize): rear-right (-1.75, +0.68)
    #   Platen 3 (Soft Politex Buff): front-center (-0.52, 0.0)
    platens = [
        ("Platen_1_Bulk",    (-1.72, -0.66, 1.12), M["pad_p1"], M["slurry_cu"],  M["wafer_cu"],  (-2.22, -1.06)),
        ("Platen_2_Barrier", (-1.72,  0.66, 1.12), M["pad_p2"], M["slurry_bar"], M["wafer_cu"],  (-2.22,  1.06)),
        ("Platen_3_Buff",    (-0.52,  0.00, 1.12), M["pad_p3"], M["slurry_buff"],M["wafer_si"],  (-0.08, -0.96)),
    ]

    for idx, (pname, (px, py, pz), pad_mat, slurry_mat, wafer_mat, (cx_cond, cy_cond)) in enumerate(platens, 1):
        # Independently rotatable Platen assembly
        p_path = f"/Asset/PolishingDeck/{pname}"
        define_xform(stage, p_path, translate=(px, py, pz))
        # Hydrostatic air-bearing spindle collar visible underneath
        add_cylinder(stage, f"{p_path}/HydrostaticSpindle", 0.16, 0.18, (0.0, 0.0, -0.10), 24, "Z", M["steel"])
        # Machined heavy stainless steel platen disc (0.86m diameter -> 0.43m radius)
        add_cylinder(stage, f"{p_path}/SteelPlaten", 0.43, 0.055, (0.0, 0.0, 0.0275), 36, "Z", M["steel"])
        # Grooved polyurethane polishing pad
        add_cylinder(stage, f"{p_path}/PolishingPad", 0.415, 0.018, (0.0, 0.0, 0.064), 36, "Z", pad_mat)
        # Concentric micro-groove visual rings on pad surface
        for gr_i, gr_r in enumerate((0.14, 0.24, 0.34), 1):
            add_ring(stage, f"{p_path}/PadGroove_{gr_i}", gr_r + 0.006, gr_r - 0.006, 0.004, (0.0, 0.0, 0.074), 32, M["dark_metal"])
        # Embedded In-Situ Optical / Eddy-Current Endpoint Detection Window!
        add_box(stage, f"{p_path}/EndpointSensorWindow", (0.09, 0.032, 0.008), (0.21, 0.0, 0.075), M["endpoint"])

        # Independently rotating + explodable Multi-Zone Carrier Head hovering on platen
        # Offset slightly from platen center (eccentric orbital geometry!)
        hx_off = 0.15 if idx != 3 else -0.14
        hy_off = 0.08 if idx == 1 else (-0.08 if idx == 2 else 0.12)
        h_path = f"/Asset/PolishingDeck/CarrierHead_{idx}"
        define_xform(stage, h_path, translate=(px + hx_off, py + hy_off, pz + 0.085))
        # 300mm Wafer (0.15m radius) right at pad interface
        add_cylinder(stage, f"{h_path}/Wafer_300mm", 0.15, 0.006, (0.0, 0.0, 0.003), 32, "Z", wafer_mat)
        # PEEK Retaining Ring encircling wafer (prevents edge-fast profile)
        add_ring(stage, f"{h_path}/RetainingRing", 0.185, 0.154, 0.028, (0.0, 0.0, 0.014), 32, M["peek_ring"])
        # 5-Zone Concentric Pneumatic Membrane Rings (visible on head explode!)
        add_cylinder(stage, f"{h_path}/Membrane_Zone1_Center", 0.06,  0.016, (0.0, 0.0, 0.028), 24, "Z", M["mem_z1"])
        add_ring(stage,     f"{h_path}/Membrane_Zone2_Mid",    0.11,  0.064, 0.016, (0.0, 0.0, 0.028), 28, M["mem_z2"])
        add_ring(stage,     f"{h_path}/Membrane_Zone3_Edge",   0.152, 0.114, 0.016, (0.0, 0.0, 0.028), 28, M["mem_z3"])
        # Upper Carrier Gimbal Body & Rotary Union Drive Shaft
        add_cylinder(stage, f"{h_path}/CarrierBody", 0.19, 0.075, (0.0, 0.0, 0.075), 28, "Z", M["steel"])
        add_ring(stage,     f"{h_path}/CarrierBezel", 0.196, 0.175, 0.024, (0.0, 0.0, 0.118), 28, M["dark_metal"])
        add_cylinder(stage, f"{h_path}/DriveShaft", 0.042, 0.44, (0.0, 0.0, 0.34), 20, "Z", M["steel"])

        # Independently sweeping Diamond Pad Conditioner Arm
        c_path = f"/Asset/PolishingDeck/Conditioner_{idx}"
        # Compute angle pointing from pivot tower toward platen outer band
        dx, dy = (px - 0.12) - cx_cond, (py + (0.20 if idx != 2 else -0.20)) - cy_cond
        arm_len = math.hypot(dx, dy)
        arm_ang_deg = math.degrees(math.atan2(dy, dx))
        define_xform(stage, c_path, translate=(cx_cond, cy_cond, pz + 0.02), rot_z=arm_ang_deg)
        add_cylinder(stage, f"{c_path}/PivotTower", 0.068, 0.34, (0.0, 0.0, 0.15), 20, "Z", M["dark_metal"])
        add_box(stage, f"{c_path}/SweepArm", (arm_len, 0.055, 0.045), (arm_len * 0.5, 0.0, 0.28), M["steel"])
        add_cylinder(stage, f"{c_path}/HeadSpindle", 0.028, 0.22, (arm_len, 0.0, 0.17), 16, "Z", M["steel"])
        add_cylinder(stage, f"{c_path}/DiamondDisk", 0.054, 0.018, (arm_len, 0.0, 0.062), 24, "Z", M["diamond"])

        # Slurry Dispense Arm & Translucent Live Flow Cone
        s_path = f"/Asset/PolishingDeck/SlurryArm_{idx}"
        sx_base = px + (0.46 if idx < 3 else -0.46)
        sy_base = py + (-0.34 if idx != 2 else 0.34)
        sdx, sdy = (px - sx_base), (py - sy_base)
        s_len = math.hypot(sdx, sdy)
        s_ang = math.degrees(math.atan2(sdy, sdx))
        define_xform(stage, s_path, translate=(sx_base, sy_base, pz + 0.02), rot_z=s_ang)
        add_cylinder(stage, f"{s_path}/ManifoldPost", 0.032, 0.26, (0.0, 0.0, 0.13), 14, "Z", M["frame_alum"])
        add_box(stage, f"{s_path}/DispenseTube", (s_len * 0.85, 0.026, 0.024), (s_len * 0.425, 0.0, 0.23), M["frame_alum"])
        add_cylinder(stage, f"{s_path}/SlurryStream", 0.014, 0.14, (s_len * 0.82, 0.0, 0.13), 12, "Z", slurry_mat)

    # Overhead Carrier Carousel Bridge (connects all 3 polishing heads above deck)
    define_xform(stage, "/Asset/PolishingDeck/CarrierGantry")
    add_cylinder(stage, "/Asset/PolishingDeck/CarrierGantry/CenterHub", 0.26, 0.22, (-1.28, 0.0, 1.72), 28, "Z", M["dark_metal"])
    add_box(stage, "/Asset/PolishingDeck/CarrierGantry/BridgeRail_Main", (2.15, 0.24, 0.16), (-1.18, 0.0, 1.74), M["frame_alum"])
    add_box(stage, "/Asset/PolishingDeck/CarrierGantry/BridgeCross_Rear", (0.24, 1.75, 0.16), (-1.58, 0.0, 1.74), M["frame_alum"])
    for gy in (-1.22, 1.22):
        add_box(stage, f"/Asset/PolishingDeck/CarrierGantry/GantryColumn_{'L' if gy < 0 else 'R'}",
                (0.18, 0.16, 0.72), (-1.58, gy, 1.44), M["dark_metal"])

    # =====================================================================
    # 3. INTEGRATED POST-CMP CLEANER (Dry-In / Dry-Out, X in [+0.28, +1.52])
    # =====================================================================
    define_xform(stage, "/Asset/PostCMPCleaner")
    add_box(stage, "/Asset/PostCMPCleaner/CleanerBase", (1.22, 2.58, 0.48), (0.90, 0.0, 0.84), M["clean_white"])

    # Module A: Megasonic Immersion Tank (-Y side)
    define_xform(stage, "/Asset/PostCMPCleaner/MegasonicTank", translate=(0.88, -0.82, 1.08))
    add_box(stage, "/Asset/PostCMPCleaner/MegasonicTank/TankBody", (0.58, 0.56, 0.44), (0.0, 0.0, 0.22), M["basin"])
    add_box(stage, "/Asset/PostCMPCleaner/MegasonicTank/UltrasonicBath", (0.48, 0.46, 0.34), (0.0, 0.0, 0.25), M["mega_glow"])
    add_cylinder(stage, "/Asset/PostCMPCleaner/MegasonicTank/SubmergedWafer", 0.15, 0.006, (0.0, 0.0, 0.26), 24, "X", M["wafer_si"])

    # Module B: Dual PVA Sponge Roller Brush Scrubbers (Center, Y = -0.15 and +0.35)
    for bi, by in enumerate((-0.14, 0.38), 1):
        bp = f"/Asset/PostCMPCleaner/BrushBox_{bi}"
        define_xform(stage, bp, translate=(0.88, by, 1.08))
        add_box(stage, f"{bp}/ChamberFrame", (0.62, 0.44, 0.46), (0.0, 0.0, 0.23), M["glass_hood"])
        add_box(stage, f"{bp}/BottomDrain", (0.62, 0.44, 0.05), (0.0, 0.0, 0.025), M["basin"])
        # Two counter-rotating PVA roller brushes (horizontal along X, scrubbing both wafer sides)
        for ri, ry in enumerate((-0.075, 0.075), 1):
            rp = f"{bp}/PVABrush_{ri}"
            define_xform(stage, rp, translate=(0.0, ry, 0.24))
            add_cylinder(stage, f"{rp}/Roller", 0.045, 0.38, (0.0, 0.0, 0.0), 20, "X", M["pva_brush"])
            add_cylinder(stage, f"{rp}/CoreShaft", 0.015, 0.46, (0.0, 0.0, 0.0), 12, "X", M["steel"])
        # Wafer vertically held between the two PVA brushes
        add_cylinder(stage, f"{bp}/WaferInBrush", 0.15, 0.006, (0.0, 0.0, 0.24), 24, "Y", M["wafer_si"])

    # Module C: IPA Marangoni Spin-Rinse-Dry (SRD) Chamber (+Y side)
    srd_p = "/Asset/PostCMPCleaner/SRD_MarangoniChamber"
    define_xform(stage, srd_p, translate=(0.88, 0.94, 1.08))
    add_cylinder(stage, f"{srd_p}/SpinBowl", 0.24, 0.44, (0.0, 0.0, 0.22), 28, "Z", M["steel"])
    add_cylinder(stage, f"{srd_p}/DryWafer", 0.15, 0.008, (0.0, 0.0, 0.34), 28, "Z", M["wafer_si"])
    add_box(stage, f"{srd_p}/IPANozzleArm", (0.28, 0.03, 0.03), (-0.08, 0.0, 0.42), M["frame_alum"])

    # =====================================================================
    # 4. EFEM FRONT-END, 3 FOUP LOAD PORTS, ROBOT & HMI (X in [+1.54, +2.60])
    # =====================================================================
    define_xform(stage, "/Asset/EFEM_FrontEnd")
    add_box(stage, "/Asset/EFEM_FrontEnd/EFEM_LowerFrame", (0.72, 2.66, 0.62), (1.88, 0.0, 0.91), M["clean_white"])
    add_box(stage, "/Asset/EFEM_FrontEnd/EFEM_UpperCanopy", (0.76, 2.70, 0.26), (1.88, 0.0, 2.08), M["clean_white"])
    # Glass front mini-environment viewing panes on EFEM
    add_box(stage, "/Asset/EFEM_FrontEnd/EFEM_FrontWindow", (0.03, 2.48, 0.72), (2.23, 0.0, 1.58), M["glass_hood"])

    # Articulating Wafer Transfer Robot inside EFEM
    rob_p = "/Asset/EFEM_FrontEnd/TransferRobot"
    define_xform(stage, rob_p, translate=(1.88, 0.0, 1.24))
    add_cylinder(stage, f"{rob_p}/RobotPedestal", 0.11, 0.22, (0.0, 0.0, 0.11), 20, "Z", M["dark_metal"])
    add_box(stage, f"{rob_p}/UpperArm", (0.34, 0.08, 0.045), (0.14, 0.0, 0.24), M["steel"])
    add_box(stage, f"{rob_p}/EndEffectorBlade", (0.26, 0.09, 0.014), (0.34, 0.0, 0.27), M["frame_alum"])
    add_cylinder(stage, f"{rob_p}/TransferredWafer", 0.15, 0.005, (0.36, 0.0, 0.282), 24, "Z", M["wafer_si"])

    # 3 FOUP Load Ports facing the cleanroom aisle (+X) for OHT handoff
    for li, ly in enumerate((-0.82, 0.0, 0.82), 1):
        lp = f"/Asset/EFEM_FrontEnd/LoadPort_{li}"
        define_xform(stage, lp, translate=(2.36, ly, 0.0))
        add_box(stage, f"{lp}/Pedestal", (0.44, 0.44, 0.90), (0.0, 0.0, 0.45), M["dark_metal"])
        add_box(stage, f"{lp}/DockPlate", (0.46, 0.46, 0.04), (0.0, 0.0, 0.92), M["steel"])
        # 300mm FOUP Pod docked on top
        add_box(stage, f"{lp}/FOUP_Body", (0.35, 0.37, 0.34), (-0.01, 0.0, 1.11), M["foup_body"])
        add_box(stage, f"{lp}/FOUP_TopFlange", (0.14, 0.14, 0.04), (-0.01, 0.0, 1.30), M["dark_metal"])
        add_box(stage, f"{lp}/FOUP_Window", (0.02, 0.25, 0.24), (0.165, 0.0, 1.11), M["glass_hood"])

    # Inline Optical Metrology Scan Station inside EFEM
    add_box(stage, "/Asset/EFEM_FrontEnd/InlineMetrologyStation", (0.42, 0.44, 0.28), (1.88, -1.04, 1.36), M["dark_metal"])
    add_box(stage, "/Asset/EFEM_FrontEnd/MetrologyLaserHead", (0.12, 0.12, 0.16), (1.88, -1.04, 1.58), M["endpoint"])

    # Operator HMI Touchscreen Swing-Arm Console & Signal Tower
    add_box(stage, "/Asset/EFEM_FrontEnd/HMI_Arm", (0.22, 0.06, 0.06), (2.28, 1.38, 1.52), M["dark_metal"])
    add_box(stage, "/Asset/EFEM_FrontEnd/OperatorHMI_Bezel", (0.05, 0.46, 0.34), (2.39, 1.38, 1.52), M["dark_metal"])
    add_box(stage, "/Asset/EFEM_FrontEnd/OperatorHMI_Screen", (0.02, 0.41, 0.29), (2.415, 1.38, 1.52), M["hmi_screen"])

    add_cylinder(stage, "/Asset/EFEM_FrontEnd/SignalPole", 0.022, 0.46, (2.15, 1.24, 2.38), 14, "Z", M["steel"])
    add_cylinder(stage, "/Asset/EFEM_FrontEnd/StatusGreen", 0.045, 0.09, (2.15, 1.24, 2.52), 18, "Z", M["tower_ok"])
    add_cylinder(stage, "/Asset/EFEM_FrontEnd/StatusAmber", 0.045, 0.09, (2.15, 1.24, 2.61), 18, "Z", M["tower_amber"])

    # =====================================================================
    # 5. CLEANROOM MINI-ENVIRONMENT ENCLOSURE (Toggleable Cutaway Hood!)
    # =====================================================================
    define_xform(stage, "/Asset/CleanroomEnclosure")
    # Extruded aluminum vertical frame posts
    for tag, (fx, fy) in [
        ("Post_SW", (-2.44, -1.36)), ("Post_NW", (-2.44, 1.36)),
        ("Post_SM", ( 0.26, -1.36)), ("Post_NM", ( 0.26, 1.36)),
        ("Post_SE", ( 1.52, -1.36)), ("Post_NE", ( 1.52, 1.36)),
    ]:
        add_box(stage, f"/Asset/CleanroomEnclosure/{tag}", (0.075, 0.075, 1.56), (fx, fy, 1.38), M["frame_alum"])

    # Top perimeter canopy rail + ULPA/FFU laminar downflow filter hood
    add_box(stage, "/Asset/CleanroomEnclosure/ULPA_CanopyRoof", (4.04, 2.78, 0.22), (-0.46, 0.0, 2.15), M["clean_white"])
    add_box(stage, "/Asset/CleanroomEnclosure/TopExhaustPlenum", (0.85, 0.95, 0.24), (-1.55, 0.0, 2.38), M["steel"])

    # Translucent safety-interlock viewing panels around wet polishing & cleaning zone
    add_box(stage, "/Asset/CleanroomEnclosure/GlassPanel_South", (3.86, 0.025, 0.92), (-0.46, -1.36, 1.58), M["glass_hood"])
    add_box(stage, "/Asset/CleanroomEnclosure/GlassPanel_North", (3.86, 0.025, 0.92), (-0.46,  1.36, 1.58), M["glass_hood"])
    add_box(stage, "/Asset/CleanroomEnclosure/GlassPanel_Rear",  (0.025, 2.64, 0.92), (-2.44, 0.0,  1.58), M["glass_hood"])

    stage.GetRootLayer().Save()
    return out_path


# ---------------------------------------------------------------------------
# 2. Standalone Hero Cutaway Showcase Stage: cmp_hero.usda
#    (Includes Sub-Fab Concrete Waffle Slab + Isolated Pedestal + Decoupled Floor)
# ---------------------------------------------------------------------------

def build_cmp_hero_showcase() -> Path:
    out_path = ROOT_DIR / "cmp_hero.usda"
    stage = init_stage(out_path, default_prim="World")

    M = {
        "concrete":    make_mat(stage, "/World/Looks/WaffleConcreteMat", (0.48, 0.50, 0.54), metallic=0.02, roughness=0.82),
        "pedestal":    make_mat(stage, "/World/Looks/IsolatedPedestalMat",(0.36, 0.40, 0.46), metallic=0.05, roughness=0.72),
        "raised_flr":  make_mat(stage, "/World/Looks/RaisedWalkwayMat",  (0.76, 0.79, 0.84), metallic=0.14, roughness=0.34),
        "stanchion":   make_mat(stage, "/World/Looks/FloorStanchionMat", (0.52, 0.56, 0.62), metallic=0.65, roughness=0.38),
        "subfab_pump": make_mat(stage, "/World/Looks/SubfabSkidMat",     (0.24, 0.34, 0.46), metallic=0.40, roughness=0.42),
        "slurry_drum": make_mat(stage, "/World/Looks/SlurryTankMat",     (0.18, 0.58, 0.74), metallic=0.10, roughness=0.35),
        "pipe_rigid":  make_mat(stage, "/World/Looks/SubfabPipeMat",     (0.70, 0.74, 0.80), metallic=0.78, roughness=0.28),
        "iso_trench":  make_mat(stage, "/World/Looks/IsoTrenchGlowMat",  (0.95, 0.68, 0.14), metallic=0.05, roughness=0.35, emissive=(0.35, 0.22, 0.02)),
    }

    # Reference the exact hero CMP asset at origin (0, 0, 0)
    cmp_xf = UsdGeom.Xform.Define(stage, "/World/CMP_HeroTool")
    cmp_xf.GetPrim().GetReferences().AddReference("./assets/cmp_polisher.usda")

    # =====================================================================
    # SUB-FAB STRUCTURAL DECOUPLING & WAFFLE-SLAB ARCHITECTURE (Z = -1.50 .. 0.0)
    # =====================================================================
    define_xform(stage, "/World/SubFabArchitecture")

    # 1. Sub-Fab Structural Concrete Waffle Slab (Z = -1.50 .. -0.85m)
    #    Deep intersecting concrete ribs with laminar air return openings between them!
    define_xform(stage, "/World/SubFabArchitecture/WaffleSlab")
    for xi, rx in enumerate((-4.2, -2.8, -1.4, 0.0, 1.4, 2.8, 4.2)):
        add_box(stage, f"/World/SubFabArchitecture/WaffleSlab/RibX_{xi}", (0.28, 7.6, 0.55), (rx, 0.0, -1.18), M["concrete"])
    for yi, ry in enumerate((-3.6, -2.2, -0.8, 0.8, 2.2, 3.6)):
        add_box(stage, f"/World/SubFabArchitecture/WaffleSlab/RibY_{yi}", (8.8, 0.28, 0.55), (0.0, ry, -1.18), M["concrete"])
    # Lower sub-fab plenum floor slab
    add_box(stage, "/World/SubFabArchitecture/SubFabPlenumFloor", (9.0, 7.8, 0.14), (0.0, 0.0, -1.52), M["concrete"])

    # 2. Dedicated Isolated Reinforced Concrete Tool Pedestal (rises cleanly from waffle slab to Z = 0.0!)
    #    Mechanically SEPARATED from the surrounding raised walkway tiles by a 60mm isolation gap!
    add_box(stage, "/World/SubFabArchitecture/IsolatedToolPedestal", (5.06, 3.06, 0.90), (0.0, 0.0, -0.45), M["pedestal"])
    # Highlighted isolation gap rim around the pedestal top (Z = -0.02)
    for tag, size, pos in [
        ("TrenchGlow_N", (5.26, 0.04, 0.03), (0.0,  1.61, -0.02)),
        ("TrenchGlow_S", (5.26, 0.04, 0.03), (0.0, -1.61, -0.02)),
        ("TrenchGlow_W", (0.04, 3.18, 0.03), (-2.61, 0.0, -0.02)),
        ("TrenchGlow_E", (0.04, 3.18, 0.03), ( 2.61, 0.0, -0.02)),
    ]:
        add_box(stage, f"/World/SubFabArchitecture/{tag}", size, pos, M["iso_trench"])

    # 3. Decoupled Raised Perforated Cleanroom Walkway surrounding the tool (4 separate slabs + stanchions!)
    define_xform(stage, "/World/SubFabArchitecture/DecoupledRaisedFloor")
    walkway_slabs = [
        ("Walkway_North", (9.0, 2.15, 0.06), (0.0,  2.74, -0.03)),
        ("Walkway_South", (9.0, 2.15, 0.06), (0.0, -2.74, -0.03)),
        ("Walkway_West",  (1.82, 3.32, 0.06), (-3.59, 0.0, -0.03)),
        ("Walkway_East",  (1.82, 3.32, 0.06), ( 3.59, 0.0, -0.03)),
    ]
    for wname, wsize, wpos in walkway_slabs:
        add_box(stage, f"/World/SubFabArchitecture/DecoupledRaisedFloor/{wname}", wsize, wpos, M["raised_flr"])
    # Raised-floor support stanchions (sitting on waffle ribs, NEVER touching the isolated pedestal!)
    st_idx = 0
    for sx in (-4.2, -2.8, 0.0, 2.8, 4.2):
        for sy in (-3.6, -2.2, 2.2, 3.6):
            st_idx += 1
            add_cylinder(stage, f"/World/SubFabArchitecture/DecoupledRaisedFloor/Stanchion_{st_idx}",
                         0.032, 0.86, (sx, sy, -0.48), 10, "Z", M["stanchion"])

    # 4. Sub-Fab Slurry Blend Skid & Vacuum Exhaust Skid (mounted BELOW the tool on sub-fab floor)
    define_xform(stage, "/World/SubFabArchitecture/SubFabSupportSkids")
    add_box(stage, "/World/SubFabArchitecture/SubFabSupportSkids/SlurryBlendSkid", (1.25, 1.45, 0.72), (-3.35, -0.45, -1.08), M["subfab_pump"])
    add_cylinder(stage, "/World/SubFabArchitecture/SubFabSupportSkids/SlurryTank_Cu",  0.22, 0.62, (-3.65, -0.82, -1.04), 20, "Z", M["slurry_drum"])
    add_cylinder(stage, "/World/SubFabArchitecture/SubFabSupportSkids/SlurryTank_Bar", 0.22, 0.62, (-3.65, -0.10, -1.04), 20, "Z", M["slurry_drum"])
    # Sub-fab rigid headers stopping BELOW the flexible bellows (visibly connected via flex joints!)
    for pi, py in enumerate((-0.55, -0.18, 0.18, 0.58), 1):
        add_cylinder(stage, f"/World/SubFabArchitecture/SubFabSupportSkids/HeaderStub_{pi}",
                     0.045, 0.85, (-2.38, py, -0.45), 14, "Z", M["pipe_rigid"])

    # Lighting + Cameras for Cycles / usdview inspection
    key = UsdLux.DistantLight.Define(stage, "/World/Lights/StudioKey")
    key.CreateIntensityAttr(1.4)
    key.CreateColorAttr(Gf.Vec3f(0.96, 0.98, 1.0))
    UsdGeom.XformCommonAPI(key).SetRotate(Gf.Vec3f(42.0, 15.0, -35.0))

    fill = UsdLux.RectLight.Define(stage, "/World/Lights/OverheadCleanroom")
    fill.CreateWidthAttr(6.0)
    fill.CreateHeightAttr(4.0)
    fill.CreateIntensityAttr(2.2)
    fill.CreateColorAttr(Gf.Vec3f(0.90, 0.96, 1.0))
    UsdGeom.XformCommonAPI(fill).SetTranslate(Gf.Vec3d(0.0, 0.0, 4.2))

    stage.GetRootLayer().Save()
    return out_path


def main():
    p_asset = build_hero_cmp_asset()
    p_hero = build_cmp_hero_showcase()
    print(f"[build_hero_cmp] Built Stage 2 hero asset: {p_asset}")
    print(f"[build_hero_cmp] Built hero cutaway showcase: {p_hero}")


if __name__ == "__main__":
    main()
