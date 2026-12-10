"""Regression tests for the Arabic-first five-region map and safe fast travel."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD = ROOT / "scripts/ui/mobile_hud.gd"
WORLD = ROOT / "scripts/world/verdant_reach.gd"
LOCALE = ROOT / "scripts/systems/game_locale.gd"


class WorldMapFastTravelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hud = HUD.read_text(encoding="utf-8")
        cls.world = WORLD.read_text(encoding="utf-8")
        cls.locale = LOCALE.read_text(encoding="utf-8")

    def test_world_map_has_five_region_rows_and_real_fast_travel_signal(self):
        self.assertIn("signal world_map_requested", self.hud)
        self.assertIn("signal fast_travel_requested(region_id: String)", self.hud)
        self.assertIn("func update_world_map(regions: Array[Dictionary])", self.hud)
        self.assertIn('travel_button.pressed.connect(func() -> void:', self.hud)
        self.assertIn("fast_travel_requested.emit(region_id)", self.hud)
        for key in ('"verdant"', '"ember"', '"frost"', '"mire"', '"citadel"'):
            self.assertIn(key, self.world)

    def test_map_reports_current_region_unlocks_and_discoveries(self):
        self.assertIn("func _current_region_id() -> String:", self.world)
        self.assertIn("func _count_region_discoveries(region_id: String) -> int:", self.world)
        self.assertIn('"current": current_id == "citadel"', self.world)
        self.assertIn('"details": "%s: %d / 3"', self.world)
        self.assertIn("discovered_landmarks.get(raw_id, false)", self.world)

    def test_fast_travel_requires_shrine_and_respects_story_unlocks(self):
        method = self.world.split("func _fast_travel_to_region(region_id: String) -> void:", 1)[1].split("func _spawn_hud()", 1)[0]
        self.assertIn("if not shrine_awakened:", method)
        self.assertIn("if region_data.is_empty() or not bool(region_data.get(\"unlocked\", false)):", method)
        self.assertIn("_enter_ember_scar()", method)
        self.assertIn("_enter_frostveil()", method)
        self.assertIn("_enter_drowned_mire()", method)
        self.assertIn("_enter_hollow_citadel()", method)

    def test_fast_travel_unwinds_through_saved_region_return_positions(self):
        method = self.world.split("func _fast_travel_to_region(region_id: String) -> void:", 1)[1].split("func _spawn_hud()", 1)[0]
        for leave in ("_leave_hollow_citadel()", "_leave_drowned_mire()", "_leave_frostveil()", "_leave_ember_scar()"):
            self.assertIn(leave, method)
        self.assertIn("if in_root_dungeon:\n\t\t_leave_root_dungeon()", method)

    def test_world_map_is_localized_in_arabic_and_english(self):
        self.assertIn('"world_map": "خريطة العالم"', self.locale)
        self.assertIn('"world_map": "World Map"', self.locale)
        self.assertIn('"region_verdant": "فيردانت ريتش — الغابة الخضراء"', self.locale)
        self.assertIn('"region_citadel": "Hollow Citadel — Rift Fortress"', self.locale)


if __name__ == "__main__":
    unittest.main()
