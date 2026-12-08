"""Regression tests for the Android landscape/fullscreen baseline."""
import unittest
from pathlib import Path


class LandscapeConfigTests(unittest.TestCase):
    def test_project_starts_in_landscape_and_uses_wide_reference_size(self):
        text = Path("project.godot").read_text(encoding="utf-8")
        self.assertIn("window/handheld/orientation=0", text)
        self.assertIn("window/size/viewport_width=1280", text)
        self.assertIn("window/size/viewport_height=720", text)
        self.assertIn('window/stretch/mode="canvas_items"', text)
        self.assertIn('window/stretch/aspect="expand"', text)

    def test_gui_controls_receive_readable_default_scale(self):
        text = Path("project.godot").read_text(encoding="utf-8")
        self.assertIn("theme/default_theme_scale=1.35", text)

    def test_android_export_is_landscape_and_immersive(self):
        text = Path("export_presets.cfg").read_text(encoding="utf-8")
        self.assertIn("screen/orientation=0", text)
        self.assertIn("screen/immersive_mode=true", text)

    def test_android_preset_supports_small_and_large_displays(self):
        text = Path("export_presets.cfg").read_text(encoding="utf-8")
        for key in (
            "screen/support_small=true",
            "screen/support_normal=true",
            "screen/support_large=true",
            "screen/support_xlarge=true",
        ):
            self.assertIn(key, text)


if __name__ == "__main__":
    unittest.main()
