"""Regression tests for readable enemy attack warning telegraphs."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class EnemyTelegraphTests(unittest.TestCase):
    def test_melee_enemy_has_visible_range_warning_during_windup(self):
        source = (ROOT / "scripts/world/rift_stalker.gd").read_text(encoding="utf-8")
        self.assertIn('attack_telegraph.name = "MeleeWarningRing"', source)
        self.assertIn("attack_telegraph.visible = true", source)
        self.assertIn("attack_telegraph.visible = false", source)
        self.assertIn("attack_windup = 0.34", source)

    def test_melee_warning_is_cancelled_by_a_heavy_stagger(self):
        source = (ROOT / "scripts/world/rift_stalker.gd").read_text(encoding="utf-8")
        self.assertIn("stagger_time = 0.42", source)
        self.assertIn("attack_windup = 0.0", source)
        self.assertIn("attack_telegraph.visible = false", source)

    def test_archer_marks_a_fixed_impact_position_before_firing(self):
        source = (ROOT / "scripts/world/thorn_archer.gd").read_text(encoding="utf-8")
        self.assertIn('attack_telegraph.name = "ArcherImpactTelegraph"', source)
        self.assertIn("telegraph_target_position = target.global_position", source)
        self.assertIn("attack_telegraph.global_position = telegraph_target_position", source)
        self.assertIn("_shoot_bolt(telegraph_target_position + Vector3.UP * 0.95)", source)

    def test_archer_warning_is_hidden_on_fire_stagger_or_lost_target(self):
        source = (ROOT / "scripts/world/thorn_archer.gd").read_text(encoding="utf-8")
        self.assertGreaterEqual(source.count("attack_telegraph.visible = false"), 3)
        self.assertIn("attack_telegraph.visible = true", source)
        self.assertIn("attack_windup = 0.0", source)

    def test_godot_smoke_test_exercises_both_telegraph_types(self):
        source = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        for marker in (
            "ENEMY_TELEGRAPH_SMOKE_OK",
            "MeleeWarningRing",
            "ArcherImpactTelegraph",
            "telegraph_stalker.attack_windup <= 0.0",
            "telegraph_archer.telegraph_target_position",
            "player.global_position += Vector3(2.0, 0.0, 0.0)",
        ):
            self.assertIn(marker, source)


if __name__ == "__main__":
    unittest.main()
