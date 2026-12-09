#!/usr/bin/env python3
"""Make the core-feel hero-facing patch resilient to earlier CI source formatting."""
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
    function_start = source.find("def patch_hero_visual() -> None:")
    function_end = source.find("\ndef ", function_start + 1)
    if function_start < 0 or function_end < 0:
        raise SystemExit("Could not locate the core hero visual patch function.")
    section = source[function_start:function_end]
    pattern = re.compile(
        r"    source = replace_once\(\s*source,\s*.*?\s*"
        r'"production hero forward-axis correction",\s*\)\s*',
        re.DOTALL,
    )
    replacement = '''    # Apply the facing correction immediately after the imported model is named;
    # do not depend on neighboring lines inserted or formatted by earlier CI patches.
    if "imported_hero.rotation.y = PI" not in source:
        imported_hero_name_line = '\\timported_hero.name = "ImportedHero"\\n'
        name_line_count = source.count(imported_hero_name_line)
        if name_line_count != 1:
            raise SystemExit(f"Expected one ImportedHero naming line for forward-axis correction, found {name_line_count}.")
        source = source.replace(
            imported_hero_name_line,
            imported_hero_name_line
            + '\\t# Night Striker is authored facing local +Z; the controller and camera use -Z as forward.\\n'
            + '\\timported_hero.rotation.y = PI\\n',
            1,
        )
'''
    updated, count = pattern.subn(replacement, section, count=1)
    if count != 1:
        raise SystemExit("Could not locate the brittle hero forward-axis patch block.")
    PATCH.write_text(source[:function_start] + updated + source[function_end:], encoding="utf-8")
    print("CORE_HERO_FORWARD_ANCHOR_NORMALIZED")

if __name__ == "__main__":
    main()
