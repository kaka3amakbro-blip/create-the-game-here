#!/usr/bin/env python3
"""Add an Arabic-first five-region map and progression-safe fast travel."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD = ROOT / "scripts/ui/mobile_hud.gd"
WORLD = ROOT / "scripts/world/verdant_reach.gd"
LOCALE = ROOT / "scripts/systems/game_locale.gd"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor, found {count}.")
    return source.replace(old, new, 1)


def add_method_before(source: str, anchor: str, method: str, label: str) -> str:
    if method.strip() in source:
        return source
    index = source.find(anchor)
    if index < 0:
        raise SystemExit(f"Missing {label} insertion point.")
    return source[:index] + method + "\n" + source[index:]


def main() -> None:
    # Keep the new map labels in the existing Arabic/English localization system.
    locale = LOCALE.read_text(encoding="utf-8")
    locale = replace_once(
        locale,
        '"forest": "الغابة الخضراء — فيردانت ريتش", "health": "الصحة",',
        '"forest": "الغابة الخضراء — فيردانت ريتش", "world_map": "خريطة العالم", "map_description": "استكشفي المناطق المفتوحة والمعالم التي اكتشفتِها. الانتقال السريع متاح بعد إيقاظ الضريح.", "map_current": "موقعك الحالي", "map_locked": "مغلقة قصصيًا", "map_travel": "انتقال سريع", "map_discoveries": "المعالم المكتشفة", "fast_travel_shrine_required": "أيقظي ضريح فيردانت أولًا لفتح الانتقال السريع.", "fast_travel_locked": "هذه المنطقة لم تُفتح بعد. أكملي مواجهة الحارس السابق.", "fast_travel_complete": "وصلتِ إلى:", "region_verdant": "فيردانت ريتش — الغابة الخضراء", "region_ember": "إمبر سكار — أرض اللهب", "region_frost": "فروستفيل — مملكة الجليد", "region_mire": "المستنقع الغارق", "region_citadel": "قلعة الصدع", "health": "الصحة",',
        "Arabic world-map localization",
    )
    locale = replace_once(
        locale,
        '"forest": "Verdant Reach — Enchanted Forest", "health": "Health",',
        '"forest": "Verdant Reach — Enchanted Forest", "world_map": "World Map", "map_description": "Explore the five regions and the landmarks you have discovered. Fast travel unlocks after awakening the Verdant Shrine.", "map_current": "Current location", "map_locked": "Story locked", "map_travel": "Fast Travel", "map_discoveries": "Landmarks discovered", "fast_travel_shrine_required": "Awaken the Verdant Shrine before using fast travel.", "fast_travel_locked": "This region is not unlocked yet. Defeat the previous guardian first.", "fast_travel_complete": "Arrived at:", "region_verdant": "Verdant Reach — Enchanted Forest", "region_ember": "Ember Scar — Volcanic Reach", "region_frost": "Frostveil — Frozen Kingdom", "region_mire": "Drowned Mire — Sunken Fen", "region_citadel": "Hollow Citadel — Rift Fortress", "health": "Health",',
        "English world-map localization",
    )
    LOCALE.write_text(locale, encoding="utf-8")

    # Add map signals and state to the touch HUD.
    hud = HUD.read_text(encoding="utf-8")
    hud = replace_once(
        hud,
        "signal armor_upgrade_requested(armor_id: String)\n",
        "signal armor_upgrade_requested(armor_id: String)\nsignal world_map_requested\nsignal fast_travel_requested(region_id: String)\n",
        "world-map signals",
    )
    hud = replace_once(
        hud,
        "var armor_upgrade_buttons: Dictionary = {}\n",
        "var armor_upgrade_buttons: Dictionary = {}\nvar world_map_panel: PanelContainer\nvar world_map_rows: VBoxContainer\nvar world_map_status_label: Label\n",
        "world-map UI state",
    )
    hud = replace_once(
        hud,
        '\troot.add_child(equipment_button)\n\t_build_equipment_panel(root)\n',
        '\troot.add_child(equipment_button)\n\t_build_equipment_panel(root)\n'
        '\tvar map_button := _action_button(_locale_text("world_map"), "world_map", Vector2(90, 48))\n'
        '\tmap_button.name = "WorldMapButton"\n'
        '\tmap_button.anchor_left = 1.0\n\tmap_button.anchor_top = 0.0\n'
        '\tmap_button.anchor_right = 1.0\n\tmap_button.anchor_bottom = 0.0\n'
        '\tmap_button.offset_left = -512\n\tmap_button.offset_top = 18\n'
        '\tmap_button.offset_right = -418\n\tmap_button.offset_bottom = 68\n'
        '\troot.add_child(map_button)\n',
        "world-map top-bar button",
    )
    hud = replace_once(
        hud,
        '\troot.add_child(interact_button)\n',
        '\troot.add_child(interact_button)\n\t_build_world_map_panel(root)\n',
        "world-map overlay construction",
    )

    world_map_methods = '''func _build_world_map_panel(root: Control) -> void:
	world_map_panel = PanelContainer.new()
	world_map_panel.name = "WorldMapPanel"
	world_map_panel.anchor_left = 0.5
	world_map_panel.anchor_top = 0.5
	world_map_panel.anchor_right = 0.5
	world_map_panel.anchor_bottom = 0.5
	world_map_panel.offset_left = -285
	world_map_panel.offset_top = -242
	world_map_panel.offset_right = 285
	world_map_panel.offset_bottom = 242
	world_map_panel.custom_minimum_size = Vector2(570, 484)
	world_map_panel.visible = false
	world_map_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	world_map_panel.add_theme_stylebox_override("panel", _panel_style())
	root.add_child(world_map_panel)

	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	world_map_panel.add_child(column)

	var title := Label.new()
	title.name = "WorldMapTitle"
	title.text = _locale_text("world_map")
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 22)
	title.add_theme_color_override("font_color", Color(0.72, 0.96, 0.87))
	column.add_child(title)

	world_map_status_label = Label.new()
	world_map_status_label.name = "WorldMapDescription"
	world_map_status_label.text = _locale_text("map_description")
	world_map_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	world_map_status_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	world_map_status_label.add_theme_font_size_override("font_size", 12)
	world_map_status_label.add_theme_color_override("font_color", Color(0.80, 0.88, 0.86))
	column.add_child(world_map_status_label)

	var separator := HSeparator.new()
	column.add_child(separator)
	world_map_rows = VBoxContainer.new()
	world_map_rows.name = "WorldMapRegionRows"
	world_map_rows.add_theme_constant_override("separation", 7)
	column.add_child(world_map_rows)

	var close_button := _action_button(_locale_text("close"), "map_close", Vector2(130, 42))
	close_button.name = "WorldMapClose"
	close_button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	column.add_child(close_button)


func update_world_map(regions: Array[Dictionary]) -> void:
	if world_map_rows == null:
		return
	for child: Node in world_map_rows.get_children():
		world_map_rows.remove_child(child)
		child.queue_free()
	for region: Dictionary in regions:
		var region_id: String = str(region.get("id", ""))
		var unlocked: bool = bool(region.get("unlocked", false))
		var current: bool = bool(region.get("current", false))
		var can_travel: bool = bool(region.get("can_travel", false))
		var row_panel := PanelContainer.new()
		row_panel.add_theme_stylebox_override("panel", _combat_panel_style())
		world_map_rows.add_child(row_panel)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		row_panel.add_child(row)
		var information := VBoxContainer.new()
		information.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		information.add_theme_constant_override("separation", 2)
		row.add_child(information)
		var region_name := Label.new()
		region_name.text = str(region.get("name", region_id))
		region_name.add_theme_font_size_override("font_size", 15)
		region_name.add_theme_color_override("font_color", Color(0.88, 0.96, 0.92) if unlocked else Color(0.55, 0.62, 0.62))
		information.add_child(region_name)
		var detail := Label.new()
		if current:
			detail.text = _locale_text("map_current") + " • " + str(region.get("details", ""))
		elif unlocked:
			detail.text = str(region.get("details", ""))
		else:
			detail.text = _locale_text("map_locked")
		detail.add_theme_font_size_override("font_size", 11)
		detail.add_theme_color_override("font_color", Color(0.58, 0.82, 0.75) if unlocked else Color(0.54, 0.57, 0.58))
		information.add_child(detail)

		var travel_button := Button.new()
		travel_button.custom_minimum_size = Vector2(118, 40)
		travel_button.text = _locale_text("map_current") if current else _locale_text("map_travel")
		travel_button.disabled = not can_travel
		travel_button.focus_mode = Control.FOCUS_NONE
		travel_button.add_theme_font_size_override("font_size", 12)
		travel_button.add_theme_color_override("font_color", Color(0.88, 0.98, 0.94))
		var button_style := StyleBoxFlat.new()
		button_style.bg_color = Color(0.08, 0.24, 0.27, 0.96) if can_travel else Color(0.10, 0.13, 0.15, 0.88)
		button_style.border_color = Color(0.24, 0.65, 0.59, 0.92) if can_travel else Color(0.22, 0.28, 0.29, 0.72)
		button_style.set_border_width_all(1)
		button_style.set_corner_radius_all(12)
		button_style.set_content_margin_all(6)
		travel_button.add_theme_stylebox_override("normal", button_style)
		travel_button.add_theme_stylebox_override("disabled", button_style)
		travel_button.pressed.connect(func() -> void:
			world_map_panel.visible = false
			fast_travel_requested.emit(region_id)
		)
		row.add_child(travel_button)


'''
    hud = add_method_before(hud, "func _build_progression_panel(root: Control) -> void:", world_map_methods, "world-map HUD methods")
    hud = replace_once(
        hud,
        '\t\t"menu": menu_pressed.emit()\n\t\t"save": save_pressed.emit()\n',
        '\t\t"menu": menu_pressed.emit()\n\t\t"save": save_pressed.emit()\n'
        '\t\t"world_map":\n'
        '\t\t\tif world_map_panel != null:\n'
        '\t\t\t\tworld_map_panel.visible = not world_map_panel.visible\n'
        '\t\t\t\tif world_map_panel.visible:\n'
        '\t\t\t\t\tif skill_panel != null: skill_panel.visible = false\n'
        '\t\t\t\t\tif equipment_panel != null: equipment_panel.visible = false\n'
        '\t\t\t\t\tif extra_action_panel != null: extra_action_panel.visible = false\n'
        '\t\t\t\t\tworld_map_requested.emit()\n'
        '\t\t"map_close":\n'
        '\t\t\tif world_map_panel != null: world_map_panel.visible = false\n',
        "world-map dispatch actions",
    )
    HUD.write_text(hud, encoding="utf-8")

    world = WORLD.read_text(encoding="utf-8")
    world = replace_once(
        world,
        '\thud.menu_pressed.connect(_return_to_menu)\n\thud.save_pressed.connect(_save_progress)\n',
        '\thud.menu_pressed.connect(_return_to_menu)\n\thud.save_pressed.connect(_save_progress)\n'
        '\thud.world_map_requested.connect(_refresh_world_map)\n'
        '\thud.fast_travel_requested.connect(_fast_travel_to_region)\n',
        "world-map signal connections",
    )
    world_methods = '''func _current_region_id() -> String:
	if in_hollow_citadel:
		return "citadel"
	if in_drowned_mire:
		return "mire"
	if in_frostveil:
		return "frost"
	if in_ember_scar:
		return "ember"
	return "verdant"


func _count_region_discoveries(region_id: String) -> int:
	var prefixes: Array[String] = []
	var exact_ids: Array[String] = []
	match region_id:
		"verdant":
			exact_ids = ["whispering_grove", "riftfall_cascade", "canopy_watchtower"]
		"ember":
			prefixes = ["ember_"]
		"frost":
			prefixes = ["frost_"]
		"mire":
			prefixes = ["mire_"]
		"citadel":
			prefixes = ["citadel_sigil_"]
	var count: int = 0
	for raw_id: Variant in discovered_landmarks.keys():
		var landmark_id: String = str(raw_id)
		if not bool(discovered_landmarks.get(raw_id, false)):
			continue
		if exact_ids.has(landmark_id):
			count += 1
			continue
		for prefix: String in prefixes:
			if landmark_id.begins_with(prefix):
				count += 1
				break
	return count


func _world_map_regions() -> Array[Dictionary]:
	var current_id: String = _current_region_id()
	var shrine_ready: bool = shrine_awakened
	var verdant_count: int = _count_region_discoveries("verdant")
	var ember_count: int = _count_region_discoveries("ember")
	var frost_count: int = _count_region_discoveries("frost")
	var mire_count: int = _count_region_discoveries("mire")
	var citadel_count: int = _count_region_discoveries("citadel")
	return [
		{"id": "verdant", "name": _locale_text("region_verdant"), "unlocked": true, "current": current_id == "verdant", "can_travel": shrine_ready and current_id != "verdant", "details": "%s: %d / 3" % [_locale_text("map_discoveries"), verdant_count]},
		{"id": "ember", "name": _locale_text("region_ember"), "unlocked": region_completed or ember_scar_unlocked, "current": current_id == "ember", "can_travel": shrine_ready and (region_completed or ember_scar_unlocked) and current_id != "ember", "details": "%s: %d / 3" % [_locale_text("map_discoveries"), ember_count]},
		{"id": "frost", "name": _locale_text("region_frost"), "unlocked": frostveil_unlocked or ember_scar_boss_defeated, "current": current_id == "frost", "can_travel": shrine_ready and (frostveil_unlocked or ember_scar_boss_defeated) and current_id != "frost", "details": "%s: %d / 3" % [_locale_text("map_discoveries"), frost_count]},
		{"id": "mire", "name": _locale_text("region_mire"), "unlocked": drowned_mire_unlocked or frostveil_boss_defeated, "current": current_id == "mire", "can_travel": shrine_ready and (drowned_mire_unlocked or frostveil_boss_defeated) and current_id != "mire", "details": "%s: %d / 3" % [_locale_text("map_discoveries"), mire_count]},
		{"id": "citadel", "name": _locale_text("region_citadel"), "unlocked": hollow_citadel_unlocked or drowned_mire_boss_defeated, "current": current_id == "citadel", "can_travel": shrine_ready and (hollow_citadel_unlocked or drowned_mire_boss_defeated) and current_id != "citadel", "details": "%s: %d / 3" % [_locale_text("map_discoveries"), citadel_count]}
	]


func _refresh_world_map() -> void:
	if is_instance_valid(hud):
		hud.update_world_map(_world_map_regions())


func _fast_travel_to_region(region_id: String) -> void:
	if not shrine_awakened:
		if is_instance_valid(hud):
			hud.show_message(_locale_text("fast_travel_shrine_required"))
		return
	var valid_regions: Array[String] = ["verdant", "ember", "frost", "mire", "citadel"]
	if not valid_regions.has(region_id):
		return
	var region_data: Dictionary = {}
	for entry: Dictionary in _world_map_regions():
		if str(entry.get("id", "")) == region_id:
			region_data = entry
			break
	if region_data.is_empty() or not bool(region_data.get("unlocked", false)):
		if is_instance_valid(hud):
			hud.show_message(_locale_text("fast_travel_locked"))
		return
	if region_id == _current_region_id():
		return

	# First unwind the current route back to Verdant Reach using the same saved
	# return positions as physical portals. Then replay only the unlocked route.
	if in_root_dungeon:
		_leave_root_dungeon()
	if in_hollow_citadel:
		_leave_hollow_citadel()
	if in_drowned_mire:
		_leave_drowned_mire()
	if in_frostveil:
		_leave_frostveil()
	if in_ember_scar:
		_leave_ember_scar()

	if region_id == "verdant":
		return
	_enter_ember_scar()
	if region_id == "ember":
		_save_progress(false)
		if is_instance_valid(hud):
			hud.show_message(_locale_text("fast_travel_complete") + " " + _locale_text("region_ember"))
		return
	_enter_frostveil()
	if region_id == "frost":
		_save_progress(false)
		if is_instance_valid(hud):
			hud.show_message(_locale_text("fast_travel_complete") + " " + _locale_text("region_frost"))
		return
	_enter_drowned_mire()
	if region_id == "mire":
		_save_progress(false)
		if is_instance_valid(hud):
			hud.show_message(_locale_text("fast_travel_complete") + " " + _locale_text("region_mire"))
		return
	_enter_hollow_citadel()
	_save_progress(false)
	if is_instance_valid(hud):
		hud.show_message(_locale_text("fast_travel_complete") + " " + _locale_text("region_citadel"))


'''
    world = add_method_before(world, "func _spawn_hud() -> void:", world_methods, "fast-travel world methods")
    WORLD.write_text(world, encoding="utf-8")

    # Idempotence and source integrity checks before CI proceeds to Godot import.
    hud_check = HUD.read_text(encoding="utf-8")
    world_check = WORLD.read_text(encoding="utf-8")
    locale_check = LOCALE.read_text(encoding="utf-8")
    for marker in (
        "signal world_map_requested",
        "signal fast_travel_requested(region_id: String)",
        "func _build_world_map_panel(root: Control) -> void:",
        "func update_world_map(regions: Array[Dictionary]) -> void:",
        'map_button.name = "WorldMapButton"',
    ):
        if marker not in hud_check:
            raise SystemExit(f"Missing world-map HUD feature: {marker}")
    for marker in (
        "func _world_map_regions() -> Array[Dictionary]:",
        "func _refresh_world_map() -> void:",
        "func _fast_travel_to_region(region_id: String) -> void:",
        "hud.fast_travel_requested.connect(_fast_travel_to_region)",
        "_leave_hollow_citadel()",
        "_enter_hollow_citadel()",
    ):
        if marker not in world_check:
            raise SystemExit(f"Missing world map / fast-travel world integration: {marker}")
    for marker in ('"world_map": "خريطة العالم"', '"world_map": "World Map"', '"region_citadel": "قلعة الصدع"'):
        if marker not in locale_check:
            raise SystemExit(f"Missing world-map localization key: {marker}")
    print("FIVE_REGION_WORLD_MAP_AND_SHRINE_GATED_FAST_TRAVEL_APPLIED")


if __name__ == "__main__":
    main()
