"""Regression tests for lazy Ember Scar region initialization."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "scripts/world/verdant_reach.gd"


def function_body(source: str, signature: str) -> str:
    marker = f"func {signature}"
    start = source.index(marker)
    next_func = source.find("\nfunc ", start + len(marker))
    return source[start:] if next_func < 0 else source[start:next_func]


class EmberLazyEntryBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = WORLD.read_text(encoding="utf-8")

    def test_builder_constructs_region_only_when_missing_or_unbuilt(self):
        body = function_body(self.source, "_build_ember_scar_for_first_entry() -> bool:")
        self.assertIn("if not is_instance_valid(ember_scar_region):", body)
        self.assertIn("if not ember_scar_region.built:", body)
        self.assertIn("ember_scar_region.build(", body)
        self.assertIn("return ember_scar_region.built", body)

    def test_first_entry_builds_before_player_transition(self):
        body = function_body(self.source, "_enter_ember_scar() -> void:")
        build_guard = "if not _build_ember_scar_for_first_entry():"
        self.assertIn(build_guard, body)
        self.assertLess(body.index(build_guard), body.index("ember_scar_return_position = player.global_position"))
        self.assertIn("if in_ember_scar:\n\t\treturn", body)
        self.assertNotIn("or ember_scar_region == null", body)

    def test_save_restore_builds_and_activates_region(self):
        body = function_body(self.source, "_spawn_ember_scar(saved_quests: Dictionary = {}) -> void:")
        self.assertIn("if in_ember_scar:", body)
        self.assertIn("if _build_ember_scar_for_first_entry():", body)
        self.assertIn("ember_scar_region.set_active(true)", body)

    def test_region_signals_are_connected_without_duplicates(self):
        body = function_body(self.source, "_build_ember_scar_for_first_entry() -> bool:")
        for signal_name, callback in (
            ("enemy_defeated", "_on_ember_enemy_defeated"),
            ("boss_health_changed", "_on_ember_boss_health_changed"),
            ("boss_phase_changed", "_on_ember_boss_phase_changed"),
            ("boss_defeated", "_on_ember_boss_defeated"),
        ):
            self.assertIn(f"ember_scar_region.{signal_name}.is_connected", body)
            self.assertIn(callback, body)


if __name__ == "__main__":
    unittest.main()
