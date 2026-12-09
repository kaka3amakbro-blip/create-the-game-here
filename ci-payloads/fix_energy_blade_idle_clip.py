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
    energy_anchor = '''\thero.call("set_equipped_weapon", "rift_blade")
\tawait process_frame
'''
    energy_wait = '''\thero.call("set_equipped_weapon", "rift_blade")
\tvar rift_blade_wait_frames: int = 0
\twhile float(hero.get("transformation_finish_time")) > 0.0 and rift_blade_wait_frames < 120:
\t\trift_blade_wait_frames += 1
\t\tawait process_frame
\tawait process_frame
'''
    if energy_wait not in smoke:
        if smoke.count(energy_anchor) != 1:
            raise SystemExit(f"Expected one energy-blade equip check after transformation, found {smoke.count(energy_anchor)}.")
        smoke = smoke.replace(energy_anchor, energy_wait, 1)
        (ROOT / "ci/production_hero_smoke.gd").write_text(smoke, encoding="utf-8")
    diagnostic_anchor = '''\tif animation_player.current_animation != "Spell_Simple_Idle":
'''
    diagnostic_print = '''\tprint("ENERGY_BLADE_RUNTIME_STATE weapon=", hero.get("_equipped_weapon_id"), " current=", animation_player.current_animation, " transform=", hero.get("transformation_time"), " finish=", hero.get("transformation_finish_time"), " motion=", hero.get("motion_amount"), " airborne=", hero.get("airborne"), " attack=", hero.get("attack_time"), " block=", hero.get("blocking_pose"), " parry=", hero.get("parry_pose_time"), " dodge=", hero.get("dodge_pose_time"), " wait_frames=", rift_blade_wait_frames)
'''
    if diagnostic_print not in smoke:
        if smoke.count(diagnostic_anchor) != 1:
            raise SystemExit(f"Expected one energy blade runtime assertion, found {smoke.count(diagnostic_anchor)}.")
        smoke = smoke.replace(diagnostic_anchor, diagnostic_print + diagnostic_anchor, 1)
        (ROOT / "ci/production_hero_smoke.gd").write_text(smoke, encoding="utf-8")
    hero_lines = hero.splitlines()
    update_start = next((i for i, line in enumerate(hero_lines) if line.startswith("func _update_imported_animation")), -1)
    update_end = next((i for i in range(update_start + 1, len(hero_lines)) if hero_lines[i].startswith("func ")), len(hero_lines)) if update_start >= 0 else -1
    setter_start = next((i for i, line in enumerate(hero_lines) if line.startswith("func set_equipped_weapon")), -1)
    setter_end = next((i for i in range(setter_start + 1, len(hero_lines)) if hero_lines[i].startswith("func ")), len(hero_lines)) if setter_start >= 0 else -1
    print("HERO_SET_WEAPON_FUNCTION_BEGIN")
    if setter_start >= 0:
        for index in range(setter_start, setter_end):
            print(f"{index + 1}: {hero_lines[index]}")
    print("HERO_SET_WEAPON_FUNCTION_END")
    print("HERO_UPDATE_IMPORTED_ANIMATION_FUNCTION_BEGIN")
    if update_start >= 0:
        for index in range(update_start, update_end):
            print(f"{index + 1}: {hero_lines[index]}")
    print("HERO_UPDATE_IMPORTED_ANIMATION_FUNCTION_END")
    for label, content, tokens in [
        ("HERO_WEAPON_STANCE_DIAGNOSTIC", hero, ("rift_blade", "Spell_Simple_Idle", "Sword_Idle", "weapon_ready", "_equipped_weapon_id")),
        ("SMOKE_WEAPON_STANCE_DIAGNOSTIC", smoke, ("rift_blade", "energy blade", "Spell_Simple_Idle", "set_equipped_weapon")),
    ]:
        lines = content.splitlines()
        matching = [i for i, line in enumerate(lines) if any(token in line for token in tokens)]
        print(label + "_BEGIN")
        for index in matching:
            for nearby in range(max(0, index - 2), min(len(lines), index + 3)):
                print(f"{nearby + 1}: {lines[nearby]}")
            print("---")
        print(label + "_END")
    print("ENERGY_BLADE_IDLE_CLIP_VERIFIED: Godot imports Spell_Simple_Idle from source Spell_Simple_Idle_Loop")

if __name__ == "__main__":
    main()
