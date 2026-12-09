"""Regression tests for Ember Scar's lazy region entry path."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "scripts/world/verdant_reach.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"


def function_body(source: str, marker: str) -> str:
    start = source.index(marker)
    end = source.find("\nfunc ", start + len(marker))
    return source[start:] if end < 0 else source[start:end]


class EmberLazyEntryBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = WORLD.read_text(encoding="utf-8")
        cls.smoke = SMOKE.read_text(encoding="utf-8")

    def test_builder_materializes_the_region_only_when_needed(self):
        body = function_body(self.world, "func _ensure_ember_scar_built() -> void:")
        self.assertIn("if ember_scar_region == null or ember_scar_region.built:", body)
        self.assertIn("ember_scar_region.build(", body)

    def test_enter_path_invokes_builder_before_activating_region(self):
        body = function_body(self.world, "func _enter_ember_scar() -> void:")
        self.assertIn("_ensure_ember_scar_built()", body)
        self.assertLess(body.index("_ensure_ember_scar_built()"), body.index("ember_scar_region.set_active(true)"))

    def test_save_restore_rebuilds_the_current_region(self):
        body = function_body(self.world, "func _spawn_ember_scar(saved_quests: Dictionary = {}) -> void:")
        self.assertIn("if in_ember_scar:", body)
        self.assertIn("_ensure_ember_scar_built()", body)

    def test_runtime_smoke_enters_the_gate_before_checking_build(self):
        call = 'instance.call("_enter_ember_scar")'
        assertion = 'if not ember_region.built:'
        self.assertIn(call, self.smoke)
        self.assertIn(assertion, self.smoke)
        self.assertLess(self.smoke.index(call), self.smoke.index(assertion))
        self.assertIn('instance.set("region_completed", true)', self.smoke)


if __name__ == "__main__":
    unittest.main()
