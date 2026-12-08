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

    def test_transformation_locale_is_resolved_without_static_autoload_reference(self):
        source = (ROOT / "scripts/systems/rift_transformation_system.gd").read_text(encoding="utf-8")
        self.assertIn('get_node_or_null("/root/GameLocale")', source)
        self.assertNotIn("GameLocale.t(", source)

    def test_hud_button_font_override_is_syntactically_closed(self):
        source = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        self.assertIn(
            'button.add_theme_font_size_override("font_size", roundi((17.0 if size.x > 90 else 16.0) * _hud_scale))',
            source,
        )


if __name__ == "__main__":
    unittest.main()
