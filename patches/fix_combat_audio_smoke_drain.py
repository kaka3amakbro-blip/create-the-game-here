#!/usr/bin/env python3
"""Allow Godot's audio server to release stopped WAV playback objects before smoke-process exit."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ROOT / "tests/godot_smoke.gd"

OLD = "\tinstance.queue_free()\n\tawait process_frame\n\tquit(0)"
NEW = (
    "\tinstance.queue_free()\n"
    "\tawait process_frame\n"
    "\t# Let the audio server drain stopped AudioStreamPlaybackWAV references before SceneTree shutdown.\n"
    "\tawait create_timer(0.35, true, false, true).timeout\n"
    "\tawait process_frame\n"
    "\tquit(0)"
)

def main() -> None:
    source = SMOKE.read_text(encoding="utf-8")
    if NEW in source:
        print("COMBAT_AUDIO_SMOKE_DRAIN_ALREADY_CONFIGURED")
        return
    if source.count(OLD) != 1:
        raise SystemExit(f"Expected one final smoke teardown sequence; found {source.count(OLD)}.")
    SMOKE.write_text(source.replace(OLD, NEW, 1), encoding="utf-8")
    print("COMBAT_AUDIO_SMOKE_DRAIN_CONFIGURED")

if __name__ == "__main__":
    main()
