#!/usr/bin/env python3
"""Ensure the real five-region world-map panel is attached to the mobile HUD."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD = ROOT / "scripts/ui/mobile_hud.gd"
ANCHOR = '\troot.add_child(map_button)\n'
PATCHED = '\troot.add_child(map_button)\n\t_build_world_map_panel(root)\n'

def main() -> None:
    source = HUD.read_text(encoding="utf-8")
    if PATCHED in source:
        print("WORLD_MAP_PANEL_BUILD_ALREADY_CONNECTED")
        return
    if source.count(ANCHOR) != 1:
        raise SystemExit(f"Expected one world-map button insertion anchor; found {source.count(ANCHOR)}.")
    if "func _build_world_map_panel(root: Control) -> void:" not in source:
        raise SystemExit("World-map panel builder is missing; refusing to add a dead call.")
    source = source.replace(ANCHOR, PATCHED, 1)
    HUD.write_text(source, encoding="utf-8")
    print("WORLD_MAP_PANEL_BUILD_CONNECTED_TO_HUD")

if __name__ == "__main__":
    main()
