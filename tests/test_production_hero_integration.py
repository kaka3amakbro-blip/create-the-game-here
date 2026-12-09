"""Static regression tests for the imported production hero integration."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProductionHeroIntegrationTests(unittest.TestCase):
    def test_patch_keeps_the_gameplay_api_and_integrates_imported_assets(self):
        patch = (ROOT / "patches/production_hero_integration.py").read_text(encoding="utf-8")
        for token in (
            "PRODUCTION_HERO_PATH", "PRODUCTION_ANIMATION_PATH",
            "_setup_imported_hero", "_create_imported_bone_attachment",
            "_update_imported_animation", "set_equipped_weapon", "set_equipped_armor",
            "Spell_Simple_Enter", "Sword_Attack", "Roll", "Hit_Chest",
        ):
            self.assertIn(token, patch)

    def test_runtime_smoke_checks_animation_binding_and_weapon_mounts(self):
        smoke = (ROOT / "ci/production_hero_smoke.gd").read_text(encoding="utf-8")
        for token in (
            "PRODUCTION_HERO_RUNTIME_SMOKE_OK", "get_bone_pose_rotation",
            'current_animation != "Sprint"', 'current_animation != "Sword_Attack"',
            'current_animation != "Roll"', 'current_animation != "Jump_Land"',
            "Weapon_dual_blades", "Spell_Simple_Enter",
        ):
            self.assertIn(token, smoke)

    def test_workflow_runs_patch_before_godot_tests(self):
        workflow = (ROOT / ".github/workflows/android-build.yml").read_text(encoding="utf-8")
        self.assertIn("python3 patches/production_hero_integration.py", workflow)
        self.assertIn("ci/production_hero_smoke.gd", workflow)
        self.assertIn("PRODUCTION_HERO_RUNTIME_SMOKE_OK", workflow)


if __name__ == "__main__":
    unittest.main(verbosity=2)
