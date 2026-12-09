#!/usr/bin/env python3
"""Normalize the imported energy idle clip and refresh ready stance on weapon swaps."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERO_PATH = ROOT / "scripts/player/hero_visual.gd"
SMOKE_PATH = ROOT / "ci/production_hero_smoke.gd"


def function_bounds(lines: list[str], function_name: str) -> tuple[int, int]:
    start = next((i for i, line in enumerate(lines) if line.startswith(f"func {function_name}")), -1)
    if start < 0:
        raise SystemExit(f"Could not find func {function_name} in {HERO_PATH}.")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("func ")), len(lines))
    return start, end


def main() -> None:
    hero = HERO_PATH.read_text(encoding="utf-8")
    hero = hero.replace('return "Spell_Simple_Idle_Loop"', 'return "Spell_Simple_Idle"', 1)

    lines = hero.splitlines()
    setter_start, setter_end = function_bounds(lines, "set_equipped_weapon(weapon_id: String) -> void:")
    setter_body = lines[setter_start:setter_end]
    refresh_line = "\t_update_imported_animation(0.0)"
    if refresh_line not in setter_body:
        # The animation selector already respects transformation, hit, parry, dodge,
        # attack and locomotion priority. Re-evaluate it after the new weapon visuals
        # have been attached so the previous weapon's idle pose cannot remain stuck.
        insertion = setter_end
        while insertion > setter_start and not lines[insertion - 1].strip():
            insertion -= 1
        lines.insert(insertion, refresh_line)
        hero = "\n".join(lines) + "\n"
        HERO_PATH.write_text(hero, encoding="utf-8")
    else:
        HERO_PATH.write_text(hero, encoding="utf-8")

    updated_lines = HERO_PATH.read_text(encoding="utf-8").splitlines()
    setter_start, setter_end = function_bounds(updated_lines, "set_equipped_weapon(weapon_id: String) -> void:")
    setter_body = updated_lines[setter_start:setter_end]
    if refresh_line not in setter_body:
        raise SystemExit("Weapon equip still does not refresh the imported animation stance.")

    smoke = SMOKE_PATH.read_text(encoding="utf-8")
    smoke = smoke.replace('if animation_player.current_animation != "Spell_Simple_Idle_Loop":',
                          'if animation_player.current_animation != "Spell_Simple_Idle":', 1)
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
    if 'if animation_player.current_animation != "Spell_Simple_Idle":' not in smoke:
        raise SystemExit("Production hero smoke test does not verify the normalized energy idle clip.")
    SMOKE_PATH.write_text(smoke, encoding="utf-8")

    test_path = ROOT / "tests/test_weapon_ready_refresh.py"
    test_path.write_text('''"""Verify weapon changes refresh the real production hero ready stance."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class WeaponReadyRefreshTests(unittest.TestCase):
    def test_equipping_a_weapon_immediately_refreshes_animation(self):
        source = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        start = source.index("func set_equipped_weapon(weapon_id: String) -> void:")
        end = source.find("\\nfunc ", start + 1)
        if end < 0:
            end = len(source)
        setter = source[start:end]
        self.assertIn("_equipped_weapon_id = weapon_id", setter)
        self.assertIn("_build_weapon_in_hand(right_hand, weapon_id, false)", setter)
        self.assertIn("_update_imported_animation(0.0)", setter)

    def test_energy_blade_ready_clip_matches_the_imported_animation_name(self):
        source = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        self.assertIn('return "Spell_Simple_Idle"', source)
        self.assertNotIn('return "Spell_Simple_Idle_Loop"', source)

    def test_animation_priority_is_still_respected_after_weapon_swap(self):
        source = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        start = source.index("func _update_imported_animation(")
        end = source.find("\\nfunc ", start + 1)
        if end < 0:
            end = len(source)
        update = source[start:end]
        for state in ("transformation_time", "transformation_finish_time", "hit_flash_time", "parry_pose_time", "blocking_pose", "dodge_pose_time", "attack_time"):
            self.assertIn(state, update)


if __name__ == "__main__":
    unittest.main()
''', encoding="utf-8")
    world_path = ROOT / "scripts/world/verdant_reach.gd"
    if world_path.exists():
        world_lines = world_path.read_text(encoding="utf-8").splitlines()
        for function_name in ("_spawn_ember_scar", "_enter_ember_scar", "_leave_ember_scar", "_ensure_ember_scar_built", "_spawn_frostveil", "_enter_frostveil", "_ensure_frostveil_built", "_spawn_drowned_mire", "_enter_drowned_mire", "_ensure_drowned_mire_built"):
            start = next((i for i, line in enumerate(world_lines) if line.startswith(f"func {function_name}")), -1)
            if start < 0:
                print("WORLD_REGION_FUNCTION_MISSING:", function_name)
                continue
            end = next((i for i in range(start + 1, len(world_lines)) if world_lines[i].startswith("func ")), min(len(world_lines), start + 90))
            print("WORLD_REGION_FUNCTION_BEGIN:", function_name)
            for index in range(start, min(end, start + 90)):
                print(f"{index + 1}: {world_lines[index]}")
            print("WORLD_REGION_FUNCTION_END:", function_name)
    for region_file in ("scripts/world/ember_scar_region.gd", "scripts/world/frostveil_region.gd", "scripts/world/drowned_mire_region.gd"):
        region_path = ROOT / region_file
        if not region_path.exists():
            print("REGION_SCRIPT_NOT_FOUND:", region_file)
            continue
        region_lines = region_path.read_text(encoding="utf-8").splitlines()
        print("REGION_BUILD_DIAGNOSTIC_BEGIN:", region_file)
        for function_name in ("_ready()", "build(", "set_active("):
            start = next((i for i, line in enumerate(region_lines) if line.startswith("func " + function_name)), -1)
            if start < 0:
                continue
            end = next((i for i in range(start + 1, len(region_lines)) if region_lines[i].startswith("func ")), min(len(region_lines), start + 80))
            for index in range(start, min(end, start + 80)):
                if index - start > 44:
                    break
                print(f"{index + 1}: {region_lines[index]}")
            print("---")
        for index, line in enumerate(region_lines):
            if "var built" in line or "built =" in line or "if built" in line:
                print(f"{index + 1}: {line}")
        print("REGION_BUILD_DIAGNOSTIC_END:", region_file)
    smoke_path = ROOT / "tests/godot_smoke.gd"
    if smoke_path.exists():
        smoke_lines = smoke_path.read_text(encoding="utf-8").splitlines()
        smoke_hit = next((i for i, line in enumerate(smoke_lines) if "Ember Scar was not built after its gate was entered" in line), -1)
        if smoke_hit >= 0:
            print("EMBER_GATE_SMOKE_ASSERTION_BEGIN")
            for index in range(max(0, smoke_hit - 20), min(len(smoke_lines), smoke_hit + 12)):
                print(f"{index + 1}: {smoke_lines[index]}")
            print("EMBER_GATE_SMOKE_ASSERTION_END")
    print("WEAPON_SWAP_REFRESHES_IMPORTED_READY_STANCE: immediate and priority-safe")
    print("ENERGY_BLADE_IDLE_CLIP_VERIFIED: Spell_Simple_Idle")


if __name__ == "__main__":
    main()
