"""Regression tests for explicit disposal of generated combat AudioStream resources."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = ROOT / "scripts/player/player_controller.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"


class CombatAudioLifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.player = PLAYER.read_text(encoding="utf-8")
        cls.smoke = SMOKE.read_text(encoding="utf-8")

    def test_player_exit_stops_playback_and_detaches_wav_streams(self):
        cleanup = self.player.split("func _release_combat_audio() -> void:", 1)[1].split("func _exit_tree()", 1)[0]
        self.assertIn("voice.stop()", cleanup)
        self.assertIn("voice.stream = null", cleanup)
        self.assertIn("voice.queue_free()", cleanup)
        self.assertIn("cue_player.stop()", cleanup)
        self.assertIn("cue_player.stream = null", cleanup)
        self.assertIn("_combat_audio_bank.clear()", cleanup)
        self.assertIn("_combat_audio_players.clear()", cleanup)
        self.assertIn("_transformation_audio_players.clear()", cleanup)

    def test_player_scene_exit_always_invokes_the_audio_cleanup(self):
        self.assertIn("func _exit_tree() -> void:", self.player)
        self.assertIn("_release_combat_audio()", self.player)
        self.assertIn("COMBAT_AUDIO_RESOURCES_RELEASED", self.player)

    def test_transformation_cues_are_tracked_and_removed_after_playback(self):
        self.assertIn("_transformation_audio_players.append(player)", self.player)
        self.assertIn("_on_transformation_audio_finished.bind(player)", self.player)
        self.assertIn("audio_player.stream = null", self.player)
        self.assertIn("_transformation_audio_players.erase(audio_player)", self.player)

    def test_godot_smoke_releases_active_voice_bank_before_quit(self):
        self.assertIn("COMBAT_AUDIO_LIFECYCLE_SMOKE_OK", self.smoke)
        self.assertIn('player.call("_play_combat_sound", "heavy_swing", 1.0)', self.smoke)
        self.assertIn('player.call("_release_combat_audio")', self.smoke)
        self.assertIn("remaining_voice_streams != 0", self.smoke)
        final_teardown = self.smoke.rsplit('instance.queue_free()', 1)[1]
        self.assertIn("await process_frame", final_teardown)
        self.assertIn("quit(0)", final_teardown)


if __name__ == "__main__":
    unittest.main()
