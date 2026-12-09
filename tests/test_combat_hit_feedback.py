"""Regression tests for readable combat impact effects on mobile."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CombatHitFeedbackTests(unittest.TestCase):
    def test_light_and_heavy_melee_hits_spawn_short_lived_sparks_and_ring(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn("func _spawn_combat_hit_feedback(target: Node3D, direction: Vector3, heavy: bool)", source)
        self.assertIn('sparks.name = "CombatImpactSparks"', source)
        self.assertIn("sparks.amount = 18 if heavy else 12", source)
        self.assertIn('ring.name = "CombatImpactRing"', source)
        self.assertIn('ring_tween.chain().tween_callback(ring.queue_free)', source)
        self.assertIn('get_tree().get_nodes_in_group("combat_impact_feedback").size() >= 6', source)
        self.assertIn('effect_parent = get_parent()', source)
        self.assertIn("_spawn_combat_hit_feedback(target as Node3D, attack_direction, heavy)", source)

    def test_bow_and_rift_burst_use_the_same_impact_feedback(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn("_spawn_combat_hit_feedback(target as Node3D, attack_direction, false)", source)
        self.assertIn("_spawn_combat_hit_feedback(target as Node3D, burst_direction, true)", source)

    def test_godot_smoke_test_requires_both_impact_effect_nodes(self):
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        self.assertIn('find_child("CombatImpactSparks", true, false)', smoke)
        self.assertIn('find_child("CombatImpactRing", true, false)', smoke)
        self.assertIn("COMBAT_IMPACT_VFX_SMOKE_OK", smoke)


if __name__ == "__main__":
    unittest.main()
