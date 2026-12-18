"""Single source of truth for the TSMC-Benchmarked 300mm Semiconductor GigaFab USD project.

All dimensions are in meters (Z-up, metersPerUnit = 1.0).
Y runs along the central cleanroom spine (-21.0m to +28.0m, 49m total).
X runs across the width (-11.0m to +11.0m), with the central aisle at X in [-1.8, +1.8].
Z = 0.0 is the raised perforated ISO Class 1 cleanroom floor; ceiling FFU plane is Z = 4.6m.
"""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
LAYERS_DIR = ROOT_DIR / "layers"
RENDERS_DIR = ROOT_DIR / "renders"

# Global cleanroom dimensions (meters)
FAB_Y_MIN = -21.0
FAB_Y_MAX = 28.0
FAB_LENGTH_Y = FAB_Y_MAX - FAB_Y_MIN  # 49.0m (Zones 1-4 Front-End + Zone 5 TSMC 3DFabric & SMP)
FAB_Y_CENTER = 0.5 * (FAB_Y_MIN + FAB_Y_MAX)
FAB_WIDTH_X = 22.0
AISLE_HALF_WIDTH = 1.8
CEILING_Z = 4.6
PLENUM_HEIGHT = 1.0
SUBFAB_DEPTH = 1.2
BAY_PITCH_Y = 6.0
FLOOR_TILE_SIZE = 0.6

# Multi-Level OHT (Murata / Daifuku + TSMC Multi-Level Express Patent)
OHT_RAIL_Z = 3.55             # Local bay FOUP delivery rail
OHT_LANE_X = 1.18             # Local bay rail X offset
OHT_EXPRESS_Z = 4.22          # Upper express bypass rail (zero bay congestion)
OHT_EXPRESS_X = 0.42          # Express rail X offset (12cm horizontal + 67cm vertical clearance!)
OHT_LOOP_Y_MIN = -19.0
OHT_LOOP_Y_MAX = 24.8

# Zone boundaries along Y (meters)
ZONES = {
    "lithography": {"y_min": -20.0, "y_max": -6.0, "label": "Zone 1: EUV Litho (ASML + TEL + TSMC Pellicle)"},
    "etch_dep":    {"y_min": -6.0,  "y_max": 6.0,  "label": "Zone 2: GAA Etch & Dep (Lam / TEL / AMAT / ASM)"},
    "cmp_clean":   {"y_min": 6.0,   "y_max": 14.0, "label": "Zone 3: CMP & Clean (AMAT / Ebara / SCREEN / Scientech)"},
    "metrology":   {"y_min": 14.0,  "y_max": 20.0, "label": "Zone 4: Metrology & AMHS (KLA / Hitachi / Murata / Gudeng)"},
    "packaging":   {"y_min": 20.0,  "y_max": 27.5, "label": "Zone 5: TSMC 3DFabric (SoIC-X / CoWoS-L) & SMP"},
}

# Equipment footprints (depth into chase X, width along bay Y, height Z)
EQUIPMENT_SPECS = {
    "euv_nxe3800e":        {"depth_x": 5.8, "width_y": 4.2, "height_z": 3.2, "asset": "../assets/euv_nxe3800e.usda"},
    "euv_exe5000":         {"depth_x": 6.2, "width_y": 4.4, "height_z": 3.9, "asset": "../assets/euv_exe5000.usda"},
    "tsmc_euv_pellicle":   {"depth_x": 4.8, "width_y": 4.0, "height_z": 2.9, "asset": "../assets/tsmc_euv_pellicle.usda"},
    "etch_lam_kiyo":       {"depth_x": 4.4, "width_y": 3.4, "height_z": 2.5, "asset": "../assets/etch_lam_kiyo.usda"},
    "etch_tel_cryo":       {"depth_x": 4.6, "width_y": 3.4, "height_z": 2.7, "asset": "../assets/etch_tel_cryo.usda"},
    "etch_amat_sym3":      {"depth_x": 4.4, "width_y": 3.4, "height_z": 2.5, "asset": "../assets/etch_amat_sym3.usda"},
    "dep_amat_endura":     {"depth_x": 4.6, "width_y": 3.4, "height_z": 2.6, "asset": "../assets/dep_amat_endura.usda"},
    "dep_asm_xp8":         {"depth_x": 4.6, "width_y": 3.4, "height_z": 2.5, "asset": "../assets/dep_asm_xp8.usda"},
    "dep_lam_sabre":       {"depth_x": 4.6, "width_y": 3.4, "height_z": 2.5, "asset": "../assets/dep_lam_sabre.usda"},
    "cmp_amat":            {"depth_x": 5.2, "width_y": 3.2, "height_z": 2.6, "asset": "../assets/oems/cmp_amat.usda"},
    "cmp_ebara":           {"depth_x": 5.2, "width_y": 3.2, "height_z": 2.6, "asset": "../assets/oems/cmp_ebara.usda"},
    "wet_screen_su3300":   {"depth_x": 4.2, "width_y": 3.2, "height_z": 2.5, "asset": "../assets/wet_screen_su3300.usda"},
    "wet_scientech_tsmc":  {"depth_x": 4.2, "width_y": 3.2, "height_z": 2.4, "asset": "../assets/wet_scientech_tsmc.usda"},
    "metro_kla_3935":      {"depth_x": 3.2, "width_y": 2.4, "height_z": 2.2, "asset": "../assets/metro_kla_3935.usda"},
    "metro_hitachi_cg7300":{"depth_x": 3.2, "width_y": 2.4, "height_z": 2.3, "asset": "../assets/metro_hitachi_cg7300.usda"},
    "stocker_murata_gudeng":{"depth_x": 3.4, "width_y": 4.8, "height_z": 4.0, "asset": "../assets/stocker_murata_gudeng.usda"},
    "tsmc_soic_bonder":    {"depth_x": 4.8, "width_y": 3.8, "height_z": 2.7, "asset": "../assets/tsmc_soic_bonder.usda"},
    "tsmc_cowos_l":        {"depth_x": 5.2, "width_y": 4.0, "height_z": 2.6, "asset": "../assets/tsmc_cowos_l.usda"},
    "tsmc_smp_command":    {"depth_x": 1.6, "width_y": 3.4, "height_z": 2.7, "asset": "../assets/tsmc_smp_command.usda"},
}

# Equipment placements: (prim_name, asset_type, side, y_center)
# Existing prim names (Litho_EUV_L1..FOUP_Stocker_R1) preserved 100% for backward compatibility with pins!
TOOL_PLACEMENTS = [
    # Zone 1: Photolithography (Yellow Room) — ASML EUV + TEL LITHIUS Pro Z + TSMC In-House CNT Pellicle
    ("Litho_EUV_L1",    "euv_nxe3800e",         "left",   -16.75),
    ("Litho_EUV_L2",    "euv_exe5000",          "left",    -9.75),
    ("Litho_EUV_R1",    "euv_nxe3800e",         "right",  -16.75),
    ("Litho_EUV_R2",    "tsmc_euv_pellicle",    "right",   -9.75),

    # Zone 2: GAA Nanosheet & A16 SPR Etch (left) + Deposition/ALD/Electroplating (right)
    ("Etch_Cluster_L1", "etch_lam_kiyo",        "left",    -3.8),
    ("Etch_Cluster_L2", "etch_tel_cryo",        "left",     0.0),
    ("Etch_Cluster_L3", "etch_amat_sym3",       "left",     3.8),
    ("Dep_CVD_R1",      "dep_amat_endura",      "right",   -3.8),
    ("Dep_CVD_R2",      "dep_asm_xp8",          "right",    0.0),
    ("Dep_CVD_R3",      "dep_lam_sabre",        "right",    3.8),

    # Zone 3: Dual-Vendor High-Detail CMP (left: AMAT Reflexion + Ebara F-REX) & Wet Clean (right: SCREEN + Scientech)
    ("CMP_Polisher_L1", "cmp_amat",             "left",     8.0),
    ("CMP_Polisher_L2", "cmp_ebara",            "left",    12.0),
    ("WetClean_R1",     "wet_screen_su3300",    "right",    8.0),
    ("WetClean_R2",     "wet_scientech_tsmc",   "right",   12.0),

    # Zone 4: Metrology (left: KLA 3935 + Hitachi CG7300/TSMC ADC) & AMHS Stocker (right: Murata/Daifuku + Gudeng)
    ("Metrology_SEM_L1","metro_kla_3935",       "left",    15.6),
    ("Metrology_SEM_L2","metro_hitachi_cg7300", "left",    18.4),
    ("FOUP_Stocker_R1", "stocker_murata_gudeng","right",   17.0),

    # Zone 5: TSMC 3DFabric (SoIC-X Bumpless Hybrid Bond + CoWoS-L 5.5x) & Intelligent Fab SMP Command
    ("TSMC_SoIC_Bond_L1","tsmc_soic_bonder",    "left",    23.4),
    ("TSMC_CoWoS_R1",    "tsmc_cowos_l",        "right",   23.4),
    ("TSMC_SMP_Command", "tsmc_smp_command",    "center",  26.4),
]

# Local bay OHT vehicles (Z = 3.55m, Murata / Daifuku standard loop)
OHT_VEHICLES = [
    (-OHT_LANE_X, -16.0, 0.0),
    (-OHT_LANE_X,  -6.5, 0.0),
    (-OHT_LANE_X,   3.0, 0.0),
    (-OHT_LANE_X,  12.5, 0.0),
    (-OHT_LANE_X,  21.5, 0.0),
    ( OHT_LANE_X,  22.0, 180.0),
    ( OHT_LANE_X,  13.0, 180.0),
    ( OHT_LANE_X,   3.5, 180.0),
    ( OHT_LANE_X,  -6.0, 180.0),
    ( OHT_LANE_X, -15.5, 180.0),
]

# Upper tier TSMC Express Bypass OHT vehicles (Z = 4.22m, high-speed inter-bay express!)
OHT_EXPRESS_VEHICLES = [
    (-OHT_EXPRESS_X, -12.0, 0.0),
    (-OHT_EXPRESS_X,  10.0, 0.0),
    ( OHT_EXPRESS_X,  18.0, 180.0),
    ( OHT_EXPRESS_X,  -4.0, 180.0),
]
