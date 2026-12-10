"""Regression coverage for persistent and accessible mobile touch controls."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8")
MENU = (ROOT / "scripts/ui/main_menu.gd").read_text(encoding="utf-8")
HUD = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
SMOKE = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")

class MobileTouchAccessibilityTests(unittest.TestCase):
    def test_left_hand_and_touch_scale_preferences_load_and_save_inside_functions(self):
        for value in ("left_handed_controls", "touch_control_scale", "set_left_handed_controls", "set_touch_control_scale"):
            self.assertIn(value, LOCALE)
        self.assertIn('\tleft_handed_controls = bool(settings.get_value("controls", "left_handed_controls", false))', LOCALE)
        self.assertIn('\ttouch_control_scale = clampf(float(settings.get_value("controls", "touch_control_scale", 1.0)), 0.85, 1.20)', LOCALE)
        self.assertIn('\tsettings.set_value("controls", "left_handed_controls", left_handed_controls)', LOCALE)
        self.assertIn('\tsettings.set_value("controls", "touch_control_scale", touch_control_scale)', LOCALE)
        self.assertNotIn('\nleft_handed_controls = bool(settings.get_value', LOCALE)
        self.assertNotIn('\nsettings.set_value("controls", "left_handed_controls"', LOCALE)

    def test_settings_screen_exposes_both_accessibility_controls(self):
        self.assertIn('left_handed_toggle.name = "LeftHandedControlsToggle"', MENU)
        self.assertIn('touch_size_slider.name = "TouchControlSizeSlider"', MENU)
        self.assertIn("GameLocale.set_left_handed_controls(value)", MENU)
        self.assertIn("GameLocale.set_touch_control_scale(value)", MENU)

    def test_default_and_left_handed_physical_layouts_are_distinct(self):
        self.assertIn("if left_handed:", HUD)
        self.assertIn("joystick.anchor_left = 1.0", HUD)
        self.assertIn("base_panel.anchor_left = 0.0", HUD)
        self.assertIn("joystick.anchor_left = 0.0", HUD)
        self.assertIn("base_panel.anchor_left = 1.0", HUD)

    def test_touch_scale_applies_to_stick_pad_buttons_and_context_action(self):
        self.assertIn("var joystick_diameter: float = 168.0 * control_scale", HUD)
        self.assertIn("var pad_width: float = 200.0 * control_scale + 18.0", HUD)
        self.assertIn('(entry["size"] as Vector2) * control_scale', HUD)
        self.assertIn('var interact_size := Vector2(112, 46) * control_scale', HUD)

    def test_scene_tree_smoke_uses_the_autoload_node_instead_of_a_global_identifier(self):
        self.assertIn('var locale: Node = root.get_node_or_null("GameLocale")', SMOKE)
        self.assertIn('locale.call("set_left_handed_controls", true)', SMOKE)
        self.assertIn('locale.call("set_touch_control_scale", 1.15)', SMOKE)
        self.assertNotIn("GameLocale.set_left_handed_controls", SMOKE)
        self.assertNotIn("GameLocale.touch_control_scale", SMOKE)

    def test_godot_runtime_smoke_exercises_both_layouts_and_settings(self):
        self.assertIn("MOBILE_ACCESSIBILITY_SETTINGS_SMOKE_OK", SMOKE)
        self.assertIn("MOBILE_TOUCH_LAYOUT_RUNTIME_SMOKE_OK", SMOKE)
        self.assertIn("alternate_hud.get_node_or_null", SMOKE)

if __name__ == "__main__":
    unittest.main()
