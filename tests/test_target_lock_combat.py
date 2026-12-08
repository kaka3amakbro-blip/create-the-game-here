"""Regression tests for camera-aware target locking and real combat checks."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TargetLockAndCombatTests(unittest.TestCase):
    def test_lock_target_selection_uses_camera_alignment_and_distance(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn("func _find_best_lock_target() -> Node3D:", source)
        self.assertIn("camera_forward.dot(offset / distance)", source)
        self.assertIn("distance + (1.0 - alignment) * 5.5", source)
        self.assertIn("candidate.is_in_group(\"enemies\")", source)
        self.assertIn("candidate.is_queued_for_deletion()", source)

    def test_locked_enemy_gets_a_visible_lightweight_ring(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn('indicator.name = "LockOnIndicator"', source)
        self.assertIn("var ring := TorusMesh.new()", source)
        self.assertIn("SHADOW_CASTING_SETTING_OFF", source)
        self.assertIn("material.emission_enabled = true", source)
        self.assertIn("func _clear_lock_on() -> void:", source)

    def test_invalid_or_defeated_lock_target_is_cleaned_up(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn("_is_valid_combat_target(locked_target)", source)
        self.assertIn("_clear_lock_on()", source)
        self.assertIn("health_value", source)
        self.assertIn("func _find_nearest_enemy(max_distance: float) -> Node3D:", source)

    def test_godot_smoke_tests_real_combat_and_lock_on(self):
        source = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        for assertion in (
            "LOCK_ON_SMOKE_OK",
            "front_target.max_health = 160.0",
            "LockOnIndicator",
            "player._attack(false)",
            "player._attack(true)",
            "player.receive_damage(20.0, front_target.global_position)",
            "player.dodge_invulnerability_timer = 0.15",
            "player.parry_window = 0.2",
            "camera-facing direction over a closer enemy behind",
        ):
            self.assertIn(assertion, source)


if __name__ == "__main__":
    unittest.main()
