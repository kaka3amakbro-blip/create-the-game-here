#!/usr/bin/env python3
"""Add independent Music/SFX/Ambience buses and saved volume controls."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(path: Path, source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one {label} anchor in {path}; found {count}.")
    result = source.replace(old, new, 1)
    path.write_text(result, encoding="utf-8")
    return result


def main() -> None:
    project_path = ROOT / "project.godot"
    project = project_path.read_text(encoding="utf-8")
    audio_setting = '[audio]\nbuses/default_bus_layout="res://default_bus_layout.tres"\n\n'
    if audio_setting not in project:
        if "[audio]\n" in project:
            project = replace_once(
                project_path, project, "[audio]\n", audio_setting, "audio project settings header"
            )
        else:
            project = replace_once(
                project_path, project, "[display]\n", audio_setting + "[display]\n", "audio project settings insertion"
            )
    project_path.write_text(project, encoding="utf-8")

    bus_layout = '''[gd_resource type="AudioBusLayout" format=3]

[resource]
bus/0/name = &"Master"
bus/0/solo = false
bus/0/mute = false
bus/0/bypass_fx = false
bus/0/volume_db = 0.0
bus/0/send = &""
bus/1/name = &"Music"
bus/1/solo = false
bus/1/mute = false
bus/1/bypass_fx = false
bus/1/volume_db = 0.0
bus/1/send = &"Master"
bus/2/name = &"SFX"
bus/2/solo = false
bus/2/mute = false
bus/2/bypass_fx = false
bus/2/volume_db = 0.0
bus/2/send = &"Master"
bus/3/name = &"Ambience"
bus/3/solo = false
bus/3/mute = false
bus/3/bypass_fx = false
bus/3/volume_db = 0.0
bus/3/send = &"Master"
'''
    bus_path = ROOT / "default_bus_layout.tres"
    if bus_path.exists() and bus_path.read_text(encoding="utf-8") != bus_layout:
        raise SystemExit("An existing default_bus_layout.tres differs from the expected project audio layout.")
    bus_path.write_text(bus_layout, encoding="utf-8")

    locale_path = ROOT / "scripts/systems/game_locale.gd"
    locale = locale_path.read_text(encoding="utf-8")
    locale = replace_once(
        locale_path,
        locale,
        "var reduced_camera_shake: bool = false\n",
        "var reduced_camera_shake: bool = false\n"
        "var music_volume: float = 0.80\n"
        "var sfx_volume: float = 1.0\n"
        "var ambience_volume: float = 0.75\n",
        "audio volume preference declarations",
    )
    locale = replace_once(
        locale_path,
        locale,
        '\treduced_camera_shake = bool(settings.get_value("accessibility", "reduced_camera_shake", false))\n',
        '\treduced_camera_shake = bool(settings.get_value("accessibility", "reduced_camera_shake", false))\n'
        '\tmusic_volume = clampf(float(settings.get_value("audio", "music_volume", 0.80)), 0.0, 1.0)\n'
        '\tsfx_volume = clampf(float(settings.get_value("audio", "sfx_volume", 1.0)), 0.0, 1.0)\n'
        '\tambience_volume = clampf(float(settings.get_value("audio", "ambience_volume", 0.75)), 0.0, 1.0)\n',
        "audio volume preference loading",
    )
    locale = replace_once(
        locale_path,
        locale,
        '\tsettings.set_value("accessibility", "reduced_camera_shake", reduced_camera_shake)\n',
        '\tsettings.set_value("accessibility", "reduced_camera_shake", reduced_camera_shake)\n'
        '\tsettings.set_value("audio", "music_volume", music_volume)\n'
        '\tsettings.set_value("audio", "sfx_volume", sfx_volume)\n'
        '\tsettings.set_value("audio", "ambience_volume", ambience_volume)\n',
        "audio volume preference saving",
    )
    locale = replace_once(
        locale_path,
        locale,
        'func set_reduced_camera_shake(value: bool) -> void:\n\treduced_camera_shake = value\n\tsave_preferences()\n',
        'func set_reduced_camera_shake(value: bool) -> void:\n\treduced_camera_shake = value\n\tsave_preferences()\n\n'
        'func _set_audio_bus_volume(bus_name: String, linear_volume: float) -> void:\n'
        '\tvar bus_index: int = AudioServer.get_bus_index(bus_name)\n'
        '\tif bus_index < 0:\n'
        '\t\tpush_warning("Audio bus is not configured: " + bus_name)\n'
        '\t\treturn\n'
        '\tvar safe_volume: float = clampf(linear_volume, 0.0, 1.0)\n'
        '\tAudioServer.set_bus_volume_db(bus_index, -80.0 if safe_volume <= 0.001 else linear_to_db(safe_volume))\n'
        '\tAudioServer.set_bus_mute(bus_index, safe_volume <= 0.001)\n\n'
        'func _apply_audio_mix() -> void:\n'
        '\t_set_audio_bus_volume("Music", music_volume)\n'
        '\t_set_audio_bus_volume("SFX", sfx_volume)\n'
        '\t_set_audio_bus_volume("Ambience", ambience_volume)\n\n'
        'func set_music_volume(value: float) -> void:\n'
        '\tmusic_volume = clampf(value, 0.0, 1.0)\n'
        '\t_apply_audio_mix()\n'
        '\tsave_preferences()\n\n'
        'func set_sfx_volume(value: float) -> void:\n'
        '\tsfx_volume = clampf(value, 0.0, 1.0)\n'
        '\t_apply_audio_mix()\n'
        '\tsave_preferences()\n\n'
        'func set_ambience_volume(value: float) -> void:\n'
        '\tambience_volume = clampf(value, 0.0, 1.0)\n'
        '\t_apply_audio_mix()\n'
        '\tsave_preferences()\n',
        "separate audio bus controls and setters",
    )
    locale = replace_once(
        locale_path,
        locale,
        '\tif settings.load(SETTINGS_PATH) != OK:\n\t\treturn\n',
        '\tif settings.load(SETTINGS_PATH) != OK:\n\t\t_apply_audio_mix()\n\t\treturn\n',
        "default audio mix application without a settings file",
    )
    locale = replace_once(
        locale_path,
        locale,
        '\tambience_volume = clampf(float(settings.get_value("audio", "ambience_volume", 0.75)), 0.0, 1.0)\n',
        '\tambience_volume = clampf(float(settings.get_value("audio", "ambience_volume", 0.75)), 0.0, 1.0)\n\t_apply_audio_mix()\n',
        "restored audio mix application",
    )
    locale = replace_once(
        locale_path,
        locale,
        '"reduced_camera_shake": "تقليل اهتزاز الكاميرا",',
        '"reduced_camera_shake": "تقليل اهتزاز الكاميرا", "music_volume": "مستوى الموسيقى", "sfx_volume": "مستوى المؤثرات الصوتية", "ambience_volume": "مستوى أجواء العالم",',
        "Arabic audio volume labels",
    )
    locale = replace_once(
        locale_path,
        locale,
        '"reduced_camera_shake": "Reduce camera shake",',
        '"reduced_camera_shake": "Reduce camera shake", "music_volume": "Music volume", "sfx_volume": "Sound effects volume", "ambience_volume": "World ambience volume",',
        "English audio volume labels",
    )
    locale_path.write_text(locale, encoding="utf-8")

    menu_path = ROOT / "scripts/ui/main_menu.gd"
    menu = menu_path.read_text(encoding="utf-8")
    menu = replace_once(
        menu_path,
        menu,
        "settings_popup.size = Vector2i(560, 620)",
        "settings_popup.size = Vector2i(560, 650)",
        "audio settings panel dimensions",
    )
    menu = replace_once(
        menu_path,
        menu,
        '\tvar column := VBoxContainer.new()\n\tcolumn.add_theme_constant_override("separation", 12)\n\tmargin.add_child(column)\n',
        '\tvar scroll := ScrollContainer.new()\n'
        '\tscroll.name = "SettingsScroll"\n'
        '\tscroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL\n'
        '\tscroll.size_flags_vertical = Control.SIZE_EXPAND_FILL\n'
        '\tmargin.add_child(scroll)\n'
        '\tvar column := VBoxContainer.new()\n'
        '\tcolumn.add_theme_constant_override("separation", 12)\n'
        '\tcolumn.size_flags_horizontal = Control.SIZE_EXPAND_FILL\n'
        '\tscroll.add_child(column)\n',
        "scrollable settings controls container",
    )
    audio_controls = '''\tvar music_volume_label := Label.new()
\tmusic_volume_label.text = GameLocale.t("music_volume")
\tcolumn.add_child(music_volume_label)
\tvar music_volume_slider := HSlider.new()
\tmusic_volume_slider.name = "MusicVolumeSlider"
\tmusic_volume_slider.min_value = 0.0
\tmusic_volume_slider.max_value = 1.0
\tmusic_volume_slider.step = 0.05
\tmusic_volume_slider.value = GameLocale.music_volume
\tmusic_volume_slider.value_changed.connect(func(value: float) -> void: GameLocale.set_music_volume(value))
\tcolumn.add_child(music_volume_slider)
\tvar sfx_volume_label := Label.new()
\tsfx_volume_label.text = GameLocale.t("sfx_volume")
\tcolumn.add_child(sfx_volume_label)
\tvar sfx_volume_slider := HSlider.new()
\tsfx_volume_slider.name = "SfxVolumeSlider"
\tsfx_volume_slider.min_value = 0.0
\tsfx_volume_slider.max_value = 1.0
\tsfx_volume_slider.step = 0.05
\tsfx_volume_slider.value = GameLocale.sfx_volume
\tsfx_volume_slider.value_changed.connect(func(value: float) -> void: GameLocale.set_sfx_volume(value))
\tcolumn.add_child(sfx_volume_slider)
\tvar ambience_volume_label := Label.new()
\tambience_volume_label.text = GameLocale.t("ambience_volume")
\tcolumn.add_child(ambience_volume_label)
\tvar ambience_volume_slider := HSlider.new()
\tambience_volume_slider.name = "AmbienceVolumeSlider"
\tambience_volume_slider.min_value = 0.0
\tambience_volume_slider.max_value = 1.0
\tambience_volume_slider.step = 0.05
\tambience_volume_slider.value = GameLocale.ambience_volume
\tambience_volume_slider.value_changed.connect(func(value: float) -> void: GameLocale.set_ambience_volume(value))
\tcolumn.add_child(ambience_volume_slider)
'''
    menu = replace_once(
        menu_path,
        menu,
        '\tcolumn.add_child(reduced_shake_toggle)\n\tvar quality_label := Label.new()\n',
        '\tcolumn.add_child(reduced_shake_toggle)\n' + audio_controls + '\tvar quality_label := Label.new()\n',
        "music SFX and ambience volume sliders",
    )
    menu_path.write_text(menu, encoding="utf-8")

    player_path = ROOT / "scripts/player/player_controller.gd"
    player = player_path.read_text(encoding="utf-8")
    player = replace_once(
        player_path,
        player,
        '\t\tvoice.volume_db = -8.0\n',
        '\t\tvoice.volume_db = -8.0\n\t\tvoice.bus = "SFX"\n',
        "pooled combat audio SFX routing",
    )
    player = replace_once(
        player_path,
        player,
        '\tplayer.volume_db = -5.0\n',
        '\tplayer.volume_db = -5.0\n\tplayer.bus = "SFX"\n',
        "transformation audio SFX routing",
    )
    player_path.write_text(player, encoding="utf-8")

    smoke_path = ROOT / "tests/godot_smoke.gd"
    smoke = smoke_path.read_text(encoding="utf-8")
    smoke = replace_once(
        smoke_path,
        smoke,
        '\tvar reduced_shake_toggle := menu_instance.find_child("ReducedCameraShakeToggle", true, false) as CheckButton\n',
        '\tvar reduced_shake_toggle := menu_instance.find_child("ReducedCameraShakeToggle", true, false) as CheckButton\n'
        '\tvar music_volume_slider := menu_instance.find_child("MusicVolumeSlider", true, false) as HSlider\n'
        '\tvar sfx_volume_slider := menu_instance.find_child("SfxVolumeSlider", true, false) as HSlider\n'
        '\tvar ambience_volume_slider := menu_instance.find_child("AmbienceVolumeSlider", true, false) as HSlider\n',
        "audio settings smoke slider lookups",
    )
    smoke = replace_once(
        smoke_path,
        smoke,
        'if left_toggle == null or touch_size_slider == null or reduced_shake_toggle == null or not is_equal_approx(touch_size_slider.min_value, 0.85) or not is_equal_approx(touch_size_slider.max_value, 1.20):',
        'if left_toggle == null or touch_size_slider == null or reduced_shake_toggle == null or music_volume_slider == null or sfx_volume_slider == null or ambience_volume_slider == null or not is_equal_approx(touch_size_slider.min_value, 0.85) or not is_equal_approx(touch_size_slider.max_value, 1.20):',
        "audio settings smoke slider requirements",
    )
    smoke = replace_once(
        smoke_path,
        smoke,
        '\treduced_shake_toggle.emit_signal("toggled", true)\n',
        '\treduced_shake_toggle.emit_signal("toggled", true)\n'
        '\tmusic_volume_slider.set_value_no_signal(0.45)\n'
        '\tmusic_volume_slider.emit_signal("value_changed", 0.45)\n'
        '\tsfx_volume_slider.set_value_no_signal(0.70)\n'
        '\tsfx_volume_slider.emit_signal("value_changed", 0.70)\n'
        '\tambience_volume_slider.set_value_no_signal(0.30)\n'
        '\tambience_volume_slider.emit_signal("value_changed", 0.30)\n',
        "audio sliders interactive smoke setting",
    )
    smoke = replace_once(
        smoke_path,
        smoke,
        'if not bool(locale.get("left_handed_controls")) or not is_equal_approx(float(locale.get("touch_control_scale")), 1.15) or not bool(locale.get("reduced_camera_shake")):',
        'if not bool(locale.get("left_handed_controls")) or not is_equal_approx(float(locale.get("touch_control_scale")), 1.15) or not bool(locale.get("reduced_camera_shake")) or not is_equal_approx(float(locale.get("music_volume")), 0.45) or not is_equal_approx(float(locale.get("sfx_volume")), 0.70) or not is_equal_approx(float(locale.get("ambience_volume")), 0.30):',
        "audio preferences persistence smoke assertion",
    )
    smoke = replace_once(
        smoke_path,
        smoke,
        '\tlocale.call("set_reduced_camera_shake", false)\n\tprint("MOBILE_ACCESSIBILITY_SETTINGS_SMOKE_OK: persisted left-handed layout, touch size and reduced camera shake.")\n',
        '\tlocale.call("set_reduced_camera_shake", false)\n'
        '\tvar music_bus_index: int = AudioServer.get_bus_index("Music")\n'
        '\tvar sfx_bus_index: int = AudioServer.get_bus_index("SFX")\n'
        '\tvar ambience_bus_index: int = AudioServer.get_bus_index("Ambience")\n'
        '\tif music_bus_index < 0 or sfx_bus_index < 0 or ambience_bus_index < 0 or not is_equal_approx(AudioServer.get_bus_volume_db(music_bus_index), linear_to_db(0.45)) or not is_equal_approx(AudioServer.get_bus_volume_db(sfx_bus_index), linear_to_db(0.70)) or not is_equal_approx(AudioServer.get_bus_volume_db(ambience_bus_index), linear_to_db(0.30)):\n'
        '\t\tpush_error("The separate music, SFX and ambience sliders did not change their actual Godot audio buses.")\n'
        '\t\tmenu_instance.queue_free()\n'
        '\t\tquit(1)\n'
        '\t\treturn\n'
        '\tlocale.call("set_music_volume", 0.80)\n'
        '\tlocale.call("set_sfx_volume", 1.0)\n'
        '\tlocale.call("set_ambience_volume", 0.75)\n'
        '\tprint("SEPARATE_AUDIO_MIX_RUNTIME_SMOKE_OK: Music, SFX and Ambience sliders persist and control their independent Godot buses.")\n'
        '\tprint("MOBILE_ACCESSIBILITY_SETTINGS_SMOKE_OK: persisted left-handed layout, touch size and reduced camera shake.")\n',
        "separate audio buses runtime assertion and default reset",
    )
    smoke = replace_once(
        smoke_path,
        smoke,
        '\tfor voice: AudioStreamPlayer in player.get("_combat_audio_players"):\n\t\tif voice.stream != null:\n\t\t\taudio_voice_streams_before_release += 1\n',
        '\tfor voice: AudioStreamPlayer in player.get("_combat_audio_players"):\n'
        '\t\tif voice.bus != "SFX":\n'
        '\t\t\tpush_error("A pooled combat sound is not routed through the independent SFX bus.")\n'
        '\t\t\tinstance.queue_free()\n'
        '\t\t\tquit(1)\n'
        '\t\t\treturn\n'
        '\t\tif voice.stream != null:\n\t\t\taudio_voice_streams_before_release += 1\n',
        "combat audio effects bus runtime check",
    )
    smoke_path.write_text(smoke, encoding="utf-8")
    print("SEPARATE_AUDIO_MIX_CONTROLS_APPLIED")


if __name__ == "__main__":
    main()
