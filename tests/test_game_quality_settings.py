"""Regression tests for persistent Android quality presets and frame-time diagnostics."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANAGER = ROOT / "scripts/systems/game_quality_manager.gd"
PROJECT = ROOT / "project.godot"
MENU = ROOT / "scripts/ui/main_menu.gd"
WORLD = ROOT / "scripts/world/verdant_reach.gd"


class GameQualitySettingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manager = MANAGER.read_text(encoding="utf-8")
        cls.project = PROJECT.read_text(encoding="utf-8")
        cls.menu = MENU.read_text(encoding="utf-8")
        cls.world = WORLD.read_text(encoding="utf-8")

    def test_quality_manager_is_a_project_autoload_and_persists_user_choice(self):
        self.assertIn('GameQualityManager="*res://scripts/systems/game_quality_manager.gd"', self.project)
        self.assertIn('SETTINGS_PATH: String = "user://echoes_of_the_rift_quality.cfg"', self.manager)
        self.assertIn('config.set_value("graphics", "preset", active_preset)', self.manager)
        self.assertIn('config.set_value("graphics", "target_fps", target_fps)', self.manager)

    def test_three_presets_change_3d_scale_particle_density_and_directional_shadows(self):
        for preset in ('"performance"', '"balanced"', '"high"'):
            self.assertIn(preset, self.manager)
        self.assertIn("viewport.scaling_3d_scale = scale_value", self.manager)
        self.assertIn("Viewport.SCALING_3D_MODE_BILINEAR", self.manager)
        self.assertNotIn("Viewport.SCALING_3D_MODE_FSR", self.manager)
        self.assertIn('_apply_particle_budget(node as GPUParticles3D, float(preset["particle_scale"]))', self.manager)
        self.assertIn('particles.set_meta("quality_base_particle_amount", particles.amount)', self.manager)
        self.assertIn("particles.amount = desired_amount", self.manager)
        self.assertNotIn(".amount_ratio", self.manager)
        self.assertIn("(node as DirectionalLight3D).shadow_enabled", self.manager)

    def test_frame_limit_is_user_selectable_and_fps_is_not_claimed_as_guaranteed(self):
        self.assertIn('Engine.max_fps = target_fps', self.manager)
        self.assertIn("target_fps = 30 if value <= 30 else 60", self.manager)
        self.assertIn('frame_limit.add_item("60 FPS", 60)', self.menu)
        self.assertIn('frame_limit.add_item("30 FPS", 30)', self.menu)

    def test_optional_overlay_reports_average_and_p95_frame_time(self):
        self.assertIn("P95 %.1f ms", self.manager)
        self.assertIn("AVG %.1f ms", self.manager)
        self.assertIn("diagnostics_enabled", self.manager)
        self.assertIn("GameQualityManager.set_diagnostics_enabled(value)", self.menu)

    def test_lazy_regions_apply_selected_quality_when_they_are_built(self):
        for region in ("ember_scar_region", "frostveil_region", "drowned_mire_region", "hollow_citadel_region"):
            self.assertIn(f"GameQualityManager.apply_to_scene({region})", self.world)


if __name__ == "__main__":
    unittest.main()
