"""Regression coverage for the first transformation's procedural hero animation."""
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RiftAwakeningVisualTests(unittest.TestCase):
    def test_four_distinct_forms_keep_their_own_energy_materials(self):
        source = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        self.assertIn("var form_accent_materials: Array[StandardMaterial3D] = []", source)
        self.assertIn("form_accent_materials.append(accent)", source)
        self.assertIn("torso.material_override = form_material", source)
        self.assertIn("energy_core.material_override = form_material", source)
        self.assertIn('group.name = "TransformationForm%d" % form_id', source)

    def test_charge_and_recovery_animate_more_than_the_arms(self):
        source = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        self.assertIn("TRANSFORMATION_CHARGE_DURATION", source)
        self.assertIn("TRANSFORMATION_FINISH_DURATION", source)
        self.assertIn("left_leg.rotation.x = lerpf(0.08, 0.18, charge_ease)", source)
        self.assertIn("torso.rotation.x = lerpf(-0.08, -0.16, charge_pulse)", source)
        self.assertIn("energy_core.scale = Vector3.ONE * (1.0 + charge_pulse * 0.38)", source)
        self.assertIn("right_leg.rotation.x = lerpf(0.18, 0.0, finish_ease)", source)

    def test_active_form_aura_has_subtle_motion_and_energy_pulse(self):
        source = (ROOT / "scripts/player/hero_visual.gd").read_text(encoding="utf-8")
        self.assertIn("form_group.rotation.x = sin(aura_phase) * 0.028", source)
        self.assertIn("form_group.rotation.z = cos(aura_phase * 0.8) * 0.022", source)
        self.assertIn("form_group.scale = Vector3.ONE * (1.0 + sin(aura_phase * 1.4) * 0.024)", source)
        self.assertIn("emission_energy_multiplier = 1.35 + sin(aura_phase * 1.8) * 0.42", source)

    def test_godot_smoke_test_exercises_the_visual_sequence(self):
        source = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        self.assertIn('hero_visual.call("play_transformation", 1)', source)
        self.assertIn('hero_visual.call("play_transformation_finish")', source)
        self.assertIn("hero_visual.form_nodes.size() != 4", source)
        self.assertIn("Rift Awakening charge/finish poses", source)


if __name__ == "__main__":
    unittest.main()
