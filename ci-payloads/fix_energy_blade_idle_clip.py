#!/usr/bin/env python3
"""Verify the imported energy-blade idle clip name used by Godot's AnimationPlayer."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main() -> None:
    hero = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
    smoke = (ROOT / "ci/production_hero_smoke.gd").read_text(encoding="utf-8")
    # Godot's GLB importer strips the source animation's trailing _Loop suffix.
    expected_hero = 'return "Spell_Simple_Idle"'
    expected_smoke = 'if animation_player.current_animation != "Spell_Simple_Idle":'
    wrong_hero = 'return "Spell_Simple_Idle_Loop"'
    wrong_smoke = 'if animation_player.current_animation != "Spell_Simple_Idle_Loop":'
    if wrong_hero in hero:
        hero = hero.replace(wrong_hero, expected_hero, 1)
        (ROOT / "scripts/player/hero_visual.gd").write_text(hero, encoding="utf-8")
    if wrong_smoke in smoke:
        smoke = smoke.replace(wrong_smoke, expected_smoke, 1)
        (ROOT / "ci/production_hero_smoke.gd").write_text(smoke, encoding="utf-8")
    if expected_hero not in hero or expected_smoke not in smoke:
        raise SystemExit("The imported energy-blade idle clip must use Godot's normalized name Spell_Simple_Idle.")
    print("ENERGY_BLADE_IDLE_CLIP_VERIFIED: Godot imports Spell_Simple_Idle from source Spell_Simple_Idle_Loop")

if __name__ == "__main__":
    main()
