#!/usr/bin/env python3
"""Release generated WAV streams and playback instances when the hero leaves a scene."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = ROOT / "scripts/player/player_controller.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"

CLEANUP_METHODS = '''func _on_transformation_audio_finished(audio_player: AudioStreamPlayer) -> void:
	if not is_instance_valid(audio_player):
		return
	audio_player.stop()
	audio_player.stream = null
	_transformation_audio_players.erase(audio_player)
	audio_player.queue_free()


func _release_combat_audio() -> void:
	# Invalidate any outstanding hit-stop continuation before restoring global time.
	_combat_hit_stop_ticket += 1
	if _combat_hit_stop_active:
		Engine.time_scale = _combat_restore_time_scale
		_combat_hit_stop_active = false
	if _combat_camera_tween != null and _combat_camera_tween.is_running():
		_combat_camera_tween.kill()
		_combat_camera_tween = null

	# stop() releases the live AudioStreamPlaybackWAV; clearing stream removes the
	# player's resource reference before the owning scene is destroyed.
	for voice: AudioStreamPlayer in _combat_audio_players:
		if is_instance_valid(voice):
			voice.stop()
			voice.stream = null
			voice.queue_free()
	for cue_player: AudioStreamPlayer in _transformation_audio_players:
		if is_instance_valid(cue_player):
			cue_player.stop()
			cue_player.stream = null
			cue_player.queue_free()

	_transformation_audio_players.clear()
	_combat_audio_players.clear()
	_combat_audio_bank.clear()
	_combat_audio_voice_index = 0
	print("COMBAT_AUDIO_RESOURCES_RELEASED")


func _exit_tree() -> void:
	_release_combat_audio()


'''

def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor, found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    player = PLAYER.read_text(encoding="utf-8")
    player = replace_once(
        player,
        "var _combat_audio_players: Array[AudioStreamPlayer] = []\n",
        "var _combat_audio_players: Array[AudioStreamPlayer] = []\n"
        "var _transformation_audio_players: Array[AudioStreamPlayer] = []\n",
        "transformation audio playback tracking",
    )
    if "func _release_combat_audio() -> void:" not in player:
        player = replace_once(
            player,
            "func _setup_combat_audio() -> void:\n",
            CLEANUP_METHODS + "func _setup_combat_audio() -> void:\n",
            "audio lifecycle helper insertion",
        )
    player = replace_once(
        player,
        "\tplayer.finished.connect(player.queue_free)\n\tplayer.play()\n",
        "\t_transformation_audio_players.append(player)\n"
        "\tplayer.finished.connect(_on_transformation_audio_finished.bind(player))\n"
        "\tplayer.play()\n",
        "transformation sound resource lifecycle",
    )
    PLAYER.write_text(player, encoding="utf-8")

    smoke = SMOKE.read_text(encoding="utf-8")
    smoke_anchor = '''\tprint("SMOKE_TEST_OK: all five connected regions, five regional bosses, three-seal final quest, rift/frozen/volcanic/mire weather, progression, equipment, save flow and four transformation cinematics.")
'''
    smoke_block = '''\t# Stop one active voice and release every synthesized WAV resource before shutdown.
\tplayer.call("_play_combat_sound", "heavy_swing", 1.0)
\tvar audio_voice_streams_before_release: int = 0
\tfor voice: AudioStreamPlayer in player.get("_combat_audio_players"):
\t\tif voice.stream != null:
\t\t\taudio_voice_streams_before_release += 1
\tplayer.call("_release_combat_audio")
\tvar remaining_voice_streams: int = 0
\tfor voice: AudioStreamPlayer in player.get("_combat_audio_players"):
\t\tif voice.stream != null:
\t\t\tremaining_voice_streams += 1
\tif audio_voice_streams_before_release <= 0 or remaining_voice_streams != 0 or not (player.get("_combat_audio_players") as Array).is_empty() or not (player.get("_combat_audio_bank") as Dictionary).is_empty() or not (player.get("_transformation_audio_players") as Array).is_empty():
\t\tpush_error("Combat audio resources were not detached and released before scene shutdown.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tprint("COMBAT_AUDIO_LIFECYCLE_SMOKE_OK: active voice stopped, WAV streams detached, playback pool and bank cleared.")

''' + smoke_anchor
    smoke = replace_once(smoke, smoke_anchor, smoke_block, "final combat audio lifecycle smoke")
    smoke = replace_once(
        smoke,
        '\tinstance.queue_free()\n\tquit(0)\n',
        '\tinstance.queue_free()\n\tawait process_frame\n\tquit(0)\n',
        "wait for queued scene resources to be freed before Godot shutdown",
    )
    SMOKE.write_text(smoke, encoding="utf-8")

    player_check = PLAYER.read_text(encoding="utf-8")
    smoke_check = SMOKE.read_text(encoding="utf-8")
    for marker in (
        "func _release_combat_audio() -> void:",
        "voice.stop()",
        "voice.stream = null",
        "_combat_audio_bank.clear()",
        "_combat_audio_players.clear()",
        "func _exit_tree() -> void:",
        "_transformation_audio_players.append(player)",
        "_on_transformation_audio_finished.bind(player)",
        "COMBAT_AUDIO_RESOURCES_RELEASED",
    ):
        if marker not in player_check:
            raise SystemExit(f"Missing combat audio lifecycle implementation: {marker}")
    for marker in (
        "COMBAT_AUDIO_LIFECYCLE_SMOKE_OK",
        "audio_voice_streams_before_release <= 0",
        "remaining_voice_streams != 0",
    ):
        if marker not in smoke_check:
            raise SystemExit(f"Missing audio cleanup runtime assertion: {marker}")
    print("COMBAT_AUDIO_RESOURCE_CLEANUP_AND_EXIT_TREE_HOOK_APPLIED")


if __name__ == "__main__":
    main()
