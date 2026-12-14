"""Single source of truth for the 300mm Semiconductor Wafer Fab USD project.

All dimensions are in meters (Z-up, metersPerUnit = 1.0).
Y runs along the central cleanroom spine (-21m to +21m).
X runs across the width (-11m to +11m), with the central aisle at X in [-1.8, +1.8].
Z = 0.0 is the raised perforated cleanroom floor surface; ceiling FFU plane is Z = 4.6m.
"""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
LAYERS_DIR = ROOT_DIR / "layers"
RENDERS_DIR = ROOT_DIR / "renders"

# Global cleanroom dimensions (meters)
FAB_LENGTH_Y = 42.0          # Y from -21.0 to +21.0
FAB_WIDTH_X = 22.0           # X from -11.0 to +11.0
AISLE_HALF_WIDTH = 1.8       # 3.6m wide central cleanroom spine
CEILING_Z = 4.6              # Cleanroom FFU ceiling plane
PLENUM_HEIGHT = 1.0          # Above-ceiling plenum shell
SUBFAB_DEPTH = 1.2           # Below-floor sub-fab plinth
BAY_PITCH_Y = 6.0            # Structural column spacing along Y
FLOOR_TILE_SIZE = 0.6        # Standard 600mm cleanroom raised floor tile

# OHT (Overhead Hoist Transport) monorail parameters
OHT_RAIL_Z = 3.65            # Rail suspension elevation
OHT_LANE_X = 1.05            # Left/right main spine rail X offset
OHT_LOOP_Y_MIN = -19.0
OHT_LOOP_Y_MAX = 19.0

# Zone boundaries along Y (meters)
ZONES = {
    "lithography": {"y_min": -20.0, "y_max": -6.0, "label": "Zone 1: Photolithography (Yellow Room)"},
    "etch_dep":    {"y_min": -6.0,  "y_max": 6.0,  "label": "Zone 2: Etch & Deposition"},
    "cmp_clean":   {"y_min": 6.0,   "y_max": 14.0, "label": "Zone 3: CMP & Wet Clean"},
    "metrology":   {"y_min": 14.0,  "y_max": 20.0, "label": "Zone 4: Metrology & FOUP Stocker"},
}

# Equipment footprints (width along bay Y, depth into chase X, height Z)
# Convention for every asset file:
#   - Origin (0, 0, 0) at floor center of the tool footprint.
#   - Local +X is the FRONT (EFEM load-port side facing the aisle).
#   - When placed on the LEFT side (X < 0), rotZ = 0 deg (+X faces aisle at X = 0).
#   - When placed on the RIGHT side (X > 0), rotZ = 180 deg (+X faces aisle at X = 0).
EQUIPMENT_SPECS = {
    "euv_scanner": {
        "depth_x": 5.4, "width_y": 4.2, "height_z": 3.2,
        "color": (0.86, 0.72, 0.28),  # Warm amber-coded litho blockout
    },
    "etch_cluster": {
        "depth_x": 4.4, "width_y": 3.4, "height_z": 2.4,
        "color": (0.34, 0.58, 0.78),  # Steel blue etch blockout
    },
    "deposition_tool": {
        "depth_x": 4.6, "width_y": 3.4, "height_z": 2.5,
        "color": (0.38, 0.70, 0.62),  # Teal CVD/ALD blockout
    },
    "cmp_polisher": {
        "depth_x": 5.2, "width_y": 3.2, "height_z": 2.2,
        "color": (0.62, 0.56, 0.76),  # Muted violet CMP blockout
    },
    "wet_clean": {
        "depth_x": 4.2, "width_y": 3.2, "height_z": 2.3,
        "color": (0.48, 0.72, 0.82),  # Cyan wet-bench blockout
    },
    "metrology_station": {
        "depth_x": 2.8, "width_y": 2.4, "height_z": 2.1,
        "color": (0.78, 0.48, 0.40),  # Coral metrology blockout
    },
    "foup_stocker": {
        "depth_x": 3.4, "width_y": 4.8, "height_z": 4.0,
        "color": (0.45, 0.48, 0.54),  # Slate automated stocker
    },
}

# Equipment placement list: (name, asset_type, side, y_center)
# side = "left" (X < 0, faces +X) or "right" (X > 0, faces -X)
TOOL_PLACEMENTS = [
    # Zone 1: Photolithography (Yellow Room) — 4 EUV/DUV Scanners
    ("Litho_EUV_L1", "euv_scanner", "left",  -16.75),
    ("Litho_EUV_L2", "euv_scanner", "left",   -9.75),
    ("Litho_EUV_R1", "euv_scanner", "right", -16.75),
    ("Litho_EUV_R2", "euv_scanner", "right",  -9.75),

    # Zone 2: Plasma Etch (left) & CVD/ALD Deposition (right)
    ("Etch_Cluster_L1", "etch_cluster",    "left",  -3.8),
    ("Etch_Cluster_L2", "etch_cluster",    "left",   0.0),
    ("Etch_Cluster_L3", "etch_cluster",    "left",   3.8),
    ("Dep_CVD_R1",      "deposition_tool", "right", -3.8),
    ("Dep_CVD_R2",      "deposition_tool", "right",  0.0),
    ("Dep_CVD_R3",      "deposition_tool", "right",  3.8),

    # Zone 3: CMP Polisher (left) & Wet Clean (right)
    ("CMP_Polisher_L1", "cmp_polisher", "left",   8.0),
    ("CMP_Polisher_L2", "cmp_polisher", "left",  12.0),
    ("WetClean_R1",     "wet_clean",    "right",  8.0),
    ("WetClean_R2",     "wet_clean",    "right", 12.0),

    # Zone 4: Metrology (left) & Automated FOUP Stocker (right)
    ("Metrology_SEM_L1", "metrology_station", "left",  15.6),
    ("Metrology_SEM_L2", "metrology_station", "left",  18.4),
    ("FOUP_Stocker_R1",  "foup_stocker",      "right", 17.0),
]

# Active OHT vehicle positions along the spine loop: (x, y, rot_z_deg)
OHT_VEHICLES = [
    (-OHT_LANE_X, -15.5, 0.0),
    (-OHT_LANE_X,  -4.0, 0.0),
    (-OHT_LANE_X,   6.5, 0.0),
    (-OHT_LANE_X,  14.5, 0.0),
    ( OHT_LANE_X,  16.0, 180.0),
    ( OHT_LANE_X,   8.0, 180.0),
    ( OHT_LANE_X,  -1.5, 180.0),
    ( OHT_LANE_X, -12.0, 180.0),
]
