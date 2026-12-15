#!/usr/bin/env bash
# Launch Blender 5.3.1 directly into the Wafer Fab USD Live-Sync workspace.
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ ! -f "$ROOT_DIR/fab_workspace.blend" ]]; then
  blender -b --python "$ROOT_DIR/scripts/build_blender_workspace.py"
fi

exec blender "$ROOT_DIR/fab_workspace.blend" --python "$ROOT_DIR/scripts/blender_usd_sync.py" "$@"
