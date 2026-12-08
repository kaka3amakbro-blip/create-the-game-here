#!/usr/bin/env python3
"""Make the Phase 3 locale lookup and landscape HUD compile cleanly in Godot 4.7."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    transformation_path = ROOT / "scripts/systems/rift_transformation_system.gd"
    transformation = transformation_path.read_text(encoding="utf-8")
    start = transformation.find("func get_form_name(form: int) -> String:")
    end = transformation.find("\nfunc _emit_state()", start)
    if start < 0 or end < 0:
        raise SystemExit("Could not locate the transformation form-name function.")
    replacement = '''func get_form_name(form: int) -> String:
\tvar locale_key := "transformation"
\tmatch form:
\t\t1: locale_key = "form_awakening"
\t\t2: locale_key = "form_wildheart"
\t\t3: locale_key = "form_astral"
\t\t4: locale_key = "form_sovereign"
\tvar locale_node := get_node_or_null("/root/GameLocale")
\tif locale_node != null and locale_node.has_method("t"):
\t\treturn str(locale_node.call("t", locale_key))
\treturn locale_key
'''
    current = transformation[start:end].strip("\n")
    desired = replacement.rstrip("\n")
    if current != desired:
        transformation = transformation[:start] + replacement + transformation[end:]
        transformation_path.write_text(transformation, encoding="utf-8")
        print("TRANSFORMATION_LOCALE_DYNAMIC_LOOKUP_APPLIED")
    else:
        print("TRANSFORMATION_LOCALE_DYNAMIC_LOOKUP_ALREADY_PRESENT")

    hud_path = ROOT / "scripts/ui/mobile_hud.gd"
    hud = hud_path.read_text(encoding="utf-8")
    malformed = 'button.add_theme_font_size_override("font_size", roundi((17.0 if size.x > 90 else 16.0) * _hud_scale)\\n'
    fixed = 'button.add_theme_font_size_override("font_size", roundi((17.0 if size.x > 90 else 16.0) * _hud_scale))\\n'
    if malformed in hud:
        hud = hud.replace(malformed, fixed, 1)
        hud_path.write_text(hud, encoding="utf-8")
        print("LANDSCAPE_HUD_FONT_CALL_FIXED")
    elif fixed in hud:
        print("LANDSCAPE_HUD_FONT_CALL_ALREADY_VALID")
    else:
        raise SystemExit("The landscape HUD button font line was not found; refusing to continue.")

    player_path = ROOT / "scripts/player/player_controller.gd"
    player = player_path.read_text(encoding="utf-8")
    if re.search(r"^\\s*var\\s+away\\s*:= ", player, re.MULTILINE):
        raise SystemExit("Player knockback vector still uses unresolved static inference.")
    if not re.search(r"^\\s*var\\s+away\\s*=", player, re.MULTILINE):
        raise SystemExit("Player knockback vector assignment is missing.")

    print("PHASE3_GDSCRIPT_FOLLOWUP_OK")


if __name__ == "__main__":
    main()
