"""Static regression guards for the runtime world map and mobile quality smoke test."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ROOT / "tests/godot_smoke.gd"


class RuntimeFeatureSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SMOKE.read_text(encoding="utf-8")

    def test_map_ui_is_rendered_and_fast_travel_is_blocked_before_shrine(self):
        self.assertIn('world_map_hud.call("_dispatch", "world_map")', self.source)
        self.assertIn('map_rows.get_child_count() != 5', self.source)
        self.assertIn('instance.set("shrine_awakened", false)', self.source)
        self.assertIn('instance.call("_fast_travel_to_region", "ember")', self.source)
        self.assertIn("WORLD_MAP_UI_RUNTIME_SMOKE_OK", self.source)

    def test_quality_presets_are_exercised_in_the_engine(self):
        self.assertIn('quality_manager.call("apply_preset", "performance")', self.source)
        self.assertIn("root.scaling_3d_scale, 0.67", self.source)
        self.assertIn("quality_probe_particles.amount != 55", self.source)
        self.assertIn('quality_manager.call("apply_preset", "high")', self.source)
        self.assertIn("Engine.max_fps != 30", self.source)
        self.assertIn("FrameTimeReadout", self.source)
        self.assertIn("MOBILE_QUALITY_RUNTIME_SMOKE_OK", self.source)

    def test_completed_story_path_fast_travels_to_fifth_region_and_back(self):
        self.assertIn('instance.call("_fast_travel_to_region", "citadel")', self.source)
        self.assertIn('instance.call("_fast_travel_to_region", "verdant")', self.source)
        self.assertIn("FAST_TRAVEL_RUNTIME_SMOKE_OK", self.source)


if __name__ == "__main__":
    unittest.main()
