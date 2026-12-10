#!/usr/bin/env python3
"""Add persistent left-handed touch controls and adjustable touch sizing."""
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
    locale = replace_once(locale_path, locale,
        'var vibration_enabled: bool = true\n',
        'var vibration_enabled: bool = true\nvar left_handed_controls: bool = false\nvar touch_control_scale: float = 1.0\n',
        "locale control preference declarations")
    locale = replace_once(locale_path, locale,
        'vibration_enabled = bool(settings.get_value("controls", "vibration_enabled", true))\n',
        'vibration_enabled = bool(settings.get_value("controls", "vibration_enabled", true))\n'
        '\tleft_handed_controls = bool(settings.get_value("controls", "left_handed_controls", false))\n'
        '\ttouch_control_scale = clampf(float(settings.get_value("controls", "touch_control_scale", 1.0)), 0.85, 1.20)\n',
        "locale control preference loading")
    locale = replace_once(locale_path, locale,
        'settings.set_value("controls", "vibration_enabled", vibration_enabled)\n',
        'settings.set_value("controls", "vibration_enabled", vibration_enabled)\n'
        '\tsettings.set_value("controls", "left_handed_controls", left_handed_controls)\n'
        '\tsettings.set_value("controls", "touch_control_scale", touch_control_scale)\n',
        "locale control preference saving")
    locale = replace_once(locale_path, locale,
        'func set_vibration_enabled(value: bool) -> void:\n\tvibration_enabled = value\n\tsave_preferences()\n',
        'func set_vibration_enabled(value: bool) -> void:\n\tvibration_enabled = value\n\tsave_preferences()\n\n'
        'func set_left_handed_controls(value: bool) -> void:\n\tleft_handed_controls = value\n\tsave_preferences()\n\n'
        'func set_touch_control_scale(value: float) -> void:\n\ttouch_control_scale = clampf(value, 0.85, 1.20)\n\tsave_preferences()\n',
        "locale control preference setters")
    locale = replace_once(locale_path, locale,
        '"performance_monitor": "مراقبة الأداء وزمن الإطار",',
        '"performance_monitor": "مراقبة الأداء وزمن الإطار", "left_handed_controls": "تخطيط اليد اليسرى", "touch_control_size": "حجم أزرار اللمس",',
        "Arabic control settings labels")
    locale = replace_once(locale_path, locale,
        '"performance_monitor": "Frame-time Monitor",',
        '"performance_monitor": "Frame-time Monitor", "left_handed_controls": "Left-handed layout", "touch_control_size": "Touch control size",',
        "English control settings labels")
    locale_path.write_text(locale, encoding="utf-8")

    menu_path = ROOT / "scripts/ui/main_menu.gd"
    menu = menu_path.read_text(encoding="utf-8")
    menu = replace_once(menu_path, menu,
        'settings_popup.size = Vector2i(520, 460)',
        'settings_popup.size = Vector2i(560, 560)',
        "settings popup dimensions")
    menu = replace_once(menu_path, menu,
        '\tcolumn.add_child(vibration)\n\tvar quality_label := Label.new()\n',
        '\tcolumn.add_child(vibration)\n'
        '\tvar left_handed_toggle := CheckButton.new()\n'
        '\tleft_handed_toggle.name = "LeftHandedControlsToggle"\n'
        '\tleft_handed_toggle.text = GameLocale.t("left_handed_controls")\n'
        '\tleft_handed_toggle.button_pressed = GameLocale.left_handed_controls\n'
        '\tleft_handed_toggle.toggled.connect(func(value: bool) -> void: GameLocale.set_left_handed_controls(value))\n'
        '\tcolumn.add_child(left_handed_toggle)\n'
        '\tvar touch_size_label := Label.new()\n'
        '\ttouch_size_label.text = GameLocale.t("touch_control_size")\n'
        '\tcolumn.add_child(touch_size_label)\n'
        '\tvar touch_size_slider := HSlider.new()\n'
        '\ttouch_size_slider.name = "TouchControlSizeSlider"\n'
        '\ttouch_size_slider.min_value = 0.85\n'
        '\ttouch_size_slider.max_value = 1.20\n'
        '\ttouch_size_slider.step = 0.05\n'
        '\ttouch_size_slider.value = GameLocale.touch_control_scale\n'
        '\ttouch_size_slider.value_changed.connect(func(value: float) -> void: GameLocale.set_touch_control_scale(value))\n'
        '\tcolumn.add_child(touch_size_slider)\n'
        '\tvar quality_label := Label.new()\n',
        "settings touch accessibility controls")
    menu_path.write_text(menu, encoding="utf-8")

    hud_path = ROOT / "scripts/ui/mobile_hud.gd"
    hud = hud_path.read_text(encoding="utf-8")
    hud = replace_once(hud_path, hud,
        '\tvar is_arabic := active_locale != null and str(active_locale.get("language")) == "ar"\n',
        '\tvar is_arabic := active_locale != null and str(active_locale.get("language")) == "ar"\n'
        '\tvar left_handed := active_locale != null and bool(active_locale.get("left_handed_controls"))\n'
        '\tvar control_scale: float = 1.0 if active_locale == null else clampf(float(active_locale.get("touch_control_scale")), 0.85, 1.20)\n',
        "HUD control preference reads")
    old_joystick = '''\tjoystick.anchor_left = 0.0
\tjoystick.anchor_top = 1.0
\tjoystick.anchor_right = 0.0
\tjoystick.anchor_bottom = 1.0
\tjoystick.offset_left = 22
\tjoystick.offset_top = -202
\tjoystick.offset_right = 190
\tjoystick.offset_bottom = -34
\tjoystick.custom_minimum_size = Vector2(168, 168)
'''
    new_joystick = '''\tjoystick.anchor_top = 1.0
\tjoystick.anchor_bottom = 1.0
\tvar joystick_diameter: float = 168.0 * control_scale
\tif left_handed:
\t\tjoystick.anchor_left = 1.0
\t\tjoystick.anchor_right = 1.0
\t\tjoystick.offset_left = -(22.0 + joystick_diameter)
\t\tjoystick.offset_right = -22.0
\telse:
\t\tjoystick.anchor_left = 0.0
\t\tjoystick.anchor_right = 0.0
\t\tjoystick.offset_left = 22.0
\t\tjoystick.offset_right = 22.0 + joystick_diameter
\tjoystick.offset_top = -(34.0 + joystick_diameter)
\tjoystick.offset_bottom = -34.0
\tjoystick.custom_minimum_size = Vector2(joystick_diameter, joystick_diameter)
'''
    hud = replace_once(hud_path, hud, old_joystick, new_joystick, "movement joystick physical side and size")
    old_panel = '''\tbase_panel.anchor_left = 1.0
\tbase_panel.anchor_top = 1.0
\tbase_panel.anchor_right = 1.0
\tbase_panel.anchor_bottom = 1.0
\tbase_panel.offset_left = -236
\tbase_panel.offset_top = -210
\tbase_panel.offset_right = -18
\tbase_panel.offset_bottom = -18
\tbase_panel.custom_minimum_size = Vector2(218, 192)
'''
    new_panel = '''\tbase_panel.anchor_top = 1.0
\tbase_panel.anchor_bottom = 1.0
\tvar pad_width: float = 200.0 * control_scale + 18.0
\tvar pad_height: float = 174.0 * control_scale + 18.0
\tif left_handed:
\t\tbase_panel.anchor_left = 0.0
\t\tbase_panel.anchor_right = 0.0
\t\tbase_panel.offset_left = 18.0
\t\tbase_panel.offset_right = 18.0 + pad_width
\telse:
\t\tbase_panel.anchor_left = 1.0
\t\tbase_panel.anchor_right = 1.0
\t\tbase_panel.offset_left = -(18.0 + pad_width)
\t\tbase_panel.offset_right = -18.0
\tbase_panel.offset_top = -(18.0 + pad_height)
\tbase_panel.offset_bottom = -18.0
\tbase_panel.custom_minimum_size = Vector2(pad_width, pad_height)
'''
    hud = replace_once(hud_path, hud, old_panel, new_panel, "combat panel physical side and size")
    hud = replace_once(hud_path, hud,
        '\tprimary_grid.add_theme_constant_override("h_separation", 5)\n\tprimary_grid.add_theme_constant_override("v_separation", 5)\n',
        '\tprimary_grid.add_theme_constant_override("h_separation", roundi(5.0 * control_scale))\n'
        '\tprimary_grid.add_theme_constant_override("v_separation", roundi(5.0 * control_scale))\n',
        "combat grid scaled spacing")
    hud = replace_once(hud_path, hud,
        '\t\tvar button := _action_button(_locale_text(str(entry["key"])), str(entry["action"]), entry["size"] as Vector2, bool(entry.get("primary", false)))\n',
        '\t\tvar button_size: Vector2 = (entry["size"] as Vector2) * control_scale\n'
        '\t\tvar button := _action_button(_locale_text(str(entry["key"])), str(entry["action"]), button_size, bool(entry.get("primary", false)))\n',
        "combat action button size scaling")
    hud = replace_once(hud_path, hud,
        '\tvar interact_button := _action_button(_locale_text("interact"), "interact", Vector2(112, 46))\n',
        '\tvar interact_size := Vector2(112, 46) * control_scale\n'
        '\tvar interact_button := _action_button(_locale_text("interact"), "interact", interact_size)\n',
        "context interaction button sizing")
    hud = replace_once(hud_path, hud,
        '\tinteract_button.offset_left = -56\n\tinteract_button.offset_top = -68\n\tinteract_button.offset_right = 56\n\tinteract_button.offset_bottom = -18\n',
        '\tinteract_button.offset_left = -interact_size.x * 0.5\n'
        '\tinteract_button.offset_top = -(interact_size.y + 18.0 * control_scale)\n'
        '\tinteract_button.offset_right = interact_size.x * 0.5\n'
        '\tinteract_button.offset_bottom = -18.0 * control_scale\n',
        "context interaction offsets")
    hud_path.write_text(hud, encoding="utf-8")

    smoke_path = ROOT / "tests/godot_smoke.gd"
    smoke = smoke_path.read_text(encoding="utf-8")
    locale_setup = """\tvar locale: Node = root.get_node_or_null("GameLocale")
\tif locale == null:
\t\tpush_error("The GameLocale autoload is missing from the Godot smoke-test tree.")
\t\tquit(1)
\t\treturn
\tlocale.call("set_left_handed_controls", false)
\tlocale.call("set_touch_control_scale", 1.0)
"""
    smoke_lines = smoke.splitlines()
    function_index = next((i for i, line in enumerate(smoke_lines) if line == "func _run_smoke_test() -> void:"), None)
    main_scene_index = next((i for i, line in enumerate(smoke_lines) if '\tvar main_scene: PackedScene = load("res://scenes/ui/main_menu.tscn")' in line), None)
    if function_index is None or main_scene_index is None or main_scene_index <= function_index:
        raise SystemExit("Could not find the start of the SceneTree smoke test and its main-scene anchor.")
    smoke_lines[function_index + 1:main_scene_index] = locale_setup.rstrip("\n").splitlines()
    smoke = "\n".join(smoke_lines) + "\n"
    smoke = smoke.replace("locale.call("set_left_handed_controls", false)", 'locale.call("set_left_handed_controls", false)')
    smoke = smoke.replace("locale.call("set_left_handed_controls", true)", 'locale.call("set_left_handed_controls", true)')
    smoke = smoke.replace("locale.call("set_touch_control_scale", 1.0)", 'locale.call("set_touch_control_scale", 1.0)')
    smoke = smoke.replace("locale.call("set_touch_control_scale", 1.15)", 'locale.call("set_touch_control_scale", 1.15)')
    smoke_path.write_text(smoke, encoding="utf-8")
    menu_anchor = '\tprint("MENU_COMPOSITION_SMOKE_OK: animated premium menu card, full 3D hero showcase, portal diorama and twenty-bone hero rig.")\n'
    menu_assertions = '''\tmenu_instance.call("_open_settings")
\tawait process_frame
\tvar left_toggle := menu_instance.find_child("LeftHandedControlsToggle", true, false) as CheckButton
\tvar touch_size_slider := menu_instance.find_child("TouchControlSizeSlider", true, false) as HSlider
\tif left_toggle == null or touch_size_slider == null or not is_equal_approx(touch_size_slider.min_value, 0.85) or not is_equal_approx(touch_size_slider.max_value, 1.20):
\t\tpush_error("The settings screen is missing the left-handed layout toggle or safe touch-size slider.")
\t\tmenu_instance.queue_free()
\t\tquit(1)
\t\treturn
\tleft_toggle.set_pressed_no_signal(true)
\tleft_toggle.emit_signal("toggled", true)
\ttouch_size_slider.set_value_no_signal(1.15)
\ttouch_size_slider.emit_signal("value_changed", 1.15)
\tif not bool(locale.get("left_handed_controls")) or not is_equal_approx(float(locale.get("touch_control_scale")), 1.15):
\t\tpush_error("Touch accessibility settings were not applied or persisted to GameLocale.")
\t\tmenu_instance.queue_free()
\t\tquit(1)
\t\treturn
\tlocale.call("set_left_handed_controls", false)
\tlocale.call("set_touch_control_scale", 1.0)
\tprint("MOBILE_ACCESSIBILITY_SETTINGS_SMOKE_OK: persisted left-handed layout and adjustable touch controls.")
'''
    smoke = replace_once(smoke_path, smoke, menu_anchor, menu_anchor + menu_assertions, "menu settings smoke assertions")
    hud_anchor = '''\tif world_map_hud == null:
\t\tpush_error("The world HUD did not create its five-region map.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    hud_assertions = '''\tvar default_stick := world_map_hud.get_node_or_null("HUDRoot/LeftMovementJoystick") as TouchJoystick
\tvar default_pad := world_map_hud.get_node_or_null("HUDRoot/RightCombatCluster") as PanelContainer
\tif default_stick == null or default_pad == null or not is_equal_approx(default_stick.anchor_left, 0.0) or not is_equal_approx(default_pad.anchor_left, 1.0):
\t\tpush_error("Default touch layout must place movement on the left and combat on the right.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tlocale.call("set_left_handed_controls", true)
\tlocale.call("set_touch_control_scale", 1.15)
\tvar alternate_hud := MobileHUD.new()
\troot.add_child(alternate_hud)
\tawait process_frame
\tvar alternate_stick := alternate_hud.get_node_or_null("HUDRoot/LeftMovementJoystick") as TouchJoystick
\tvar alternate_pad := alternate_hud.get_node_or_null("HUDRoot/RightCombatCluster") as PanelContainer
\tvar alternate_attack := alternate_hud.get_node_or_null("HUDRoot/RightCombatCluster/PrimaryActions/Right_Light") as Button
\tif alternate_stick == null or alternate_pad == null or alternate_attack == null or not is_equal_approx(alternate_stick.anchor_left, 1.0) or not is_equal_approx(alternate_pad.anchor_left, 0.0) or not is_equal_approx(alternate_attack.custom_minimum_size.x, 64.0 * 1.15):
\t\tpush_error("Left-handed mode must swap physical touch zones and scale all combat buttons together.")
\t\talternate_hud.queue_free()
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\talternate_hud.queue_free()
\tawait process_frame
\tlocale.call("set_left_handed_controls", false)
\tlocale.call("set_touch_control_scale", 1.0)
\tprint("MOBILE_TOUCH_LAYOUT_RUNTIME_SMOKE_OK: right-handed and left-handed physical sides plus scaled controls.")
'''
    smoke = replace_once(smoke_path, smoke, hud_anchor, hud_anchor + hud_assertions, "world touch layout runtime assertions")
    smoke_path.write_text(smoke, encoding="utf-8")

    legacy_test_path = ROOT / "tests/test_mobile_controls_camera.py"
    legacy_tests = legacy_test_path.read_text(encoding="utf-8")
    legacy_tests = replace_once(
        legacy_test_path, legacy_tests,
        'self.assertIn("joystick.custom_minimum_size = Vector2(168, 168)", source)',
        'self.assertIn("var joystick_diameter: float = 168.0 * control_scale", source)',
        "movement joystick default-size regression assertion",
    )
    legacy_test_path.write_text(legacy_tests, encoding="utf-8")
    print("MOBILE_ACCESSIBILITY_CONTROLS_APPLIED")

if __name__ == "__main__":
    main()
