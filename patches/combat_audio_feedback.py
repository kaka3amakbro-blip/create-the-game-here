"""Add generated combat sounds, true-damage numbers, camera shake and guarded micro hit-stop."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = ROOT / "scripts/player/player_controller.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"
FEEDBACK_TEST = ROOT / "tests/test_combat_hit_feedback.py"
AUDIO_TEST = ROOT / "tests/test_combat_audio_feedback.py"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    player = PLAYER.read_text(encoding="utf-8")
    player = replace_once(
        player,
        "var progression: PlayerProgression\n",
        "var progression: PlayerProgression\n"
        "var _combat_audio_bank: Dictionary = {}\n"
        "var _combat_audio_players: Array[AudioStreamPlayer] = []\n"
        "var _combat_audio_voice_index: int = 0\n"
        "var _combat_camera_tween: Tween\n"
        "var _combat_hit_stop_ticket: int = 0\n"
        "var _combat_hit_stop_active: bool = false\n"
        "var _combat_restore_time_scale: float = 1.0\n",
        "combat feedback fields",
    )
    player = replace_once(
        player,
        "\tcinematic_camera.make_current()\n",
        "\tcinematic_camera.make_current()\n\t_setup_combat_audio()\n",
        "combat audio startup",
    )

    helpers = '''func _setup_combat_audio() -> void:
	for voice_index in range(4):
		var voice := AudioStreamPlayer.new()
		voice.name = "CombatAudioVoice%d" % voice_index
		voice.volume_db = -8.0
		add_child(voice)
		_combat_audio_players.append(voice)
	for sound_name in ["light_swing", "heavy_swing", "bow_release", "impact", "heavy_impact", "parry", "block"]:
		_combat_audio_bank[sound_name] = _make_combat_sound(sound_name)

func _make_combat_sound(sound_name: String) -> AudioStreamWAV:
	var duration: float = 0.12
	var start_frequency: float = 520.0
	var end_frequency: float = 150.0
	var tone_mix: float = 0.56
	var noise_mix: float = 0.10
	var decay: float = 2.2
	match sound_name:
		"heavy_swing":
			duration = 0.18
			start_frequency = 340.0
			end_frequency = 70.0
			tone_mix = 0.48
			noise_mix = 0.28
			decay = 1.8
		"bow_release":
			duration = 0.14
			start_frequency = 960.0
			end_frequency = 260.0
			tone_mix = 0.50
			noise_mix = 0.14
			decay = 2.8
		"impact":
			duration = 0.11
			start_frequency = 190.0
			end_frequency = 42.0
			tone_mix = 0.55
			noise_mix = 0.38
			decay = 2.6
		"heavy_impact":
			duration = 0.20
			start_frequency = 145.0
			end_frequency = 32.0
			tone_mix = 0.68
			noise_mix = 0.42
			decay = 1.8
		"parry":
			duration = 0.22
			start_frequency = 1120.0
			end_frequency = 310.0
			tone_mix = 0.72
			noise_mix = 0.13
			decay = 1.9
		"block":
			duration = 0.13
			start_frequency = 285.0
			end_frequency = 92.0
			tone_mix = 0.48
			noise_mix = 0.30
			decay = 2.5
	var sample_count: int = maxi(1, int(22050.0 * duration))
	var pcm := PackedByteArray()
	pcm.resize(sample_count * 2)
	var phase: float = 0.0
	for sample_index in range(sample_count):
		var progress: float = float(sample_index) / float(maxi(1, sample_count - 1))
		var frequency: float = lerpf(start_frequency, end_frequency, progress)
		phase += TAU * frequency / 22050.0
		var envelope: float = pow(maxf(0.0, 1.0 - progress), decay)
		var noise: float = sin(float(sample_index) * 12.9898) * cos(float(sample_index) * 78.233)
		var sample_value: float = clampf((sin(phase) * tone_mix + noise * noise_mix) * envelope, -1.0, 1.0)
		pcm.encode_s16(sample_index * 2, int(round(sample_value * 32767.0)))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = 22050
	stream.stereo = false
	stream.data = pcm
	return stream

func _play_combat_sound(sound_name: String, pitch: float = 1.0) -> void:
	if not _combat_audio_bank.has(sound_name) or _combat_audio_players.is_empty():
		return
	var voice: AudioStreamPlayer = _combat_audio_players[_combat_audio_voice_index]
	_combat_audio_voice_index = (_combat_audio_voice_index + 1) % _combat_audio_players.size()
	voice.stop()
	voice.stream = _combat_audio_bank[sound_name] as AudioStreamWAV
	voice.pitch_scale = clampf(pitch, 0.78, 1.28)
	voice.play()

func _apply_combat_camera_shake(strength: float) -> void:
	if not is_instance_valid(cinematic_camera) or transformation_cinematic:
		return
	if _combat_camera_tween != null and _combat_camera_tween.is_running():
		_combat_camera_tween.kill()
	var amplitude: float = clampf(strength, 0.0, 0.40)
	cinematic_camera.h_offset = 0.0
	cinematic_camera.v_offset = 0.0
	_combat_camera_tween = create_tween()
	_combat_camera_tween.tween_property(cinematic_camera, "h_offset", amplitude, 0.026)
	_combat_camera_tween.parallel().tween_property(cinematic_camera, "v_offset", amplitude * 0.5, 0.026)
	_combat_camera_tween.tween_property(cinematic_camera, "h_offset", -amplitude * 0.5, 0.042)
	_combat_camera_tween.parallel().tween_property(cinematic_camera, "v_offset", -amplitude * 0.22, 0.042)
	_combat_camera_tween.tween_property(cinematic_camera, "h_offset", 0.0, 0.075)
	_combat_camera_tween.parallel().tween_property(cinematic_camera, "v_offset", 0.0, 0.075)

func _request_combat_hit_stop(duration: float, slow_scale: float) -> void:
	if not _combat_hit_stop_active:
		_combat_restore_time_scale = Engine.time_scale
	_combat_hit_stop_active = true
	_combat_hit_stop_ticket += 1
	var ticket: int = _combat_hit_stop_ticket
	Engine.time_scale = minf(Engine.time_scale, slow_scale)
	await get_tree().create_timer(duration, true, false, true).timeout
	if ticket == _combat_hit_stop_ticket:
		Engine.time_scale = _combat_restore_time_scale
		_combat_hit_stop_active = false

'''
    if "func _setup_combat_audio() -> void:" not in player:
        player = replace_once(player, "func _setup_input_map() -> void:\n", helpers + "func _setup_input_map() -> void:\n", "combat audio helper methods")

    # Play a weapon-specific sweep before the attack's hit query/raycast.
    player = replace_once(
        player,
        '\tif str(weapon_profile.get("style", "melee")) == "ranged":\n',
        '\tvar is_ranged_style := str(weapon_profile.get("style", "melee")) == "ranged"\n'
        '\t_play_combat_sound("bow_release" if is_ranged_style else ("heavy_swing" if heavy else "light_swing"), 0.95 if heavy else 1.04)\n'
        '\tif str(weapon_profile.get("style", "melee")) == "ranged":\n',
        "weapon swing sound routing",
    )

    player = replace_once(
        player,
        "func _spawn_combat_hit_feedback(target: Node3D, direction: Vector3, heavy: bool) -> void:\n",
        "func _spawn_combat_hit_feedback(target: Node3D, direction: Vector3, heavy: bool, damage: float = 0.0, play_sound: bool = true) -> void:\n",
        "combat impact helper damage signature",
    )
    player = replace_once(
        player,
        '\tring_tween.chain().tween_callback(ring.queue_free)\n',
        '\tring_tween.chain().tween_callback(ring.queue_free)\n'
        '\tvar damage_number := Label3D.new()\n'
        '\tdamage_number.name = "CombatDamageNumber"\n'
        '\tdamage_number.text = str(int(round(damage)))\n'
        '\tdamage_number.font_size = 48 if heavy else 38\n'
        '\tdamage_number.pixel_size = 0.005\n'
        '\tdamage_number.billboard = BaseMaterial3D.BILLBOARD_ENABLED\n'
        '\tdamage_number.no_depth_test = true\n'
        '\tdamage_number.outline_size = 10\n'
        '\tdamage_number.outline_modulate = Color(0.06, 0.03, 0.02, 0.98)\n'
        '\tdamage_number.modulate = Color(accent.r, accent.g, accent.b, 1.0)\n'
        '\teffect_parent.add_child(damage_number)\n'
        '\tdamage_number.global_position = impact_position + Vector3.UP * 0.55\n'
        '\tvar number_tween := create_tween()\n'
        '\tnumber_tween.set_parallel(true)\n'
        '\tnumber_tween.tween_property(damage_number, "global_position", damage_number.global_position + Vector3.UP * 0.78, 0.58).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)\n'
        '\tnumber_tween.tween_property(damage_number, "modulate", Color(accent.r, accent.g, accent.b, 0.0), 0.58).set_delay(0.12)\n'
        '\tnumber_tween.chain().tween_callback(damage_number.queue_free)\n'
        '\tif play_sound:\n'
        '\t\t_play_combat_sound("heavy_impact" if heavy else "impact", 1.0 if heavy else 1.08)\n'
        '\t_apply_combat_camera_shake(0.26 if heavy else 0.13)\n'
        '\tif heavy:\n'
        '\t\t_request_combat_hit_stop(0.042, 0.15)\n',
        "impact damage label audio and camera response",
    )

    for old, new, label in [
        ('_spawn_combat_hit_feedback(target as Node3D, attack_direction, heavy)', '_spawn_combat_hit_feedback(target as Node3D, attack_direction, heavy, damage)', 'melee damage argument'),
        ('_spawn_combat_hit_feedback(target as Node3D, attack_direction, false)', '_spawn_combat_hit_feedback(target as Node3D, attack_direction, false, damage)', 'bow damage argument'),
        ('_spawn_combat_hit_feedback(target as Node3D, burst_direction, true)', '_spawn_combat_hit_feedback(target as Node3D, burst_direction, true, 42.0 + float(form) * 9.0)', 'Rift Burst damage argument'),
    ]:
        if old in player:
            player = replace_once(player, old, new, label)
        elif new not in player:
            raise SystemExit(f"Missing {label} source call.")

    # Parry sound and time response on activation and on a successful counter.
    player = replace_once(
        player,
        '\tif visual.has_method("play_parry"):\n\t\tvisual.call("play_parry")\n',
        '\tif visual.has_method("play_parry"):\n\t\tvisual.call("play_parry")\n'
        '\t_play_combat_sound("parry", 1.0)\n'
        '\t_apply_combat_camera_shake(0.28)\n'
        '\t_request_combat_hit_stop(0.045, 0.14)\n',
        "parry audio response",
    )
    player = replace_once(
        player,
        '\tif parry_window > 0.0:\n\t\tparry_window = 0.0\n',
        '\tif parry_window > 0.0:\n\t\tparry_window = 0.0\n'
        '\t\t_play_combat_sound("parry", 1.15)\n'
        '\t\t_apply_combat_camera_shake(0.36)\n'
        '\t\t_request_combat_hit_stop(0.055, 0.12)\n',
        "successful parry counter feedback",
    )
    player = replace_once(
        player,
        '\t\tif is_instance_valid(counter_target) and counter_target.has_method("receive_damage"):\n'
        '\t\t\tcounter_target.call("receive_damage", 24.0)\n',
        '\t\tif is_instance_valid(counter_target) and counter_target.has_method("receive_damage"):\n'
        '\t\t\tcounter_target.call("receive_damage", 24.0)\n'
        '\t\t\t_spawn_combat_hit_feedback(counter_target, Vector3.UP, true, 24.0)\n',
        "counter attack impact",
    )

    # A hit on the player uses the same visual number but keeps block/body audio distinct.
    player = replace_once(
        player,
        '\tif blocking:\n\t\tvar guard_cost := amount * (1.0 if has_progression_skill("iron_guard") else 1.25)\n',
        '\tvar was_blocking := blocking\n\tif blocking:\n\t\tvar guard_cost := amount * (1.0 if has_progression_skill("iron_guard") else 1.25)\n',
        "capture guard state",
    )
    player = replace_once(
        player,
        '\tif visual.has_method("play_hit_reaction"):\n'
        '\t\tvisual.call("play_hit_reaction")\n'
        '\thealth_changed.emit(health, max_health)\n',
        '\tif visual.has_method("play_hit_reaction"):\n'
        '\t\tvisual.call("play_hit_reaction")\n'
        '\t_spawn_combat_hit_feedback(self, Vector3.BACK if source_position == Vector3.ZERO else global_position - source_position, amount >= 18.0, amount, false)\n'
        '\tif was_blocking:\n'
        '\t\t_play_combat_sound("block", 0.92)\n'
        '\t\t_apply_combat_camera_shake(0.10)\n'
        '\telse:\n'
        '\t\t_play_combat_sound("heavy_impact" if amount >= 18.0 else "impact", 0.88)\n'
        '\t\t_apply_combat_camera_shake(0.22 if amount < 18.0 else 0.32)\n'
        '\thealth_changed.emit(health, max_health)\n',
        "player hit and guard response",
    )
    PLAYER.write_text(player, encoding="utf-8")

    smoke = SMOKE.read_text(encoding="utf-8")
    smoke_anchor = 'print("COMBAT_IMPACT_VFX_SMOKE_OK: pooled-budget GPU sparks and expanding emissive contact ring.")\n'
    smoke_add = (
        '\tplayer.call("_spawn_combat_hit_feedback", front_target, Vector3.RIGHT, true, 37.0)\n'
        '\tawait process_frame\n'
        '\tvar found_damage_number := false\n'
        '\tfor damage_node in instance.find_children("CombatDamageNumber", "Label3D", true, false):\n'
        '\t\tif str(damage_node.text) == "37":\n'
        '\t\t\tfound_damage_number = true\n'
        '\t\t\tbreak\n'
        '\tvar audio_bank: Dictionary = player.get("_combat_audio_bank")\n'
        '\tvar audio_voices: Array = player.get("_combat_audio_players")\n'
        '\tprint("COMBAT_AUDIO_DIAGNOSTIC damage=", found_damage_number, " sounds=", audio_bank.size(), " voices=", audio_voices.size(), " current_scene=", get_tree().current_scene != null)\n'
        '\tif not found_damage_number or audio_bank.size() < 7 or audio_voices.size() < 4:\n'
        '\t\tpush_error("Combat hits must show floating true-damage numbers and initialize the seven-sound, four-voice audio bank.")\n'
        '\t\tinstance.queue_free()\n'
        '\t\tquit(1)\n'
        '\t\treturn\n'
        '\tplayer.call("_play_combat_sound", "parry", 1.0)\n'
        '\tif not player.has_method("_apply_combat_camera_shake") or not player.has_method("_request_combat_hit_stop"):\n'
        '\t\tpush_error("Parry and heavy impacts must provide camera response and guarded hit-stop.")\n'
        '\t\tinstance.queue_free()\n'
        '\t\tquit(1)\n'
        '\t\treturn\n'
        '\tprint("COMBAT_AUDIO_FEEDBACK_SMOKE_OK: seven synthesized combat sounds, four voices, floating true-damage labels, camera shake and guarded hit-stop.")\n'
    )
    if "COMBAT_AUDIO_FEEDBACK_SMOKE_OK" not in smoke:
        smoke = replace_once(smoke, smoke_anchor, smoke_anchor + smoke_add, "combat audio and damage-number smoke check")
    SMOKE.write_text(smoke, encoding="utf-8")

    feedback_test = FEEDBACK_TEST.read_text(encoding="utf-8")
    feedback_test = replace_once(
        feedback_test,
        'self.assertIn("func _spawn_combat_hit_feedback(target: Node3D, direction: Vector3, heavy: bool)", source)',
        'self.assertIn("func _spawn_combat_hit_feedback(target: Node3D, direction: Vector3, heavy: bool, damage: float = 0.0, play_sound: bool = true)", source)',
        "impact helper signature regression assertion",
    )
    feedback_test = replace_once(
        feedback_test,
        'self.assertIn("_spawn_combat_hit_feedback(target as Node3D, attack_direction, heavy)", source)',
        'self.assertIn("_spawn_combat_hit_feedback(target as Node3D, attack_direction, heavy, damage)", source)',
        "melee damage argument regression assertion",
    )
    feedback_test = replace_once(
        feedback_test,
        'self.assertIn("_spawn_combat_hit_feedback(target as Node3D, attack_direction, false)", source)',
        'self.assertIn("_spawn_combat_hit_feedback(target as Node3D, attack_direction, false, damage)", source)',
        "bow damage argument regression assertion",
    )
    feedback_test = replace_once(
        feedback_test,
        'self.assertIn("_spawn_combat_hit_feedback(target as Node3D, burst_direction, true)", source)',
        'self.assertIn("_spawn_combat_hit_feedback(target as Node3D, burst_direction, true, 42.0 + float(form) * 9.0)", source)',
        "Rift Burst damage argument regression assertion",
    )
    FEEDBACK_TEST.write_text(feedback_test, encoding="utf-8")

    AUDIO_TEST.write_text(
        '''"""Source checks for generated combat sound, hit-stop and floating damage labels."""\n'''
        'import unittest\n'
        'from pathlib import Path\n\n'
        'ROOT = Path(__file__).resolve().parents[1]\n\n\n'
        'class CombatAudioFeedbackTests(unittest.TestCase):\n'
        '    def test_original_combat_sounds_are_synthesized_as_pcm_wav(self):\n'
        '        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")\n'
        '        for sound in ("light_swing", "heavy_swing", "bow_release", "impact", "heavy_impact", "parry", "block"):\n'
        '            self.assertIn(f"\\"{sound}\\"", source)\n'
        '        self.assertIn("AudioStreamWAV.FORMAT_16_BITS", source)\n'
        '        self.assertIn("pcm.encode_s16", source)\n'
        '        self.assertIn("_combat_audio_players: Array[AudioStreamPlayer] = []", source)\n\n'
        '    def test_hits_display_the_applied_damage_number_and_create_camera_feedback(self):\n'
        '        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")\n'
        '        self.assertIn(\'damage_number.name = "CombatDamageNumber"\', source)\n'
        '        self.assertIn("damage_number.text = str(int(round(damage)))", source)\n'
        '        self.assertIn("func _apply_combat_camera_shake(strength: float)", source)\n\n'
        '    def test_hit_stop_restores_original_time_scale_after_unscaled_timer(self):\n'
        '        source = (ROOT / "scripts/player/player_controller.gd").read_text(encoding="utf-8")\n'
        '        self.assertIn("func _request_combat_hit_stop(duration: float, slow_scale: float)", source)\n'
        '        self.assertIn("create_timer(duration, true, false, true)", source)\n'
        '        self.assertIn("_combat_hit_stop_ticket", source)\n\n'
        '    def test_godot_smoke_checks_damage_label_audio_pool_camera_and_hit_stop(self):\n'
        '        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")\n'
        '        self.assertIn("COMBAT_AUDIO_FEEDBACK_SMOKE_OK", smoke)\n'
        '        self.assertIn("audio_bank.size() < 7", smoke)\n'
        '        self.assertIn("found_damage_number", smoke)\n\n\n'
        'if __name__ == "__main__":\n'
        '    unittest.main()\n',
        encoding="utf-8",
    )
    print("COMBAT_AUDIO_FEEDBACK_APPLIED")
    print("COMBAT_DAMAGE_NUMBERS_SMOKE_APPLIED")


if __name__ == "__main__":
    main()