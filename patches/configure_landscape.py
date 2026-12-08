#!/usr/bin/env python3
"""Apply the Android landscape/fullscreen and readable UI baseline idempotently."""
from __future__ import annotations

import re
from pathlib import Path


def set_section_values(path: Path, section: str, values: dict[str, str]) -> None:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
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

    section_lines = lines[start + 1:end]
    for key, value in values.items():
        key_pattern = re.compile(rf"^(\s*){re.escape(key)}\s*=.*$")
        matches = [i for i, line in enumerate(section_lines) if key_pattern.match(line)]
        if matches:
            first = matches[0]
            section_lines[first] = f"{key}={value}"
            for duplicate in reversed(matches[1:]):
                del section_lines[duplicate]
        else:
            section_lines.append(f"{key}={value}")

    lines[start + 1:end] = section_lines
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def android_option_sections(text: str) -> list[str]:
    lines = text.splitlines()
    sections: list[str] = []
    for index, line in enumerate(lines):
        match = re.fullmatch(r"\[preset\.(\d+)\]", line.strip())
        if not match:
            continue
        preset_number = match.group(1)
        end = len(lines)
        for next_index in range(index + 1, len(lines)):
            if re.match(r"^\s*\[[^\]]+\]\s*$", lines[next_index]):
                end = next_index
                break
        if any(re.fullmatch(r'\s*platform\s*=\s*"Android"\s*', x) for x in lines[index + 1:end]):
            sections.append(f"preset.{preset_number}.options")
    return sections


def main() -> None:
    project = Path("project.godot")
    presets = Path("export_presets.cfg")
    if not project.is_file() or not presets.is_file():
        raise SystemExit("Landscape setup requires project.godot and export_presets.cfg.")

    set_section_values(project, "display", {
        "window/handheld/orientation": "0",
        "window/size/viewport_width": "1280",
        "window/size/viewport_height": "720",
        "window/stretch/mode": '"canvas_items"',
        "window/stretch/aspect": '"expand"',
    })
    set_section_values(project, "gui", {
        "theme/default_theme_scale": "1.2",
    })

    preset_text = presets.read_text(encoding="utf-8")
    sections = android_option_sections(preset_text)
    if not sections:
        raise SystemExit("No Android export preset was found; refusing to create a portrait APK.")
    for section in sections:
        set_section_values(presets, section, {
            "screen/orientation": "0",
            "screen/immersive_mode": "true",
            "screen/support_small": "true",
            "screen/support_normal": "true",
            "screen/support_large": "true",
            "screen/support_xlarge": "true",
        })

    project_text = project.read_text(encoding="utf-8")
    preset_text = presets.read_text(encoding="utf-8")
    required_project = (
        "window/handheld/orientation=0",
        "window/size/viewport_width=1280",
        "window/size/viewport_height=720",
        'window/stretch/mode="canvas_items"',
        'window/stretch/aspect="expand"',
        "theme/default_theme_scale=1.2",
    )
    required_preset = ("screen/orientation=0", "screen/immersive_mode=true")
    if not all(item in project_text for item in required_project):
        raise SystemExit("Landscape project settings failed post-write verification.")
    if not all(item in preset_text for item in required_preset):
        raise SystemExit("Landscape Android export settings failed post-write verification.")

    print("LANDSCAPE_CONFIG_OK: 1280x720, locked landscape, expand/canvas UI, theme scale 1.2, Android immersive fullscreen.")


if __name__ == "__main__":
    main()
