#!/usr/bin/env python3
"""Repair the locale singleton registration and an untyped vector local."""
from pathlib import Path
import re


def set_section_value(path: Path, section: str, key: str, value: str) -> None:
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
    assignment = f'{key}={value}'
    if matches:
        lines[matches[0]] = assignment
        for duplicate in reversed(matches[1:]):
            del lines[duplicate]
    else:
        lines.insert(end, assignment)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def main() -> None:
    project = Path("project.godot")
    locale = Path("scripts/systems/game_locale.gd")
    player = Path("scripts/player/player_controller.gd")
    if not project.is_file() or not locale.is_file() or not player.is_file():
        raise SystemExit("Required project, GameLocale, or PlayerController source is missing.")

    locale_text = locale.read_text(encoding="utf-8")
    project_text = project.read_text(encoding="utf-8")
    has_global_class = re.search(r"^\s*class_name\s+GameLocale\b", locale_text, re.MULTILINE)
    autoload_assignment = 'GameLocale="*res://scripts/systems/game_locale.gd"'
    if has_global_class:
        print("GAME_LOCALE_GLOBAL_CLASS_PRESENT")
    elif autoload_assignment not in project_text:
        set_section_value(project, "autoload", "GameLocale", '"*res://scripts/systems/game_locale.gd"')
        print("GAME_LOCALE_AUTOLOAD_REGISTERED")
    else:
        print("GAME_LOCALE_AUTOLOAD_ALREADY_REGISTERED")

    source = player.read_text(encoding="utf-8")
    pattern = re.compile(r"^(\s*var\s+away)\s*:=\s*(.+)$", re.MULTILINE)
    updated, count = pattern.subn(r"\1 = \2", source)
    if count:
        player.write_text(updated, encoding="utf-8")
        print("PLAYER_AWAY_VARIANT_INFERENCE_FIXED")
    elif re.search(r"^\s*var\s+away\s*=", source, re.MULTILINE):
        print("PLAYER_AWAY_VARIANT_FIX_ALREADY_PRESENT")
    else:
        raise SystemExit("Expected PlayerController away declaration was not found.")

    locale_check = locale.read_text(encoding="utf-8")
    project_check = project.read_text(encoding="utf-8")
    if not re.search(r"^\s*class_name\s+GameLocale\b", locale_check, re.MULTILINE):
        if autoload_assignment not in project_check:
            raise SystemExit("GameLocale autoload registration failed verification.")
    player_check = player.read_text(encoding="utf-8")
    if re.search(r"^\s*var\s+away\s*:=", player_check, re.MULTILINE):
        raise SystemExit("PlayerController away variable still requires static inference.")

    print("LOCALE_AND_PLAYER_TYPE_FIX_OK")


if __name__ == "__main__":
    main()
