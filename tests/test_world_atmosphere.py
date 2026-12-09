"""Regression tests for the Verdant Reach day/night and weather system."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class WorldAtmosphereTests(unittest.TestCase):
    def test_day_night_cycle_and_named_periods_exist(self):
        source = (ROOT / "scripts/systems/world_atmosphere.gd").read_text(encoding="utf-8")
        self.assertIn("const DAY_LENGTH_SECONDS: float = 720.0", source)
        self.assertIn("func get_period() -> String:", source)
        for period in ("dawn", "morning", "afternoon", "sunset", "night"):
            self.assertIn(f'"{period}"', source)
        self.assertIn("sky_material.sky_top_color", source)
        self.assertIn("sun_light.light_energy", source)

    def test_mobile_limited_weather_effects_and_states_exist(self):
        source = (ROOT / "scripts/systems/world_atmosphere.gd").read_text(encoding="utf-8")
        for weather in ("clear", "mist", "rain", "storm"):
            self.assertIn(f'"{weather}"', source)
        self.assertIn("rain_particles.amount = 320", source)
        self.assertIn("world_environment.fog_enabled", source)
        self.assertIn("lightning_flash_time", source)
        self.assertIn("func set_weather(next_weather: String) -> void:", source)

    def test_time_and_weather_state_are_persisted_and_restored(self):
        save = (ROOT / "scripts/systems/save_manager.gd").read_text(encoding="utf-8")
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        self.assertIn('"atmosphere": data.get_value("world", "atmosphere", {})', save)
        self.assertIn("world_atmosphere.get_state()", world)
        self.assertIn("world_atmosphere.restore_state(saved_state)", world)
        self.assertIn('data.set_value("world", "atmosphere", atmosphere_data.duplicate(true))', save)

    def test_hud_displays_localized_clock_and_weather(self):
        hud = (ROOT / "scripts/ui/mobile_hud.gd").read_text(encoding="utf-8")
        locale = (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8")
        self.assertIn('atmosphere_label.name = "AtmosphereLabel"', hud)
        self.assertIn("func update_atmosphere(hour: float, period: String, weather_id: String) -> void:", hud)
        for key in ("time_dawn", "time_night", "weather_mist", "weather_rain", "weather_storm"):
            self.assertIn(f'"{key}"', locale)

    def test_godot_smoke_exercises_weather_and_clock_restore(self):
        source = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        for marker in (
            "ATMOSPHERE_SMOKE_OK",
            'get_node_or_null("WorldAtmosphere")',
            'atmosphere.set_time_of_day(12.0)',
            'atmosphere.set_weather("rain")',
            'atmosphere.set_weather("storm")',
            "atmosphere.restore_state(atmosphere_snapshot)",
            'get_node_or_null("HUDRoot/AtmosphereLabel")',
        ):
            self.assertIn(marker, source)


if __name__ == "__main__":
    unittest.main()
