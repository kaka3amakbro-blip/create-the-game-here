#!/usr/bin/env python3
"""Add a persistent reduced-camera-shake accessibility option and runtime checks."""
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
    locale_path = ROOT / "scripts/systems/game_locale.gd"
    locale = locale_path.read_text(encoding="utf-8")
    locale = replace_once(
        locale_path,
        locale,
        "var touch_control_scale: float = 1.0\n",
        "var touch_control_scale: float = 1.0\nvar reduced_camera_shake: bool = false\n",
        "reduced camera shake preference declaration",
    )
    locale = replace_once(
        locale_path,
        locale,
        '\ttouch_control_scale = clampf(float(settings.get_value("controls", "touch_control_scale", 1.0)), 0.85, 1.20)\n',
        '\ttouch_control_scale = clampf(float(settings.get_value("controls", "touch_control_scale", 1.0)), 0.85, 1.20)\n'
        '\treduced_camera_shake = bool(settings.get_value("accessibility", "reduced_camera_shake", false))\n',
        "reduced camera shake preference loading",
    )
    locale = replace_once(
        locale_path,
        locale,
        '\tsettings.set_value("controls", "touch_control_scale", touch_control_scale)\n',
        '\tsettings.set_value("controls", "touch_control_scale", touch_control_scale)\n'
        '\tsettings.set_value("accessibility", "reduced_camera_shake", reduced_camera_shake)\n',
        "reduced camera shake preference saving",
    )
    locale = replace_once(
        locale_path,
        locale,
        'func set_touch_control_scale(value: float) -> void:\n\ttouch_control_scale = clampf(value, 0.85, 1.20)\n\tsave_preferences()\n',
        'func set_touch_control_scale(value: float) -> void:\n\ttouch_control_scale = clampf(value, 0.85, 1.20)\n\tsave_preferences()\n\n'
        'func set_reduced_camera_shake(value: bool) -> void:\n\treduced_camera_shake = value\n\tsave_preferences()\n',
        "reduced camera shake preference setter",
    )
    locale = replace_once(
        locale_path,
        locale,
        '"touch_control_size": "حجم أزرار اللمس",',
        '"touch_control_size": "حجم أزرار اللمس", "reduced_camera_shake": "تقليل اهتزاز الكاميرا",',
        "Arabic reduced camera shake label",
    )
    locale = replace_once(
        locale_path,
        locale,
        '"touch_control_size": "Touch control size",',
        '"touch_control_size": "Touch control size", "reduced_camera_shake": "Reduce camera shake",',
        "English reduced camera shake label",
    )
    locale_path.write_text(locale, encoding="utf-8")

    menu_path = ROOT / "scripts/ui/main_menu.gd"
    menu = menu_path.read_text(encoding="utf-8")
    menu = replace_once(
        menu_path,
        menu,
        'settings_popup.size = Vector2i(560, 560)',
        'settings_popup.size = Vector2i(560, 620)',
        "settings popup accessibility height",
    )
    menu = replace_once(
        menu_path,
        menu,
        '\tcolumn.add_child(touch_size_slider)\n\tvar quality_label := Label.new()\n',
        '\tcolumn.add_child(touch_size_slider)\n'
        '\tvar reduced_shake_toggle := CheckButton.new()\n'
        '\treduced_shake_toggle.name = "ReducedCameraShakeToggle"\n'
        '\treduced_shake_toggle.text = GameLocale.t("reduced_camera_shake")\n'
        '\treduced_shake_toggle.button_pressed = GameLocale.reduced_camera_shake\n'
        '\treduced_shake_toggle.toggled.connect(func(value: bool) -> void: GameLocale.set_reduced_camera_shake(value))\n'
        '\tcolumn.add_child(reduced_shake_toggle)\n'
        '\tvar quality_label := Label.new()\n',
        "reduced camera shake settings toggle",
    )
    menu_path.write_text(menu, encoding="utf-8")

    player_path = ROOT / "scripts/player/player_controller.gd"
    player = player_path.read_text(encoding="utf-8")
    player = replace_once(
        player_path,
        player,
        'func _apply_combat_camera_shake(strength: float) -> void:\n',
        'func _get_combat_camera_shake_amplitude(strength: float) -> float:\n'
        '\tvar locale: Node = get_node_or_null("/root/GameLocale")\n\tvar reduce_motion: bool = locale != null and bool(locale.get("reduced_camera_shake"))\n\tvar shake_scale: float = 0.25 if reduce_motion else 1.0\n'
        '\treturn clampf(strength * shake_scale, 0.0, 0.40)\n\n'
        'func _apply_combat_camera_shake(strength: float) -> void:\n',
        "combat camera shake amplitude helper",
    )
    player = replace_once(
        player_path,
        player,
        '\tvar amplitude: float = clampf(strength, 0.0, 0.40)\n',
        '\tvar amplitude: float = _get_combat_camera_shake_amplitude(strength)\n',
        "combat camera shake reduced-motion scaling",
    )
    player_path.write_text(player, encoding="utf-8")

    smoke_path = ROOT / "tests/godot_smoke.gd"
    smoke = smoke_path.read_text(encoding="utf-8")
    smoke = replace_once(
        smoke_path,
        smoke,
        '\tvar touch_size_slider := menu_instance.find_child("TouchControlSizeSlider", true, false) as HSlider\n',
        '\tvar touch_size_slider := menu_instance.find_child("TouchControlSizeSlider", true, false) as HSlider\n'
        '\tvar reduced_shake_toggle := menu_instance.find_child("ReducedCameraShakeToggle", true, false) as CheckButton\n',
        "reduced shake settings smoke lookup",
    )
    smoke = replace_once(
        smoke_path,
        smoke,
        'if left_toggle == null or touch_size_slider == null or not is_equal_approx(touch_size_slider.min_value, 0.85) or not is_equal_approx(touch_size_slider.max_value, 1.20):',
        'if left_toggle == null or touch_size_slider == null or reduced_shake_toggle == null or not is_equal_approx(touch_size_slider.min_value, 0.85) or not is_equal_approx(touch_size_slider.max_value, 1.20):',
        "reduced shake settings smoke requirement",
    )
    smoke = replace_once(
        smoke_path,
        smoke,
        '\ttouch_size_slider.emit_signal("value_changed", 1.15)\n',
        '\ttouch_size_slider.emit_signal("value_changed", 1.15)\n'
        '\treduced_shake_toggle.set_pressed_no_signal(true)\n'
        '\treduced_shake_toggle.emit_signal("toggled", true)\n',
        "reduced shake settings toggle interaction",
    )
    smoke = replace_once(
        smoke_path,
        smoke,
        'if not bool(locale.get("left_handed_controls")) or not is_equal_approx(float(locale.get("touch_control_scale")), 1.15):',
        'if not bool(locale.get("left_handed_controls")) or not is_equal_approx(float(locale.get("touch_control_scale")), 1.15) or not bool(locale.get("reduced_camera_shake")):',
        "reduced shake preference persistence assertion",
    )
    smoke = replace_once(
        smoke_path,
        smoke,
        '\tlocale.call("set_touch_control_scale", 1.0)\n\tprint("MOBILE_ACCESSIBILITY_SETTINGS_SMOKE_OK: persisted left-handed layout and adjustable touch controls.")\n',
        '\tlocale.call("set_touch_control_scale", 1.0)\n'
        '\tlocale.call("set_reduced_camera_shake", false)\n'
        '\tprint("MOBILE_ACCESSIBILITY_SETTINGS_SMOKE_OK: persisted left-handed layout, touch size and reduced camera shake.")\n',
        "reduced shake accessibility smoke reset",
    )
    player_anchor = '''\tif player == null or not player is CharacterBody3D:
\t\tpush_error("The world did not create a CharacterBody3D player.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    shake_smoke = player_anchor + '''\tvar shake_player := player as PlayerController
\tvar normal_shake: float = float(shake_player.call("_get_combat_camera_shake_amplitude", 0.40))
\tlocale.call("set_reduced_camera_shake", true)
\tvar reduced_shake: float = float(shake_player.call("_get_combat_camera_shake_amplitude", 0.40))
\tif not is_equal_approx(normal_shake, 0.40) or not is_equal_approx(reduced_shake, 0.10):
\t\tpush_error("Reduced camera shake must lower combat camera amplitude to 25 percent while preserving normal feedback when disabled.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tlocale.call("set_reduced_camera_shake", false)
\tprint("REDUCED_CAMERA_SHAKE_RUNTIME_SMOKE_OK: persistent accessibility toggle scales combat camera motion to 25 percent.")
'''
    smoke = replace_once(smoke_path, smoke, player_anchor, shake_smoke, "camera shake runtime smoke insertion")
    smoke_path.write_text(smoke, encoding="utf-8")
    print("REDUCED_CAMERA_SHAKE_ACCESSIBILITY_APPLIED")


if __name__ == "__main__":
    main()
