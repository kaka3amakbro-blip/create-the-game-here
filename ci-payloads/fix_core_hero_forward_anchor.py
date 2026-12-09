#!/usr/bin/env python3
"""Normalize the forward-axis edit in the generated core gameplay patch."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches/core_feel_overhaul.py"


def main() -> None:
    source = PATCH.read_text(encoding="utf-8")
    marker = 'if "imported_hero.rotation.y = PI" not in source:'
    if marker in source:
        print("CORE_HERO_FORWARD_ANCHOR_ALREADY_ROBUST")
        return
    start = source.find("def patch_hero_visual() -> None:")
    end = source.find("\ndef ", start + 1)
    if start < 0 or end < 0:
        raise SystemExit("Could not locate the core hero visual patch function.")
    section = source[start:end]
    pattern = re.compile(
        r"    source = replace_once\(\s*source,\s*.*?\s*"
        r'"production hero forward-axis correction",\s*\)',
        re.DOTALL,
    )
    lines = [
        "    # Apply the facing correction after the imported model is named.",
        '    if "imported_hero.rotation.y = PI" not in source:',
        "        imported_hero_name_line = " + repr('\timported_hero.name = "ImportedHero"\n'),
        "        name_line_count = source.count(imported_hero_name_line)",
        "        if name_line_count != 1:",
        "            print('CORE_HERO_SOURCE_DIAGNOSTIC_BEGIN')",
        "            for candidate_line in source.splitlines():",
        "                if any(token in candidate_line.lower() for token in ('imported_hero', 'importedhero', 'night-striker', 'night_striker', 'hero_model', 'hero_scene')):",
        "                    print(candidate_line)",
        "            print('CORE_HERO_SOURCE_DIAGNOSTIC_END')",
        '            raise SystemExit(f"Expected one ImportedHero naming line for forward-axis correction, found {name_line_count}; inspect source diagnostic.")',
        "        source = source.replace(",
        "            imported_hero_name_line,",
        "            imported_hero_name_line + " + repr('\t# Night Striker is authored facing local +Z; the controller and camera use -Z as forward.\n\timported_hero.rotation.y = PI\n') + ",",
        "            1,",
        "        )",
    ]
    replacement = "\n".join(lines) + "\n"
    updated, count = pattern.subn(lambda _: replacement, section, count=1)
    if count != 1:
        raise SystemExit("Could not locate the brittle hero forward-axis patch block.")
    PATCH.write_text(source[:start] + updated + source[end:], encoding="utf-8")
    compile(PATCH.read_text(encoding="utf-8"), str(PATCH), "exec")
    print("CORE_HERO_FORWARD_ANCHOR_NORMALIZED_AND_COMPILED")


if __name__ == "__main__":
    main()
