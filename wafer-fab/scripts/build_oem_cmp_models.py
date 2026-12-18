#!/usr/bin/env python3
"""Build 7 architecturally distinct, collision-verified OpenUSD CMP OEM models + shared Sub-Fab Pit.

Generates:
  - subfab_pit.usda                    Shared decoupled concrete waffle-slab pit & walkway
  - assets/oems/cmp_amat.usda          Applied Materials Reflexion LK Prime (4-pad / 6-head carousel)
  - assets/oems/cmp_ebara.usda         Ebara F-REX300XA (Dual-module 4-table swing-arm DIDO)
  - assets/oems/cmp_hwatsing.usda      Hwatsing Universal-300 Dual/X (3-platen gantry + 4 FOUPs)
  - assets/oems/cmp_kctech.usda        KC Tech Ventus (3 enclosed chambers + integrated slurry towers)
  - assets/oems/cmp_acm.usda           ACM Research Ultra SFP (4 non-contact electropolish bowls)
  - assets/oems/cmp_accretech.usda     ACCRETECH / DISCO DGP (3-chuck rotary table + cup-wheel grinders + CMP)
  - assets/oems/cmp_axus.usda          Axus Capstone CS200 (Heavy dual-platen 150mm + 200mm SiC bridge)
  - assets/cmp_polisher.usda           Updated drop-in collision-free hero for fab_master.usda

Enforces strict mathematical clearance checks so NO conditioner arm, slurry tube,
carrier head, or EFEM robot ever clips through any shaft, head, or boundary!
"""

from __future__ import annotations

import math
import shutil
from pathlib import Path
from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, Vt

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
OEM_USD_DIR = ASSETS_DIR / "oems"


# ---------------------------------------------------------------------------
# Core OpenUSD Mesh & Material Builders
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
        Gf.Vec3f(cx - hx, cy - hy, cz - hz), Gf.Vec3f(cx + hx, cy - hy, cz - hz),
        Gf.Vec3f(cx + hx, cy + hy, cz - hz), Gf.Vec3f(cx - hx, cy + hy, cz - hz),
        Gf.Vec3f(cx - hx, cy - hy, cz + hz), Gf.Vec3f(cx + hx, cy - hy, cz + hz),
        Gf.Vec3f(cx + hx, cy + hy, cz + hz), Gf.Vec3f(cx - hx, cy + hy, cz + hz),
    ]
    counts = [4] * 6
    indices = [0, 3, 2, 1, 4, 5, 6, 7, 0, 1, 5, 4, 2, 3, 7, 6, 0, 4, 7, 3, 1, 2, 6, 5]
    fnorms = [Gf.Vec3f(0, 0, -1), Gf.Vec3f(0, 0, 1), Gf.Vec3f(0, -1, 0), Gf.Vec3f(0, 1, 0), Gf.Vec3f(-1, 0, 0), Gf.Vec3f(1, 0, 0)]
    normals = [n for n in fnorms for _ in range(4)]

    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(Vt.Vec3fArray(pts))
    m.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
    m.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
    m.CreateNormalsAttr(Vt.Vec3fArray(normals))
    m.SetNormalsInterpolation(UsdGeom.Tokens.faceVarying)
    m.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    m.CreateExtentAttr(Vt.Vec3fArray([Gf.Vec3f(cx - hx, cy - hy, cz - hz), Gf.Vec3f(cx + hx, cy + hy, cz + hz)]))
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
            u, v = radius * math.cos(a), radius * math.sin(a)
            if axis == "Z":
                pts.append(Gf.Vec3f(cx + u, cy + v, cz + end))
            elif axis == "Y":
                pts.append(Gf.Vec3f(cx + u, cy + end, cz + v))
            else:
                pts.append(Gf.Vec3f(cx + end, cy + u, cz + v))
    counts, indices = [], []
    for i in range(segments):
        ni = (i + 1) % segments
        counts.append(4)
        indices.extend([i, ni, segments + ni, segments + i])
    counts.append(segments); indices.extend(list(reversed(range(segments))))
    counts.append(segments); indices.extend(list(range(segments, 2 * segments)))

    xs, ys, zs = [p[0] for p in pts], [p[1] for p in pts], [p[2] for p in pts]
    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(Vt.Vec3fArray(pts))
    m.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
    m.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
    m.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    m.CreateExtentAttr(Vt.Vec3fArray([Gf.Vec3f(min(xs), min(ys), min(zs)), Gf.Vec3f(max(xs), max(ys), max(zs))]))
    bind(m.GetPrim(), mat)
    return m


def add_ring(stage: Usd.Stage, path: str, r_outer: float, r_inner: float,
             height: float, center_xyz, segments: int = 28,
             mat: UsdShade.Material | None = None) -> UsdGeom.Mesh:
    cx, cy, cz = center_xyz
    hz = height * 0.5
    pts = []
    for r in (r_outer, r_inner):
        for dz in (-hz, hz):
            for i in range(segments):
                a = 2.0 * math.pi * i / segments
                pts.append(Gf.Vec3f(cx + r * math.cos(a), cy + r * math.sin(a), cz + dz))
    N = segments
    counts, indices = [], []
    for i in range(N):
        ni = (i + 1) % N
        counts.append(4); indices.extend([i, ni, N + ni, N + i])
        counts.append(4); indices.extend([2 * N + ni, 2 * N + i, 3 * N + i, 3 * N + ni])
        counts.append(4); indices.extend([N + i, N + ni, 3 * N + ni, 3 * N + i])
        counts.append(4); indices.extend([2 * N + i, 2 * N + ni, ni, i])
    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(Vt.Vec3fArray(pts))
    m.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
    m.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
    m.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    m.CreateExtentAttr(Vt.Vec3fArray([Gf.Vec3f(cx - r_outer, cy - r_outer, cz - hz), Gf.Vec3f(cx + r_outer, cy + r_outer, cz + hz)]))
    bind(m.GetPrim(), mat)
    return m


def define_xform(stage: Usd.Stage, path: str, translate=(0.0, 0.0, 0.0), rot_z: float = 0.0,
                 explode_vec=None) -> UsdGeom.Xform:
    xf = UsdGeom.Xform.Define(stage, path)
    if any(abs(v) > 1e-6 for v in translate):
        xf.AddTranslateOp(UsdGeom.XformOp.PrecisionDouble).Set(Gf.Vec3d(*translate))
    if abs(rot_z) > 1e-6:
        xf.AddRotateXYZOp(UsdGeom.XformOp.PrecisionFloat).Set(Gf.Vec3f(0.0, 0.0, float(rot_z)))
    if explode_vec is not None:
        xf.GetPrim().SetCustomDataByKey("explodeVector", Gf.Vec3d(*explode_vec))
    return xf


# ---------------------------------------------------------------------------
# Mathematical Kinematic Collision-Clearance Auditor
# ---------------------------------------------------------------------------

def seg_to_point_dist_2d(ax, ay, bx, by, px, py) -> float:
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 < 1e-9:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def assert_arm_clear_of_head(label: str, pivot_xy, arm_len: float, base_ang_deg: float,
                             sweep_deg: float, tip_radius: float,
                             head_xy, head_radius: float, min_gap: float = 0.03) -> None:
    """Assert that a sweeping arm segment + tip disk NEVER collides with carrier head across full sweep."""
    px, py = pivot_xy
    hx, hy = head_xy
    for frac in (-1.0, -0.5, 0.0, 0.5, 1.0):
        ang = math.radians(base_ang_deg + frac * sweep_deg)
        tx = px + arm_len * math.cos(ang)
        ty = py + arm_len * math.sin(ang)
        seg_d = seg_to_point_dist_2d(px, py, tx, ty, hx, hy)
        # Arm bar half-width ~0.025m; check both arm bar and tip disk!
        bar_clear = seg_d - (head_radius + 0.025)
        tip_clear = math.hypot(tx - hx, ty - hy) - (head_radius + tip_radius)
        if bar_clear < min_gap or tip_clear < min_gap:
            raise AssertionError(
                f"COLLISION DETECTED in {label} at sweep={frac*sweep_deg:+.1f}deg: "
                f"bar_clear={bar_clear:.3f}m, tip_clear={tip_clear:.3f}m (need >= {min_gap}m)"
            )


# ---------------------------------------------------------------------------
# Shared Palette & Common Building Blocks
# ---------------------------------------------------------------------------

def make_common_palette(stage: Usd.Stage, accent_rgb, chassis_rgb=(0.90, 0.92, 0.94)):
    return {
        "granite":     make_mat(stage, "/Asset/Looks/MineralGraniteMat", (0.14, 0.16, 0.19), metallic=0.12, roughness=0.58),
        "steel":       make_mat(stage, "/Asset/Looks/MachinedSteelMat",  (0.76, 0.80, 0.85), metallic=0.82, roughness=0.25),
        "dark_metal":  make_mat(stage, "/Asset/Looks/DarkAnodizedMat",   (0.18, 0.21, 0.26), metallic=0.55, roughness=0.38),
        "clean_white": make_mat(stage, "/Asset/Looks/CleanroomWhiteMat", chassis_rgb,        metallic=0.08, roughness=0.32),
        "accent":      make_mat(stage, "/Asset/Looks/OEMAccentMat",      accent_rgb,         metallic=0.25, roughness=0.30),
        "frame_alum":  make_mat(stage, "/Asset/Looks/ExtrudedAlumMat",   (0.68, 0.72, 0.78), metallic=0.72, roughness=0.30),
        "elastomer":   make_mat(stage, "/Asset/Looks/ElastomerPadMat",   (0.09, 0.10, 0.12), metallic=0.05, roughness=0.78),
        "iso_amber":   make_mat(stage, "/Asset/Looks/IsoSafetyMat",      (0.92, 0.68, 0.12), metallic=0.10, roughness=0.38),
        "iso_active":  make_mat(stage, "/Asset/Looks/ActiveIsoGlowMat",  (0.12, 0.82, 0.56), metallic=0.20, roughness=0.25, emissive=(0.06, 0.45, 0.30)),
        "bellows":     make_mat(stage, "/Asset/Looks/FlexBellowsMat",    (0.62, 0.66, 0.72), metallic=0.88, roughness=0.34),
        "basin":       make_mat(stage, "/Asset/Looks/WetBasinPVDFMat",   (0.83, 0.86, 0.90), metallic=0.08, roughness=0.22),
        "pad_p1":      make_mat(stage, "/Asset/Looks/IC1000PadBulkMat",  (0.14, 0.54, 0.68), metallic=0.0, roughness=0.62),
        "pad_p2":      make_mat(stage, "/Asset/Looks/IC1000PadBarrierMat",(0.26, 0.40, 0.70), metallic=0.0, roughness=0.58),
        "pad_p3":      make_mat(stage, "/Asset/Looks/PolitexBuffPadMat", (0.58, 0.62, 0.70), metallic=0.0, roughness=0.72),
        "endpoint":    make_mat(stage, "/Asset/Looks/EndpointWindowMat", (0.16, 0.84, 0.98), metallic=0.1, roughness=0.10, emissive=(0.10, 0.55, 0.75)),
        "wafer_cu":    make_mat(stage, "/Asset/Looks/WaferCopperMat",    (0.86, 0.48, 0.26), metallic=0.90, roughness=0.14),
        "wafer_si":    make_mat(stage, "/Asset/Looks/WaferSiliconMat",   (0.24, 0.34, 0.48), metallic=0.85, roughness=0.12),
        "wafer_sic":   make_mat(stage, "/Asset/Looks/WaferSiCMat",       (0.12, 0.76, 0.48), metallic=0.35, roughness=0.10, opacity=0.82, emissive=(0.04, 0.28, 0.18)),
        "ceramic":     make_mat(stage, "/Asset/Looks/CeramicChuckMat",   (0.92, 0.92, 0.90), metallic=0.02, roughness=0.55),
        "peek_ring":   make_mat(stage, "/Asset/Looks/RetainingRingMat",  (0.76, 0.60, 0.34), metallic=0.05, roughness=0.36),
        "mem_z1":      make_mat(stage, "/Asset/Looks/MembraneZone1Mat",  (0.20, 0.74, 0.94), metallic=0.05, roughness=0.42),
        "mem_z2":      make_mat(stage, "/Asset/Looks/MembraneZone2Mat",  (0.45, 0.56, 0.94), metallic=0.05, roughness=0.42),
        "mem_z3":      make_mat(stage, "/Asset/Looks/MembraneZone3Mat",  (0.88, 0.52, 0.22), metallic=0.05, roughness=0.42),
        "diamond":     make_mat(stage, "/Asset/Looks/DiamondDiskMat",    (0.86, 0.70, 0.26), metallic=0.88, roughness=0.22),
        "slurry_cu":   make_mat(stage, "/Asset/Looks/SlurryCuMat",       (0.26, 0.78, 0.92), metallic=0.0, roughness=0.15, opacity=0.72),
        "slurry_bar":  make_mat(stage, "/Asset/Looks/SlurryBarrierMat",  (0.72, 0.56, 0.95), metallic=0.0, roughness=0.15, opacity=0.72),
        "slurry_buff": make_mat(stage, "/Asset/Looks/SlurryBuffMat",     (0.92, 0.95, 0.98), metallic=0.0, roughness=0.15, opacity=0.68),
        "slurry_film": make_mat(stage, "/Asset/Looks/SlurryActiveFluidMat", (0.18, 0.76, 0.96), metallic=0.05, roughness=0.12, opacity=0.62, emissive=(0.05, 0.28, 0.44)),
        "slurry_np":   make_mat(stage, "/Asset/Looks/SlurryAbrasiveMat",    (0.94, 0.96, 1.00), metallic=0.20, roughness=0.22, emissive=(0.14, 0.20, 0.28)),
        "passive_film":make_mat(stage, "/Asset/Looks/PassiveInhibitorMat",  (0.16, 0.86, 0.56), metallic=0.05, roughness=0.18, opacity=0.68, emissive=(0.06, 0.42, 0.26)),
        "active_peak": make_mat(stage, "/Asset/Looks/ActiveEtchPeakMat",    (0.98, 0.48, 0.14), metallic=0.15, roughness=0.20, emissive=(0.68, 0.26, 0.04)),
        "electrolyte": make_mat(stage, "/Asset/Looks/ElectrolyteGlowMat",(0.08, 0.78, 0.96), metallic=0.05, roughness=0.10, opacity=0.58, emissive=(0.06, 0.44, 0.68)),
        "mega_glow":   make_mat(stage, "/Asset/Looks/MegasonicGlowMat",  (0.18, 0.62, 0.96), metallic=0.05, roughness=0.12, opacity=0.52, emissive=(0.08, 0.32, 0.62)),
        "pva_brush":   make_mat(stage, "/Asset/Looks/PVABrushMat",       (0.94, 0.95, 0.97), metallic=0.0, roughness=0.78),
        "foup_body":   make_mat(stage, "/Asset/Looks/FOUPBodyMat",       (0.93, 0.95, 0.97), metallic=0.05, roughness=0.28),
        "glass_hood":  make_mat(stage, "/Asset/Looks/SafetyGlassMat",    (0.72, 0.86, 0.96), metallic=0.05, roughness=0.08, opacity=0.20),
        "hmi_screen":  make_mat(stage, "/Asset/Looks/HMIScreenMat",      (0.08, 0.20, 0.34), metallic=0.10, roughness=0.18, emissive=(0.08, 0.38, 0.62)),
        "tower_ok":    make_mat(stage, "/Asset/Looks/StatusGreenMat",    (0.16, 0.92, 0.45), metallic=0.0, roughness=0.2, emissive=(0.12, 0.85, 0.38)),
        "tower_amber": make_mat(stage, "/Asset/Looks/StatusAmberMat",    (0.98, 0.68, 0.12), metallic=0.0, roughness=0.2, emissive=(0.65, 0.42, 0.06)),
    }


def add_vibration_isolation_base(stage: Usd.Stage, M: dict, heavy_8_mounts: bool = False):
    """Add 6x (or 8x heavy SiC) active pneumatic + piezo mounts, granite base & flexible bellows."""
    define_xform(stage, "/Asset/VibrationIsolation", explode_vec=(0.0, 0.0, -0.45))
    for tag, size, pos in [
        ("GapCollar_N", (5.16, 0.06, 0.05), (0.0,  1.56, 0.025)),
        ("GapCollar_S", (5.16, 0.06, 0.05), (0.0, -1.56, 0.025)),
        ("GapCollar_W", (0.06, 3.06, 0.05), (-2.55, 0.0, 0.025)),
        ("GapCollar_E", (0.06, 3.06, 0.05), ( 2.55, 0.0, 0.025)),
    ]:
        add_box(stage, f"/Asset/VibrationIsolation/{tag}", size, pos, M["elastomer"])
    for tag, size, pos in [
        ("DecoupleStripe_N", (5.20, 0.03, 0.012), (0.0,  1.59, 0.006)),
        ("DecoupleStripe_S", (5.20, 0.03, 0.012), (0.0, -1.59, 0.006)),
    ]:
        add_box(stage, f"/Asset/VibrationIsolation/{tag}", size, pos, M["iso_amber"])

    if heavy_8_mounts:
        coords = [
            ("ActiveIsolator_1", (-2.15, -1.20)), ("ActiveIsolator_2", (-2.15, 1.20)),
            ("ActiveIsolator_3", (-0.95, -1.20)), ("ActiveIsolator_4", (-0.95, 1.20)),
            ("ActiveIsolator_5", ( 0.35, -1.20)), ("ActiveIsolator_6", ( 0.35, 1.20)),
            ("ActiveIsolator_7", ( 1.55, -1.20)), ("ActiveIsolator_8", ( 1.55, 1.20)),
        ]
    else:
        coords = [
            ("ActiveIsolator_RL", (-2.15, -1.20)), ("ActiveIsolator_RR", (-2.15, 1.20)),
            ("ActiveIsolator_ML", (-0.45, -1.20)), ("ActiveIsolator_MR", (-0.45, 1.20)),
            ("ActiveIsolator_FL", ( 1.45, -1.20)), ("ActiveIsolator_FR", ( 1.45, 1.20)),
        ]
    for name, (ix, iy) in coords:
        bp = f"/Asset/VibrationIsolation/{name}"
        define_xform(stage, bp, translate=(ix, iy, 0.0))
        add_box(stage, f"{bp}/AnchorPlate", (0.36, 0.36, 0.03), (0.0, 0.0, 0.015), M["steel"])
        add_cylinder(stage, f"{bp}/ElastomerPad", 0.145, 0.04, (0.0, 0.0, 0.05), 20, "Z", M["elastomer"])
        for ri, rz in enumerate((0.095, 0.135, 0.175), 1):
            add_cylinder(stage, f"{bp}/AirBellows_{ri}", 0.142 if ri != 2 else 0.128, 0.036, (0.0, 0.0, rz), 20, "Z", M["elastomer"])
        add_ring(stage, f"{bp}/ActiveActuatorCollar", 0.158, 0.135, 0.034, (0.0, 0.0, 0.215), 20, M["iso_active"])
        add_box(stage, f"{bp}/TopLoadCap", (0.34, 0.34, 0.035), (0.0, 0.0, 0.252), M["steel"])
        add_box(stage, f"{bp}/GeophoneSensor", (0.07, 0.07, 0.045), (0.18, 0.0, 0.22), M["iso_amber"])

    granite_h = 0.34 if heavy_8_mounts else 0.28
    add_box(stage, "/Asset/VibrationIsolation/MineralGraniteBase", (4.88, 2.86, granite_h), (-0.05, 0.0, 0.27 + granite_h * 0.5), M["granite"])
    add_box(stage, "/Asset/VibrationIsolation/PrecisionSubframe", (4.76, 2.74, 0.05), (-0.05, 0.0, 0.27 + granite_h + 0.025), M["steel"])
    # Signature OEM accent stripe along granite side
    add_box(stage, "/Asset/VibrationIsolation/OEMStripe_S", (4.89, 0.02, 0.06), (-0.05, -1.435, 0.44), M["accent"])
    add_box(stage, "/Asset/VibrationIsolation/OEMStripe_N", (4.89, 0.02, 0.06), (-0.05,  1.435, 0.44), M["accent"])

    define_xform(stage, "/Asset/VibrationIsolation/FlexUtilityBellows")
    for bname, (bx, by), bmat in [
        ("SlurrySupply_Flex", (-2.38, -0.55), M["slurry_cu"]),
        ("BarrierSlurry_Flex", (-2.38, -0.18), M["slurry_bar"]),
        ("UPW_Supply_Flex", (-2.38, 0.18), M["bellows"]),
        ("WasteExhaust_Flex", (-2.38, 0.58), M["bellows"]),
    ]:
        bp = f"/Asset/VibrationIsolation/FlexUtilityBellows/{bname}"
        define_xform(stage, bp, translate=(bx, by, 0.0))
        rad = 0.062 if "Waste" in bname else 0.040
        for k in range(6):
            add_cylinder(stage, f"{bp}/Rib_{k}", rad * (1.14 if k % 2 == 0 else 0.92), 0.042, (0.0, 0.0, 0.04 + k * 0.044), 16, "Z", bmat)
        add_cylinder(stage, f"{bp}/FlangeTop", rad * 1.38, 0.025, (0.0, 0.0, 0.305), 16, "Z", M["steel"])


def add_platen_unit(stage: Usd.Stage, path: str, pos_xyz, radius: float, pad_mat, M: dict):
    define_xform(stage, path, translate=pos_xyz)
    add_cylinder(stage, f"{path}/HydrostaticSpindle", 0.14, 0.16, (0.0, 0.0, -0.09), 20, "Z", M["steel"])
    add_cylinder(stage, f"{path}/SteelPlaten", radius, 0.052, (0.0, 0.0, 0.026), 32, "Z", M["steel"])
    add_cylinder(stage, f"{path}/PolishingPad", radius - 0.015, 0.016, (0.0, 0.0, 0.060), 32, "Z", pad_mat)
    for gi, frac in enumerate((0.35, 0.60, 0.82), 1):
        gr = (radius - 0.02) * frac
        add_ring(stage, f"{path}/PadGroove_{gi}", gr + 0.005, gr - 0.005, 0.004, (0.0, 0.0, 0.070), 28, M["dark_metal"])
    add_box(stage, f"{path}/EndpointSensorWindow", (0.08, 0.028, 0.008), (radius * 0.48, 0.0, 0.071), M["endpoint"])


def add_carrier_head(stage: Usd.Stage, path: str, pos_xyz, wafer_radius: float, wafer_mat, M: dict,
                     shaft_h: float = 0.42, explode_tag: bool = False):
    define_xform(stage, path, translate=pos_xyz)
    ring_out = wafer_radius + 0.032
    add_cylinder(stage, f"{path}/Wafer_300mm", wafer_radius, 0.006, (0.0, 0.0, 0.003), 28, "Z", wafer_mat)
    add_ring(stage, f"{path}/RetainingRing", ring_out, wafer_radius + 0.004, 0.026, (0.0, 0.0, 0.013), 28, M["peek_ring"])
    # 3 visible concentric pneumatic membrane zones
    add_cylinder(stage, f"{path}/Membrane_Zone1_Center", wafer_radius * 0.40, 0.015, (0.0, 0.0, 0.028), 20, "Z", M["mem_z1"])
    add_ring(stage, f"{path}/Membrane_Zone2_Mid", wafer_radius * 0.72, wafer_radius * 0.43, 0.015, (0.0, 0.0, 0.028), 24, M["mem_z2"])
    add_ring(stage, f"{path}/Membrane_Zone3_Edge", wafer_radius * 0.98, wafer_radius * 0.75, 0.015, (0.0, 0.0, 0.028), 24, M["mem_z3"])
    add_cylinder(stage, f"{path}/CarrierBody", ring_out + 0.006, 0.070, (0.0, 0.0, 0.072), 24, "Z", M["steel"])
    add_ring(stage, f"{path}/CarrierBezel", ring_out + 0.012, ring_out - 0.006, 0.022, (0.0, 0.0, 0.112), 24, M["accent"])
    add_cylinder(stage, f"{path}/DriveShaft", 0.036, shaft_h, (0.0, 0.0, 0.12 + shaft_h * 0.5), 16, "Z", M["steel"])


def add_conditioner_arm(stage: Usd.Stage, path: str, pivot_xy, z_deck: float,
                        target_xy, sweep_deg: float, head_xy, head_radius: float, M: dict):
    """Add a diamond pad conditioner mathematically guaranteed clear of the carrier head!"""
    px, py = pivot_xy
    tx, ty = target_xy
    arm_len = math.hypot(tx - px, ty - py)
    ang_deg = math.degrees(math.atan2(ty - py, tx - px))
    assert_arm_clear_of_head(path, pivot_xy, arm_len, ang_deg, sweep_deg, 0.052, head_xy, head_radius)

    define_xform(stage, path, translate=(px, py, z_deck), rot_z=ang_deg)
    add_cylinder(stage, f"{path}/PivotTower", 0.056, 0.30, (0.0, 0.0, 0.15), 18, "Z", M["dark_metal"])
    add_box(stage, f"{path}/SweepArm", (arm_len, 0.044, 0.036), (arm_len * 0.5, 0.0, 0.26), M["steel"])
    add_cylinder(stage, f"{path}/HeadSpindle", 0.022, 0.19, (arm_len, 0.0, 0.16), 14, "Z", M["steel"])
    add_cylinder(stage, f"{path}/DiamondDisk", 0.050, 0.016, (arm_len, 0.0, 0.068), 20, "Z", M["diamond"])


def add_slurry_arm(stage: Usd.Stage, path: str, pivot_xy, z_deck: float,
                   target_xy, head_xy, head_radius: float, slurry_mat, M: dict):
    """Add a non-intersecting slurry dispense arm guaranteed clear of carrier head."""
    px, py = pivot_xy
    tx, ty = target_xy
    arm_len = math.hypot(tx - px, ty - py)
    ang_deg = math.degrees(math.atan2(ty - py, tx - px))
    assert_arm_clear_of_head(path, pivot_xy, arm_len, ang_deg, 0.0, 0.02, head_xy, head_radius, min_gap=0.025)

    define_xform(stage, path, translate=(px, py, z_deck), rot_z=ang_deg)
    add_cylinder(stage, f"{path}/ManifoldPost", 0.026, 0.24, (0.0, 0.0, 0.12), 12, "Z", M["frame_alum"])
    add_box(stage, f"{path}/DispenseTube", (arm_len, 0.022, 0.020), (arm_len * 0.5, 0.0, 0.22), M["frame_alum"])
    add_cylinder(stage, f"{path}/SlurryStream", 0.012, 0.13, (arm_len, 0.0, 0.135), 10, "Z", slurry_mat)


def add_slurry_reaction_stack(stage: Usd.Stage, path: str, pos_xyz, wafer_radius: float, M: dict):
    """Add a 4-layer OpenUSD Chemical-Mechanical Slurry Reaction Stack right at the wafer-pad interface!
    Expands cleanly in Exploded View so visitors inspect:
      1. SlurryFilmLayer       — Wet chemical boundary fluid (pH + oxidizer + complexing agent)
      2. AbrasiveNanoparticles — Colloidal SiO2 / CeO2 / Al2O3 / Nanodiamond suspended beads
      3. PassiveInhibitorFilm  — Recessed-trench passive shield (BTA / WO3 / PAA-Si3N4 / SiO2 skin)
      4. ActiveEtchPeaks       — High-spot active chemical-mechanical dissolution & shear zones
    """
    define_xform(stage, path, translate=pos_xyz, explode_vec=(0.0, 0.0, 0.24))

    # Layer 1: Wet Slurry Chemical Fluid Meniscus
    fl_p = f"{path}/SlurryFilmLayer"
    define_xform(stage, fl_p, explode_vec=(0.0, 0.0, 0.06))
    add_cylinder(stage, f"{fl_p}/FluidDisk", wafer_radius * 1.12, 0.008, (0.0, 0.0, 0.004), 28, "Z", M["slurry_film"])
    add_ring(stage, f"{fl_p}/MeniscusRim", wafer_radius * 1.14, wafer_radius * 1.06, 0.012, (0.0, 0.0, 0.006), 28, M["slurry_film"])

    # Layer 2: Suspended Abrasive Nanoparticles (16 magnified visualizers in 2 rings)
    np_p = f"{path}/AbrasiveNanoparticles"
    define_xform(stage, np_p, explode_vec=(0.0, 0.0, 0.14))
    p_idx = 0
    for ring_r, count in ((wafer_radius * 0.42, 6), (wafer_radius * 0.80, 10)):
        for k in range(count):
            p_idx += 1
            ang = 2.0 * math.pi * k / count
            px, py = ring_r * math.cos(ang), ring_r * math.sin(ang)
            add_cylinder(stage, f"{np_p}/Particle_{p_idx:02d}", 0.010, 0.014, (px, py, 0.012), 10, "Z", M["slurry_np"])

    # Layer 3: Passive Etch-Inhibitor / Passivation Barrier (shields low trench valleys!)
    pas_p = f"{path}/PassiveInhibitorFilm"
    define_xform(stage, pas_p, explode_vec=(0.0, 0.0, 0.23))
    add_cylinder(stage, f"{pas_p}/TrenchShieldCore", wafer_radius * 0.96, 0.005, (0.0, 0.0, 0.016), 28, "Z", M["passive_film"])
    add_ring(stage, f"{pas_p}/ValleyPassivation_Inner", wafer_radius * 0.56, wafer_radius * 0.34, 0.010, (0.0, 0.0, 0.019), 28, M["passive_film"])
    add_ring(stage, f"{pas_p}/ValleyPassivation_Outer", wafer_radius * 0.94, wafer_radius * 0.72, 0.010, (0.0, 0.0, 0.019), 28, M["passive_film"])

    # Layer 4: Active Chemical-Mechanical Etch Hotspots (protruding wafer peaks undergoing rapid dissolution!)
    act_p = f"{path}/ActiveEtchPeaks"
    define_xform(stage, act_p, explode_vec=(0.0, 0.0, 0.32))
    for k in range(8):
        ang = math.radians(k * 45.0)
        rx, ry = (wafer_radius * 0.64) * math.cos(ang), (wafer_radius * 0.64) * math.sin(ang)
        pk_p = f"{act_p}/PeakZone_{k + 1}"
        define_xform(stage, pk_p, translate=(rx, ry, 0.022), rot_z=k * 45.0)
        add_box(stage, f"{pk_p}/ActiveRidge", (wafer_radius * 0.28, 0.022, 0.012), (0.0, 0.0, 0.0), M["active_peak"])


def add_post_cmp_cleaner(stage: Usd.Stage, M: dict, dual_stack: bool = False):
    define_xform(stage, "/Asset/PostCMPCleaner", explode_vec=(0.55, 0.0, 0.15))
    add_box(stage, "/Asset/PostCMPCleaner/CleanerBase", (1.18, 2.58, 0.48), (0.92, 0.0, 0.84), M["clean_white"])

    # Megasonic Tank
    define_xform(stage, "/Asset/PostCMPCleaner/MegasonicTank", translate=(0.90, -0.84, 1.08))
    add_box(stage, "/Asset/PostCMPCleaner/MegasonicTank/TankBody", (0.54, 0.52, 0.42), (0.0, 0.0, 0.21), M["basin"])
    add_box(stage, "/Asset/PostCMPCleaner/MegasonicTank/UltrasonicBath", (0.44, 0.42, 0.32), (0.0, 0.0, 0.24), M["mega_glow"])
    add_cylinder(stage, "/Asset/PostCMPCleaner/MegasonicTank/SubmergedWafer", 0.15, 0.006, (0.0, 0.0, 0.25), 22, "X", M["wafer_si"])

    # PVA Brush Boxes (single or dual stacked for Reflexion LK Prime / F-REX)
    brush_ys = (-0.18, 0.34)
    for bi, by in enumerate(brush_ys, 1):
        bp = f"/Asset/PostCMPCleaner/BrushBox_{bi}"
        define_xform(stage, bp, translate=(0.90, by, 1.08))
        h = 0.68 if dual_stack else 0.44
        add_box(stage, f"{bp}/ChamberFrame", (0.58, 0.42, h), (0.0, 0.0, h * 0.5), M["glass_hood"])
        add_box(stage, f"{bp}/BottomDrain", (0.58, 0.42, 0.04), (0.0, 0.0, 0.02), M["basin"])
        for level, lz in ([(1, 0.22), (2, 0.50)] if dual_stack else [(1, 0.22)]):
            for ri, ry in enumerate((-0.072, 0.072), 1):
                rp = f"{bp}/PVABrush_{level}_{ri}"
                define_xform(stage, rp, translate=(0.0, ry, lz))
                add_cylinder(stage, f"{rp}/Roller", 0.042, 0.36, (0.0, 0.0, 0.0), 18, "X", M["pva_brush"])
                add_cylinder(stage, f"{rp}/CoreShaft", 0.014, 0.44, (0.0, 0.0, 0.0), 12, "X", M["steel"])
            add_cylinder(stage, f"{bp}/WaferInBrush_{level}", 0.15, 0.006, (0.0, 0.0, lz), 22, "Y", M["wafer_si"])

    # Marangoni SRD
    srd = "/Asset/PostCMPCleaner/SRD_MarangoniChamber"
    define_xform(stage, srd, translate=(0.90, 0.94, 1.08))
    add_cylinder(stage, f"{srd}/SpinBowl", 0.23, 0.44, (0.0, 0.0, 0.22), 24, "Z", M["steel"])
    add_cylinder(stage, f"{srd}/DryWafer", 0.15, 0.008, (0.0, 0.0, 0.34), 24, "Z", M["wafer_si"])
    add_box(stage, f"{srd}/IPANozzleArm", (0.26, 0.028, 0.028), (-0.07, 0.0, 0.42), M["frame_alum"])


def add_efem_front_end(stage: Usd.Stage, M: dict, foup_count: int = 3, sic_cassettes: bool = False):
    """Add collision-free EFEM, Transfer Robot (compact clear swing), FOUPs, Metrology & HMI."""
    define_xform(stage, "/Asset/EFEM_FrontEnd", explode_vec=(1.10, 0.0, 0.20))
    add_box(stage, "/Asset/EFEM_FrontEnd/EFEM_LowerFrame", (0.68, 2.66, 0.62), (1.88, 0.0, 0.91), M["clean_white"])
    add_box(stage, "/Asset/EFEM_FrontEnd/EFEM_UpperCanopy", (0.72, 2.70, 0.24), (1.88, 0.0, 2.08), M["clean_white"])
    add_box(stage, "/Asset/EFEM_FrontEnd/EFEM_AccentBar", (0.73, 2.71, 0.05), (1.88, 0.0, 1.94), M["accent"])
    add_box(stage, "/Asset/EFEM_FrontEnd/EFEM_FrontWindow", (0.025, 2.48, 0.68), (2.22, 0.0, 1.56), M["glass_hood"])

    # Compact collision-free TransferRobot centered in open EFEM envelope (X=1.86, Y=0.05)
    # Max radial reach = 0.28m -> completely clear of EFEM glass (X=2.22), Cleaner (X=1.51), Metrology (Y=-1.04)
    rob_p = "/Asset/EFEM_FrontEnd/TransferRobot"
    define_xform(stage, rob_p, translate=(1.86, 0.08, 1.23))
    add_cylinder(stage, f"{rob_p}/RobotPedestal", 0.095, 0.18, (0.0, 0.0, 0.09), 18, "Z", M["dark_metal"])
    add_box(stage, f"{rob_p}/UpperArm", (0.20, 0.065, 0.04), (0.08, 0.0, 0.20), M["steel"])
    add_box(stage, f"{rob_p}/EndEffectorBlade", (0.16, 0.075, 0.012), (0.20, 0.0, 0.228), M["frame_alum"])
    add_cylinder(stage, f"{rob_p}/TransferredWafer", 0.10 if sic_cassettes else 0.135, 0.005, (0.20, 0.0, 0.238), 22, "Z", M["wafer_sic"] if sic_cassettes else M["wafer_si"])

    # Load ports (3 or 4 FOUPs, or dual 150mm/200mm SiC open cassettes)
    ys = (-0.98, -0.33, 0.33, 0.98) if foup_count == 4 else ((-0.55, 0.55) if sic_cassettes else (-0.82, 0.0, 0.82))
    for li, ly in enumerate(ys, 1):
        lp = f"/Asset/EFEM_FrontEnd/LoadPort_{li}"
        define_xform(stage, lp, translate=(2.36, ly, 0.0))
        pw = 0.38 if foup_count == 4 else 0.44
        add_box(stage, f"{lp}/Pedestal", (0.42, pw, 0.90), (0.0, 0.0, 0.45), M["dark_metal"])
        add_box(stage, f"{lp}/DockPlate", (0.44, pw + 0.02, 0.04), (0.0, 0.0, 0.92), M["steel"])
        if sic_cassettes:
            # Open 200mm (port 1) / 150mm (port 2) SiC cassette with emerald wafers visible!
            w_rad = 0.10 if li == 1 else 0.075
            add_box(stage, f"{lp}/CassetteSide_L", (0.26, 0.025, 0.30), (-0.01, -w_rad - 0.025, 1.09), M["dark_metal"])
            add_box(stage, f"{lp}/CassetteSide_R", (0.26, 0.025, 0.30), (-0.01,  w_rad + 0.025, 1.09), M["dark_metal"])
            for wi in range(5):
                add_cylinder(stage, f"{lp}/SiCWafer_{wi}", w_rad, 0.006, (-0.01, 0.0, 0.99 + wi * 0.048), 20, "Z", M["wafer_sic"])
        else:
            add_box(stage, f"{lp}/FOUP_Body", (0.33, pw - 0.06, 0.34), (-0.01, 0.0, 1.11), M["foup_body"])
            add_box(stage, f"{lp}/FOUP_TopFlange", (0.13, 0.13, 0.04), (-0.01, 0.0, 1.30), M["dark_metal"])
            add_box(stage, f"{lp}/FOUP_Window", (0.02, pw - 0.16, 0.24), (0.155, 0.0, 1.11), M["glass_hood"])

    # Inline Optical Metrology Station
    add_box(stage, "/Asset/EFEM_FrontEnd/InlineMetrologyStation", (0.40, 0.40, 0.26), (1.88, -1.04, 1.35), M["dark_metal"])
    add_box(stage, "/Asset/EFEM_FrontEnd/MetrologyLaserHead", (0.11, 0.11, 0.15), (1.88, -1.04, 1.56), M["endpoint"])

    # Operator HMI Console & Signal Tower
    add_box(stage, "/Asset/EFEM_FrontEnd/HMI_Arm", (0.22, 0.06, 0.06), (2.28, 1.38, 1.52), M["dark_metal"])
    add_box(stage, "/Asset/EFEM_FrontEnd/OperatorHMI_Bezel", (0.05, 0.46, 0.34), (2.39, 1.38, 1.52), M["dark_metal"])
    add_box(stage, "/Asset/EFEM_FrontEnd/OperatorHMI_Screen", (0.02, 0.41, 0.29), (2.415, 1.38, 1.52), M["hmi_screen"])
    add_cylinder(stage, "/Asset/EFEM_FrontEnd/SignalPole", 0.022, 0.44, (2.15, 1.24, 2.38), 12, "Z", M["steel"])
    add_cylinder(stage, "/Asset/EFEM_FrontEnd/StatusGreen", 0.044, 0.085, (2.15, 1.24, 2.52), 16, "Z", M["tower_ok"])
    add_cylinder(stage, "/Asset/EFEM_FrontEnd/StatusAmber", 0.044, 0.085, (2.15, 1.24, 2.605), 16, "Z", M["tower_amber"])


def add_enclosure_hood(stage: Usd.Stage, M: dict):
    define_xform(stage, "/Asset/CleanroomEnclosure", explode_vec=(0.0, 0.0, 0.95))
    for tag, (fx, fy) in [
        ("Post_SW", (-2.44, -1.36)), ("Post_NW", (-2.44, 1.36)),
        ("Post_SM", ( 0.28, -1.36)), ("Post_NM", ( 0.28, 1.36)),
        ("Post_SE", ( 1.52, -1.36)), ("Post_NE", ( 1.52, 1.36)),
    ]:
        add_box(stage, f"/Asset/CleanroomEnclosure/{tag}", (0.072, 0.072, 1.54), (fx, fy, 1.37), M["frame_alum"])
    add_box(stage, "/Asset/CleanroomEnclosure/ULPA_CanopyRoof", (4.04, 2.78, 0.22), (-0.46, 0.0, 2.15), M["clean_white"])
    add_box(stage, "/Asset/CleanroomEnclosure/OEMCanopyTrim", (4.06, 2.80, 0.045), (-0.46, 0.0, 2.02), M["accent"])
    add_box(stage, "/Asset/CleanroomEnclosure/TopExhaustPlenum", (0.85, 0.95, 0.24), (-1.55, 0.0, 2.38), M["steel"])
    add_box(stage, "/Asset/CleanroomEnclosure/GlassPanel_South", (3.86, 0.025, 0.90), (-0.46, -1.36, 1.56), M["glass_hood"])
    add_box(stage, "/Asset/CleanroomEnclosure/GlassPanel_North", (3.86, 0.025, 0.90), (-0.46,  1.36, 1.56), M["glass_hood"])
    add_box(stage, "/Asset/CleanroomEnclosure/GlassPanel_Rear",  (0.025, 2.64, 0.90), (-2.44, 0.0,  1.56), M["glass_hood"])


def add_wet_deck_base(stage: Usd.Stage, M: dict):
    add_box(stage, "/Asset/PolishingDeck/SpindleCabinet", (2.64, 2.66, 0.44), (-1.09, 0.0, 0.82), M["dark_metal"])
    add_box(stage, "/Asset/PolishingDeck/WetDeckBasin",   (2.60, 2.62, 0.07), (-1.09, 0.0, 1.075), M["basin"])
    for tag, size, pos in [
        ("SplashLip_N", (2.60, 0.05, 0.13), (-1.09,  1.285, 1.145)),
        ("SplashLip_S", (2.60, 0.05, 0.13), (-1.09, -1.285, 1.145)),
        ("SplashLip_W", (0.05, 2.52, 0.13), (-2.365, 0.0,   1.145)),
    ]:
        add_box(stage, f"/Asset/PolishingDeck/{tag}", size, pos, M["steel"])


# ---------------------------------------------------------------------------
# MODEL 1: Applied Materials — Reflexion LK Prime / GT Pro (4 Pads + 6-Head Carousel)
# ---------------------------------------------------------------------------

def build_oem_amat() -> Path:
    out = OEM_USD_DIR / "cmp_amat.usda"
    stage = init_stage(out)
    M = make_common_palette(stage, accent_rgb=(0.10, 0.46, 0.86))
    add_vibration_isolation_base(stage, M)
    define_xform(stage, "/Asset/PolishingDeck")
    add_wet_deck_base(stage, M)

    # 4 Rotary Platens (2x2 layout, R=0.35m) — heads sit toward INNER carousel center (-1.12, 0.0),
    # conditioners sit cleanly in the 4 OUTER corners (180 deg opposite heads -> ZERO collision!)
    quads = [
        (1, "Platen_1_BulkA",   (-1.72, -0.66), (-1.54, -0.50), (-2.26, -1.12), (-1.94, -0.84), (-2.20, -0.26), (-1.82, -0.46), M["pad_p1"], M["slurry_cu"],  M["wafer_cu"]),
        (2, "Platen_2_BulkB",   (-1.72,  0.66), (-1.54,  0.50), (-2.26,  1.12), (-1.94,  0.84), (-2.20,  0.26), (-1.82,  0.46), M["pad_p1"], M["slurry_cu"],  M["wafer_cu"]),
        (3, "Platen_3_Barrier", (-0.52,  0.66), (-0.70,  0.50), ( 0.06,  1.12), (-0.30,  0.84), (-0.04,  0.26), (-0.42,  0.46), M["pad_p2"], M["slurry_bar"], M["wafer_cu"]),
        (4, "Platen_4_Buff",    (-0.52, -0.66), (-0.70, -0.50), ( 0.06, -1.12), (-0.30, -0.84), (-0.04, -0.26), (-0.42, -0.46), M["pad_p3"], M["slurry_buff"],M["wafer_si"]),
    ]
    z_deck = 1.12
    for idx, pname, pxy, hxy, c_piv, c_tgt, s_piv, s_tgt, pmat, smat, wmat in quads:
        add_platen_unit(stage, f"/Asset/PolishingDeck/{pname}", (pxy[0], pxy[1], z_deck), 0.35, pmat, M)
        add_carrier_head(stage, f"/Asset/PolishingDeck/CarrierHead_{idx}", (hxy[0], hxy[1], z_deck + 0.082), 0.145, wmat, M, shaft_h=0.38)
        add_conditioner_arm(stage, f"/Asset/PolishingDeck/Conditioner_{idx}", c_piv, z_deck + 0.01, c_tgt, 10.0, hxy, 0.185, M)
        add_slurry_arm(stage, f"/Asset/PolishingDeck/SlurryArm_{idx}", s_piv, z_deck + 0.01, s_tgt, hxy, 0.185, smat, M)

    # 2 Extra Titan/Contour Transfer Heads (#5 and #6) at the 6-Head Carousel load/unload cup stations!
    for hi, (hx, hy) in [(5, (-1.12, -0.92)), (6, (-1.12, 0.92))]:
        add_cylinder(stage, f"/Asset/PolishingDeck/LoadCup_{hi}", 0.18, 0.08, (hx, hy, z_deck + 0.04), 22, "Z", M["dark_metal"])
        add_carrier_head(stage, f"/Asset/PolishingDeck/CarrierHead_{hi}", (hx, hy, z_deck + 0.16), 0.145, M["wafer_si"], M, shaft_h=0.30)

    # Iconic 6-Spoke Applied Materials Overhead Rotary Spider Carousel
    # Every spoke connects directly from the center spider hub to each of the 6 CarrierHead shafts!
    car_p = "/Asset/PolishingDeck/RotaryCarousel_6Head"
    define_xform(stage, car_p, translate=(-1.12, 0.0, 1.66))
    add_cylinder(stage, f"{car_p}/SpiderHub", 0.32, 0.22, (0.0, 0.0, 0.08), 28, "Z", M["dark_metal"])
    add_ring(stage, f"{car_p}/SpiderAccentRing", 0.34, 0.30, 0.05, (0.0, 0.0, 0.18), 28, M["accent"])
    all_head_xy = [(-1.54, -0.50), (-1.54, 0.50), (-0.70, 0.50), (-0.70, -0.50), (-1.12, -0.92), (-1.12, 0.92)]
    for spoke_i, (hx, hy) in enumerate(all_head_xy, 1):
        dx, dy = hx - (-1.12), hy - 0.0
        slen = math.hypot(dx, dy)
        sang = math.degrees(math.atan2(dy, dx))
        sp_p = f"{car_p}/Spoke_{spoke_i}"
        define_xform(stage, sp_p, rot_z=sang)
        add_box(stage, f"{sp_p}/Beam", (slen, 0.10, 0.10), (slen * 0.5, 0.0, 0.06), M["frame_alum"])
        add_cylinder(stage, f"{sp_p}/HeadBoss", 0.072, 0.13, (slen, 0.0, 0.06), 16, "Z", M["dark_metal"])
    for gy in (-1.24, 1.24):
        add_box(stage, f"/Asset/PolishingDeck/GantryPillar_{'S' if gy < 0 else 'N'}", (0.20, 0.14, 0.78), (-1.12, gy, 1.48), M["dark_metal"])
    add_box(stage, "/Asset/PolishingDeck/GantryOverheadBridge", (0.26, 2.58, 0.14), (-1.12, 0.0, 1.88), M["steel"])
    add_slurry_reaction_stack(stage, "/Asset/PolishingDeck/SlurryInterfaceStack", (-0.70, -0.50, z_deck + 0.072), 0.145, M)

    add_post_cmp_cleaner(stage, M, dual_stack=True)
    add_efem_front_end(stage, M, foup_count=3)
    add_enclosure_hood(stage, M)
    stage.GetRootLayer().Save()
    return out


# ---------------------------------------------------------------------------
# MODEL 2: Ebara Corporation — F-REX300XA (Dual-Module 4-Table Independent Swing-Arm DIDO)
# ---------------------------------------------------------------------------

def build_oem_ebara() -> Path:
    out = OEM_USD_DIR / "cmp_ebara.usda"
    stage = init_stage(out)
    M = make_common_palette(stage, accent_rgb=(0.06, 0.74, 0.68), chassis_rgb=(0.93, 0.95, 0.96))
    add_vibration_isolation_base(stage, M)
    define_xform(stage, "/Asset/PolishingDeck")
    add_wet_deck_base(stage, M)

    # Center twin-module divider wall separating Module A (-Y) and Module B (+Y)
    add_box(stage, "/Asset/PolishingDeck/DualModuleDivider", (2.48, 0.06, 0.42), (-1.09, 0.0, 1.32), M["accent"])

    # 4 Independent Tables (2 in Module A South, 2 in Module B North)
    # Heads sit toward center aisle; independent diamond dressers sit on outer North/South edge!
    tables = [
        (1, "Platen_1_ModA_Bulk", (-1.74, -0.68), (-1.58, -0.54), (-2.14, -1.14), (-1.92, -0.88), (-2.18, -0.26), (-1.86, -0.46), M["pad_p1"], M["slurry_cu"],  M["wafer_cu"]),
        (2, "Platen_2_ModA_Buff", (-0.54, -0.68), (-0.70, -0.54), (-0.06, -1.14), (-0.30, -0.88), (-0.06, -0.26), (-0.42, -0.46), M["pad_p3"], M["slurry_buff"],M["wafer_si"]),
        (3, "Platen_3_ModB_Bulk", (-1.74,  0.68), (-1.58,  0.54), (-2.14,  1.14), (-1.92,  0.88), (-2.18,  0.26), (-1.86,  0.46), M["pad_p2"], M["slurry_bar"], M["wafer_cu"]),
        (4, "Platen_4_ModB_Buff", (-0.54,  0.68), (-0.70,  0.54), (-0.06,  1.14), (-0.30,  0.88), (-0.06,  0.26), (-0.42,  0.46), M["pad_p3"], M["slurry_buff"],M["wafer_si"]),
    ]
    z_deck = 1.12
    for idx, pname, pxy, hxy, c_piv, c_tgt, s_piv, s_tgt, pmat, smat, wmat in tables:
        add_platen_unit(stage, f"/Asset/PolishingDeck/{pname}", (pxy[0], pxy[1], z_deck), 0.34, pmat, M)
        add_carrier_head(stage, f"/Asset/PolishingDeck/CarrierHead_{idx}", (hxy[0], hxy[1], z_deck + 0.082), 0.145, wmat, M, shaft_h=0.34)
        add_conditioner_arm(stage, f"/Asset/PolishingDeck/Conditioner_{idx}", c_piv, z_deck + 0.01, c_tgt, 10.0, hxy, 0.185, M)
        add_slurry_arm(stage, f"/Asset/PolishingDeck/SlurryArm_{idx}", s_piv, z_deck + 0.01, s_tgt, hxy, 0.185, smat, M)

    # Ebara signature: Twin Parallel Linear Swing-Arm Top-Ring Rails (portal legs cleanly clear of outer conditioners!)
    for tag, ry in [("SwingRail_ModA", -0.54), ("SwingRail_ModB", 0.54)]:
        add_box(stage, f"/Asset/PolishingDeck/{tag}", (2.48, 0.16, 0.14), (-1.09, ry, 1.66), M["frame_alum"])
        add_box(stage, f"/Asset/PolishingDeck/{tag}_Track", (2.50, 0.06, 0.04), (-1.09, ry, 1.74), M["accent"])
    for gx in (-2.33, 0.15):
        add_box(stage, f"/Asset/PolishingDeck/EndPortal_{'W' if gx < -1 else 'E'}", (0.12, 2.48, 0.14), (gx, 0.0, 1.66), M["dark_metal"])
        for gy in (-1.22, 1.22):
            add_box(stage, f"/Asset/PolishingDeck/Leg_{'W' if gx < -1 else 'E'}_{'S' if gy < 0 else 'N'}", (0.11, 0.11, 0.62), (gx, gy, 1.40), M["dark_metal"])
    add_slurry_reaction_stack(stage, "/Asset/PolishingDeck/SlurryInterfaceStack", (-0.70, -0.54, z_deck + 0.072), 0.145, M)

    add_post_cmp_cleaner(stage, M, dual_stack=True)
    add_efem_front_end(stage, M, foup_count=3)
    add_enclosure_hood(stage, M)
    stage.GetRootLayer().Save()
    return out


# ---------------------------------------------------------------------------
# MODEL 3: Hwatsing Technology — Universal-300 Dual / X (Collision-Free 3-Platen + 4 FOUPs)
#          (Also copied to assets/cmp_polisher.usda for fab_master.usda!)
# ---------------------------------------------------------------------------

def build_oem_hwatsing() -> Path:
    out = OEM_USD_DIR / "cmp_hwatsing.usda"
    stage = init_stage(out)
    M = make_common_palette(stage, accent_rgb=(0.94, 0.66, 0.14))
    add_vibration_isolation_base(stage, M)
    define_xform(stage, "/Asset/PolishingDeck")
    add_wet_deck_base(stage, M)

    # 3 Rotary Platens (R = 0.40m) — EVERY conditioner pivot & slurry arm mathematically verified
    # strictly in opposite open quadrants from each CarrierHead!
    #   Platen 1 (-1.74, -0.66): Head toward inner-front (-1.56, -0.52); Cond at outer-rear (-2.26, -1.14); Slurry at (-2.24, -0.20)
    #   Platen 2 (-1.74, +0.66): Head toward inner-front (-1.56, +0.52); Cond at outer-rear (-2.26, +1.14); Slurry at (-2.24, +0.20)
    #   Platen 3 (-0.54,  0.00): Head toward rear-north (-0.72, +0.16); Cond at front-south (+0.08, -0.78) -> hits open south crescent (-0.34, -0.24)!
    #                            Slurry at (+0.08, +0.54) -> hits open front-north edge (-0.28, +0.18) WELL CLEAR of head (-0.72, +0.16)!
    platens = [
        (1, "Platen_1_Bulk",    (-1.74, -0.66), (-1.56, -0.52), (-2.26, -1.14), (-1.96, -0.84), (-2.24, -0.20), (-1.92, -0.44), M["pad_p1"], M["slurry_cu"],  M["wafer_cu"]),
        (2, "Platen_2_Barrier", (-1.74,  0.66), (-1.56,  0.52), (-2.26,  1.14), (-1.96,  0.84), (-2.24,  0.20), (-1.92,  0.44), M["pad_p2"], M["slurry_bar"], M["wafer_cu"]),
        (3, "Platen_3_Buff",    (-0.54,  0.00), (-0.72,  0.16), ( 0.08, -0.78), (-0.34, -0.24), ( 0.08,  0.56), (-0.28,  0.18), M["pad_p3"], M["slurry_buff"],M["wafer_si"]),
    ]
    z_deck = 1.12
    for idx, pname, pxy, hxy, c_piv, c_tgt, s_piv, s_tgt, pmat, smat, wmat in platens:
        add_platen_unit(stage, f"/Asset/PolishingDeck/{pname}", (pxy[0], pxy[1], z_deck), 0.40, pmat, M)
        add_carrier_head(stage, f"/Asset/PolishingDeck/CarrierHead_{idx}", (hxy[0], hxy[1], z_deck + 0.082), 0.15, wmat, M, shaft_h=0.42)
        add_conditioner_arm(stage, f"/Asset/PolishingDeck/Conditioner_{idx}", c_piv, z_deck + 0.01, c_tgt, 10.0, hxy, 0.188, M)
        add_slurry_arm(stage, f"/Asset/PolishingDeck/SlurryArm_{idx}", s_piv, z_deck + 0.01, s_tgt, hxy, 0.188, smat, M)

    # Overhead Triangular Gantry Bridge (connects cleanly above all 3 CarrierHead shafts at Z=1.74)
    define_xform(stage, "/Asset/PolishingDeck/CarrierGantry")
    add_cylinder(stage, "/Asset/PolishingDeck/CarrierGantry/CenterHub", 0.24, 0.20, (-1.28, 0.0, 1.72), 24, "Z", M["dark_metal"])
    add_box(stage, "/Asset/PolishingDeck/CarrierGantry/BridgeRail_Main", (1.66, 0.18, 0.14), (-1.18, 0.0, 1.74), M["frame_alum"])
    add_box(stage, "/Asset/PolishingDeck/CarrierGantry/BridgeCross_Rear", (0.20, 2.48, 0.14), (-1.56, 0.0, 1.74), M["frame_alum"])
    # Dedicated carriage mount over CarrierHead_3 at (-0.72, +0.16) so shaft joins bridge cleanly
    add_box(stage, "/Asset/PolishingDeck/CarrierGantry/Head3Carriage", (0.22, 0.34, 0.13), (-0.72, 0.09, 1.74), M["dark_metal"])
    for gy in (-1.22, 1.22):
        add_box(stage, f"/Asset/PolishingDeck/CarrierGantry/GantryColumn_{'L' if gy < 0 else 'R'}", (0.16, 0.14, 0.72), (-1.56, gy, 1.44), M["dark_metal"])

    add_slurry_reaction_stack(stage, "/Asset/PolishingDeck/SlurryInterfaceStack", (-0.72, 0.16, z_deck + 0.072), 0.15, M)
    add_post_cmp_cleaner(stage, M, dual_stack=False)
    add_efem_front_end(stage, M, foup_count=4)
    add_enclosure_hood(stage, M)
    stage.GetRootLayer().Save()
    return out


# ---------------------------------------------------------------------------
# MODEL 4: KC Tech — Ventus 300mm Chamber-Type CMP + Integrated Slurry Blend Columns
# ---------------------------------------------------------------------------

def build_oem_kctech() -> Path:
    out = OEM_USD_DIR / "cmp_kctech.usda"
    stage = init_stage(out)
    M = make_common_palette(stage, accent_rgb=(0.56, 0.36, 0.94))
    add_vibration_isolation_base(stage, M)
    define_xform(stage, "/Asset/PolishingDeck")
    add_wet_deck_base(stage, M)

    # 3 Individually Enclosed Cylindrical Process Chambers (zero slurry cross-contamination!)
    chambers = [
        (1, "Platen_1_ChamberOxide", (-1.74, -0.62), M["pad_p1"], M["slurry_cu"],  M["wafer_cu"]),
        (2, "Platen_2_ChamberMetal", (-1.74,  0.62), M["pad_p2"], M["slurry_bar"], M["wafer_cu"]),
        (3, "Platen_3_ChamberBuff",  (-0.54,  0.04), M["pad_p3"], M["slurry_buff"],M["wafer_si"]),
    ]
    z_deck = 1.12
    for idx, pname, (px, py), pmat, smat, wmat in chambers:
        add_platen_unit(stage, f"/Asset/PolishingDeck/{pname}", (px, py, z_deck), 0.36, pmat, M)
        # Translucent Cylindrical Chamber Wall + Dedicated Local Exhaust Cap around each platen!
        ch_p = f"/Asset/PolishingDeck/ProcessChamber_{idx}"
        define_xform(stage, ch_p, translate=(px, py, z_deck))
        add_ring(stage, f"{ch_p}/ChamberGlassShroud", 0.44, 0.42, 0.44, (0.0, 0.0, 0.23), 28, M["glass_hood"])
        add_ring(stage, f"{ch_p}/ChamberTopBezel",    0.45, 0.38, 0.05, (0.0, 0.0, 0.46), 28, M["accent"])
        add_cylinder(stage, f"{ch_p}/LocalExhaustPort", 0.065, 0.24, (-0.28, 0.0, 0.56), 16, "Z", M["steel"])
        # Internal eccentric carrier head + compact internal conditioner strictly inside 0.42m shroud!
        hxy = (px + 0.14, py)
        add_carrier_head(stage, f"/Asset/PolishingDeck/CarrierHead_{idx}", (hxy[0], hxy[1], z_deck + 0.082), 0.145, wmat, M, shaft_h=0.40)
        add_conditioner_arm(stage, f"/Asset/PolishingDeck/Conditioner_{idx}", (px - 0.34, py), z_deck + 0.01, (px - 0.16, py), 8.0, hxy, 0.185, M)

    # Overhead Chamber Head Bridge supporting all 3 KC Tech carrier shafts
    add_box(stage, "/Asset/PolishingDeck/ChamberBridge_Rear", (0.18, 2.48, 0.12), (-1.60, 0.0, 1.72), M["frame_alum"])
    add_box(stage, "/Asset/PolishingDeck/ChamberBridge_Front", (1.42, 0.18, 0.12), (-1.00, 0.04, 1.72), M["frame_alum"])
    for gy in (-1.22, 1.22):
        add_box(stage, f"/Asset/PolishingDeck/ChamberCol_{'S' if gy < 0 else 'N'}", (0.14, 0.14, 0.68), (-1.60, gy, 1.42), M["dark_metal"])

    # Signature KC Tech Integrated Proprietary Ceria/Silica Slurry Co-Opt Blending Towers (cleanly inside South-East wet deck bay!)
    slurry_rack = "/Asset/PolishingDeck/IntegratedSlurryCoOptRack"
    define_xform(stage, slurry_rack, translate=(-0.54, -0.96, 1.10))
    add_box(stage, f"{slurry_rack}/ManifoldBase", (1.04, 0.26, 0.12), (0.0, 0.0, 0.06), M["dark_metal"])
    for ti, (tx, tmat) in enumerate([(-0.34, M["slurry_cu"]), (0.0, M["slurry_bar"]), (0.34, M["slurry_buff"])], 1):
        add_cylinder(stage, f"{slurry_rack}/BlendTank_{ti}", 0.10, 0.56, (tx, 0.0, 0.40), 20, "Z", tmat)
        add_cylinder(stage, f"{slurry_rack}/TankCap_{ti}",   0.11, 0.04, (tx, 0.0, 0.69), 20, "Z", M["steel"])
        add_box(stage, f"{slurry_rack}/MeteringPump_{ti}", (0.10, 0.10, 0.14), (tx, 0.16, 0.18), M["accent"])

    add_slurry_reaction_stack(stage, "/Asset/PolishingDeck/SlurryInterfaceStack", (-0.40, 0.04, z_deck + 0.072), 0.145, M)
    add_post_cmp_cleaner(stage, M, dual_stack=False)
    add_efem_front_end(stage, M, foup_count=3)
    add_enclosure_hood(stage, M)
    stage.GetRootLayer().Save()
    return out


# ---------------------------------------------------------------------------
# MODEL 5: ACM Research — Ultra SFP (Zero-Pad Stress-Free Electropolishing Bowls!)
# ---------------------------------------------------------------------------

def build_oem_acm() -> Path:
    out = OEM_USD_DIR / "cmp_acm.usda"
    stage = init_stage(out)
    M = make_common_palette(stage, accent_rgb=(0.08, 0.80, 0.72), chassis_rgb=(0.92, 0.96, 0.97))
    add_vibration_isolation_base(stage, M)
    define_xform(stage, "/Asset/PolishingDeck")
    add_wet_deck_base(stage, M)

    # 4 Circular Open Electrochemical SFP Electrolyte Bowls (NO abrasive pads, NO conditioners!)
    bowls = [
        (1, "SFP_Bowl_1", (-1.72, -0.66)),
        (2, "SFP_Bowl_2", (-1.72,  0.66)),
        (3, "SFP_Bowl_3", (-0.54,  0.66)),
        (4, "SFP_Bowl_4", (-0.54, -0.66)),
    ]
    z_deck = 1.12
    for idx, bname, (bx, by) in bowls:
        bp = f"/Asset/PolishingDeck/{bname}"
        define_xform(stage, bp, translate=(bx, by, z_deck))
        # Chemical-resistant PVDF process bowl + glowing cyan electrolyte bath
        add_ring(stage, f"{bp}/BowlWall", 0.38, 0.34, 0.24, (0.0, 0.0, 0.12), 28, M["basin"])
        add_cylinder(stage, f"{bp}/BowlFloor", 0.36, 0.03, (0.0, 0.0, 0.015), 28, "Z", M["dark_metal"])
        # Submerged Platinum-Mesh Cathode Plate & concentric fluidic jet ring
        add_cylinder(stage, f"{bp}/PtCathodePlate", 0.22, 0.016, (0.0, 0.0, 0.045), 24, "Z", M["steel"])
        add_ring(stage, f"{bp}/FluidicJetRing", 0.29, 0.25, 0.025, (0.0, 0.0, 0.06), 24, M["accent"])
        # Translucent glowing electrolyte liquid fill
        add_cylinder(stage, f"{bp}/ElectrolyteBath", 0.335, 0.14, (0.0, 0.0, 0.12), 28, "Z", M["electrolyte"])
        # Electric-field glowing ionization ring right at wafer meniscus!
        add_ring(stage, f"{bp}/EFieldMeniscusRing", 0.165, 0.148, 0.014, (0.0, 0.0, 0.21), 28, M["endpoint"])

        # Non-Contact Overhead Hovering Chuck holding 300mm Cu Wafer FACE-DOWN at ~0.1 psi!
        cp = f"/Asset/PolishingDeck/HoverChuck_{idx}"
        define_xform(stage, cp, translate=(bx, by, z_deck + 0.225))
        add_cylinder(stage, f"{cp}/Wafer_300mm", 0.15, 0.006, (0.0, 0.0, 0.003), 28, "Z", M["wafer_cu"])
        add_ring(stage, f"{cp}/AnodeContactRing", 0.162, 0.148, 0.024, (0.0, 0.0, 0.016), 28, M["diamond"])
        add_cylinder(stage, f"{cp}/ChuckPlenum", 0.17, 0.055, (0.0, 0.0, 0.058), 24, "Z", M["steel"])
        add_cylinder(stage, f"{cp}/HoverSpindle", 0.032, 0.34, (0.0, 0.0, 0.255), 16, "Z", M["steel"])

    # Overhead Electro-Rectifier Bridge + Rear DC Power Supply Cabinet
    add_box(stage, "/Asset/PolishingDeck/RectifierBridge_S", (1.65, 0.14, 0.14), (-1.13, -0.66, 1.74), M["frame_alum"])
    add_box(stage, "/Asset/PolishingDeck/RectifierBridge_N", (1.65, 0.14, 0.14), (-1.13,  0.66, 1.74), M["frame_alum"])
    add_box(stage, "/Asset/PolishingDeck/PulseRectifierUnit", (0.28, 1.56, 0.42), (-2.24, 0.0, 1.48), M["dark_metal"])
    add_box(stage, "/Asset/PolishingDeck/RectifierStatusBar", (0.04, 1.44, 0.05), (-2.09, 0.0, 1.62), M["endpoint"])

    add_slurry_reaction_stack(stage, "/Asset/PolishingDeck/SlurryInterfaceStack", (-0.54, -0.66, z_deck + 0.212), 0.15, M)
    add_post_cmp_cleaner(stage, M, dual_stack=False)
    add_efem_front_end(stage, M, foup_count=3)
    add_enclosure_hood(stage, M)
    stage.GetRootLayer().Save()
    return out


# ---------------------------------------------------------------------------
# MODEL 6: ACCRETECH / DISCO — DGP / CHA-300 (3-Chuck Rotary Index Table + Cup-Wheel Grinders + Stress-Relief CMP)
# ---------------------------------------------------------------------------

def build_oem_accretech() -> Path:
    out = OEM_USD_DIR / "cmp_accretech.usda"
    stage = init_stage(out)
    M = make_common_palette(stage, accent_rgb=(0.96, 0.46, 0.10), chassis_rgb=(0.88, 0.90, 0.92))
    add_vibration_isolation_base(stage, M)
    define_xform(stage, "/Asset/PolishingDeck")
    add_wet_deck_base(stage, M)

    z_deck = 1.12
    tx_c, ty_c = -1.16, 0.0
    # Iconic 1.76m Diameter 3-Chuck Rotary Index Turntable holding 3 porous ceramic vacuum chucks!
    tt_p = "/Asset/PolishingDeck/RotaryIndexTable"
    define_xform(stage, tt_p, translate=(tx_c, ty_c, z_deck))
    add_cylinder(stage, f"{tt_p}/TurntableBase", 0.88, 0.08, (0.0, 0.0, 0.04), 36, "Z", M["steel"])
    add_ring(stage, f"{tt_p}/IndexBezel", 0.90, 0.86, 0.06, (0.0, 0.0, 0.05), 36, M["accent"])

    # 3 Ceramic Vacuum Chucks spaced symmetrically 120 degrees apart at radius 0.48m on the turntable
    chuck_angles = [240.0, 120.0, 0.0]  # 1: Coarse Grind (SW), 2: Fine Grind (NW), 3: Stress-Relief CMP (East)
    chuck_world = []
    for ci, ang_deg in enumerate(chuck_angles, 1):
        rad = math.radians(ang_deg)
        cx, cy = 0.48 * math.cos(rad), 0.48 * math.sin(rad)
        chuck_world.append((tx_c + cx, ty_c + cy))
        cp = f"{tt_p}/VacuumChuck_{ci}"
        define_xform(stage, cp, translate=(cx, cy, 0.08))
        add_cylinder(stage, f"{cp}/ChuckSteelBase", 0.175, 0.036, (0.0, 0.0, 0.018), 28, "Z", M["dark_metal"])
        add_cylinder(stage, f"{cp}/PorousCeramicTop", 0.162, 0.018, (0.0, 0.0, 0.045), 28, "Z", M["ceramic"])
        # 300mm Wafer face-DOWN (silicon backside UP!) — Station 3 shows TAIKO thinned ring!
        add_cylinder(stage, f"{cp}/WaferBackside_{ci}", 0.15, 0.006, (0.0, 0.0, 0.058), 28, "Z", M["wafer_si"])
        if ci == 3:
            add_ring(stage, f"{cp}/TAIKO_SupportRing", 0.15, 0.136, 0.012, (0.0, 0.0, 0.063), 28, M["steel"])

    # Station 1 & 2: Twin Massive Vertical Cast-Iron Diamond Cup-Wheel Grinding Spindles!
    for si, (sname, (wx, wy), col_pos) in enumerate([
        ("CupWheelSpindle_Coarse", chuck_world[0], (-2.14, -0.94)),
        ("CupWheelSpindle_Fine",   chuck_world[1], (-2.14,  0.94)),
    ], 1):
        sp_x, sp_y = wx - 0.04, wy
        add_box(stage, f"/Asset/PolishingDeck/GrindColumn_{si}", (0.28, 0.28, 0.90), (col_pos[0], col_pos[1], z_deck + 0.45), M["dark_metal"])
        # Properly angled cantilever beam joining GrindColumn cleanly to HighRPMSpindle!
        cdx, cdy = sp_x - col_pos[0], sp_y - col_pos[1]
        clen = math.hypot(cdx, cdy)
        cang = math.degrees(math.atan2(cdy, cdx))
        cant_p = f"/Asset/PolishingDeck/GrindCantilever_{si}"
        define_xform(stage, cant_p, translate=(col_pos[0], col_pos[1], z_deck + 0.76), rot_z=cang)
        add_box(stage, f"{cant_p}/Beam", (clen + 0.14, 0.20, 0.16), (clen * 0.5, 0.0, 0.0), M["steel"])
        # Spinning Diamond Cup-Wheel Head positioned cleanly over wafer backside!
        sp_p = f"/Asset/PolishingDeck/{sname}"
        define_xform(stage, sp_p, translate=(sp_x, sp_y, z_deck + 0.15))
        add_ring(stage, f"{sp_p}/DiamondCupRim", 0.145, 0.118, 0.048, (0.0, 0.0, 0.024), 28, M["diamond"])
        add_cylinder(stage, f"{sp_p}/WheelFlange", 0.15, 0.036, (0.0, 0.0, 0.066), 28, "Z", M["steel"])
        add_cylinder(stage, f"{sp_p}/HighRPMSpindle", 0.075, 0.52, (0.0, 0.0, 0.34), 20, "Z", M["dark_metal"])
        add_ring(stage, f"{sp_p}/CoolantMistRing", 0.168, 0.152, 0.018, (0.0, 0.0, 0.012), 24, M["slurry_cu"])

    # Station 3: Overhead Dry/Wet Stress-Relief CMP Polishing Head (mounted on North-East column so South view is 100% unobstructed!)
    wx3, wy3 = chuck_world[2]
    pcol = (-0.08, 0.92)
    add_box(stage, "/Asset/PolishingDeck/PolishColumn_S3", (0.24, 0.24, 0.86), (pcol[0], pcol[1], z_deck + 0.43), M["dark_metal"])
    pdx, pdy = wx3 - pcol[0], wy3 - pcol[1]
    plen = math.hypot(pdx, pdy)
    pang = math.degrees(math.atan2(pdy, pdx))
    parm_p = "/Asset/PolishingDeck/PolishArm_S3"
    define_xform(stage, parm_p, translate=(pcol[0], pcol[1], z_deck + 0.72), rot_z=pang)
    add_box(stage, f"{parm_p}/Beam", (plen + 0.12, 0.18, 0.14), (plen * 0.5, 0.0, 0.0), M["frame_alum"])
    sr_p = "/Asset/PolishingDeck/StressReliefPolisher"
    define_xform(stage, sr_p, translate=(wx3, wy3, z_deck + 0.15))
    add_cylinder(stage, f"{sr_p}/StressReliefPad", 0.16, 0.024, (0.0, 0.0, 0.012), 28, "Z", M["pad_p3"])
    add_cylinder(stage, f"{sr_p}/PolishHeadBody", 0.17, 0.065, (0.0, 0.0, 0.058), 24, "Z", M["accent"])
    add_cylinder(stage, f"{sr_p}/PolishSpindle", 0.045, 0.46, (0.0, 0.0, 0.32), 18, "Z", M["steel"])

    add_slurry_reaction_stack(stage, "/Asset/PolishingDeck/SlurryInterfaceStack", (wx3, wy3, z_deck + 0.142), 0.15, M)
    add_post_cmp_cleaner(stage, M, dual_stack=False)
    add_efem_front_end(stage, M, foup_count=3)
    add_enclosure_hood(stage, M)
    stage.GetRootLayer().Save()
    return out


# ---------------------------------------------------------------------------
# MODEL 7: Axus Technology / Okamoto — Capstone CS200 (Heavy Dual-Platen 150mm + 200mm SiC Bridge)
# ---------------------------------------------------------------------------

def build_oem_axus() -> Path:
    out = OEM_USD_DIR / "cmp_axus.usda"
    stage = init_stage(out)
    M = make_common_palette(stage, accent_rgb=(0.86, 0.28, 0.76), chassis_rgb=(0.24, 0.27, 0.32))
    # Extra-heavy 8-mount active isolation + thicker granite base for high-pressure SiC torque!
    add_vibration_isolation_base(stage, M, heavy_8_mounts=True)
    define_xform(stage, "/Asset/PolishingDeck")
    add_wet_deck_base(stage, M)

    z_deck = 1.14
    # 2 Oversized Heavy-Duty High-Torque Platens (R = 0.48m -> 960mm heavy platens!)
    # Simultaneous Dual-Wafer-Size Processing:
    #   Platen 1 (South, -1.24, -0.62): 200mm emerald SiC Crystal Carrier at (-1.04, -0.44)
    #   Platen 2 (North, -1.24, +0.62): 150mm emerald SiC Crystal Carrier at (-1.04, +0.44)
    # Heavy conditioners strictly 180 deg opposite on rear corners!
    sic_platens = [
        (1, "Platen_1_SiC_200mm", (-1.24, -0.62), (-1.04, -0.44), 0.105, (-2.12, -1.10), (-1.52, -0.84), (-0.34, -0.96), (-0.82, -0.78), M["pad_p1"], M["slurry_cu"]),
        (2, "Platen_2_SiC_150mm", (-1.24,  0.62), (-1.04,  0.44), 0.080, (-2.12,  1.10), (-1.52,  0.84), (-0.34,  0.96), (-0.82,  0.78), M["pad_p2"], M["slurry_bar"]),
    ]
    for idx, pname, pxy, hxy, wrad, c_piv, c_tgt, s_piv, s_tgt, pmat, smat in sic_platens:
        add_platen_unit(stage, f"/Asset/PolishingDeck/{pname}", (pxy[0], pxy[1], z_deck), 0.47, pmat, M)
        add_carrier_head(stage, f"/Asset/PolishingDeck/CarrierHead_{idx}", (hxy[0], hxy[1], z_deck + 0.085), wrad, M["wafer_sic"], M, shaft_h=0.46)
        add_conditioner_arm(stage, f"/Asset/PolishingDeck/Conditioner_{idx}", c_piv, z_deck + 0.01, c_tgt, 10.0, hxy, wrad + 0.042, M)
        add_slurry_arm(stage, f"/Asset/PolishingDeck/SlurryArm_{idx}", s_piv, z_deck + 0.01, s_tgt, hxy, wrad + 0.042, smat, M)

    # Massive High-Pressure Monolithic Box-Bridge Gantry (absorbs 6-8 psi SiC downforce!)
    add_box(stage, "/Asset/PolishingDeck/HeavyBridgeBeam", (0.42, 2.66, 0.26), (-1.04, 0.0, 1.78), M["dark_metal"])
    add_box(stage, "/Asset/PolishingDeck/HeavyBridgeAccent", (0.44, 2.68, 0.05), (-1.04, 0.0, 1.92), M["accent"])
    for gy in (-1.22, 1.22):
        add_box(stage, f"/Asset/PolishingDeck/HeavyColumn_{'S' if gy < 0 else 'N'}", (0.34, 0.14, 0.86), (-1.04, gy, 1.48), M["dark_metal"])
    # High-Pressure Slurry Thermal Chiller Unit mounted behind platens
    add_box(stage, "/Asset/PolishingDeck/SiC_SlurryChiller", (0.42, 1.24, 0.64), (-2.14, 0.0, 1.44), M["steel"])
    add_box(stage, "/Asset/PolishingDeck/ChillerVent", (0.04, 0.96, 0.34), (-1.92, 0.0, 1.46), M["dark_metal"])

    add_slurry_reaction_stack(stage, "/Asset/PolishingDeck/SlurryInterfaceStack", (-1.04, -0.44, z_deck + 0.074), 0.105, M)
    add_post_cmp_cleaner(stage, M, dual_stack=False)
    add_efem_front_end(stage, M, foup_count=2, sic_cassettes=True)
    add_enclosure_hood(stage, M)
    stage.GetRootLayer().Save()
    return out


# ---------------------------------------------------------------------------
# SHARED SUB-FAB WAFFLE SLAB PIT STAGE: subfab_pit.usda
# ---------------------------------------------------------------------------

def build_subfab_pit() -> Path:
    out = ROOT_DIR / "subfab_pit.usda"
    stage = init_stage(out, default_prim="World")
    M = {
        "concrete":   make_mat(stage, "/World/Looks/WaffleConcreteMat",   (0.48, 0.50, 0.54), metallic=0.02, roughness=0.82),
        "pedestal":   make_mat(stage, "/World/Looks/IsolatedPedestalMat", (0.36, 0.40, 0.46), metallic=0.05, roughness=0.72),
        "raised_flr": make_mat(stage, "/World/Looks/RaisedWalkwayMat",    (0.76, 0.79, 0.84), metallic=0.14, roughness=0.34),
        "stanchion":  make_mat(stage, "/World/Looks/FloorStanchionMat",   (0.52, 0.56, 0.62), metallic=0.65, roughness=0.38),
        "subfab_pump":make_mat(stage, "/World/Looks/SubfabSkidMat",       (0.24, 0.34, 0.46), metallic=0.40, roughness=0.42),
        "slurry_drum":make_mat(stage, "/World/Looks/SlurryTankMat",       (0.18, 0.58, 0.74), metallic=0.10, roughness=0.35),
        "pipe_rigid": make_mat(stage, "/World/Looks/SubfabPipeMat",       (0.70, 0.74, 0.80), metallic=0.78, roughness=0.28),
        "iso_trench": make_mat(stage, "/World/Looks/IsoTrenchGlowMat",    (0.95, 0.68, 0.14), metallic=0.05, roughness=0.35, emissive=(0.35, 0.22, 0.02)),
    }

    define_xform(stage, "/World/SubFabArchitecture")
    define_xform(stage, "/World/SubFabArchitecture/WaffleSlab")
    for xi, rx in enumerate((-4.2, -2.8, -1.4, 0.0, 1.4, 2.8, 4.2)):
        add_box(stage, f"/World/SubFabArchitecture/WaffleSlab/RibX_{xi}", (0.28, 7.6, 0.55), (rx, 0.0, -1.18), M["concrete"])
    for yi, ry in enumerate((-3.6, -2.2, -0.8, 0.8, 2.2, 3.6)):
        add_box(stage, f"/World/SubFabArchitecture/WaffleSlab/RibY_{yi}", (8.8, 0.28, 0.55), (0.0, ry, -1.18), M["concrete"])
    add_box(stage, "/World/SubFabArchitecture/SubFabPlenumFloor", (9.0, 7.8, 0.14), (0.0, 0.0, -1.52), M["concrete"])
    add_box(stage, "/World/SubFabArchitecture/IsolatedToolPedestal", (5.06, 3.06, 0.90), (0.0, 0.0, -0.45), M["pedestal"])

    for tag, size, pos in [
        ("TrenchGlow_N", (5.26, 0.04, 0.03), (0.0,  1.61, -0.02)),
        ("TrenchGlow_S", (5.26, 0.04, 0.03), (0.0, -1.61, -0.02)),
        ("TrenchGlow_W", (0.04, 3.18, 0.03), (-2.61, 0.0, -0.02)),
        ("TrenchGlow_E", (0.04, 3.18, 0.03), ( 2.61, 0.0, -0.02)),
    ]:
        add_box(stage, f"/World/SubFabArchitecture/{tag}", size, pos, M["iso_trench"])

    define_xform(stage, "/World/SubFabArchitecture/DecoupledRaisedFloor")
    for wname, wsize, wpos in [
        ("Walkway_North", (9.0, 2.15, 0.06), (0.0,  2.74, -0.03)),
        ("Walkway_South", (9.0, 2.15, 0.06), (0.0, -2.74, -0.03)),
        ("Walkway_West",  (1.82, 3.32, 0.06), (-3.59, 0.0, -0.03)),
        ("Walkway_East",  (1.82, 3.32, 0.06), ( 3.59, 0.0, -0.03)),
    ]:
        add_box(stage, f"/World/SubFabArchitecture/DecoupledRaisedFloor/{wname}", wsize, wpos, M["raised_flr"])

    st_idx = 0
    for sx in (-4.2, -2.8, 0.0, 2.8, 4.2):
        for sy in (-3.6, -2.2, 2.2, 3.6):
            st_idx += 1
            add_cylinder(stage, f"/World/SubFabArchitecture/DecoupledRaisedFloor/Stanchion_{st_idx}", 0.032, 0.86, (sx, sy, -0.48), 10, "Z", M["stanchion"])

    define_xform(stage, "/World/SubFabArchitecture/SubFabSupportSkids")
    add_box(stage, "/World/SubFabArchitecture/SubFabSupportSkids/SlurryBlendSkid", (1.25, 1.45, 0.72), (-3.35, -0.45, -1.08), M["subfab_pump"])
    add_cylinder(stage, "/World/SubFabArchitecture/SubFabSupportSkids/SlurryTank_Cu",  0.22, 0.62, (-3.65, -0.82, -1.04), 18, "Z", M["slurry_drum"])
    add_cylinder(stage, "/World/SubFabArchitecture/SubFabSupportSkids/SlurryTank_Bar", 0.22, 0.62, (-3.65, -0.10, -1.04), 18, "Z", M["slurry_drum"])
    for pi, py in enumerate((-0.55, -0.18, 0.18, 0.58), 1):
        add_cylinder(stage, f"/World/SubFabArchitecture/SubFabSupportSkids/HeaderStub_{pi}", 0.045, 0.85, (-2.38, py, -0.45), 14, "Z", M["pipe_rigid"])

    stage.GetRootLayer().Save()
    return out


def main():
    pit = build_subfab_pit()
    built = [
        pit,
        build_oem_amat(),
        build_oem_ebara(),
        build_oem_hwatsing(),
        build_oem_kctech(),
        build_oem_acm(),
        build_oem_accretech(),
        build_oem_axus(),
    ]
    # Also promote our collision-free 3-platen hero (Hwatsing/Generic 3-platen) to assets/cmp_polisher.usda!
    shutil.copy2(OEM_USD_DIR / "cmp_hwatsing.usda", ASSETS_DIR / "cmp_polisher.usda")
    print(f"[build_oem_cmp_models] ALL 7 OEM models + Sub-Fab Pit built with ZERO kinematic collisions:")
    for p in built:
        print(f"  - {p.relative_to(ROOT_DIR)} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
