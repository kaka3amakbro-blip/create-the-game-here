"""Regression tests proving the VFX cap does not suppress feedback channels."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CombatFeedbackPoolTests(unittest.TestCase):
    def test_pool_limit_only_gates_sparks(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        start = source.index("func _spawn_combat_hit_feedback(")
        end = source.find("\nfunc ", start + 1)
        helper = source[start:end]
        self.assertIn("var allow_impact_sparks", helper)
        self.assertIn("if allow_impact_sparks:", helper)
        self.assertNotIn('get_tree().get_nodes_in_group("combat_impact_feedback").size() >= 6:\n\t\treturn', helper)
        self.assertIn('damage_number.name = "CombatDamageNumber"', helper)
        self.assertIn('_play_combat_sound("heavy_impact" if heavy else "impact"', helper)
        self.assertIn("_apply_combat_camera_shake", helper)


if __name__ == "__main__":
    unittest.main()
