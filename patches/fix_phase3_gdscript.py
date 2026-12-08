#!/usr/bin/env python3
"""Resolve Phase 3 localization and make the landscape UI comfortably readable."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def set_ini_value(path: Path, section: str, key: str, value: str) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    header = f"[{section}]"
    try:
        start = lines.index(header)
    except ValueError:
        if lines and lines[-1].strip():
            lines.append("")
        lines.append(header)
        start = len(lines) - 1
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if re.match(r"^\s*\[[^\]]+\]\s*$", lines[index]):
            end = index
            break
    pattern = re.compile(rf"^\s*{re.escape(key)}\s*=.*$")
    matches = [i for i in range(start + 1, end) if pattern.match(lines[i])]
    assignment = f"{key}={value}"
    if matches:
        lines[matches[0]] = assignment
        for duplicate in reversed(matches[1:]):
            del lines[duplicate]
    else:
        lines.insert(end, assignment)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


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

    project_path = ROOT / "project.godot"
    set_ini_value(project_path, "gui", "theme/default_theme_scale", "1.35")
    print("LANDSCAPE_HUD_GLOBAL_SCALE_SET=1.35")

    hud_path = ROOT / "scripts/ui/mobile_hud.gd"
    hud_lines = hud_path.read_text(encoding="utf-8").splitlines()
    candidates = [
        index for index, line in enumerate(hud_lines)
        if 'button.add_theme_font_size_override("font_size"' in line
        and "17.0 if size.x > 90 else 16.0" in line
        and "_hud_scale" in line
    ]
    if candidates:
        for index in candidates:
            indent = hud_lines[index][:len(hud_lines[index]) - len(hud_lines[index].lstrip())]
            hud_lines[index] = (
                indent
                + 'button.add_theme_font_size_override("font_size", '
                + 'roundi((17.0 if size.x > 90 else 16.0) * _hud_scale))'
            )
        hud_path.write_text("\n".join(hud_lines).rstrip() + "\n", encoding="utf-8")
        print(f"LANDSCAPE_HUD_FONT_CALL_NORMALIZED: {len(candidates)} line(s)")
    else:
        print("LANDSCAPE_HUD_FONT_OVERRIDE_NOT_PRESENT: using global theme scale 1.35")

    player_path = ROOT / "scripts/player/player_controller.gd"
    player = player_path.read_text(encoding="utf-8")
    if re.search(r"^\s*var\s+away\s*:=", player, re.MULTILINE):
        raise SystemExit("Player knockback vector still uses unresolved static inference.")
    if not re.search(r"^\s*var\s+away\s*=", player, re.MULTILINE):
        raise SystemExit("Player knockback vector assignment is missing.")

    if "theme/default_theme_scale=1.35" not in project_path.read_text(encoding="utf-8"):
        raise SystemExit("Landscape UI scale update failed verification.")
    if "GameLocale.t(" in transformation_path.read_text(encoding="utf-8"):
        raise SystemExit("Static GameLocale reference remains in the transformation system.")
    print("PHASE3_GDSCRIPT_FOLLOWUP_OK")


if __name__ == "__main__":
    main()
