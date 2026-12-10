"""Regression tests for per-weapon combo animation and melee hit profile differences."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRESSION = ROOT / "scripts/systems/player_progression.gd"
PLAYER = ROOT / "scripts/player/player_controller.gd"
HERO = ROOT / "scripts/player/hero_visual.gd"
SMOKE = ROOT / "ci/production_hero_smoke.gd"


class WeaponFamilyComboTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.progression = PROGRESSION.read_text(encoding="utf-8")
        cls.player = PLAYER.read_text(encoding="utf-8")
        cls.hero = HERO.read_text(encoding="utf-8")
        cls.smoke = SMOKE.read_text(encoding="utf-8")

    def test_each_melee_weapon_has_its_own_attack_arc_width_and_timing(self):
        self.assertIn('"dual_blades":', self.progression)
        self.assertIn('"sweep_width": 0.98', self.progression)
        self.assertIn('"greatsword":', self.progression)
        self.assertIn('"hit_radius": 0.94', self.progression)
        self.assertIn('"spear":', self.progression)
        self.assertIn('"sweep_width": 0.18', self.progression)
        self.assertIn('"rift_blade":', self.progression)
        self.assertIn('profile["weapon_id"] = equipped_weapon', self.progression)

    def test_melee_arc_and_knockback_use_the_equipped_weapon_profile(self):
        self.assertIn("_melee_attack_arc_width = clampf(sweep_width, 0.12, 1.15)", self.player)
        self.assertIn("var lateral_spread: float = _melee_probe_shape.radius * _melee_attack_arc_width", self.player)
        self.assertIn('"dual_blades":', self.player)
        self.assertIn("weapon_knockback = 0.72", self.player)
        self.assertIn('"greatsword":', self.player)
        self.assertIn("weapon_knockback = 1.42", self.player)
        self.assertIn('"spear":', self.player)
        self.assertIn("weapon_knockback = 1.12", self.player)
        self.assertIn("_melee_attack_knockback_scale = maxf(0.1, knockback_scale)", self.player)
        self.assertIn("base_knockback * _melee_attack_knockback_scale", self.player)

    def test_animation_variants_are_generated_per_weapon_family(self):
        for name in ("DualBlades", "Greatsword", "Spear", "RiftBlade"):
            self.assertIn(f'"{name}": [', self.hero)
            self.assertIn(f'"{name}"', self.hero)
        self.assertIn("func _make_weapon_animation_variant(", self.hero)
        self.assertIn("func has_weapon_combo_variants(weapon_id: String) -> bool:", self.hero)
        self.assertIn("func _weapon_attack_animation(heavy: bool) -> String:", self.hero)

    def test_weapon_selection_chooses_family_combo_and_finisher(self):
        self.assertIn('clip = weapon_variant if not weapon_variant.is_empty() else "Sword_Attack"', self.hero)
        self.assertIn('clip = rift_variant if not rift_variant.is_empty() else "Spell_Simple_Shoot"', self.hero)
        self.assertIn('var dual_durations: Array[float]', self.hero)
        self.assertIn('var spear_durations: Array[float]', self.hero)
        for clip in ("DualBlades/Combo1", "Greatsword/Combo1", "Spear/Combo1", "RiftBlade/Combo1"):
            self.assertIn(clip, self.smoke)
        self.assertIn('library_name + "/Finisher"', self.smoke)

    def test_runtime_hero_smoke_checks_distinct_attacks_and_heavy_finishers(self):
        self.assertIn("has_weapon_combo_variants", self.smoke)
        self.assertNotIn("Heavy combo did not preserve the dedicated finisher arc", self.smoke)
        self.assertIn("The heavy sword attack did not use the dedicated finisher arc", self.smoke)
        self.assertIn("weapon did not select its own first combo animation", self.smoke)
        self.assertIn("weapon did not select its own heavy finisher animation", self.smoke)


if __name__ == "__main__":
    unittest.main()
