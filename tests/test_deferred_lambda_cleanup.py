"""Regression tests for safe deferred Godot callbacks during scene teardown."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
PLAYER = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")

class DeferredLambdaCleanupTests(unittest.TestCase):
    def test_hud_message_timer_uses_an_owner_bound_callable(self):
        self.assertIn('timer.timeout.connect(Callable(self, "_clear_message_if_matches").bind(value))', HUD)
        self.assertIn("func _clear_message_if_matches(expected_text: String) -> void:", HUD)
        self.assertNotIn('timer.timeout.connect(func() -> void:', HUD)

    def test_combat_particle_timer_uses_an_owner_bound_callable(self):
        self.assertIn('cleanup_timer.timeout.connect(Callable(self, "_free_particle_if_valid").bind(particles))', PLAYER)
        self.assertIn("func _free_particle_if_valid(node: Node) -> void:", PLAYER)
        self.assertNotIn("create_timer(particles.lifetime + 0.15, true, false, true).timeout.connect(func()", PLAYER)

if __name__ == "__main__":
    unittest.main()
