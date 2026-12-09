#!/usr/bin/env python3
"""Use the exact imported Quaternius energy idle clip name (43-clip library)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    source = path.read_text(encoding="utf-8")
    if new in source:
        return
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one {label} anchor in {path.relative_to(ROOT)}, found {count}.")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

def main() -> None:
    replace_once(
        ROOT / "scripts/player/hero_visual.gd",
        'return "Spell_Simple_Idle"',
        'return "Spell_Simple_Idle_Loop"',
        "energy blade ready animation",
    )
    replace_once(
        ROOT / "ci/production_hero_smoke.gd",
        'if animation_player.current_animation != "Spell_Simple_Idle":',
        'if animation_player.current_animation != "Spell_Simple_Idle_Loop":',
        "energy blade smoke assertion",
    )
    test_path = ROOT / "tests/test_core_feel_overhaul.py"
    if test_path.exists():
        source = test_path.read_text(encoding="utf-8")
        source = source.replace('return "Spell_Simple_Idle"', 'return "Spell_Simple_Idle_Loop"')
        test_path.write_text(source, encoding="utf-8")
    print("ENERGY_BLADE_IDLE_CLIP_MATCHES_IMPORTED_LIBRARY: Spell_Simple_Idle_Loop")

if __name__ == "__main__":
    main()
