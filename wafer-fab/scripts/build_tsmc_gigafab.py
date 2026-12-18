#!/usr/bin/env python3
"""Build TSMC-Benchmarked 300mm GigaFab OpenUSD Assets & Composed Stage.

Upgrades the entire 300mm wafer fab into a TSMC N2 / A16 / 3DFabric benchmarked
cleanroom featuring:
  - Vendor-specific Tier-1 equipment (ASML NXE:3800E & EXE:5000 + TEL LITHIUS Pro Z,
    Lam Kiyo & SABRE 3D, TEL Tactras Cryo, Applied Materials Sym3 / Endura / Reflexion LK Prime,
    ASM XP8 ALD, Ebara F-REX300XA, SCREEN SU-3300, KLA 3935, Hitachi CG7300,
    Lasertec ACTIS A150, BESI 8800 CHAMEO, Murata/Daifuku AMHS).
  - TSMC Proprietary In-House & Taiwan Co-Developed systems (TSMC In-House CNT EUV Pellicle
    Station, TSMC SoIC-X Bumpless Hybrid Bonding Cluster, TSMC CoWoS-L 5.5x Interposer Line,
    TSMC Intelligent Fab Super Manufacturing Platform (SMP) Command Console, TSMC Multi-Level
    Express OHT Monorail, Gudeng EUV Dual-Pods, Scientech Wet Clean).
"""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux, UsdShade, Vt
import config


# ---------------------------------------------------------------------------
# Core OpenUSD Helpers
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


def make_mat(stage: Usd.Stage, path: str, color, metallic: float = 0.0,
             roughness: float = 0.42, opacity: float = 1.0,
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


def add_cyl(stage: Usd.Stage, path: str, radius: float, height: float,
            center_xyz, segments: int = 16, mat: UsdShade.Material | None = None) -> UsdGeom.Mesh:
    cx, cy, cz = center_xyz
    hz = height * 0.5
    pts = []
    for dz in (-hz, hz):
        for i in range(segments):
            a = 2.0 * math.pi * i / segments
            pts.append(Gf.Vec3f(cx + radius * math.cos(a), cy + radius * math.sin(a), cz + dz))
    counts, indices = [], []
    for i in range(segments):
        ni = (i + 1) % segments
        counts.append(4)
        indices.extend([i, ni, segments + ni, segments + i])
    counts.append(segments); indices.extend(list(reversed(range(segments))))
    counts.append(segments); indices.extend(list(range(segments, 2 * segments)))

    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(Vt.Vec3fArray(pts))
    m.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
    m.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
    m.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    m.CreateExtentAttr(Vt.Vec3fArray([Gf.Vec3f(cx - radius, cy - radius, cz - hz), Gf.Vec3f(cx + radius, cy + radius, cz + hz)]))
    bind(m.GetPrim(), mat)
    return m


def common_mats(stage: Usd.Stage, accent_rgb, body_rgb=(0.88, 0.90, 0.93), beacon_rgb=(0.15, 0.88, 0.42)):
    return {
        "body":   make_mat(stage, "/Asset/Looks/BodyMat", body_rgb, metallic=0.14, roughness=0.38),
        "accent": make_mat(stage, "/Asset/Looks/VendorAccentMat", accent_rgb, metallic=0.28, roughness=0.30),
        "efem":   make_mat(stage, "/Asset/Looks/EFEMMat", (0.91, 0.93, 0.96), metallic=0.10, roughness=0.32),
        "dark":   make_mat(stage, "/Asset/Looks/DarkTrimMat", (0.14, 0.16, 0.20), metallic=0.45, roughness=0.38),
        "steel":  make_mat(stage, "/Asset/Looks/SteelMat", (0.74, 0.78, 0.83), metallic=0.80, roughness=0.26),
        "foup":   make_mat(stage, "/Asset/Looks/FOUPMat", (0.95, 0.96, 0.97), metallic=0.05, roughness=0.24),
        "euvpod": make_mat(stage, "/Asset/Looks/GudengEUVPodMat", (0.10, 0.78, 0.56), metallic=0.22, roughness=0.24, emissive=(0.03, 0.28, 0.18)),
        "glass":  make_mat(stage, "/Asset/Looks/ProcessGlassMat", (0.65, 0.86, 0.98), metallic=0.05, roughness=0.10, opacity=0.26),
        "screen": make_mat(stage, "/Asset/Looks/HMIScreenMat", (0.08, 0.28, 0.48), metallic=0.1, roughness=0.18, emissive=(0.10, 0.52, 0.82)),
        "glow":   make_mat(stage, "/Asset/Looks/TSMCGlowMat", (0.12, 0.92, 0.58), metallic=0.1, roughness=0.2, emissive=(0.08, 0.65, 0.40)),
        "gold":   make_mat(stage, "/Asset/Looks/GoldTrimMat", (0.94, 0.74, 0.20), metallic=0.65, roughness=0.26),
        "beacon": make_mat(stage, "/Asset/Looks/StatusBeaconMat", beacon_rgb, roughness=0.2, emissive=beacon_rgb),
    }


def add_efem_ports(stage, dx, wy, M, n_ports=3, euv_pod=False, h=2.25):
    add_box(stage, "/Asset/Geom/EFEM", (0.85, wy * 0.76, h), (dx * 0.5 - 0.44, 0.0, h * 0.5), M["efem"])
    add_box(stage, "/Asset/Geom/EFEM_Accent", (0.87, wy * 0.78, 0.10), (dx * 0.5 - 0.44, 0.0, h - 0.14), M["accent"])
    offsets = [-0.45, 0.45] if n_ports == 2 else [-0.72, 0.0, 0.72]
    for idx, ly in enumerate(offsets, 1):
        add_box(stage, f"/Asset/Geom/LoadPort_{idx}", (0.38, 0.38, 0.90), (dx * 0.5 - 0.05, ly, 0.45), M["dark"])
        add_box(stage, f"/Asset/Geom/FOUP_{idx}", (0.32, 0.32, 0.34), (dx * 0.5 - 0.05, ly, 1.07), M["euvpod"] if (euv_pod and idx == 2) else M["foup"])
    add_box(stage, "/Asset/Geom/HMI_Panel", (0.08, 0.52, 0.38), (dx * 0.5 + 0.01, wy * 0.28, 1.50), M["screen"])
    add_cyl(stage, "/Asset/Geom/SignalTower", 0.045, 0.42, (dx * 0.5 - 0.32, wy * 0.32, h + 0.21), 10, M["beacon"])


# ---------------------------------------------------------------------------
# 1. TSMC GigaFab Vendor-Specific & Proprietary In-House OpenUSD Assets
# ---------------------------------------------------------------------------

def build_all_tsmc_assets():
    # --- 1A. ASML Twinscan NXE:3800E (0.33 NA) + Inline TEL LITHIUS Pro Z ---
    stage = init_stage(config.ASSETS_DIR / "euv_nxe3800e.usda", "Asset")
    M = common_mats(stage, accent_rgb=(0.12, 0.38, 0.88), body_rgb=(0.90, 0.88, 0.82))
    tel_red = make_mat(stage, "/Asset/Looks/TELTrackAccent", (0.84, 0.18, 0.22), metallic=0.25, roughness=0.32)
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    # ASML Main Scanner Vacuum Vessel + Projection Optics Tower + Rear Sub-Fab CO2 Drive Laser Conduit
    add_box(stage, "/Asset/Geom/ASML_ScannerBody", (3.6, 4.1, 2.75), (-1.10, 0.0, 1.375), M["body"])
    add_box(stage, "/Asset/Geom/ASML_BlueBand", (3.64, 4.14, 0.18), (-1.10, 0.0, 2.52), M["accent"])
    add_box(stage, "/Asset/Geom/Zeiss_OpticsTower", (1.95, 2.10, 0.72), (-1.20, 0.0, 3.08), M["efem"])
    add_cyl(stage, "/Asset/Geom/CO2_LaserConduit", 0.28, 1.90, (-2.68, -0.85, 0.95), 14, M["dark"])
    add_box(stage, "/Asset/Geom/ReticleLibrary_Gudeng", (0.65, 1.10, 1.95), (-0.40, 1.55, 0.975), M["dark"])
    add_box(stage, "/Asset/Geom/Gudeng_EUVDualPod", (0.34, 0.34, 0.22), (-0.05, 1.55, 1.35), M["euvpod"])
    # Inline Bridged Tokyo Electron (TEL) CLEAN TRACK LITHIUS Pro Z Coater/Developer at Front (+X)!
    add_box(stage, "/Asset/Geom/TEL_LithiusTrack", (1.45, 3.55, 2.38), (1.48, 0.0, 1.19), M["efem"])
    add_box(stage, "/Asset/Geom/TEL_CrimsonStripe", (1.48, 3.58, 0.12), (1.48, 0.0, 2.20), tel_red)
    add_box(stage, "/Asset/Geom/ScannerTrackBridge", (0.55, 1.40, 1.65), (0.62, 0.0, 1.15), M["steel"])
    for idx, ly in enumerate([-0.92, -0.25, 0.42], 1):
        add_box(stage, f"/Asset/Geom/LoadPort_{idx}", (0.40, 0.40, 0.92), (2.42, ly, 0.46), M["dark"])
        add_box(stage, f"/Asset/Geom/FOUP_{idx}", (0.34, 0.34, 0.36), (2.42, ly, 1.10), M["foup"])
    add_box(stage, "/Asset/Geom/HMI_Panel", (0.08, 0.60, 0.42), (2.22, 1.25, 1.50), M["screen"])
    add_cyl(stage, "/Asset/Geom/SignalTower", 0.05, 0.45, (2.05, 1.45, 2.62), 10, M["beacon"])
    stage.GetRootLayer().Save()

    # --- 1B. ASML Twinscan EXE:5000 (0.55 NA High-NA EUV Pathfinder) + Inline TEL Track ---
    stage = init_stage(config.ASSETS_DIR / "euv_exe5000.usda", "Asset")
    M = common_mats(stage, accent_rgb=(0.08, 0.56, 0.96), body_rgb=(0.86, 0.88, 0.92))
    tel_red = make_mat(stage, "/Asset/Looks/TELTrackAccent", (0.84, 0.18, 0.22), metallic=0.25, roughness=0.32)
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    # Noticeably taller twin-tower High-NA anamorphic Zeiss optics + oversized wafer stage
    add_box(stage, "/Asset/Geom/HighNA_MainVessel", (4.0, 4.35, 3.05), (-1.10, 0.0, 1.525), M["body"])
    add_box(stage, "/Asset/Geom/HighNA_AccentBand", (4.04, 4.38, 0.22), (-1.10, 0.0, 2.86), M["accent"])
    add_box(stage, "/Asset/Geom/HighNA_AnamorphicTower", (2.35, 2.45, 0.92), (-1.15, 0.0, 3.48), M["steel"])
    add_box(stage, "/Asset/Geom/HighNA_GoldCap", (2.40, 2.50, 0.10), (-1.15, 0.0, 3.92), M["gold"])
    add_cyl(stage, "/Asset/Geom/TinDropletVessel", 0.55, 2.40, (-2.85, 0.0, 1.20), 16, M["dark"])
    # Inline TEL Track
    add_box(stage, "/Asset/Geom/TEL_HighNATrack", (1.45, 3.70, 2.45), (1.72, 0.0, 1.225), M["efem"])
    add_box(stage, "/Asset/Geom/TEL_Stripe", (1.48, 3.72, 0.12), (1.72, 0.0, 2.28), tel_red)
    for idx, ly in enumerate([-0.96, -0.25, 0.46], 1):
        add_box(stage, f"/Asset/Geom/LoadPort_{idx}", (0.40, 0.40, 0.92), (2.64, ly, 0.46), M["dark"])
        add_box(stage, f"/Asset/Geom/FOUP_{idx}", (0.34, 0.34, 0.36), (2.64, ly, 1.10), M["euvpod"] if idx == 2 else M["foup"])
    add_box(stage, "/Asset/Geom/HMI_Panel", (0.08, 0.60, 0.42), (2.46, 1.32, 1.52), M["screen"])
    add_cyl(stage, "/Asset/Geom/SignalTower", 0.05, 0.45, (2.25, 1.55, 2.68), 10, M["beacon"])
    stage.GetRootLayer().Save()

    # --- 1C. TSMC Proprietary In-House CNT EUV Pellicle + Lasertec ACTIS A150 + Gudeng Reticle Cell ---
    stage = init_stage(config.ASSETS_DIR / "tsmc_euv_pellicle.usda", "Asset")
    M = common_mats(stage, accent_rgb=(0.08, 0.78, 0.52), body_rgb=(0.20, 0.24, 0.28), beacon_rgb=(0.14, 0.94, 0.62))
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    # TSMC Proprietary In-House CNT Pellicle Mounting Vacuum Chamber (left/rear bay)
    add_box(stage, "/Asset/Geom/TSMC_PellicleVault", (2.60, 3.80, 2.45), (-0.95, 0.0, 1.225), M["body"])
    add_box(stage, "/Asset/Geom/TSMC_ProprietaryBand", (2.64, 3.84, 0.16), (-0.95, 0.0, 2.34), M["glow"])
    add_box(stage, "/Asset/Geom/TSMC_GoldCrown", (2.64, 3.84, 0.08), (-0.95, 0.0, 2.50), M["gold"])
    # Actinic EUV Mask Inspection Turret (Lasertec ACTIS A150 integrated inline!)
    add_cyl(stage, "/Asset/Geom/Lasertec_ACTIS_Column", 0.58, 1.35, (-1.05, -0.85, 2.95), 18, M["steel"])
    add_cyl(stage, "/Asset/Geom/Actinic_SourceGlow", 0.24, 0.32, (-1.05, -0.85, 3.65), 14, M["glow"])
    # CNT Pellicle Frame Inspection Window (translucent chamber + visible glowing mask frame)
    add_box(stage, "/Asset/Geom/CNT_PellicleChamber", (1.25, 1.35, 0.85), (-0.75, 0.85, 2.88), M["glass"])
    add_box(stage, "/Asset/Geom/CNT_PellicleMembrane", (0.68, 0.68, 0.04), (-0.75, 0.85, 2.72), M["gold"])
    # Front Gudeng EUV Dual-Pod Purge Interface
    add_efem_ports(stage, 4.8, 4.0, M, n_ports=3, euv_pod=True, h=2.30)
    stage.GetRootLayer().Save()

    # --- 1D. Zone 2 Etch & Deposition Vendor-Specific Radial Clusters ---
    clusters = [
        ("etch_lam_kiyo.usda",   (0.08, 0.62, 0.78), 6, False, False),  # Lam Kiyo/Vantex 6-chamber GAA etch
        ("etch_tel_cryo.usda",   (0.84, 0.18, 0.22), 4, True,  False),  # TEL Tactras/Certas Cryogenic HAR Etch
        ("etch_amat_sym3.usda",  (0.10, 0.44, 0.88), 4, False, False),  # Applied Materials Sym3 Y Magnum Etch
        ("dep_amat_endura.usda", (0.12, 0.48, 0.90), 5, False, False),  # Applied Materials Endura PVD / Epi
        ("dep_asm_xp8.usda",     (0.94, 0.46, 0.10), 4, False, True),   # ASM XP8 QCM Twin-Chamber ALD
        ("dep_lam_sabre.usda",   (0.06, 0.72, 0.66), 4, False, True),   # Lam Striker ALD / SABRE 3D Plating
    ]
    for fname, acc_rgb, n_ch, has_cryo, is_ald_quad in clusters:
        stage = init_stage(config.ASSETS_DIR / fname, "Asset")
        M = common_mats(stage, accent_rgb=acc_rgb)
        UsdGeom.Xform.Define(stage, "/Asset/Geom")
        dx = 4.6 if ("dep_" in fname or "tel" in fname) else 4.4
        add_efem_ports(stage, dx, 3.4, M, n_ports=3, h=2.25)
        add_cyl(stage, "/Asset/Geom/TransferChamber", 1.02, 1.32, (-0.18, 0.0, 1.15), 8, M["dark"])
        add_cyl(stage, "/Asset/Geom/TransferTrim", 1.06, 0.12, (-0.18, 0.0, 1.80), 8, M["accent"])
        add_cyl(stage, "/Asset/Geom/TransferPedestal", 0.72, 0.55, (-0.18, 0.0, 0.275), 8, M["steel"])
        if n_ch == 6:
            angles = [60, 115, 160, 200, 245, 300]
            rad_c = 0.44
        elif n_ch == 5:
            angles = [68, 128, 180, 232, 292]
            rad_c = 0.50
        else:
            angles = [65, 135, 225, 295]
            rad_c = 0.56
        for i, deg in enumerate(angles, 1):
            r = math.radians(deg)
            cx, cy = -0.18 + 1.42 * math.cos(r), 1.42 * math.sin(r)
            if is_ald_quad:
                add_box(stage, f"/Asset/Geom/QuadChamber_{i}", (rad_c * 1.8, rad_c * 1.8, 1.42), (cx, cy, 1.24), M["body"])
                add_box(stage, f"/Asset/Geom/QuadCap_{i}", (rad_c * 1.84, rad_c * 1.84, 0.14), (cx, cy, 2.00), M["accent"])
            else:
                add_cyl(stage, f"/Asset/Geom/ProcessChamber_{i}", rad_c, 1.42, (cx, cy, 1.24), 14, M["body"])
                add_cyl(stage, f"/Asset/Geom/ChamberRing_{i}", rad_c + 0.03, 0.14, (cx, cy, 1.88), 14, M["accent"])
            add_cyl(stage, f"/Asset/Geom/RFMatchTower_{i}", 0.16, 0.65, (cx, cy, 2.28), 10, M["dark"])
        if has_cryo:
            # Signature TEL Cryogenic Chiller Tower at Rear (-X) for A16 HAR backside vias!
            add_cyl(stage, "/Asset/Geom/CryoChillerTank", 0.44, 2.45, (-1.92, 0.0, 1.225), 16, M["steel"])
            add_cyl(stage, "/Asset/Geom/CryoRing", 0.47, 0.16, (-1.92, 0.0, 2.20), 16, M["accent"])
        stage.GetRootLayer().Save()

    # --- 1E. Zone 3 Wet Clean Tools: SCREEN SU-3300 & Scientech (Taiwan Co-Developed) ---
    for fname, acc_rgb, is_taiwan in [
        ("wet_screen_su3300.usda",  (0.10, 0.68, 0.92), False),
        ("wet_scientech_tsmc.usda", (0.10, 0.80, 0.56), True),
    ]:
        stage = init_stage(config.ASSETS_DIR / fname, "Asset")
        M = common_mats(stage, accent_rgb=acc_rgb)
        UsdGeom.Xform.Define(stage, "/Asset/Geom")
        add_box(stage, "/Asset/Geom/WetMainChassis", (3.25, 3.15, 2.35), (-0.45, 0.0, 1.175), M["body"])
        add_box(stage, "/Asset/Geom/WetAccentBand", (3.28, 3.18, 0.14), (-0.45, 0.0, 2.22), M["accent"])
        # Visible translucent multi-tier spin-clean chamber windows!
        for ti, ty in enumerate([-0.92, 0.0, 0.92], 1):
            add_box(stage, f"/Asset/Geom/SpinBay_{ti}", (0.72, 0.68, 1.45), (-0.25, ty, 1.38), M["glass"])
            add_cyl(stage, f"/Asset/Geom/SpinChuck_{ti}", 0.24, 0.14, (-0.25, ty, 1.22), 14, M["steel"])
        if is_taiwan:
            add_box(stage, "/Asset/Geom/TSMC_CoDevGoldTrim", (3.28, 3.18, 0.06), (-0.45, 0.0, 2.34), M["gold"])
        add_efem_ports(stage, 4.2, 3.2, M, n_ports=3, h=2.25)
        stage.GetRootLayer().Save()

    # --- 1F. Zone 4 Metrology: KLA 3935 & Hitachi CG7300 + TSMC AI ADC Edge Node ---
    # KLA 3935 Broadband Plasma Optical + eSL10
    stage = init_stage(config.ASSETS_DIR / "metro_kla_3935.usda", "Asset")
    M = common_mats(stage, accent_rgb=(0.14, 0.36, 0.82))
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    add_box(stage, "/Asset/Geom/KLA_OpticsChassis", (2.25, 2.35, 2.15), (-0.45, 0.0, 1.075), M["body"])
    add_box(stage, "/Asset/Geom/KLA_GoldStripe", (2.28, 2.38, 0.12), (-0.45, 0.0, 1.98), M["gold"])
    add_box(stage, "/Asset/Geom/BBP_LaserBridge", (1.15, 1.45, 0.42), (-0.50, 0.0, 2.36), M["dark"])
    add_efem_ports(stage, 3.2, 2.4, M, n_ports=2, h=2.10)
    stage.GetRootLayer().Save()

    # Hitachi High-Tech CG7300 CD-SEM + TSMC In-House AI ADC/APC Edge Rack
    stage = init_stage(config.ASSETS_DIR / "metro_hitachi_cg7300.usda", "Asset")
    M = common_mats(stage, accent_rgb=(0.06, 0.72, 0.78))
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    add_box(stage, "/Asset/Geom/Hitachi_Base", (2.25, 2.35, 1.85), (-0.45, 0.0, 0.925), M["body"])
    add_cyl(stage, "/Asset/Geom/CDSEM_ElectronColumn", 0.32, 1.25, (-0.55, -0.25, 2.15), 18, M["steel"])
    add_cyl(stage, "/Asset/Geom/ColumnTrim", 0.35, 0.10, (-0.55, -0.25, 2.65), 18, M["accent"])
    # Attached TSMC In-House AI Defect Classification (ADC) Edge Server Rack!
    add_box(stage, "/Asset/Geom/TSMC_ADC_EdgeRack", (0.72, 0.72, 2.15), (-0.65, 0.82, 1.075), M["dark"])
    add_box(stage, "/Asset/Geom/TSMC_ADC_GlowBar", (0.75, 0.75, 0.10), (-0.65, 0.82, 2.02), M["glow"])
    add_efem_ports(stage, 3.2, 2.4, M, n_ports=2, h=2.10)
    stage.GetRootLayer().Save()

    # --- 1G. Zone 4 AMHS Stocker: Murata / Daifuku + Gudeng EUV Dual-Pods ---
    stage = init_stage(config.ASSETS_DIR / "stocker_murata_gudeng.usda", "Asset")
    M = common_mats(stage, accent_rgb=(0.18, 0.56, 0.88), body_rgb=(0.36, 0.40, 0.46))
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    add_box(stage, "/Asset/Geom/MainTower", (2.8, 4.8, 4.0), (-0.3, 0.0, 2.0), M["body"])
    add_box(stage, "/Asset/Geom/MurataBlueBand", (2.84, 4.84, 0.18), (-0.3, 0.0, 3.78), M["accent"])
    add_box(stage, "/Asset/Geom/FrontGlassBay", (0.35, 4.4, 3.6), (1.35, 0.0, 1.85), M["glass"])
    for row in range(4):
        for col in range(4):
            # Top row stores glowing emerald Gudeng EUV Dual-Pods; lower rows store 300mm FOUPs!
            mat_pod = M["euvpod"] if row == 3 else M["foup"]
            add_box(stage, f"/Asset/Geom/StoredPod_{row}_{col}", (0.34, 0.36, 0.36),
                    (1.42, -1.35 + col * 0.9, 0.9 + row * 0.72), mat_pod)
    add_box(stage, "/Asset/Geom/OHT_IO_Port", (0.65, 1.25, 1.05), (1.65, 0.0, 0.525), M["efem"])
    add_box(stage, "/Asset/Geom/N2PurgeManifold", (0.28, 4.2, 0.24), (-1.55, 0.0, 3.35), M["steel"])
    stage.GetRootLayer().Save()

    # --- 1H. Zone 5: TSMC 3DFabric SoIC-X Bumpless Hybrid Bonding Cluster (BESI 8800 + TSMC In-House) ---
    stage = init_stage(config.ASSETS_DIR / "tsmc_soic_bonder.usda", "Asset")
    M = common_mats(stage, accent_rgb=(0.10, 0.82, 0.56), body_rgb=(0.22, 0.26, 0.32), beacon_rgb=(0.16, 0.95, 0.62))
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    add_box(stage, "/Asset/Geom/SoIC_VacuumBase", (3.65, 3.70, 1.25), (-0.45, 0.0, 0.625), M["body"])
    add_box(stage, "/Asset/Geom/TSMC_EmeraldStripe", (3.70, 3.74, 0.16), (-0.45, 0.0, 1.18), M["glow"])
    add_box(stage, "/Asset/Geom/TSMC_GoldStripe", (3.70, 3.74, 0.08), (-0.45, 0.0, 1.32), M["gold"])
    # Twin Sub-100nm BESI 8800 Hybrid Bonding Turrets + Plasma Activation Dome under Glass Enclosure!
    add_box(stage, "/Asset/Geom/BondingCleanHood", (3.55, 3.60, 1.35), (-0.45, 0.0, 2.02), M["glass"])
    for bi, by in enumerate([-0.92, 0.92], 1):
        add_cyl(stage, f"/Asset/Geom/BESI_BondStage_{bi}", 0.56, 0.24, (-0.45, by, 1.48), 20, M["steel"])
        add_cyl(stage, f"/Asset/Geom/BondedWaferStack_{bi}", 0.32, 0.08, (-0.45, by, 1.65), 20, M["gold"])
        add_cyl(stage, f"/Asset/Geom/Sub100nm_BondHead_{bi}", 0.24, 0.72, (-0.45, by, 2.22), 16, M["dark"])
    add_cyl(stage, "/Asset/Geom/TSMC_PlasmaActivationDome", 0.48, 0.68, (-1.45, 0.0, 1.72), 18, M["glow"])
    add_efem_ports(stage, 4.8, 3.8, M, n_ports=3, h=2.35)
    stage.GetRootLayer().Save()

    # --- 1I. Zone 5: TSMC Proprietary CoWoS-L 5.5x Multi-Reticle Interposer Integration Line ---
    stage = init_stage(config.ASSETS_DIR / "tsmc_cowos_l.usda", "Asset")
    M = common_mats(stage, accent_rgb=(0.94, 0.68, 0.14), body_rgb=(0.24, 0.27, 0.33), beacon_rgb=(0.98, 0.74, 0.18))
    hbm_mat = make_mat(stage, "/Asset/Looks/HBMStackMat", (0.14, 0.68, 0.96), metallic=0.75, roughness=0.20)
    gpu_mat = make_mat(stage, "/Asset/Looks/AIGPUDieMat", (0.86, 0.44, 0.22), metallic=0.85, roughness=0.16)
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    add_box(stage, "/Asset/Geom/CoWoS_MainBed", (4.05, 3.90, 1.22), (-0.45, 0.0, 0.61), M["body"])
    add_box(stage, "/Asset/Geom/CoWoS_GoldBand", (4.08, 3.94, 0.14), (-0.45, 0.0, 1.15), M["gold"])
    add_box(stage, "/Asset/Geom/CoWoS_EmeraldTrim", (4.08, 3.94, 0.08), (-0.45, 0.0, 1.27), M["glow"])
    # Giant 5.5x Reticle Interposer Visual Carrier (Dual AI GPU Compute Dies + 8x HBM4 Stacks!)
    add_box(stage, "/Asset/Geom/InterposerStage", (2.20, 2.60, 0.14), (-0.45, 0.0, 1.38), M["steel"])
    add_box(stage, "/Asset/Geom/RDL_LSI_Substrate", (1.65, 2.05, 0.06), (-0.45, 0.0, 1.48), M["glow"])
    # 2 Giant AI Accelerator Compute Dies in center
    for gi, gy in enumerate([-0.38, 0.38], 1):
        add_box(stage, f"/Asset/Geom/AI_ComputeDie_{gi}", (0.62, 0.62, 0.09), (-0.45, gy, 1.56), gpu_mat)
    # 8 HBM4 Memory Stacks flanking compute dies (4 west, 4 east)
    for sx_off, stag in [(-0.56, "W"), (0.56, "E")]:
        for hi, hy in enumerate([-0.68, -0.23, 0.23, 0.68], 1):
            add_box(stage, f"/Asset/Geom/HBM4_Stack_{stag}{hi}", (0.28, 0.34, 0.14), (-0.45 + sx_off, hy, 1.58), hbm_mat)
    # Overhead Precision Pick-and-Place Gantry (Allring / TSMC CoWoS automation)
    add_box(stage, "/Asset/Geom/CoWoS_GantryBridge", (0.36, 3.70, 0.24), (-0.45, 0.0, 2.36), M["steel"])
    for gy in (-1.78, 1.78):
        add_box(stage, f"/Asset/Geom/CoWoS_Leg_{'S' if gy < 0 else 'N'}", (0.28, 0.22, 1.25), (-0.45, gy, 1.82), M["dark"])
    add_efem_ports(stage, 5.2, 4.0, M, n_ports=3, h=2.35)
    stage.GetRootLayer().Save()

    # --- 1J. Zone 5 Center: TSMC Proprietary Super Manufacturing Platform (SMP) AI Command Console ---
    stage = init_stage(config.ASSETS_DIR / "tsmc_smp_command.usda", "Asset")
    M = common_mats(stage, accent_rgb=(0.10, 0.88, 0.58), body_rgb=(0.14, 0.18, 0.24), beacon_rgb=(0.16, 0.96, 0.64))
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    # Oriented facing -Y (down the central spine aisle!) when placed at X=0, Y=+26.4
    add_box(stage, "/Asset/Geom/SMP_ServerPedestal", (3.30, 1.20, 1.05), (0.0, 0.0, 0.525), M["body"])
    add_box(stage, "/Asset/Geom/SMP_GoldBaseTrim", (3.36, 1.26, 0.10), (0.0, 0.0, 1.06), M["gold"])
    # Twin Panoramic Glowing SCADA / Intelligent Fab Digital Twin Displays!
    add_box(stage, "/Asset/Geom/SMP_DisplayFrame", (3.20, 0.18, 1.48), (0.0, 0.25, 1.92), M["dark"])
    add_box(stage, "/Asset/Geom/SMP_Screen_Yield", (1.42, 0.04, 1.26), (-0.76, 0.15, 1.92), M["screen"])
    add_box(stage, "/Asset/Geom/SMP_Screen_OHT",   (1.42, 0.04, 1.26), ( 0.76, 0.15, 1.92), M["glow"])
    add_box(stage, "/Asset/Geom/SMP_TopSignBar",   (3.26, 0.26, 0.18), (0.0, 0.25, 2.72), M["accent"])
    stage.GetRootLayer().Save()

    # --- 1K. Express OHT Vehicle (TSMC Gold/Emerald Upper-Tier High-Speed Shuttle) ---
    stage = init_stage(config.ASSETS_DIR / "oht_express_vehicle.usda", "Asset")
    mat_oht = make_mat(stage, "/Asset/Looks/OHTExpressBody", (0.16, 0.22, 0.28), metallic=0.35, roughness=0.28)
    mat_acc = make_mat(stage, "/Asset/Looks/OHTExpressGlow", (0.12, 0.86, 0.58), metallic=0.2, roughness=0.26, emissive=(0.06, 0.45, 0.30))
    mat_pod = make_mat(stage, "/Asset/Looks/GudengExpressPod", (0.95, 0.76, 0.18), metallic=0.3, roughness=0.25)
    mat_dark = make_mat(stage, "/Asset/Looks/Dark", (0.14, 0.16, 0.20), metallic=0.45, roughness=0.38)
    UsdGeom.Xform.Define(stage, "/Asset/Geom")
    add_box(stage, "/Asset/Geom/Bogie", (0.26, 0.78, 0.16), (0.0, 0.0, -0.08), mat_dark)
    add_box(stage, "/Asset/Geom/CFrameTop", (0.56, 0.90, 0.18), (0.0, 0.0, -0.26), mat_oht)
    add_box(stage, "/Asset/Geom/SideShieldL", (0.07, 0.80, 0.54), (-0.27, 0.0, -0.57), mat_acc)
    add_box(stage, "/Asset/Geom/SideShieldR", (0.07, 0.80, 0.54), ( 0.27, 0.0, -0.57), mat_acc)
    add_box(stage, "/Asset/Geom/CarriedEUVPod", (0.34, 0.34, 0.34), (0.0, 0.0, -0.56), mat_pod)
    stage.GetRootLayer().Save()


# ---------------------------------------------------------------------------
# 2. Upgraded Architecture Layer (49m GigaFab Spine + Zone 5 3DFabric Partition)
# ---------------------------------------------------------------------------

def build_architecture_layer():
    path = config.LAYERS_DIR / "architecture.usda"
    stage = init_stage(path, "World")
    UsdGeom.Xform.Define(stage, "/World/Architecture")

    mat_floor = make_mat(stage, "/World/Looks/CleanroomFloor", (0.76, 0.79, 0.82), metallic=0.15, roughness=0.32)
    mat_pkg_floor = make_mat(stage, "/World/Looks/PackagingFloor", (0.68, 0.76, 0.78), metallic=0.18, roughness=0.32)
    mat_aisle = make_mat(stage, "/World/Looks/AisleFloor", (0.64, 0.68, 0.73), metallic=0.22, roughness=0.28)
    mat_stripe = make_mat(stage, "/World/Looks/SafetyStripe", (0.92, 0.72, 0.10), metallic=0.0, roughness=0.4)
    mat_wall = make_mat(stage, "/World/Looks/CleanroomWall", (0.88, 0.90, 0.92), metallic=0.05, roughness=0.45)
    mat_col = make_mat(stage, "/World/Looks/ColumnMat", (0.78, 0.81, 0.85), metallic=0.25, roughness=0.35)
    mat_subfab = make_mat(stage, "/World/Looks/SubfabPlinth", (0.28, 0.30, 0.34), metallic=0.1, roughness=0.75)
    mat_yellow_glass = make_mat(stage, "/World/Looks/YellowRoomGlass", (0.96, 0.68, 0.08), metallic=0.0, roughness=0.12, opacity=0.36)
    mat_pkg_glass = make_mat(stage, "/World/Looks/TSMC3DFabricGlass", (0.10, 0.82, 0.62), metallic=0.0, roughness=0.12, opacity=0.30)
    mat_litho_floor = make_mat(stage, "/World/Looks/LithoFloor", (0.78, 0.73, 0.58), metallic=0.15, roughness=0.35)

    # Full 49m sub-fab slab & zone-coded raised perforated floors
    add_box(stage, "/World/Architecture/SubfabSlab",
            (config.FAB_WIDTH_X, config.FAB_LENGTH_Y, config.SUBFAB_DEPTH),
            (0.0, config.FAB_Y_CENTER, -config.SUBFAB_DEPTH * 0.5 - 0.04), mat_subfab)
    # Zone 1 Litho Floor (-21 to -6 = 15m)
    add_box(stage, "/World/Architecture/RaisedFloorLitho", (config.FAB_WIDTH_X, 15.0, 0.04), (0.0, -13.5, -0.02), mat_litho_floor)
    # Zones 2-4 White Cleanroom Floor (-6 to +20 = 26m)
    add_box(stage, "/World/Architecture/RaisedFloorWhite", (config.FAB_WIDTH_X, 26.0, 0.04), (0.0, 7.0, -0.02), mat_floor)
    # Zone 5 TSMC 3DFabric Advanced Packaging Floor (+20 to +28 = 8m)
    add_box(stage, "/World/Architecture/RaisedFloor3DFabric", (config.FAB_WIDTH_X, 8.0, 0.04), (0.0, 24.0, -0.02), mat_pkg_floor)

    # Central cleanroom spine walkway
    add_box(stage, "/World/Architecture/CentralAisle",
            (config.AISLE_HALF_WIDTH * 2.0 - 0.16, config.FAB_LENGTH_Y - 1.0, 0.006),
            (0.0, config.FAB_Y_CENTER, 0.003), mat_aisle)
    for sx, tag in [(-config.AISLE_HALF_WIDTH + 0.06, "L"), (config.AISLE_HALF_WIDTH - 0.06, "R")]:
        add_box(stage, f"/World/Architecture/AisleStripe_{tag}",
                (0.08, config.FAB_LENGTH_Y - 1.0, 0.008),
                (sx, config.FAB_Y_CENTER, 0.004), mat_stripe)

    wall_h = config.CEILING_Z
    add_box(stage, "/World/Architecture/Wall_Left", (0.25, config.FAB_LENGTH_Y, wall_h), (-config.FAB_WIDTH_X * 0.5, config.FAB_Y_CENTER, wall_h * 0.5), mat_wall)
    add_box(stage, "/World/Architecture/Wall_Right", (0.25, config.FAB_LENGTH_Y, wall_h), (config.FAB_WIDTH_X * 0.5, config.FAB_Y_CENTER, wall_h * 0.5), mat_wall)
    add_box(stage, "/World/Architecture/Wall_Back", (config.FAB_WIDTH_X, 0.25, wall_h), (0.0, config.FAB_Y_MAX, wall_h * 0.5), mat_wall)

    # Zone 1 Yellow Room Glass Partition (Y = -6.0) & Zone 5 TSMC 3DFabric Glass Partition (Y = +20.0)
    bay_span = (config.FAB_WIDTH_X * 0.5) - config.AISLE_HALF_WIDTH
    for py, ptag, gmat in [(-6.0, "Litho", mat_yellow_glass), (20.0, "TSMC3DFabric", mat_pkg_glass)]:
        for sign, side in [(-1.0, "L"), (1.0, "R")]:
            cx = sign * (config.AISLE_HALF_WIDTH + bay_span * 0.5)
            add_box(stage, f"/World/Architecture/{ptag}Partition_{side}", (bay_span, 0.08, wall_h), (cx, py, wall_h * 0.5), gmat)
        # Compact 0.28m transom cleanly clears upper Express OHT rail at Z = 4.22m!
        add_box(stage, f"/World/Architecture/{ptag}PortalHeader", (config.AISLE_HALF_WIDTH * 2.0, 0.14, 0.28), (0.0, py, config.CEILING_Z - 0.14), gmat)

    # Structural columns via PointInstancer
    col_inst = UsdGeom.PointInstancer.Define(stage, "/World/Architecture/StructuralColumns")
    UsdGeom.Scope.Define(stage, "/World/Architecture/StructuralColumns/Prototypes")
    add_box(stage, "/World/Architecture/StructuralColumns/Prototypes/Column", (0.28, 0.28, wall_h), (0.0, 0.0, wall_h * 0.5), mat_col)
    col_inst.CreatePrototypesRel().AddTarget("/World/Architecture/StructuralColumns/Prototypes/Column")

    col_positions = []
    for y in (-20.0, -13.5, -6.0, 6.0, 14.0, 20.0, 27.0):
        for x in (-1.94, 1.94):
            col_positions.append(Gf.Vec3f(float(x), float(y), 0.0))
    for y in range(-18, 27, int(config.BAY_PITCH_Y)):
        for x in (-9.6, 9.6):
            col_positions.append(Gf.Vec3f(float(x), float(y), 0.0))
    col_inst.CreatePositionsAttr(Vt.Vec3fArray(col_positions))
    col_inst.CreateProtoIndicesAttr(Vt.IntArray([0] * len(col_positions)))

    # Ceiling FFU Grid via PointInstancer
    ffu_inst = UsdGeom.PointInstancer.Define(stage, "/World/Architecture/CeilingFFUGrid")
    ffu_proto = stage.DefinePrim("/World/Architecture/CeilingFFUGrid/Prototypes/FFUTile", "Xform")
    ffu_proto.GetReferences().AddReference("../assets/ceiling_ffu_tile.usda")
    ffu_inst.CreatePrototypesRel().AddTarget("/World/Architecture/CeilingFFUGrid/Prototypes/FFUTile")

    ffu_positions = []
    for x in (-9.0, -7.2, -5.4, -3.6, -1.8, 0.0, 1.8, 3.6, 5.4, 7.2, 9.0):
        for y in range(-19, 27, 3):
            ffu_positions.append(Gf.Vec3f(float(x), float(y), config.CEILING_Z))
    ffu_inst.CreatePositionsAttr(Vt.Vec3fArray(ffu_positions))
    ffu_inst.CreateProtoIndicesAttr(Vt.IntArray([0] * len(ffu_positions)))

    stage.GetRootLayer().Save()


# ---------------------------------------------------------------------------
# 3. Upgraded Layout Layer (20 TSMC/Vendor Tools + Multi-Level OHT Monorail)
# ---------------------------------------------------------------------------

def build_layout_layer():
    path = config.LAYERS_DIR / "layout.usda"
    stage = init_stage(path, "World")
    UsdGeom.Xform.Define(stage, "/World/Equipment")
    UsdGeom.Xform.Define(stage, "/World/OHTSystem")

    for name, tool_type, side, y_pos in config.TOOL_PLACEMENTS:
        spec = config.EQUIPMENT_SPECS[tool_type]
        depth_x = spec["depth_x"]
        if side == "left":
            x_pos = -(config.AISLE_HALF_WIDTH + depth_x * 0.5 + 0.15)
            rot_z = 0.0
        elif side == "right":
            x_pos = +(config.AISLE_HALF_WIDTH + depth_x * 0.5 + 0.15)
            rot_z = 180.0
        else:
            x_pos = 0.0
            rot_z = 0.0

        prim_path = f"/World/Equipment/{name}"
        xform = UsdGeom.Xform.Define(stage, prim_path)
        xform.GetPrim().GetReferences().AddReference(spec["asset"])
        api = UsdGeom.XformCommonAPI(xform)
        api.SetTranslate(Gf.Vec3d(x_pos, y_pos, 0.0))
        if rot_z != 0.0:
            api.SetRotate(Gf.Vec3f(0.0, 0.0, rot_z))

    # Multi-Level OHT Overhead Monorail (Murata/Daifuku + TSMC Multi-Level Express Bypass!)
    mat_rail = make_mat(stage, "/World/Looks/OHTRailMat", (0.76, 0.79, 0.83), metallic=0.65, roughness=0.3)
    mat_bus_local = make_mat(stage, "/World/Looks/OHTPowerBus", (0.16, 0.45, 0.85), metallic=0.3, roughness=0.35)
    mat_bus_exp = make_mat(stage, "/World/Looks/OHTExpressBus", (0.12, 0.86, 0.56), metallic=0.3, roughness=0.30, emissive=(0.05, 0.42, 0.25))

    rail_len = config.OHT_LOOP_Y_MAX - config.OHT_LOOP_Y_MIN
    rail_y_mid = 0.5 * (config.OHT_LOOP_Y_MAX + config.OHT_LOOP_Y_MIN)

    # Tier 1: Local Bay Rail (Z = 3.55m, X = +/- 1.18m)
    for rx, tag in [(-config.OHT_LANE_X, "Left"), (config.OHT_LANE_X, "Right")]:
        add_box(stage, f"/World/OHTSystem/SpineRail_{tag}", (0.16, rail_len, 0.18), (rx, rail_y_mid, config.OHT_RAIL_Z), mat_rail)
        add_box(stage, f"/World/OHTSystem/PowerBus_{tag}", (0.18, rail_len, 0.04), (rx, rail_y_mid, config.OHT_RAIL_Z + 0.05), mat_bus_local)
    for ry, tag in [(config.OHT_LOOP_Y_MIN, "South"), (config.OHT_LOOP_Y_MAX, "North")]:
        add_box(stage, f"/World/OHTSystem/Crossover_{tag}", (config.OHT_LANE_X * 2.0 + 0.16, 0.16, 0.18), (0.0, ry, config.OHT_RAIL_Z), mat_rail)

    # Tier 2: Upper TSMC Express Bypass Rail (Z = 4.22m, X = +/- 0.42m)
    for rx, tag in [(-config.OHT_EXPRESS_X, "Left"), (config.OHT_EXPRESS_X, "Right")]:
        add_box(stage, f"/World/OHTSystem/ExpressRail_{tag}", (0.14, rail_len - 1.2, 0.14), (rx, rail_y_mid, config.OHT_EXPRESS_Z), mat_rail)
        add_box(stage, f"/World/OHTSystem/ExpressBus_{tag}", (0.16, rail_len - 1.2, 0.04), (rx, rail_y_mid, config.OHT_EXPRESS_Z + 0.04), mat_bus_exp)
    for ry, tag in [(config.OHT_LOOP_Y_MIN + 0.6, "South"), (config.OHT_LOOP_Y_MAX - 0.6, "North")]:
        add_box(stage, f"/World/OHTSystem/ExpressCrossover_{tag}", (config.OHT_EXPRESS_X * 2.0 + 0.14, 0.14, 0.14), (0.0, ry, config.OHT_EXPRESS_Z), mat_rail)

    # Suspension hangers
    hanger_inst = UsdGeom.PointInstancer.Define(stage, "/World/OHTSystem/RailHangers")
    UsdGeom.Scope.Define(stage, "/World/OHTSystem/RailHangers/Prototypes")
    hanger_h = config.CEILING_Z - config.OHT_RAIL_Z
    add_box(stage, "/World/OHTSystem/RailHangers/Prototypes/Hanger", (0.05, 0.05, hanger_h), (0.0, 0.0, hanger_h * 0.5), mat_rail)
    hanger_inst.CreatePrototypesRel().AddTarget("/World/OHTSystem/RailHangers/Prototypes/Hanger")
    hanger_pts = []
    for y in range(-18, 25, 3):
        hanger_pts.append(Gf.Vec3f(-config.OHT_LANE_X, float(y), config.OHT_RAIL_Z))
        hanger_pts.append(Gf.Vec3f( config.OHT_LANE_X, float(y), config.OHT_RAIL_Z))
    hanger_inst.CreatePositionsAttr(Vt.Vec3fArray(hanger_pts))
    hanger_inst.CreateProtoIndicesAttr(Vt.IntArray([0] * len(hanger_pts)))

    # Local Bay OHT Shuttles (10 vehicles)
    oht_inst = UsdGeom.PointInstancer.Define(stage, "/World/OHTSystem/Vehicles")
    oht_proto = stage.DefinePrim("/World/OHTSystem/Vehicles/Prototypes/OHT", "Xform")
    oht_proto.GetReferences().AddReference("../assets/oht_vehicle.usda")
    oht_inst.CreatePrototypesRel().AddTarget("/World/OHTSystem/Vehicles/Prototypes/OHT")
    v_pos, v_ori = [], []
    for vx, vy, rot_deg in config.OHT_VEHICLES:
        v_pos.append(Gf.Vec3f(float(vx), float(vy), config.OHT_RAIL_Z - 0.09))
        half = math.radians(rot_deg) * 0.5
        v_ori.append(Gf.Quath(math.cos(half), 0.0, 0.0, math.sin(half)))
    oht_inst.CreatePositionsAttr(Vt.Vec3fArray(v_pos))
    oht_inst.CreateOrientationsAttr(Vt.QuathArray(v_ori))
    oht_inst.CreateProtoIndicesAttr(Vt.IntArray([0] * len(v_pos)))

    # Upper Tier Express Bypass OHT Shuttles (4 TSMC high-speed express vehicles)
    exp_inst = UsdGeom.PointInstancer.Define(stage, "/World/OHTSystem/ExpressVehicles")
    exp_proto = stage.DefinePrim("/World/OHTSystem/ExpressVehicles/Prototypes/OHTExpress", "Xform")
    exp_proto.GetReferences().AddReference("../assets/oht_express_vehicle.usda")
    exp_inst.CreatePrototypesRel().AddTarget("/World/OHTSystem/ExpressVehicles/Prototypes/OHTExpress")
    e_pos, e_ori = [], []
    for vx, vy, rot_deg in config.OHT_EXPRESS_VEHICLES:
        e_pos.append(Gf.Vec3f(float(vx), float(vy), config.OHT_EXPRESS_Z - 0.07))
        half = math.radians(rot_deg) * 0.5
        e_ori.append(Gf.Quath(math.cos(half), 0.0, 0.0, math.sin(half)))
    exp_inst.CreatePositionsAttr(Vt.Vec3fArray(e_pos))
    exp_inst.CreateOrientationsAttr(Vt.QuathArray(e_ori))
    exp_inst.CreateProtoIndicesAttr(Vt.IntArray([0] * len(e_pos)))

    stage.GetRootLayer().Save()


def main():
    build_all_tsmc_assets()
    build_architecture_layer()
    build_layout_layer()
    print("[build_tsmc_gigafab] Upgraded 300mm GigaFab USD (20 TSMC/Vendor tools, Zone 5 3DFabric, Multi-Level OHT)!")


if __name__ == "__main__":
    main()
