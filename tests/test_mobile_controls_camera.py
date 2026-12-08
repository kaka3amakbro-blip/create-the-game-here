"""Regression tests for left/right mobile layout and active third-person camera input."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class MobileControlsCameraTests(unittest.TestCase):
    def test_movement_joystick_is_isolated_on_the_left(self):
        source = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        self.assertIn('joystick.name = "MovementJoystick"', source)
        self.assertIn("joystick.anchor_left = 0.0", source)
        self.assertIn("joystick.offset_left = 34", source)
        self.assertIn("joystick.custom_minimum_size = Vector2(168, 168)", source)

    def test_combat_actions_are_grouped_in_a_right_three_by_three_pad(self):
        source = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        self.assertIn('action_panel.name = "RightActionPad"', source)
        self.assertIn('action_grid.name = "ActionGrid"', source)
        self.assertIn("action_grid.columns = 3", source)
        self.assertIn("action_grid.layout_direction = Control.LAYOUT_DIRECTION_LTR", source)
        self.assertIn('"action": "light", "primary": true', source)
        self.assertIn('"action": "jump"', source)
        self.assertIn('"action": "dodge"', source)
        self.assertIn("_action_panel_style()", source)
        self.assertNotIn("_add_corner_button", source)

    def test_camera_touch_uses_drag_relative_and_keeps_pinch_zoom(self):
        source = (ROOT / "scripts/ui/camera_touch_area.gd").read_text(encoding="utf-8")
        self.assertIn("var drag_delta: Vector2 = event.relative", source)
        self.assertIn("dragged.emit(drag_delta)", source)
        self.assertIn("zoomed.emit(distance_change)", source)
        self.assertIn("_mouse_drag_active", source)
        self.assertIn("accept_event()", source)

    def test_player_camera_is_attached_active_and_can_look_both_axes(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn("camera_pivot.top_level = false", source)
        self.assertIn("cinematic_camera.make_current()", source)
        self.assertIn("CAMERA_DRAG_MULTIPLIER", source)
        self.assertIn("CAMERA_MIN_PITCH", source)
        self.assertIn("CAMERA_MAX_PITCH", source)
        self.assertIn("camera_pivot.rotation.y = wrapf", source)
        self.assertIn("camera_pivot.rotation.x = clampf", source)

    def test_godot_smoke_test_checks_layout_and_camera_rotation(self):
        source = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        self.assertIn('"HUDRoot/MovementJoystick"', source)
        self.assertIn('"HUDRoot/RightActionPad/ActionGrid"', source)
        self.assertIn("camera_yaw_before", source)
        self.assertIn("camera_pitch_before", source)
        self.assertIn("Horizontal touch dragging did not rotate", source)
        self.assertIn("Vertical touch dragging did not tilt", source)

    def test_localized_combat_labels_exist_in_arabic_and_english(self):
        source = (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8")
        for key in ("ctrl_attack", "ctrl_heavy", "ctrl_jump", "ctrl_dodge", "ctrl_guard", "ctrl_parry", "ctrl_lock", "ctrl_transform", "ctrl_special"):
            self.assertIn(f'"{key}"', source)


if __name__ == "__main__":
    unittest.main()
