"""Regression tests for the mirrored, compact mobile controls."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class MobileControlsCameraTests(unittest.TestCase):
    def test_movement_stick_is_on_the_right(self):
        source = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        self.assertIn('joystick.name = "RightMovementJoystick"', source)
        self.assertIn("joystick.anchor_left = 1.0", source)
        self.assertIn("joystick.anchor_right = 1.0", source)
        self.assertIn("joystick.offset_left = -202", source)
        self.assertIn("joystick.custom_minimum_size = Vector2(168, 168)", source)

    def test_only_three_primary_actions_and_more_are_always_visible(self):
        source = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        self.assertIn('base_panel.name = "LeftCombatCluster"', source)
        self.assertIn('primary_grid.name = "PrimaryActions"', source)
        self.assertIn("primary_grid.columns = 2", source)
        self.assertIn('attack_button.name = "PrimaryAttack"', source)
        self.assertIn('jump_button.name = "PrimaryJump"', source)
        self.assertIn('dodge_button.name = "PrimaryDodge"', source)
        self.assertIn('more_button.name = "MoreActionsButton"', source)
        self.assertNotIn("action_grid.columns = 3", source)

    def test_secondary_moves_are_hidden_until_more_is_pressed(self):
        source = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        self.assertIn('extra_action_panel.name = "LeftExtraActions"', source)
        self.assertIn("extra_action_panel.visible = false", source)
        self.assertIn('extra_grid.name = "SecondaryActions"', source)
        self.assertIn("extra_grid.columns = 2", source)
        self.assertIn('"more":', source)
        self.assertIn("extra_action_panel.visible = not extra_action_panel.visible", source)
        self.assertIn('extra_action_panel.visible = false', source)

    def test_camera_drag_stays_in_the_central_play_area(self):
        source = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        self.assertIn('camera_area.name = "CameraDragArea"', source)
        self.assertIn("camera_area.anchor_left = 0.18", source)
        self.assertIn("camera_area.anchor_right = 0.82", source)

    def test_right_stick_axes_feed_camera_relative_movement(self):
        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertIn("func camera_relative_move_direction(direction_input: Vector2) -> Vector3:", source)
        self.assertIn("return (right * direction_input.x + forward * direction_input.y).normalized()", source)
        self.assertIn("var move_direction := camera_relative_move_direction(direction_input)", source)
        self.assertIn('Input.get_vector("move_left", "move_right", "move_back", "move_forward")', source)
        self.assertNotIn('Input.get_vector("move_left", "move_right", "move_forward", "move_back")', source)
        stick = (ROOT / "scripts/ui/touch_joystick.gd").read_text(encoding="utf-8")
        self.assertIn("Vector2(offset.x / radius, -offset.y / radius)", stick)

    def test_godot_smoke_checks_layout_axes_and_camera(self):
        source = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        self.assertIn("camera_relative_move_direction(Vector2(0.0, 1.0))", source)
        for value in (
            '"HUDRoot/RightMovementJoystick"',
            '"HUDRoot/LeftCombatCluster/PrimaryActions"',
            '"HUDRoot/LeftExtraActions"',
            "stick_right.x < 0.95",
            "stick_up.y < 0.95",
            "camera_relative_move_direction",
            "camera_yaw_before",
        ):
            self.assertIn(value, source)


if __name__ == "__main__":
    unittest.main()
