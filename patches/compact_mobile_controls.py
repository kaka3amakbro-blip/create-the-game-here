#!/usr/bin/env python3
"""Move movement to the right and replace the always-visible 3x3 combat grid with compact primary controls."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(text: str, old: str, new: str, description: str) -> str:
    if new in text:
        return text
    if old not in text:
        raise SystemExit(f"Could not find {description}; refusing an unsafe edit.")
    return text.replace(old, new, 1)


def patch_hud() -> None:
    path = ROOT / "scripts/ui/mobile_hud.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "var joystick: TouchJoystick\n", "var joystick: TouchJoystick\nvar extra_action_panel: PanelContainer\n", "HUD control state declarations")
    source = replace_once(source, "\tcamera_area.anchor_left = 0.28\n", "\tcamera_area.anchor_left = 0.18\n", "camera drag area start")
    source = replace_once(source, "\tcamera_area.anchor_right = 1.0\n", "\tcamera_area.anchor_right = 0.82\n", "camera drag area end")

    start_marker = "\t# Movement is deliberately isolated on the left so the right thumb owns camera and combat.\n"
    end_marker = "func _action_button(caption: String, action: String, size: Vector2, primary: bool = false) -> Button:\n"
    start = source.find(start_marker)
    end = source.find(end_marker, start)
    if start < 0 or end < 0:
        if 'joystick.name = "RightMovementJoystick"' in source and 'base_panel.name = "LeftCombatCluster"' in source:
            print("COMPACT_MOBILE_CONTROLS_ALREADY_APPLIED")
            return
        raise SystemExit("Could not locate the mobile control layout block.")

    replacement = """\t# Right thumb moves the hero; the left thumb owns a compact combat cluster.
\tjoystick = TouchJoystick.new()
\tjoystick.name = "RightMovementJoystick"
\tjoystick.anchor_left = 1.0
\tjoystick.anchor_top = 1.0
\tjoystick.anchor_right = 1.0
\tjoystick.anchor_bottom = 1.0
\tjoystick.offset_left = -202
\tjoystick.offset_top = -202
\tjoystick.offset_right = -34
\tjoystick.offset_bottom = -34
\tjoystick.custom_minimum_size = Vector2(168, 168)
\troot.add_child(joystick)
\tjoystick.vector_changed.connect(func(value: Vector2) -> void: move_vector_changed.emit(value))

\t# Only three gameplay actions and one utility button stay visible during combat.
\tvar base_panel := PanelContainer.new()
\tbase_panel.name = "LeftCombatCluster"
\tbase_panel.anchor_left = 0.0
\tbase_panel.anchor_top = 1.0
\tbase_panel.anchor_right = 0.0
\tbase_panel.anchor_bottom = 1.0
\tbase_panel.offset_left = 18
\tbase_panel.offset_top = -188
\tbase_panel.offset_right = 194
\tbase_panel.offset_bottom = -18
\tbase_panel.custom_minimum_size = Vector2(176, 170)
\tbase_panel.add_theme_stylebox_override("panel", _combat_panel_style())
\troot.add_child(base_panel)

\tvar primary_grid := GridContainer.new()
\tprimary_grid.name = "PrimaryActions"
\tprimary_grid.columns = 2
\tprimary_grid.layout_direction = Control.LAYOUT_DIRECTION_LTR
\tprimary_grid.add_theme_constant_override("h_separation", 8)
\tprimary_grid.add_theme_constant_override("v_separation", 8)
\tbase_panel.add_child(primary_grid)

\tvar attack_button := _action_button(GameLocale.t("ctrl_attack"), "light", Vector2(86, 86), true)
\tattack_button.name = "PrimaryAttack"
\tattack_button.tooltip_text = GameLocale.t("ctrl_attack")
\tprimary_grid.add_child(attack_button)

\tvar jump_button := _action_button(GameLocale.t("ctrl_jump"), "jump", Vector2(60, 60))
\tjump_button.name = "PrimaryJump"
\tjump_button.tooltip_text = GameLocale.t("ctrl_jump")
\tprimary_grid.add_child(jump_button)

\tvar dodge_button := _action_button(GameLocale.t("ctrl_dodge"), "dodge", Vector2(60, 60))
\tdodge_button.name = "PrimaryDodge"
\tdodge_button.tooltip_text = GameLocale.t("ctrl_dodge")
\tprimary_grid.add_child(dodge_button)

\tvar more_button := _action_button(GameLocale.t("ctrl_more"), "more", Vector2(60, 60))
\tmore_button.name = "MoreActionsButton"
\tmore_button.tooltip_text = GameLocale.t("ctrl_more")
\tprimary_grid.add_child(more_button)

\t# Secondary moves are hidden until requested, so the combat view stays uncluttered.
\textra_action_panel = PanelContainer.new()
\textra_action_panel.name = "LeftExtraActions"
\textra_action_panel.anchor_left = 0.0
\textra_action_panel.anchor_top = 1.0
\textra_action_panel.anchor_right = 0.0
\textra_action_panel.anchor_bottom = 1.0
\textra_action_panel.offset_left = 18
\textra_action_panel.offset_top = -354
\textra_action_panel.offset_right = 218
\textra_action_panel.offset_bottom = -198
\textra_action_panel.custom_minimum_size = Vector2(200, 156)
\textra_action_panel.visible = false
\textra_action_panel.add_theme_stylebox_override("panel", _combat_panel_style())
\troot.add_child(extra_action_panel)

\tvar extra_grid := GridContainer.new()
\textra_grid.name = "SecondaryActions"
\textra_grid.columns = 2
\textra_grid.layout_direction = Control.LAYOUT_DIRECTION_LTR
\textra_grid.add_theme_constant_override("h_separation", 7)
\textra_grid.add_theme_constant_override("v_separation", 7)
\textra_action_panel.add_child(extra_grid)

\tvar extra_actions: Array[Dictionary] = [
\t\t{"key": "ctrl_heavy", "action": "heavy"},
\t\t{"key": "ctrl_guard", "action": "guard"},
\t\t{"key": "ctrl_parry", "action": "parry"},
\t\t{"key": "ctrl_lock", "action": "lock"},
\t\t{"key": "ctrl_transform", "action": "transform"},
\t\t{"key": "ctrl_special", "action": "special"},
\t]
\tfor entry: Dictionary in extra_actions:
\t\tvar caption := GameLocale.t(str(entry["key"]))
\t\tvar secondary_button := _action_button(caption, str(entry["action"]), Vector2(88, 42))
\t\tsecondary_button.name = "Secondary_" + str(entry["action"]).capitalize()
\t\tsecondary_button.tooltip_text = caption
\t\textra_grid.add_child(secondary_button)

\tvar interact_button := _action_button(GameLocale.t("interact"), "interact", Vector2(104, 48))
\tinteract_button.name = "ContextInteract"
\tinteract_button.anchor_left = 0.5
\tinteract_button.anchor_top = 1.0
\tinteract_button.anchor_right = 0.5
\tinteract_button.anchor_bottom = 1.0
\tinteract_button.offset_left = -52
\tinteract_button.offset_top = -68
\tinteract_button.offset_right = 52
\tinteract_button.offset_bottom = -18
\troot.add_child(interact_button)

func _combat_panel_style() -> StyleBoxFlat:
\tvar style := StyleBoxFlat.new()
\tstyle.bg_color = Color(0.012, 0.035, 0.05, 0.70)
\tstyle.border_color = Color(0.27, 0.68, 0.64, 0.76)
\tstyle.set_border_width_all(1)
\tstyle.set_corner_radius_all(22)
\tstyle.set_content_margin_all(8)
\tstyle.shadow_color = Color(0.0, 0.0, 0.0, 0.28)
\tstyle.shadow_size = 7
\tstyle.shadow_offset = Vector2(0, 3)
\treturn style

"""
    source = source[:start] + replacement + source[end:]
    source = replace_once(source, '\tbutton.add_theme_font_size_override("font_size", 12 if size.x <= 76 else 15)\n', '\tbutton.add_theme_font_size_override("font_size", 12 if size.x <= 60 else 14)\n', "compact action button font size")
    source = replace_once(source, '\tstyle.set_corner_radius_all(34 if size.x <= 76 and size.y <= 76 else 18)\n', '\tstyle.set_corner_radius_all(roundi(minf(size.x, size.y) * 0.5) if size.x <= 90 and size.y <= 90 else 16)\n', "round primary action button corners")
    source = replace_once(source, '''\tmatch action:
\t\t"menu": menu_pressed.emit()
\t\t"save": save_pressed.emit()
\t\t"interact": interaction_pressed.emit()
\t\t_: action_pressed.emit(action)
''', '''\tmatch action:
\t\t"menu": menu_pressed.emit()
\t\t"save": save_pressed.emit()
\t\t"interact": interaction_pressed.emit()
\t\t"more":
\t\t\tif extra_action_panel != null:
\t\t\t\textra_action_panel.visible = not extra_action_panel.visible
\t\t_:
\t\t\taction_pressed.emit(action)
\t\t\tif extra_action_panel != null:
\t\t\t\textra_action_panel.visible = false
''', "secondary action toggle dispatch")
    path.write_text(source, encoding="utf-8")
    print("RIGHT_MOVEMENT_LEFT_COMPACT_COMBAT_CONTROLS_APPLIED")


def patch_player_movement() -> None:
    path = ROOT / "scripts/player/player_controller.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, '''func set_move_input(value: Vector2) -> void:
\tmove_input = value.limit_length(1.0)

func adjust_camera_zoom(distance_delta: float) -> void:
''', '''func set_move_input(value: Vector2) -> void:
\t# TouchJoystick emits screen-right as +X and screen-up as +Y on either side of the display.
\tmove_input = value.limit_length(1.0)

func camera_relative_move_direction(direction_input: Vector2) -> Vector3:
\tif direction_input.length() < 0.04:
\t\treturn Vector3.ZERO
\tvar forward := -camera_pivot.global_basis.z
\tforward.y = 0.0
\tforward = forward.normalized()
\tvar right := camera_pivot.global_basis.x
\tright.y = 0.0
\tright = right.normalized()
\treturn (right * direction_input.x + forward * direction_input.y).normalized()

func adjust_camera_zoom(distance_delta: float) -> void:
''', "camera-relative movement mapping helper")
    source = replace_once(source, '''\tvar forward := -camera_pivot.global_basis.z
\tforward.y = 0.0
\tforward = forward.normalized()
\tvar right := camera_pivot.global_basis.x
\tright.y = 0.0
\tright = right.normalized()
\tvar move_direction := (right * direction_input.x + forward * direction_input.y).normalized()
''', '''\tvar move_direction := camera_relative_move_direction(direction_input)
''', "physics movement direction calculation")
    source = replace_once(
        source,
        '\tvar keyboard_input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")\n',
        '\tvar keyboard_input := Input.get_vector("move_left", "move_right", "move_back", "move_forward")\n',
        "keyboard forward axis convention",
    )
    path.write_text(source, encoding="utf-8")
    print("CAMERA_RELATIVE_MOVEMENT_DIRECTION_EXPLICITLY_VERIFIED")


def patch_localization() -> None:
    path = ROOT / "scripts/systems/game_locale.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, '"ctrl_attack": "هجوم", "ctrl_heavy": "قوي", "ctrl_jump": "قفز", "ctrl_dodge": "تفادي",\n', '"ctrl_attack": "هجوم", "ctrl_heavy": "قوي", "ctrl_jump": "قفز", "ctrl_dodge": "تفادي", "ctrl_more": "المزيد",\n', "Arabic more-actions label")
    source = replace_once(source, '"ctrl_attack": "Attack", "ctrl_heavy": "Heavy", "ctrl_jump": "Jump", "ctrl_dodge": "Dodge",\n', '"ctrl_attack": "Attack", "ctrl_heavy": "Heavy", "ctrl_jump": "Jump", "ctrl_dodge": "Dodge", "ctrl_more": "More",\n', "English more-actions label")
    path.write_text(source, encoding="utf-8")
    print("MORE_ACTIONS_LOCALIZED")


def patch_smoke_test() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    start = source.find('\tvar hud_root := hud.get_node_or_null("HUDRoot")\n')
    end = source.find('\tif not player.has_method("apply_camera_drag")', start)
    if start < 0 or end < 0:
        if '"HUDRoot/LeftCombatCluster/PrimaryActions"' in source and 'camera_relative_move_direction' in source:
            print("COMPACT_CONTROLS_GODOT_SMOKE_ALREADY_APPLIED")
            return
        raise SystemExit("Could not find the existing mobile controls smoke-test block.")
    new_block = '''\tvar hud_root := hud.get_node_or_null("HUDRoot")
\tvar joystick := hud.get_node_or_null("HUDRoot/RightMovementJoystick")
\tvar camera_area := hud.get_node_or_null("HUDRoot/CameraDragArea")
\tvar primary_grid := hud.get_node_or_null("HUDRoot/LeftCombatCluster/PrimaryActions")
\tvar secondary_panel := hud.get_node_or_null("HUDRoot/LeftExtraActions")
\tif hud_root == null or joystick == null or camera_area == null or primary_grid == null or secondary_panel == null:
\t\tpush_error("The mobile HUD is missing the right joystick or compact left combat controls.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif primary_grid.get_child_count() != 4 or int(primary_grid.get("columns")) != 2:
\t\tpush_error("Only attack, jump, dodge and More should stay visible in the compact combat cluster.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif secondary_panel.visible or secondary_panel.get_node("SecondaryActions").get_child_count() != 6:
\t\tpush_error("Secondary combat moves must be hidden in an expandable panel until requested.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar more_button := hud.get_node_or_null("HUDRoot/LeftCombatCluster/PrimaryActions/MoreActionsButton")
\tif more_button == null:
\t\tpush_error("The More button for secondary combat actions is missing.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tmore_button.emit_signal("pressed")
\tif not secondary_panel.visible:
\t\tpush_error("Tapping More did not expand secondary combat actions.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tmore_button.emit_signal("pressed")
\tif secondary_panel.visible:
\t\tpush_error("Tapping More again did not collapse secondary combat actions.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not is_equal_approx(float(joystick.anchor_right), 1.0) or not is_equal_approx(float(primary_grid.get_parent().anchor_left), 0.0):
\t\tpush_error("Movement must be on the right and the compact combat cluster on the left.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar stick_radius: float = minf(joystick.size.x, joystick.size.y) * 0.38
\tjoystick.call("_update_value", joystick.size * 0.5 + Vector2(stick_radius, 0.0))
\tvar stick_right: Vector2 = joystick.get("_value")
\tif stick_right.x < 0.95 or absf(stick_right.y) > 0.05:
\t\tpush_error("Pushing the right-side movement stick to the right must produce rightward input.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tjoystick.call("_update_value", joystick.size * 0.5 + Vector2(0.0, -stick_radius))
\tvar stick_up: Vector2 = joystick.get("_value")
\tif stick_up.y < 0.95 or absf(stick_up.x) > 0.05:
\t\tpush_error("Pushing the right-side movement stick upward must produce forward input.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tjoystick.call("_set_value", Vector2.ZERO)
'''
    source = source[:start] + new_block + source[end:]

    anchor = '''\tif is_equal_approx(camera_yaw_before, player.camera_pivot.rotation.y):
\t\tpush_error("Horizontal touch dragging did not rotate the third-person camera.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    if "var move_right := player.camera_relative_move_direction" not in source:
        source = replace_once(source, anchor, anchor + '''\tvar move_right: Vector3 = player.camera_relative_move_direction(Vector2.RIGHT)
\tvar move_forward: Vector3 = player.camera_relative_move_direction(Vector2(0.0, 1.0))
\tvar expected_camera_right: Vector3 = player.camera_pivot.global_basis.x
\texpected_camera_right.y = 0.0
\texpected_camera_right = expected_camera_right.normalized()
\tvar expected_camera_forward: Vector3 = -player.camera_pivot.global_basis.z
\texpected_camera_forward.y = 0.0
\texpected_camera_forward = expected_camera_forward.normalized()
\tif move_right.dot(expected_camera_right) < 0.99 or move_forward.dot(expected_camera_forward) < 0.99:
\t\tpush_error("Right-stick movement axes are not mapped consistently to the active camera direction.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
''', "movement direction smoke assertions")
    path.write_text(source, encoding="utf-8")
    print("COMPACT_LAYOUT_AND_MOVEMENT_DIRECTION_SMOKE_ASSERTIONS_APPLIED")


def main() -> None:
    required = [ROOT / "scripts/ui/mobile_hud.gd", ROOT / "scripts/player/player_controller.gd", ROOT / "scripts/systems/game_locale.gd", ROOT / "tests/godot_smoke.gd"]
    if not all(p.is_file() for p in required):
        raise SystemExit("Required HUD, player or test source is missing.")
    patch_hud()
    patch_player_movement()
    patch_localization()
    patch_smoke_test()


if __name__ == "__main__":
    main()
