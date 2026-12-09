"""Guard the Godot progression smoke test against XP earned by earlier gameplay checks."""
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ProgressionSmokeDeterminismTests(unittest.TestCase):
    def test_level_carry_over_check_subtracts_existing_experience(self):
        patch = (ROOT / "patches/progression_inventory_skills.py").read_text(encoding="utf-8")
        self.assertIn("var starting_experience: int = player.progression.current_experience", patch)
        self.assertIn('player.grant_progression_reward(250 - starting_experience, {"rift_shard": 2, "verdant_essence": 1})', patch)
        self.assertIn("player.progression.current_experience != 5", patch)
        self.assertIn("player.progression.skill_points != 2", patch)
        self.assertIn("player.progression.attribute_points != 2", patch)


if __name__ == "__main__":
    unittest.main()
