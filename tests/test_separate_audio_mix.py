"""Source regression coverage for the independently controlled audio mix."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = (ROOT / "project.godot").read_text(encoding="utf-8")
BUS_LAYOUT = (ROOT / "default_bus_layout.tres").read_text(encoding="utf-8")
LOCALE = (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8")
MENU = (ROOT / "scripts/ui/main_menu.gd").read_text(encoding="utf-8")
PLAYER = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")
SMOKE = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")


class SeparateAudioMixTests(unittest.TestCase):
    def test_godot_project_loads_a_four_bus_audio_layout(self):
        self.assertIn('[audio]\nbuses/default_bus_layout="res://default_bus_layout.tres"', PROJECT)
        for index, bus in enumerate(("Master", "Music", "SFX", "Ambience")):
            self.assertIn(f'bus/{index}/name = &"{bus}"', BUS_LAYOUT)
        self.assertIn('bus/1/send = &"Master"', BUS_LAYOUT)
        self.assertIn('bus/2/send = &"Master"', BUS_LAYOUT)
        self.assertIn('bus/3/send = &"Master"', BUS_LAYOUT)

    def test_volumes_are_saved_clamped_and_applied_to_real_audio_buses(self):
        for setting in ("music_volume", "sfx_volume", "ambience_volume"):
            self.assertIn(f'float(settings.get_value("audio", "{setting}"', LOCALE)
            self.assertIn(f'settings.set_value("audio", "{setting}"', LOCALE)
        self.assertIn('AudioServer.get_bus_index(bus_name)', LOCALE)
        self.assertIn('AudioServer.set_bus_volume_db(bus_index', LOCALE)
        self.assertIn('AudioServer.set_bus_mute(bus_index', LOCALE)
        self.assertIn('_apply_audio_mix()', LOCALE)

    def test_arabic_and_english_audio_controls_exist(self):
        for key in ("music_volume", "sfx_volume", "ambience_volume"):
            self.assertIn(f'"{key}":', LOCALE)
        self.assertIn('"music_volume": "مستوى الموسيقى"', LOCALE)
        self.assertIn('"music_volume": "Music volume"', LOCALE)

    def test_settings_screen_has_three_independent_scrollable_sliders(self):
        self.assertIn('scroll.name = "SettingsScroll"', MENU)
        self.assertIn('music_volume_slider.name = "MusicVolumeSlider"', MENU)
        self.assertIn('sfx_volume_slider.name = "SfxVolumeSlider"', MENU)
        self.assertIn('ambience_volume_slider.name = "AmbienceVolumeSlider"', MENU)
        self.assertIn('GameLocale.set_music_volume(value)', MENU)
        self.assertIn('GameLocale.set_sfx_volume(value)', MENU)
        self.assertIn('GameLocale.set_ambience_volume(value)', MENU)

    def test_combat_and_transformation_effects_use_the_sfx_bus(self):
        self.assertIn('voice.bus = "SFX"', PLAYER)
        self.assertIn('player.bus = "SFX"', PLAYER)

    def test_godot_smoke_checks_slider_persistence_and_real_bus_levels(self):
        self.assertIn("SEPARATE_AUDIO_MIX_RUNTIME_SMOKE_OK", SMOKE)
        self.assertIn('AudioServer.get_bus_index("Music")', SMOKE)
        self.assertIn('AudioServer.get_bus_index("SFX")', SMOKE)
        self.assertIn('AudioServer.get_bus_index("Ambience")', SMOKE)
        self.assertIn('voice.bus != "SFX"', SMOKE)


if __name__ == "__main__":
    unittest.main()
