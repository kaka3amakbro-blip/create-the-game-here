"""Regression tests for the GameLocale singleton and player vector type."""
import re
import unittest
from pathlib import Path


class LocaleAndPlayerTypingTests(unittest.TestCase):
    def test_game_locale_is_available_to_game_scripts(self):
        locale = Path("scripts/systems/game_locale.gd").read_text(encoding="utf-8")
        project = Path("project.godot").read_text(encoding="utf-8")
        has_class = re.search(r"^\s*class_name\s+GameLocale\b", locale, re.MULTILINE)
        autoload = 'GameLocale="*res://scripts/systems/game_locale.gd"'
        self.assertTrue(has_class or autoload in project)

    def test_player_away_vector_does_not_use_unresolved_static_inference(self):
        source = Path("scripts/player/player_controller.gd").read_text(encoding="utf-8")
        self.assertNotRegex(source, re.compile(r"^\s*var\s+away\s*:=", re.MULTILINE))
        self.assertRegex(source, re.compile(r"^\s*var\s+away\s*=", re.MULTILINE))


if __name__ == "__main__":
    unittest.main()
