#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ASSET_SCRIPT="$SCRIPT_DIR/prepare_unity_assets.py"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
VERSION_FILE="$PROJECT_DIR/ProjectSettings/ProjectVersion.txt"
EXPECTED_EDITOR_VERSION="6000.7.0f1"

if ! grep -qx "m_EditorVersion: $EXPECTED_EDITOR_VERSION" "$VERSION_FILE"; then
  echo "ERROR: ECHOES is pinned to Unity $EXPECTED_EDITOR_VERSION. Refusing an unexpected project editor version." >&2
  exit 1
fi

if [[ -n "${UNITY_VERSION:-}" && "$UNITY_VERSION" != "$EXPECTED_EDITOR_VERSION" ]]; then
  echo "ERROR: UBA selected Unity $UNITY_VERSION, but ECHOES requires $EXPECTED_EDITOR_VERSION. No assets were downloaded." >&2
  exit 1
fi

if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "ERROR: Python 3 is required on the Unity Build Automation worker." >&2
  exit 1
fi

echo "ECHOES_UBA_PREBUILD: project pin and available UBA UNITY_VERSION verified for $EXPECTED_EDITOR_VERSION; downloading and verifying pinned character, animation and CC0 world assets."
"$PYTHON_BIN" "$ASSET_SCRIPT"
echo "ECHOES_UBA_PREBUILD_OK"
