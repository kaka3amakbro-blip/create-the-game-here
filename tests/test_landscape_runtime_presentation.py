"""Regression checks for the mobile landscape presentation and Phase 3 parser fixes."""
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class LandscapeRuntimePresentationTests(unittest.TestCase):
    def test_android_project_and_export_are_fullscreen_landscape(self):
        project = (ROOT / "project.godot").read_text(encoding="utf-8")
        preset = (ROOT / "export_presets.cfg").read_text(encoding="utf-8")
        self.assertIn("window/handheld/orientation=0", project)
        self.assertIn("window/size/viewport_width=1280", project)
        self.assertIn("window/size/viewport_height=720", project)
        self.assertIn('window/stretch/aspect="expand"', project)
        self.assertIn('window/stretch/mode="canvas_items"', project)
        self.assertIn("screen/immersive_mode=true", preset)

    def test_landscape_ui_uses_larger_global_theme_scale(self):
        project = (ROOT / "project.godot").read_text(encoding="utf-8")
        self.assertIn("theme/default_theme_scale=1.35", project)

    def test_transformation_locale_is_resolved_without_static_autoload_reference(self):
        source = (ROOT / "scripts/systems/rift_transformation_system.gd").read_text(encoding="utf-8")
        self.assertIn('get_node_or_null("/root/GameLocale")', source)
        self.assertNotIn("GameLocale.t(", source)


if __name__ == "__main__":
    unittest.main()
