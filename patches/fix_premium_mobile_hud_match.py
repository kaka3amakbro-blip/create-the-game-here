#!/usr/bin/env python3
"""Repair the empty legacy 'more' match arm after the premium HUD removes that button."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD = ROOT / "scripts/ui/mobile_hud.gd"
OLD = '\\t\\t"more":\\n\\t\\t_:'
NEW = '\\t\\t_:'

def main() -> None:
    source = HUD.read_text(encoding="utf-8")
    if OLD in source:
        source = source.replace(OLD, NEW, 1)
        HUD.write_text(source, encoding="utf-8")
        print("PREMIUM_MOBILE_HUD_EMPTY_MATCH_ARM_FIXED")
        return
    if '\\t\\t"more":\\n' in source:
        raise SystemExit("The legacy more-action match arm still exists but its following branch does not match the expected safe structure.")
    if '\\t\\t_:\\n' not in source:
        raise SystemExit("The mobile HUD action match fallback is missing.")
    print("PREMIUM_MOBILE_HUD_MATCH_ARM_ALREADY_VALID")

if __name__ == "__main__":
    main()
