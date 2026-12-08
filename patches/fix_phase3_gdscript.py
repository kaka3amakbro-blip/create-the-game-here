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
	var locale_key := "transformation"
	match form:
		1: locale_key = "form_awakening"
		2: locale_key = "form_wildheart"
		3: locale_key = "form_astral"
		4: locale_key = "form_sovereign"
	var locale_node := get_node_or_null("/root/GameLocale")
	if locale_node != null and locale_node.has_method("t"):
		return str(locale_node.call("t", locale_key))
	return locale_key
'''
    if transformation[start:end].strip("\n") != replacement.rstrip("\n"):
        transformation = transformation[:start] + replacement + transformation[end:]
        transformation_path.write_text(transformation, encoding="utf-8")
        print("TRANSFORMATION_LOCALE_DYNAMIC_LOOKUP_APPLIED")
    else:
        print("TRANSFORMATION_LOCALE_DYNAMIC_LOOKUP_ALREADY_PRESENT")

    hud_path = ROOT / "scripts/ui/mobile_hud.gd"
    hud_lines = hud_path.read_text(encoding="utf-8").splitlines()
    candidates = [
        index for index, line in enumerate(hud_lines)
        if 'button.add_theme_font_size_override("font_size"' in line
        and "17.0 if size.x > 90 else 16.0" in line
        and "_hud_scale" in line
    ]
    if not candidates:
        raise SystemExit(
            "Could not identify the landscape HUD button font override by its "
            "font-size expression; refusing to change unrelated UI code."
        )

    for index in candidates:
        indent = hud_lines[index][:len(hud_lines[index]) - len(hud_lines[index].lstrip())]
        hud_lines[index] = (
            indent
            + 'button.add_theme_font_size_override("font_size", '
            + 'roundi((17.0 if size.x > 90 else 16.0) * _hud_scale))'
        )
    hud_path.write_text("\n".join(hud_lines).rstrip() + "\n", encoding="utf-8")
    print(f"LANDSCAPE_HUD_FONT_CALL_NORMALIZED: {len(candidates)} line(s)")

    player_path = ROOT / "scripts/player/player_controller.gd"
    player = player_path.read_text(encoding="utf-8")
    if re.search(r"^\s*var\s+away\s*:=", player, re.MULTILINE):
        raise SystemExit("Player knockback vector still uses unresolved static inference.")
    if not re.search(r"^\s*var\s+away\s*=", player, re.MULTILINE):
        raise SystemExit("Player knockback vector assignment is missing.")

    hud_check = hud_path.read_text(encoding="utf-8")
    if 'button.add_theme_font_size_override("font_size", roundi((17.0 if size.x > 90 else 16.0) * _hud_scale))' not in hud_check:
        raise SystemExit("Normalized HUD font override failed verification.")
    print("PHASE3_GDSCRIPT_FOLLOWUP_OK")


if __name__ == "__main__":
    main()
