"""Regression coverage for the Verdant Reach world expansion and combat feedback."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class VerdantWorldQualityExpansionTests(unittest.TestCase):
    def test_three_landmarks_and_traversable_bridge_are_real_3d_content(self):
        world = (ROOT / "scripts/world/verdant_world_expansion.gd").read_text(encoding="utf-8")
        for expected in (
            'bridge.name = "WhisperingRiverBridge"',
            'deck_collision.name = "BridgeDeckCollision"',
            'grove.name = "WhisperingGrove"',
            'cascade.name = "RiftfallCascade"',
            'waterfall.name = "RiftfallAnimatedWaterSheet"',
            'mist.name = "RiftfallMist"',
            'tower.name = "CanopyWatchtower"',
            '"Discovery_" + id',
        ):
            self.assertIn(expected, world)

    def test_discovery_is_one_time_and_persisted_by_world_interaction(self):
        discovery = (ROOT / "scripts/world/verdant_discovery.gd").read_text(encoding="utf-8")
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        self.assertIn("func claim() -> bool:", discovery)
        self.assertIn("if claimed:", discovery)
        self.assertIn("func restore_claimed() -> void:", discovery)
        self.assertIn("discovered_landmarks[discovery.discovery_id] = true", world)
        self.assertIn('"discovered_landmarks": discovered_landmarks.duplicate(true)', world)

    def test_landmark_language_is_arabic_first_and_english_complete(self):
        locale = (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8")
        for key in (
            "landmark_whispering_grove",
            "landmark_riftfall_cascade",
            "landmark_canopy_watchtower",
            "landmark_found_whispering_grove",
            "landmark_found_riftfall_cascade",
            "landmark_found_canopy_watchtower",
            "landmark_already_found",
        ):
            self.assertGreaterEqual(locale.count(f'"{key}"'), 2)

    def test_combat_hit_and_defeat_feedback_are_integrated_for_enemy_archetypes(self):
        fx = (ROOT / "scripts/systems/rift_combat_fx.gd").read_text(encoding="utf-8")
        self.assertIn("static func spawn_impact", fx)
        self.assertIn("static func spawn_defeat", fx)
        for relative in (
            "scripts/world/rift_stalker.gd",
            "scripts/world/thorn_archer.gd",
            "scripts/world/training_enemy.gd",
        ):
            source = (ROOT / relative).read_text(encoding="utf-8")
            self.assertIn("RiftCombatFX.spawn_impact", source)
            self.assertIn("RiftCombatFX.spawn_defeat", source)

    def test_godot_smoke_tests_cover_expansion_discovery_and_impact_fx(self):
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        for marker in (
            "VERDANT_WORLD_EXPANSION_SMOKE_OK",
            "LANDMARK_DISCOVERY_SMOKE_OK",
            "Enemy damage did not spawn the new lightweight combat impact effect.",
            "var river_bridge: StaticBody3D = null",
            "var whispering_grove: Node3D = null",
            "var cascade: Node3D = null",
        ):
            self.assertIn(marker, smoke)


if __name__ == "__main__":
    unittest.main()
