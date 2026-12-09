"""Regression tests for Godot-discovered articulated hero GDScript fixes."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class VisualGDScriptHotfixTests(unittest.TestCase):
    def test_weapon_guard_gem_uses_a_locally_defined_emissive_material(self):
        hero = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        self.assertIn('var glow := _material(energy_color, 0.32, 0.2, energy_color * 0.92)', hero)
        self.assertIn('"GuardGem"', hero)

    def test_transformation_box_helper_accepts_angles_then_material_and_names_mesh(self):
        hero = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        self.assertIn('func _add_form_box(parent: Node3D, size: Vector3, at: Vector3, angles: Vector3, material: Material)', hero)
        self.assertIn('_add_box(parent, size, at, material, angles, "FormArmourPlate")', hero)
        self.assertIn('Vector3(0, 1.18, 0.2), Vector3.ZERO, dark_accent)', hero)


if __name__ == "__main__":
    unittest.main()
