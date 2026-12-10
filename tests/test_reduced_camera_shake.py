"""Regression tests for reduced camera-motion accessibility."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8")
MENU = (ROOT / "scripts/ui/main_menu.gd").read_text(encoding="utf-8")
PLAYER = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
SMOKE = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")


class ReducedCameraShakeTests(unittest.TestCase):
    def test_preference_is_localized_persisted_and_restored(self):
        self.assertIn("var reduced_camera_shake: bool = false", LOCALE)
        self.assertIn('reduced_camera_shake = bool(settings.get_value("accessibility", "reduced_camera_shake", false))', LOCALE)
        self.assertIn('settings.set_value("accessibility", "reduced_camera_shake", reduced_camera_shake)', LOCALE)
        self.assertIn("func set_reduced_camera_shake(value: bool) -> void:", LOCALE)
        self.assertIn('"reduced_camera_shake": "تقليل اهتزاز الكاميرا"', LOCALE)
        self.assertIn('"reduced_camera_shake": "Reduce camera shake"', LOCALE)

    def test_settings_screen_exposes_persistent_toggle(self):
        self.assertIn('reduced_shake_toggle.name = "ReducedCameraShakeToggle"', MENU)
        self.assertIn('reduced_shake_toggle.text = GameLocale.t("reduced_camera_shake")', MENU)
        self.assertIn("GameLocale.set_reduced_camera_shake(value)", MENU)
        self.assertIn("GameLocale.reduced_camera_shake", MENU)

    def test_all_combat_shake_uses_the_accessibility_amplitude_helper(self):
        self.assertIn("func _get_combat_camera_shake_amplitude(strength: float) -> float:", PLAYER)
        self.assertIn('var locale: Node = get_node_or_null("/root/GameLocale")', PLAYER)
        self.assertIn("var shake_scale: float = 0.25 if reduce_motion else 1.0", PLAYER)
        self.assertNotIn("GameLocale.reduced_camera_shake", PLAYER)
        self.assertIn("var amplitude: float = _get_combat_camera_shake_amplitude(strength)", PLAYER)
        self.assertNotIn("var amplitude: float = clampf(strength, 0.0, 0.40)", PLAYER)

    def test_godot_runtime_smoke_checks_the_toggle_and_actual_combat_amplitude(self):
        self.assertIn('find_child("ReducedCameraShakeToggle", true, false)', SMOKE)
        self.assertIn('locale.call("set_reduced_camera_shake", true)', SMOKE)
        self.assertIn('locale.call("set_reduced_camera_shake", false)', SMOKE)
        self.assertIn('"_get_combat_camera_shake_amplitude", 0.40', SMOKE)
        self.assertIn("REDUCED_CAMERA_SHAKE_RUNTIME_SMOKE_OK", SMOKE)


if __name__ == "__main__":
    unittest.main()
