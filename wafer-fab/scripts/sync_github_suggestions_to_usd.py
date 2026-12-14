#!/usr/bin/env python3
"""Pull approved collaborative 3D suggestions from GitHub Issues into OpenUSD.

Usage:
  # Pull a specific issue number into layers/overrides.usda
  ~/.venvs/usd/bin/python3 wafer-fab/scripts/sync_github_suggestions_to_usd.py --issue 12

  # Pull all open issues labeled both `fab-suggestion` and `approved`
  ~/.venvs/usd/bin/python3 wafer-fab/scripts/sync_github_suggestions_to_usd.py --approved

After syncing, rebuild the web viewer GLB with:
  blender -b --python wafer-fab/scripts/export_web_glb.py
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
from pathlib import Path

from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, Vt

ROOT_DIR = Path(__file__).resolve().parent.parent
LAYERS_DIR = ROOT_DIR / "layers"
OVERRIDES_USD = LAYERS_DIR / "overrides.usda"
ADDITIONS_DIR = LAYERS_DIR / "additions"
REPO = "JeremyHow-source/Semiconductors"

BLOCK_COLORS = {
    "module": (0.95, 0.58, 0.14),
    "console": (0.18, 0.72, 0.94),
    "routing": (0.66, 0.44, 0.92),
    "fixture": (0.20, 0.80, 0.54),
}


def sanitize(name: str) -> str:
    s = re.sub(r"[^A-Za-z0-9_]", "_", name.strip())
    s = re.sub(r"_+", "_", s).strip("_") or "Suggestion"
    return f"S_{s}" if s[0].isdigit() else s


def extract_payload(issue_body: str) -> dict | None:
    if not issue_body:
        return None
    m = re.search(r"```json\s*(\{[\s\S]*?\})\s*```", issue_body)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
        if data.get("schema") == "waferfab-suggestion-v1":
            return data
    except Exception:
        return None
    return None


def build_box_addition_usda(out_path: Path, size_xyz, color_rgb) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()
    stage = Usd.Stage.CreateNew(str(out_path))
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    root = UsdGeom.Xform.Define(stage, "/Addition")
    stage.SetDefaultPrim(root.GetPrim())

    mat = UsdShade.Material.Define(stage, "/Addition/_materials/CommunityBlockMat")
    sh = UsdShade.Shader.Define(stage, "/Addition/_materials/CommunityBlockMat/PBR")
    sh.CreateIdAttr("UsdPreviewSurface")
    sh.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*color_rgb))
    sh.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(0.38)
    sh.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(0.15)
    mat.CreateSurfaceOutput().ConnectToSource(sh.CreateOutput("surface", Sdf.ValueTypeNames.Token))

    sx, sy, sz = [max(0.05, float(v)) for v in size_xyz]
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    pts = [
        Gf.Vec3f(-hx, -hy, -hz), Gf.Vec3f(hx, -hy, -hz), Gf.Vec3f(hx, hy, -hz), Gf.Vec3f(-hx, hy, -hz),
        Gf.Vec3f(-hx, -hy,  hz), Gf.Vec3f(hx, -hy,  hz), Gf.Vec3f(hx, hy,  hz), Gf.Vec3f(-hx, hy,  hz),
    ]
    counts = [4, 4, 4, 4, 4, 4]
    indices = [0, 3, 2, 1, 4, 5, 6, 7, 0, 1, 5, 4, 2, 3, 7, 6, 0, 4, 7, 3, 1, 2, 6, 5]
    mesh = UsdGeom.Mesh.Define(stage, "/Addition/Block")
    mesh.CreatePointsAttr(Vt.Vec3fArray(pts))
    mesh.CreateFaceVertexCountsAttr(Vt.IntArray(counts))
    mesh.CreateFaceVertexIndicesAttr(Vt.IntArray(indices))
    mesh.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    mesh.CreateExtentAttr(Vt.Vec3fArray([Gf.Vec3f(-hx, -hy, -hz), Gf.Vec3f(hx, hy, hz)]))
    UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(mat)
    stage.GetRootLayer().Save()


def apply_suggestion_to_overrides(issue_num: int, payload: dict) -> str:
    master = Usd.Stage.Open(str(ROOT_DIR / "fab_master.usda"))
    target_prim_path = str(payload.get("targetPrim") or "/World")
    usd_pos = payload.get("usdPos", [0.0, 0.0, 0.5])
    usd_size = payload.get("usdSize", [0.8, 0.8, 0.8])
    rot_z = float(payload.get("rotZDeg", 0.0))
    block_type = str(payload.get("blockType", "module"))

    if block_type == "pin":
        return f"Skipped pin-only issue #{issue_num} (no geometry block)"

    # Convert world USD position into target prim's local coordinate space
    world_pt = Gf.Vec3d(float(usd_pos[0]), float(usd_pos[1]), float(usd_pos[2]))
    target_prim = master.GetPrimAtPath(target_prim_path)
    if target_prim and target_prim.IsValid() and target_prim_path != "/World":
        xc = UsdGeom.XformCache()
        inv = xc.GetLocalToWorldTransform(target_prim).GetInverse()
        local_pt = inv.Transform(world_pt)
        inst_key = sanitize(target_prim_path.strip("/").split("/")[-1])
        parent_path = f"{target_prim_path}/Additions"
    else:
        local_pt = world_pt
        inst_key = "World"
        parent_path = "/World/UserAdditions"

    part_name = sanitize(f"Issue_{issue_num}_{payload.get('title', 'Block')[:24]}")
    out_usda = ADDITIONS_DIR / inst_key / f"{part_name}.usda"
    rel_ref = f"./additions/{inst_key}/{part_name}.usda"
    build_box_addition_usda(out_usda, usd_size, BLOCK_COLORS.get(block_type, (0.95, 0.58, 0.14)))

    stage = Usd.Stage.Open(str(OVERRIDES_USD))
    layer = stage.GetRootLayer()
    UsdGeom.Xform.Define(stage, parent_path)
    part_path = f"{parent_path}/{part_name}"
    part_xf = UsdGeom.Xform.Define(stage, part_path)

    # Restore non-destructive `over` on ancestors above Additions
    segs = part_path.strip("/").split("/")
    for i in range(1, len(segs)):
        anc = "/" + "/".join(segs[:i])
        if anc.endswith("/Additions") or anc == "/World/UserAdditions":
            continue
        spec = layer.GetPrimAtPath(anc)
        if spec is not None:
            spec.specifier = Sdf.SpecifierOver

    prim = part_xf.GetPrim()
    prim.GetReferences().ClearReferences()
    prim.GetReferences().AddReference(rel_ref)
    part_xf.ClearXformOpOrder()
    part_xf.AddTranslateOp(UsdGeom.XformOp.PrecisionDouble).Set(local_pt)
    if abs(rot_z) > 1e-3:
        part_xf.AddRotateXYZOp(UsdGeom.XformOp.PrecisionFloat).Set(Gf.Vec3f(0.0, 0.0, rot_z))
    layer.Save()
    return f"Synced issue #{issue_num} -> {part_path} ({out_usda.relative_to(ROOT_DIR)})"


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "WaferFab-USD-Sync"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    ap = argparse.ArgumentParser(description="Sync collaborative GitHub suggestion issues into OpenUSD")
    ap.add_argument("--issue", type=int, help="Specific GitHub issue number to import")
    ap.add_argument("--approved", action="store_true", help="Import all open issues labeled fab-suggestion + approved")
    args = ap.parse_args()

    if args.issue:
        issues = [fetch_json(f"https://api.github.com/repos/{REPO}/issues/{args.issue}")]
    elif args.approved:
        issues = fetch_json(
            f"https://api.github.com/repos/{REPO}/issues?labels=fab-suggestion,approved&state=open&per_page=100"
        )
    else:
        ap.error("Specify --issue N or --approved")
        return

    for iss in issues:
        payload = extract_payload(iss.get("body", ""))
        if not payload:
            print(f"Issue #{iss.get('number')}: no waferfab-suggestion-v1 JSON block found")
            continue
        print(apply_suggestion_to_overrides(iss["number"], payload))


if __name__ == "__main__":
    main()
