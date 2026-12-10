"""Regression test for draining Godot audio resources before smoke shutdown."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ROOT / "tests/godot_smoke.gd"
WORKFLOW = ROOT / ".github/workflows/android-build.yml"

class CombatAudioSmokeDrainTests(unittest.TestCase):
    def test_smoke_waits_for_audio_server_after_scene_is_freed(self):
        source = SMOKE.read_text(encoding="utf-8")
        teardown = source.rsplit("instance.queue_free()", 1)[1]
        self.assertIn("await process_frame", teardown)
        self.assertIn("await create_timer(0.35, true, false, true).timeout", teardown)
        self.assertIn("quit(0)", teardown)

    def test_ci_fails_if_godot_reports_objectdb_leaks(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("if grep -q 'ObjectDB instances were leaked' godot-smoke.log; then", workflow)
        self.assertIn("Godot smoke test reported leaked ObjectDB resources during shutdown.", workflow)

if __name__ == "__main__":
    unittest.main()
