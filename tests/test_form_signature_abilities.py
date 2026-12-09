"""Source and runtime regression coverage for the four transformation signature abilities."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = ROOT / "scripts/player/player_controller.gd"
HUD = ROOT / "scripts/ui/mobile_hud.gd"
WORLD = ROOT / "scripts/world/verdant_reach.gd"
LOCALE = ROOT / "scripts/systems/game_locale.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"


class FormSignatureAbilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.player = PLAYER.read_text(encoding="utf-8")
        cls.hud = HUD.read_text(encoding="utf-8")
        cls.world = WORLD.read_text(encoding="utf-8")
        cls.locale = LOCALE.read_text(encoding="utf-8")
        cls.smoke = SMOKE.read_text(encoding="utf-8")

    def test_each_transformation_routes_to_a_distinct_attack_mechanic(self):
        for method in ("_cast_rift_burst", "_cast_earthbreaker", "_cast_astral_spear", "_cast_void_impact"):
            self.assertIn(f"func {method}() -> void:", self.player)
        self.assertIn('1: _cast_rift_burst()', self.player)
        self.assertIn('2: _cast_earthbreaker()', self.player)
        self.assertIn('3: _cast_astral_spear()', self.player)
        self.assertIn('4: _cast_void_impact()', self.player)

    def test_abilities_have_different_geometry_damage_and_timing(self):
        self.assertIn("_collect_signature_targets(center, 5.95, 32)", self.player)
        self.assertIn("[2.4, 4.65, 6.9]", self.player)
        self.assertIn("_collect_signature_targets(origin + direction * distance, 1.82, 24)", self.player)
        self.assertIn("[2.4, 5.2, 8.0, 10.8, 13.6, 16.4]", self.player)
        self.assertIn("_collect_signature_targets(origin + direction * distance, 0.92, 24)", self.player)
        self.assertIn('get_tree().get_nodes_in_group("enemies")', self.player)
        self.assertIn('find_child("CollisionShape3D", true, false)', self.player)
        self.assertIn("effective_radius_squared", self.player)
        self.assertIn("create_timer(0.66, true, false, true)", self.player)
        self.assertIn("func _spawn_void_detonation_flash(center: Vector3)", self.player)
        self.assertIn("_spawn_void_detonation_flash(impact_center)", self.player)
        self.assertIn("_collect_signature_targets(impact_center, 7.0, 48)", self.player)
        for damage in ("51.0", "68.0", "84.0", "118.0"):
            self.assertIn(damage, self.player)

    def test_signature_ability_cost_and_cooldown_scale_by_form(self):
        self.assertIn("[25.0, 30.0, 34.0, 40.0]", self.player)
        self.assertIn("[3.8, 5.2, 6.4, 8.0]", self.player)
        self.assertIn('feedback_requested.emit(_locale_text("form_ability_used_" + str(form)))', self.player)

    def test_mobile_button_displays_active_form_ability_name(self):
        self.assertIn('func update_special_ability(active_form: int) -> void:', self.hud)
        self.assertIn('find_child("Secondary_Special"', self.hud)
        self.assertIn('hud.update_special_ability(active_form)', self.world)
        for key in ("form_ability_1", "form_ability_2", "form_ability_3", "form_ability_4"):
            self.assertIn(f'"{key}"', self.locale)

    def test_godot_smoke_exercises_real_enemy_damage_for_all_four_abilities(self):
        self.assertIn("FORM_SIGNATURE_ABILITIES_SMOKE_OK", self.smoke)
        self.assertIn("player.transformation_cinematic = false", self.smoke)
        self.assertIn("player.rift_power.remaining_duration = 30.0", self.smoke)
        self.assertIn("player.recovering_from_defeat = false", self.smoke)
        self.assertIn('for ability_form: int in range(1, 5)', self.smoke)
        self.assertIn('await physics_frame', self.smoke)
        self.assertIn('var signature_target := stalker_scene.instantiate() as RiftStalker', self.smoke)
        self.assertIn('var probe_targets: Array = player._collect_signature_targets', self.smoke)
        self.assertIn('signature_target.add_to_group("enemies")', self.smoke)
        self.assertIn('var probe_center: Vector3 = signature_target.global_position + Vector3.UP * 0.9', self.smoke)
        self.assertIn('probe_targets.has(signature_target)', self.smoke)
        self.assertIn('player.call("_rift_burst")', self.smoke)
        self.assertIn("signature_target.health >= health_before_signature", self.smoke)
        self.assertIn('await create_timer(0.78, true).timeout', self.smoke)


if __name__ == "__main__":
    unittest.main()
