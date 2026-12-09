"""Regression tests for weapon categories, equipment upgrades and armor effects."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class EquipmentWeaponTests(unittest.TestCase):
    def test_six_weapons_have_distinct_profiles(self):
        source = (ROOT / "scripts/systems/player_progression.gd").read_text(encoding="utf-8")
        for weapon in ("single_sword", "dual_blades", "greatsword", "spear", "bow", "rift_blade"):
            self.assertIn(f'"{weapon}"', source)
        self.assertIn('"style": "ranged"', source)
        self.assertIn('"combo_steps": 4', source)
        self.assertIn('"reach": 0.78', source)

    def test_weapons_can_be_unlocked_equipped_upgraded_and_saved(self):
        source = (ROOT / "scripts/systems/player_progression.gd").read_text(encoding="utf-8")
        for method in ("unlock_weapon", "equip_weapon", "upgrade_weapon", "get_weapon_profile"):
            self.assertIn(f"func {method}(", source)
        self.assertIn('"unlocked_weapons": unlocked_weapons.duplicate(true)', source)
        self.assertIn('"equipped_weapon": equipped_weapon', source)
        self.assertIn('"weapon_levels": weapon_levels.duplicate(true)', source)

    def test_three_armor_sets_change_defence_and_character_stats(self):
        progression = (ROOT / "scripts/systems/player_progression.gd").read_text(encoding="utf-8")
        player = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn('"trail_leather": {"damage_reduction": 0.0', progression)
        for armor in ("trail_leather", "groveguard", "rift_plate"):
            self.assertIn(f'"{armor}"', progression)
        self.assertIn("func get_armor_profile() -> Dictionary:", progression)
        self.assertIn('armor_profile.get("damage_reduction", 0.0)', player)
        self.assertIn('armor_profile.get("max_health", 0)', player)
        self.assertIn('armor_profile.get("max_stamina", 0)', player)

    def test_bow_uses_real_raycast_not_melee_sphere(self):
        player = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn('str(weapon_profile.get("style", "melee")) == "ranged"', player)
        self.assertIn("func _perform_bow_attack(", player)
        self.assertIn("PhysicsRayQueryParameters3D.create(shot_origin, shot_end)", player)
        self.assertIn("intersect_ray(query)", player)

    def test_hero_visual_changes_weapon_and_armor_models(self):
        visual = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        self.assertIn("func set_equipped_weapon(weapon_id: String) -> void:", visual)
        self.assertIn("func set_equipped_armor(armor_id: String) -> void:", visual)
        self.assertIn("Weapon_" , visual)
        self.assertIn('"groveguard"', visual)
        self.assertIn('"rift_plate"', visual)

    def test_mobile_hud_has_weapon_and_armor_unlock_and_upgrade_controls(self):
        hud = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        self.assertIn('equipment_panel.name = "EquipmentPanel"', hud)
        self.assertIn('action_button.name = "WeaponAction_" + weapon_id', hud)
        self.assertIn('upgrade_button.name = "WeaponUpgrade_" + weapon_id', hud)
        self.assertIn('action_button.name = "ArmorAction_" + armor_id', hud)
        self.assertIn("func update_equipment(state: Dictionary) -> void:", hud)
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        self.assertIn('hud.find_child("WeaponAction_bow", true, false) as Button', smoke)

    def test_godot_smoke_checks_gear_upgrades_bow_and_save_restore(self):
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        for marker in (
            "EQUIPMENT_SMOKE_OK",
            'unlock_weapon("greatsword")',
            'upgrade_weapon("greatsword")',
            'str(player.progression.get_weapon_profile().get("style", "")) != "ranged"',
            "player._attack(false)",
            'unlock_armor("groveguard")',
            "equipment_restore.restore(equipment_snapshot)",
            'get_node_or_null("HUDRoot/EquipmentPanel")',
        ):
            self.assertIn(marker, smoke)


if __name__ == "__main__":
    unittest.main()
