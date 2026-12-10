"""Regression tests for a genuinely flying magical Aetherwing enemy."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WING = ROOT / "scripts/world/aetherwing_caster.gd"
SHARD = ROOT / "scripts/world/aether_shard.gd"
WORLD = ROOT / "scripts/world/verdant_reach.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"


class AetherwingEnemyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wing = WING.read_text(encoding="utf-8")
        cls.shard = SHARD.read_text(encoding="utf-8")
        cls.world = WORLD.read_text(encoding="utf-8")
        cls.smoke = SMOKE.read_text(encoding="utf-8")

    def test_enemy_is_a_real_airborne_character_not_a_recoloured_ground_stalker(self):
        self.assertIn("class_name AetherwingCaster", self.wing)
        self.assertIn("extends CharacterBody3D", self.wing)
        self.assertIn("hover_height: float = 4.35", self.wing)
        self.assertIn("orbit_goal", self.wing)
        self.assertIn("var orbit_radius: float = 6.8 + sin(orbit_phase * 1.35) * 2.2", self.wing)
        self.assertIn("cos(orbit_phase) * orbit_radius", self.wing)
        self.assertIn("sin(orbit_phase) * orbit_radius", self.wing)
        self.assertIn("velocity = velocity.move_toward(desired_velocity", self.wing)
        self.assertNotIn("RiftStalker", self.wing)

    def test_enemy_has_two_distinct_magical_attacks_with_readable_windups(self):
        self.assertIn("ATTACK_VOLLEY", self.wing)
        self.assertIn("ATTACK_GROUND_NOVA", self.wing)
        self.assertIn("func _begin_aether_volley() -> void:", self.wing)
        self.assertIn("func _begin_ground_nova() -> void:", self.wing)
        self.assertIn("func _fire_aether_volley() -> void:", self.wing)
        self.assertIn("func _fire_ground_nova() -> void:", self.wing)
        self.assertIn("attack_windup = 0.92", self.wing)
        self.assertIn("attack_windup = 0.84", self.wing)

    def test_ground_nova_is_telegraphed_and_dodgeable_by_leaving_locked_circle(self):
        self.assertIn("attack_telegraph.global_position = locked_target_position", self.wing)
        self.assertIn("target.global_position.distance_to(locked_target_position)", self.wing)
        self.assertIn("if distance_to_mark <= 2.2:", self.wing)
        self.assertIn("attack_telegraph.visible = false", self.wing)

    def test_projectile_is_a_real_colliding_area_that_only_damages_player(self):
        self.assertIn("class_name AetherShard", self.shard)
        self.assertIn("extends Area3D", self.shard)
        self.assertIn('collision_mask = 1', self.shard)
        self.assertIn('body_entered.connect(_on_body_entered)', self.shard)
        self.assertIn('body.is_in_group("player")', self.shard)
        self.assertIn('body.call("receive_damage", damage, global_position)', self.shard)
        self.assertIn('for offset: float in [-0.66, 0.0, 0.66]', self.wing)

    def test_enemy_is_added_to_root_vault_as_a_real_encounter_with_rewards(self):
        self.assertIn('load("res://scripts/world/aetherwing_caster.gd")', self.world)
        self.assertIn('aetherwing.name = "RootVaultAetherwingCaster"', self.world)
        self.assertIn('aetherwing.add_to_group("root_dungeon_enemies")', self.world)
        self.assertIn('aetherwing.call("activate_against", player)', self.world)
        self.assertIn('aetherwing.connect("health_changed", Callable(self, "_on_enemy_health_changed"))', self.world)
        self.assertIn('aetherwing.connect("defeated", Callable(self, "_on_field_enemy_defeated"))', self.world)
        self.assertIn('aetherwing.position = Vector3(55.0, -13.72, 31.5)', self.world)
        self.assertIn('aetherwing.add_to_group("root_dungeon_enemies")', self.world)

    def test_root_vault_runtime_smoke_requires_the_real_spawned_flyer(self):
        self.assertIn('var spawned_aetherwing := instance.get_node_or_null("RootVaultAetherwingCaster") as CharacterBody3D', self.smoke)
        self.assertIn('root_enemy_count < 3', self.smoke)
        self.assertIn('spawned_aetherwing.global_position.y < player.global_position.y + 3.0', self.smoke)

    def test_godot_runtime_smoke_covers_flight_windup_interruption_dodge_and_projectiles(self):
        self.assertIn('aetherwing.name = "AetherwingSmokeProbe"', self.smoke)
        for marker in (
            "AETHERWING_FLYING_MAGIC_SMOKE_OK",
            "true hover, ranged volley tell",
            "A heavy stagger did not cancel the Aetherwing",
            "ground nova hit the player after they dodged clear",
            "aether_shards.size() < 3",
        ):
            self.assertIn(marker, self.smoke)


if __name__ == "__main__":
    unittest.main()
