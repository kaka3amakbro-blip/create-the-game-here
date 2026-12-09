"""Regression tests for floating damage labels in the world and spark-cap scope."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CombatFeedbackVisibilityTests(unittest.TestCase):
    def test_damage_label_is_attached_to_the_hit_target(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        start = source.index("func _spawn_combat_hit_feedback(")
        end = source.find("\nfunc ", start + 1)
        helper = source[start:end]
        self.assertIn('damage_number.name = "CombatDamageNumber"', helper)
        self.assertIn("target.add_child(damage_number)", helper)
        self.assertNotIn("effect_parent.add_child(damage_number)", helper)

    def test_spark_pool_limit_does_not_return_before_other_feedback(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        start = source.index("func _spawn_combat_hit_feedback(")
        end = source.find("\nfunc ", start + 1)
        helper = source[start:end]
        self.assertIn("var allow_impact_sparks", helper)
        self.assertEqual(helper.count("if allow_impact_sparks:"), 1)
        self.assertIn('ring.name = "CombatImpactRing"', helper)
        self.assertIn('damage_number.name = "CombatDamageNumber"', helper)
        self.assertIn("_play_combat_sound", helper)

    def test_smoke_test_reports_audio_and_damage_visibility_separately(self):
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        self.assertIn("COMBAT_AUDIO_DIAGNOSTIC", smoke)
        self.assertIn("damage_label_values", smoke)
        self.assertIn("seven sounds and four concurrent voices", smoke)


if __name__ == "__main__":
    unittest.main()
