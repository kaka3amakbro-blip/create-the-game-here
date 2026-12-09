"""Regression tests for defensive animation priority and mobile readability."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class VisualDodgePriorityTests(unittest.TestCase):
    def test_dodge_pose_has_mobile_readable_duration(self):
        hero = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        self.assertIn("const DODGE_POSE_DURATION: float = 0.46", hero)

    def test_dodge_cancels_lingering_attack_guard_and_parry(self):
        hero = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        start = hero.index("func play_dodge(")
        end = hero.find("\nfunc ", start + 1)
        dodge = hero[start:end]
        self.assertIn("attack_time = 0.0", dodge)
        self.assertIn("blocking_pose = false", dodge)
        self.assertIn("parry_pose_time = 0.0", dodge)
        self.assertIn('animation_state = "dodge"', dodge)


if __name__ == "__main__":
    unittest.main()
