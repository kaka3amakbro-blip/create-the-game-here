"""Regression tests for defensive animation priority and mobile readability."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class VisualDodgePriorityTests(unittest.TestCase):
    def test_dodge_pose_has_mobile_readable_duration(self):
        hero = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        self.assertIn("const DODGE_POSE_DURATION: float = 0.46", hero)

    def test_dodge_cancels_every_lingering_pose_that_can_override_it(self):
        hero = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        start = hero.index("func play_dodge(")
        end = hero.find("\nfunc ", start + 1)
        dodge = hero[start:end]
        for state in (
            "attack_time = 0.0",
            "blocking_pose = false",
            "parry_pose_time = 0.0",
            "hit_flash_time = 0.0",
            "transformation_time = 0.0",
            "transformation_finish_time = 0.0",
            'animation_state = "dodge"',
        ):
            self.assertIn(state, dodge)

    def test_godot_smoke_test_starts_heavy_attack_then_dodges(self):
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        heavy = smoke.index('hero_visual.call("play_combo_attack", 2, true)')
        dodge = smoke.index('hero_visual.call("play_dodge", Vector3.RIGHT)')
        self.assertLess(heavy, dodge)
        self.assertLess(dodge, smoke.index('if str(hero_visual.get("animation_state")) != "dodge"', dodge))


if __name__ == "__main__":
    unittest.main()
