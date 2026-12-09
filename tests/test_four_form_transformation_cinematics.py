"""Source regression tests for four distinct transformation choreographies."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class FourFormTransformationCinematicTests(unittest.TestCase):
    def test_hero_visual_has_four_distinct_charge_and_finish_profiles(self):
        source = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        self.assertIn("func _apply_transformation_charge_pose(form: int, pulse: float, eased: float)", source)
        self.assertIn("func _apply_transformation_finish_pose(form: int, eased: float)", source)
        self.assertEqual(source.count("transformation_charge_duration = "), 4)
        self.assertEqual(source.count("transformation_finish_duration = "), 4)
        for profile in ('"transformation_charge" + "_%d" % transformation_form', '"transformation_finish" + "_%d" % transformation_form'):
            self.assertIn(profile, source)

    def test_camera_time_dilation_and_audio_profiles_are_per_form(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn("func _transformation_cinematic_profile(form: int) -> Dictionary:", source)
        self.assertIn("_play_transformation_audio(form)", source)
        self.assertIn("func _play_transformation_audio(form: int = 1)", source)
        for label in ("orbit_yaw", "orbit_pitch", "slow_scale", "charge_duration", "return_duration"):
            self.assertGreaterEqual(source.count(f'"{label}"'), 4)

    def test_particles_lighting_and_smoke_cover_each_form(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn("match clampi(form, 1, 4):", source)
        self.assertIn("form_velocity_max", source)
        self.assertIn("float(form) * 1.35", source)
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        self.assertIn("TRANSFORMATION_FORMS_SMOKE_OK", smoke)
        self.assertIn("charge_durations", smoke)
        self.assertIn("orbit_profiles", smoke)


if __name__ == "__main__":
    unittest.main()
