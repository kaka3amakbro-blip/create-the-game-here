"""Regression guard for the final generated mobile HUD action dispatcher."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD = ROOT / "scripts/ui/mobile_hud.gd"

class PremiumMobileHudParseTests(unittest.TestCase):
    def test_removed_more_button_does_not_leave_an_empty_match_arm(self):
        source = HUD.read_text(encoding="utf-8")
        self.assertNotIn('\\t\\t"more":\\n\\t\\t_:', source)
        self.assertNotIn('\\t\\t"more":\\n', source)
        self.assertIn('\\t\\t_:\\n\\t\\t\\taction_pressed.emit(action)', source)

    def test_premium_physical_layout_keeps_left_movement_and_right_combat(self):
        source = HUD.read_text(encoding="utf-8")
        self.assertIn('joystick.name = "LeftMovementJoystick"', source)
        self.assertIn('base_panel.name = "RightCombatCluster"', source)
        self.assertIn('root.layout_direction = Control.LAYOUT_DIRECTION_LTR', source)

if __name__ == "__main__":
    unittest.main()
