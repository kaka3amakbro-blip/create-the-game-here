"""Regression tests for the five-region world-map UI connection."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD = ROOT / "scripts/ui/mobile_hud.gd"

class WorldMapPanelBuildTests(unittest.TestCase):
    def test_hud_builds_world_map_panel_after_adding_the_map_button(self):
        source = HUD.read_text(encoding="utf-8")
        anchor = '\troot.add_child(map_button)\n\t_build_world_map_panel(root)'
        self.assertIn(anchor, source)
        self.assertIn('world_map_panel.name = "WorldMapPanel"', source)
        self.assertIn('world_map_rows.name = "WorldMapRegionRows"', source)

    def test_map_panel_is_explicitly_hidden_until_the_player_opens_it(self):
        source = HUD.read_text(encoding="utf-8")
        self.assertIn("world_map_panel.visible = false", source)
        self.assertIn('"world_map":', source)
        self.assertIn("world_map_requested.emit()", source)
        self.assertIn("func update_world_map(regions: Array[Dictionary]) -> void:", source)

if __name__ == "__main__":
    unittest.main()
