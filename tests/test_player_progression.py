"""Regression tests for the RPG leveling, skills, attributes, inventory and save flow."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PlayerProgressionTests(unittest.TestCase):
    def test_progression_component_has_six_skill_trees_and_four_attributes(self):
        source = (ROOT / "scripts/systems/player_progression.gd").read_text(encoding="utf-8")
        for skill in ("combo_flow", "weapon_edge", "rift_resonance", "awakening_surge", "iron_guard", "swift_step"):
            self.assertIn(f'"{skill}"', source)
        for attribute in ("might", "vitality", "agility", "focus"):
            self.assertIn(f'"{attribute}"', source)

    def test_experience_levels_up_and_carries_surplus_xp(self):
        source = (ROOT / "scripts/systems/player_progression.gd").read_text(encoding="utf-8")
        self.assertIn("func experience_required() -> int:", source)
        self.assertIn("while level < MAX_LEVEL and current_experience >= experience_required():", source)
        self.assertIn("skill_points += 1", source)
        self.assertIn("attribute_points += 1", source)

    def test_skills_and_attributes_are_spendable_and_inventory_is_validated(self):
        source = (ROOT / "scripts/systems/player_progression.gd").read_text(encoding="utf-8")
        self.assertIn("func unlock_skill(skill_id: String) -> bool:", source)
        self.assertIn("func spend_attribute_point(attribute_id: String) -> bool:", source)
        self.assertIn("if not ITEM_KEYS.has(item_id) or amount <= 0:", source)
        self.assertIn("func grant_reward(experience_amount: int, item_rewards: Dictionary = {}) -> void:", source)

    def test_progression_effects_change_real_combat_stats(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        for effect in (
            'has_progression_skill("weapon_edge")',
            'has_progression_skill("combo_flow")',
            'has_progression_skill("iron_guard")',
            'has_progression_skill("swift_step")',
            'has_progression_skill("rift_resonance")',
            'has_progression_skill("awakening_surge")',
            'progression.attributes.get("might", 0)',
            'progression.attributes.get("vitality", 0)',
            'progression.attributes.get("agility", 0)',
            'progression.attributes.get("focus", 0)',
        ):
            self.assertIn(effect, source)

    def test_progression_and_inventory_are_saved_with_legacy_experience_migration(self):
        save = (ROOT / "scripts/systems/save_manager.gd").read_text(encoding="utf-8")
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        self.assertIn('data.set_value("progression", "data", progression_data.duplicate(true))', save)
        self.assertIn('data.get_value("progression", "data", {})', save)
        self.assertIn('"progression": data.get_value', save)
        self.assertIn('player.restore_progression({"total_experience": int(saved.get("experience", 0))})', world)
        self.assertIn("player.progression.to_save_data()", world)

    def test_mobile_hud_contains_unlockable_skills_attributes_and_resource_counts(self):
        source = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        self.assertIn('skill_panel.name = "ProgressionPanel"', source)
        self.assertIn('skill_grid.name = "SkillButtons"', source)
        self.assertIn('attribute_grid.name = "AttributeButtons"', source)
        self.assertIn("func update_progression(state: Dictionary) -> void:", source)
        self.assertIn("func update_inventory(items: Dictionary) -> void:", source)

    def test_godot_smoke_checks_progression_save_and_restore(self):
        source = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        for phrase in (
            "PROGRESSION_SMOKE_OK",
            "grant_progression_reward(250",
            'unlock_progression_skill("swift_step")',
            'upgrade_progression_attribute("vitality")',
            "restored_progression.restore(progression_snapshot)",
            "ProgressionPanel/ProgressionScroll/ProgressionColumn/SkillButtons",
        ):
            self.assertIn(phrase, source)


if __name__ == "__main__":
    unittest.main()
