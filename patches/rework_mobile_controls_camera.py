#!/usr/bin/env python3
"""Rebuild the mobile action pad and make touch-driven third-person camera input reliable."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, description: str) -> str:
    if new in source:
        return source
    if old not in source:
        raise SystemExit(f"Could not find {description}; refusing an unsafe patch.")
    return source.replace(old, new, 1)


def patch_mobile_hud() -> None:
    path = ROOT / "scripts/ui/mobile_hud.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "\tvar root := Control.new()\n\troot.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)\n", "\tvar root := Control.new()\n\troot.name = \"HUDRoot\"\n\troot.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)\n", "HUD root declaration")
    source = replace_once(source, "\tvar camera_area := CameraTouchArea.new()\n\tcamera_area.anchor_left = 0.34\n", "\tvar camera_area := CameraTouchArea.new()\n\tcamera_area.name = \"CameraDragArea\"\n\tcamera_area.anchor_left = 0.28\n", "camera drag region declaration")
    source = replace_once(source, "\tcamera_area.dragged.connect(func(delta_pixels: Vector2) -> void: camera_dragged.emit(delta_pixels))\n", "\tcamera_area.dragged.connect(func(delta_pixels: Vector2) -> void: camera_dragged.emit(delta_pixels))\n\tcamera_area.zoomed.connect(func(distance_delta: float) -> void: camera_zoomed.emit(distance_delta))\n", "camera drag signal forwarding")
    if 'action_panel.name = "RightActionPad"' not in source:
        start = source.find("\tjoystick = TouchJoystick.new()\n")
        end = source.find("func _action_button(", start)
        if start < 0 or end < 0:
            raise SystemExit("Could not locate the mobile joystick/action-button layout block.")
        new_block = '''\t# Movement is deliberately isolated on the left so the right thumb owns camera and combat.
\tjoystick = TouchJoystick.new()
\tjoystick.name = "MovementJoystick"
\tjoystick.anchor_left = 0.0
\tjoystick.anchor_top = 1.0
\tjoystick.anchor_right = 0.0
\tjoystick.anchor_bottom = 1.0
\tjoystick.offset_left = 34
\tjoystick.offset_top = -202
\tjoystick.offset_right = 202
\tjoystick.offset_bottom = -34
\tjoystick.custom_minimum_size = Vector2(168, 168)
\troot.add_child(joystick)
\tjoystick.vector_changed.connect(func(value: Vector2) -> void: move_vector_changed.emit(value))

\t# A single padded 3×3 action dock replaces the old overlapping corner-button scatter.
\tvar action_panel := PanelContainer.new()
\taction_panel.name = "RightActionPad"
\taction_panel.anchor_left = 1.0
\taction_panel.anchor_top = 1.0
\taction_panel.anchor_right = 1.0
\taction_panel.anchor_bottom = 1.0
\taction_panel.offset_left = -270
\taction_panel.offset_top = -270
\taction_panel.offset_right = -14
\taction_panel.offset_bottom = -14
\taction_panel.custom_minimum_size = Vector2(256, 256)
\taction_panel.add_theme_stylebox_override("panel", _action_panel_style())
\troot.add_child(action_panel)

\tvar action_grid := GridContainer.new()
\taction_grid.name = "ActionGrid"
\taction_grid.columns = 3
\taction_grid.layout_direction = Control.LAYOUT_DIRECTION_LTR
\taction_grid.add_theme_constant_override("h_separation", 8)
\taction_grid.add_theme_constant_override("v_separation", 8)
\taction_panel.add_child(action_grid)

\tvar actions: Array[Dictionary] = [
\t\t{"key": "ctrl_lock", "action": "lock", "primary": false},
\t\t{"key": "ctrl_transform", "action": "transform", "primary": true},
\t\t{"key": "ctrl_special", "action": "special", "primary": false},
\t\t{"key": "ctrl_guard", "action": "guard", "primary": false},
\t\t{"key": "ctrl_parry", "action": "parry", "primary": false},
\t\t{"key": "ctrl_heavy", "action": "heavy", "primary": false},
\t\t{"key": "ctrl_dodge", "action": "dodge", "primary": false},
\t\t{"key": "ctrl_jump", "action": "jump", "primary": false},
\t\t{"key": "ctrl_attack", "action": "light", "primary": true},
\t]
\tfor entry: Dictionary in actions:
\t\tvar caption := GameLocale.t(str(entry["key"]))
\t\tvar button := _action_button(caption, str(entry["action"]), Vector2(72, 72), bool(entry["primary"]))
\t\tbutton.name = "Action_" + str(entry["action"]).capitalize()
\t\tbutton.tooltip_text = caption
\t\taction_grid.add_child(button)

\tvar interact_button := _action_button(GameLocale.t("interact"), "interact", Vector2(112, 48))
\tinteract_button.name = "ContextInteract"
\tinteract_button.anchor_left = 0.5
\tinteract_button.anchor_top = 1.0
\tinteract_button.anchor_right = 0.5
\tinteract_button.anchor_bottom = 1.0
\tinteract_button.offset_left = -56
\tinteract_button.offset_top = -72
\tinteract_button.offset_right = 56
\tinteract_button.offset_bottom = -16
\troot.add_child(interact_button)

func _action_panel_style() -> StyleBoxFlat:
\tvar style := StyleBoxFlat.new()
\tstyle.bg_color = Color(0.012, 0.035, 0.05, 0.64)
\tstyle.border_color = Color(0.27, 0.68, 0.64, 0.72)
\tstyle.set_border_width_all(1)
\tstyle.set_corner_radius_all(24)
\tstyle.set_content_margin_all(8)
\tstyle.shadow_color = Color(0.0, 0.0, 0.0, 0.28)
\tstyle.shadow_size = 8
\tstyle.shadow_offset = Vector2(0, 3)
\treturn style

'''
        source = source[:start] + new_block + source[end:]
        print("MOBILE_HUD_ACTION_PAD_REPLACED")
    else:
        print("MOBILE_HUD_ACTION_PAD_ALREADY_PRESENT")
    source = replace_once(source, '\tbutton.add_theme_font_size_override("font_size", 16 if size.x > 90 else 14)\n', '''\tbutton.add_theme_font_size_override("font_size", 12 if size.x <= 76 else 15)
\tbutton.focus_mode = Control.FOCUS_NONE
\tbutton.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
''', "action button typography")
    source = replace_once(source, '\tstyle.set_corner_radius_all(22)\n', '''\tstyle.set_corner_radius_all(34 if size.x <= 76 and size.y <= 76 else 18)
\tstyle.shadow_color = Color(0.0, 0.0, 0.0, 0.32)
\tstyle.shadow_size = 5
\tstyle.shadow_offset = Vector2(0, 2)
''', "action button shape")
    path.write_text(source, encoding="utf-8")
    print("MOBILE_HUD_LEFT_JOYSTICK_AND_RIGHT_ACTION_GRID_APPLIED")


def patch_camera_touch_area() -> None:
    path = ROOT / "scripts/ui/camera_touch_area.gd"
    source = '''class_name CameraTouchArea
extends Control

signal dragged(delta_pixels: Vector2)
signal zoomed(distance_delta: float)

var _touch_positions: Dictionary = {}
var _pinch_distance: float = 0.0
var _mouse_drag_active: bool = false

func _ready() -> void:
\tmouse_filter = Control.MOUSE_FILTER_STOP
\tmouse_default_cursor_shape = Control.CURSOR_DRAG

func _gui_input(event: InputEvent) -> void:
\tif event is InputEventScreenTouch:
\t\tif event.pressed:
\t\t\t_touch_positions[event.index] = event.position
\t\t\tif _touch_positions.size() == 2:
\t\t\t\t_pinch_distance = _current_pinch_distance()
\t\telse:
\t\t\t_touch_positions.erase(event.index)
\t\t\tif _touch_positions.size() < 2:
\t\t\t\t_pinch_distance = 0.0
\t\taccept_event()
\telif event is InputEventScreenDrag:
\t\tvar drag_delta: Vector2 = event.relative
\t\tif not _touch_positions.has(event.index):
\t\t\t# Recover the drag if Android delivered the first move before the press to this Control.
\t\t\t_touch_positions[event.index] = event.position - drag_delta
\t\t_touch_positions[event.index] = event.position
\t\tif _touch_positions.size() >= 2:
\t\t\tvar next_distance := _current_pinch_distance()
\t\t\tif _pinch_distance > 0.0:
\t\t\t\tvar distance_change := next_distance - _pinch_distance
\t\t\t\tif absf(distance_change) > 0.35:
\t\t\t\t\tzoomed.emit(distance_change)
\t\t\t_pinch_distance = next_distance
\t\telse:
\t\t\tif drag_delta.length() > 0.25:
\t\t\t\tdragged.emit(drag_delta)
\t\taccept_event()
\telif event is InputEventMouseButton:
\t\tif event.button_index == MOUSE_BUTTON_RIGHT:
\t\t\t_mouse_drag_active = event.pressed
\t\t\taccept_event()
\t\telif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP:
\t\t\tzoomed.emit(32.0)
\t\t\taccept_event()
\t\telif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
\t\t\tzoomed.emit(-32.0)
\t\t\taccept_event()
\telif event is InputEventMouseMotion and _mouse_drag_active:
\t\tif event.relative.length() > 0.25:
\t\t\tdragged.emit(event.relative)
\t\taccept_event()

func _current_pinch_distance() -> float:
\tvar positions: Array = _touch_positions.values()
\tif positions.size() < 2:
\t\treturn 0.0
\tvar first_position: Vector2 = positions[0]
\tvar second_position: Vector2 = positions[1]
\treturn first_position.distance_to(second_position)
'''
    path.write_text(source, encoding="utf-8")
    print("CAMERA_TOUCH_DRAG_AND_PINCH_INPUT_REBUILT")


def patch_player_camera() -> None:
    path = ROOT / "scripts/player/player_controller.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, 'var rift_power: RiftTransformationSystem\n\nfunc _ready() -> void:\n', 'var rift_power: RiftTransformationSystem\n\nconst CAMERA_DRAG_MULTIPLIER: float = 1.45\nconst CAMERA_MIN_PITCH: float = -0.96\nconst CAMERA_MAX_PITCH: float = 0.58\n\nfunc _ready() -> void:\n', "player camera tuning constants")
    source = replace_once(source, '''\t_setup_input_map()
\trift_power = RiftTransformationSystem.new()
''', '''\t_setup_input_map()
\t# The pivot is a child of the hero, so it follows the player's world position continuously.
\tcamera_pivot.top_level = false
\tcamera_pivot.position = Vector3(0.0, 1.48, 0.0)
\tcamera_pivot.rotation.x = deg_to_rad(-9.0)
\tspring_arm.spring_length = 5.3
\tcinematic_camera.make_current()
\trift_power = RiftTransformationSystem.new()
''', "player camera follow initialization")
    source = replace_once(source, '''func apply_camera_drag(delta_pixels: Vector2) -> void:
\tcamera_pivot.rotation.y -= delta_pixels.x * GameLocale.camera_sensitivity
\tcamera_pivot.rotation.x = clampf(
\t\tcamera_pivot.rotation.x - delta_pixels.y * GameLocale.camera_sensitivity,
\t\tdeg_to_rad(-42.0), deg_to_rad(28.0)
\t)
''', '''func apply_camera_drag(delta_pixels: Vector2) -> void:
\tif transformation_cinematic or delta_pixels.length() < 0.25:
\t\treturn
\tvar sensitivity: float = GameLocale.camera_sensitivity * CAMERA_DRAG_MULTIPLIER
\tcamera_pivot.rotation.y = wrapf(camera_pivot.rotation.y - delta_pixels.x * sensitivity, -PI, PI)
\tcamera_pivot.rotation.x = clampf(
\t\tcamera_pivot.rotation.x - delta_pixels.y * sensitivity,
\t\tCAMERA_MIN_PITCH, CAMERA_MAX_PITCH
\t)
''', "player camera drag implementation")
    path.write_text(source, encoding="utf-8")
    print("THIRD_PERSON_CAMERA_FOLLOW_AND_LOOK_CONTROLS_APPLIED")


def patch_localization() -> None:
    path = ROOT / "scripts/systems/game_locale.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, '"jump": "قفز", "dodge": "مراوغة", "interact": "تفاعل", "menu": "القائمة", "save": "حفظ",\n', '''"jump": "قفز", "dodge": "مراوغة", "interact": "تفاعل", "menu": "القائمة", "save": "حفظ",
\t\t"ctrl_attack": "هجوم", "ctrl_heavy": "قوي", "ctrl_jump": "قفز", "ctrl_dodge": "تفادي",
\t\t"ctrl_guard": "حراسة", "ctrl_parry": "صد", "ctrl_lock": "قفل", "ctrl_transform": "تحول", "ctrl_special": "انفجار",
''', "Arabic compact combat labels")
    source = replace_once(source, '"jump": "Jump", "dodge": "Dodge", "interact": "Interact", "menu": "Menu", "save": "Save",\n', '''"jump": "Jump", "dodge": "Dodge", "interact": "Interact", "menu": "Menu", "save": "Save",
\t\t"ctrl_attack": "Attack", "ctrl_heavy": "Heavy", "ctrl_jump": "Jump", "ctrl_dodge": "Dodge",
\t\t"ctrl_guard": "Guard", "ctrl_parry": "Parry", "ctrl_lock": "Lock", "ctrl_transform": "Awaken", "ctrl_special": "Burst",
''', "English compact combat labels")
    path.write_text(source, encoding="utf-8")
    print("COMPACT_AR_EN_COMBAT_LABELS_APPLIED")


def patch_smoke_test() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    anchor = '''\tif hud == null:
\t\tpush_error("The world did not create its touch HUD.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    addition = anchor + '''\tvar hud_root := hud.get_node_or_null("HUDRoot")
\tvar joystick := hud.get_node_or_null("HUDRoot/MovementJoystick")
\tvar camera_area := hud.get_node_or_null("HUDRoot/CameraDragArea")
\tvar action_grid := hud.get_node_or_null("HUDRoot/RightActionPad/ActionGrid")
\tif hud_root == null or joystick == null or camera_area == null or action_grid == null:
\t\tpush_error("The mobile HUD is missing its left joystick, right camera zone or grouped action pad.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif action_grid.get_child_count() != 9 or int(action_grid.get("columns")) != 3:
\t\tpush_error("The right-side combat controls must be a clean 3×3 action grid.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not is_equal_approx(float(joystick.anchor_left), 0.0) or not is_equal_approx(float(action_grid.get_parent().anchor_right), 1.0):
\t\tpush_error("Movement must stay left while the combat action dock stays right.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    source = replace_once(source, anchor, addition, "mobile HUD smoke-test insertion point")
    anchor2 = '''\tif not player.has_method("apply_camera_drag") or not player.has_method("adjust_camera_zoom") or not player.has_method("handle_action"):
\t\tpush_error("The player controller is missing core camera or action methods.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    addition2 = anchor2 + '''\tif not bool(player.cinematic_camera.current) or player.camera_pivot.get_parent() != player:
\t\tpush_error("The third-person camera must be active and follow the player node.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar camera_yaw_before: float = player.camera_pivot.rotation.y
\tplayer.apply_camera_drag(Vector2(90.0, 0.0))
\tif is_equal_approx(camera_yaw_before, player.camera_pivot.rotation.y):
\t\tpush_error("Horizontal touch dragging did not rotate the third-person camera.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar camera_pitch_before: float = player.camera_pivot.rotation.x
\tplayer.apply_camera_drag(Vector2(0.0, -70.0))
\tif is_equal_approx(camera_pitch_before, player.camera_pivot.rotation.x):
\t\tpush_error("Vertical touch dragging did not tilt the third-person camera.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    source = replace_once(source, anchor2, addition2, "third-person camera smoke-test insertion point")
    path.write_text(source, encoding="utf-8")
    print("MOBILE_CONTROLS_AND_FREE_CAMERA_SMOKE_ASSERTIONS_APPLIED")


def main() -> None:
    required = [
        ROOT / "scripts/ui/mobile_hud.gd",
        ROOT / "scripts/ui/camera_touch_area.gd",
        ROOT / "scripts/player/player_controller.gd",
        ROOT / "scripts/systems/game_locale.gd",
        ROOT / "tests/godot_smoke.gd",
    ]
    if not all(item.is_file() for item in required):
        raise SystemExit("One or more mobile HUD/camera source files are missing.")
    patch_mobile_hud()
    patch_camera_touch_area()
    patch_player_camera()
    patch_localization()
    patch_smoke_test()


if __name__ == "__main__":
    main()
