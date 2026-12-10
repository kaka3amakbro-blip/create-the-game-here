#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ASSET_SCRIPT="$SCRIPT_DIR/prepare_unity_assets.py"

if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "ERROR: Python 3 is required on the Unity Build Automation worker." >&2
  exit 1
fi

echo "ECHOES_UBA_PREBUILD: downloading and verifying pinned character, animation and CC0 world assets."
"$PYTHON_BIN" "$ASSET_SCRIPT"
echo "ECHOES_UBA_PREBUILD_OK"
