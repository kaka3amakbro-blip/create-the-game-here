"""Regression tests for animation-synchronized melee hit windows."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = ROOT / "scripts/player/player_controller.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"


def block(source: str, start: str, end: str) -> str:
    begin = source.index(start)
    finish = source.index(end, begin + len(start))
    return source[begin:finish]


class MeleeCombatWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.player = PLAYER.read_text(encoding="utf-8")
        cls.smoke = SMOKE.read_text(encoding="utf-8")

    def test_melee_attack_starts_a_window_instead_of_dealing_immediate_damage(self):
        attack = block(self.player, "func _attack(heavy: bool) -> void:", "func _setup_melee_probe()")
        self.assertIn("_begin_melee_hit_window(", attack)
        self.assertIn("_perform_bow_attack(", attack)
        self.assertNotIn("intersect_shape(", attack)
        self.assertNotIn('target.call("receive_damage", damage)', attack)

    def test_windup_then_swept_active_window_only_hits_each_enemy_once(self):
        tick = block(self.player, "func _tick_melee_attack_window(delta: float) -> void:", "func _cancel_melee_attack()")
        self.assertIn("_melee_windup_remaining", tick)
        self.assertIn("sweep_centers", tick)
        self.assertIn("intersect_shape(_melee_probe_query, 12)", tick)
        self.assertIn("_melee_hit_ids.has(target_id)", tick)
        self.assertIn("_is_valid_combat_target(target_node)", tick)
        self.assertIn('target_node.call("receive_damage", _melee_attack_damage)', tick)
        self.assertIn("_melee_active_remaining", tick)

    def test_physics_tick_and_player_actions_cancel_the_pending_hit_window(self):
        physics = block(self.player, "func _physics_process(delta: float) -> void:", "func _jump()")
        dodge = block(self.player, "func _dodge() -> void:", "func _attack(heavy: bool) -> void:")
        parry = block(self.player, "func _parry() -> void:", "func toggle_lock_on()")
        self.assertIn("_tick_melee_attack_window(delta)", physics)
        self.assertIn("_cancel_melee_attack()", dodge)
        self.assertIn("_cancel_melee_attack()", parry)

    def test_block_and_transformation_cancel_pending_melee(self):
        blocking = block(self.player, "func _toggle_block() -> void:", "func _parry()")
        transform = block(self.player, "func _activate_transformation() -> void:", "func _transformation_cinematic_profile")
        self.assertIn("_cancel_melee_attack()", blocking)
        self.assertIn("_cancel_melee_attack()", transform)

    def test_smoke_verifies_no_instant_hit_then_light_and_heavy_contacts(self):
        self.assertIn("A light combo must spend stamina immediately but must not deal damage", self.smoke)
        self.assertIn("await create_timer(0.24).timeout", self.smoke)
        self.assertIn("await create_timer(0.38).timeout", self.smoke)
        self.assertIn("The timed light sword hit window did not connect", self.smoke)
        self.assertIn("The timed heavy sword hit window did not connect", self.smoke)


if __name__ == "__main__":
    unittest.main()
