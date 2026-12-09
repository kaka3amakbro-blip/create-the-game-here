#!/usr/bin/env python3
"""Implement persistent RPG leveling, six useful skill branches, attributes, loot and a mobile progression panel."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, name: str) -> str:
    if new in source:
        return source
    if old not in source:
        raise SystemExit(f"Missing expected source section for {name}; refusing a partial patch.")
    return source.replace(old, new, 1)


def create_progression_system() -> None:
    path = ROOT / "scripts/systems/player_progression.gd"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(r'''class_name PlayerProgression
extends Node

signal progression_changed(state: Dictionary)
signal inventory_changed(items: Dictionary)
signal leveled_up(new_level: int)
signal skill_unlocked(skill_id: String)
signal attribute_upgraded(attribute_id: String)

const MAX_LEVEL: int = 50
const SKILLS: Dictionary = {
	"combo_flow": {"cost": 1, "tree": "physical"},
	"weapon_edge": {"cost": 1, "tree": "weapon"},
	"rift_resonance": {"cost": 1, "tree": "energy"},
	"awakening_surge": {"cost": 1, "tree": "transformation"},
	"iron_guard": {"cost": 1, "tree": "defence"},
	"swift_step": {"cost": 1, "tree": "mobility"},
}
const ATTRIBUTES: Array[String] = ["might", "vitality", "agility", "focus"]
const ITEM_KEYS: Array[String] = ["rift_shard", "verdant_essence", "forest_herb"]

var level: int = 1
var current_experience: int = 0
var total_experience: int = 0
var skill_points: int = 0
var attribute_points: int = 0
var unlocked_skills: Dictionary = {}
var attributes: Dictionary = {"might": 0, "vitality": 0, "agility": 0, "focus": 0}
var inventory: Dictionary = {"rift_shard": 0, "verdant_essence": 0, "forest_herb": 0}

func experience_required() -> int:
	return 100 + maxi(0, level - 1) * 45

func add_experience(amount: int) -> void:
	if amount <= 0 or level >= MAX_LEVEL:
		return
	total_experience += amount
	current_experience += amount
	while level < MAX_LEVEL and current_experience >= experience_required():
		current_experience -= experience_required()
		level += 1
		skill_points += 1
		attribute_points += 1
		leveled_up.emit(level)
	if level >= MAX_LEVEL:
		current_experience = mini(current_experience, experience_required())
	_emit_state()

func add_item(item_id: String, amount: int = 1) -> bool:
	if not ITEM_KEYS.has(item_id) or amount <= 0:
		return false
	inventory[item_id] = maxi(0, int(inventory.get(item_id, 0)) + amount)
	inventory_changed.emit(inventory.duplicate(true))
	_emit_state()
	return true

func grant_reward(experience_amount: int, item_rewards: Dictionary = {}) -> void:
	add_experience(experience_amount)
	for item_id: Variant in item_rewards.keys():
		add_item(str(item_id), int(item_rewards[item_id]))

func unlock_skill(skill_id: String) -> bool:
	if not SKILLS.has(skill_id) or bool(unlocked_skills.get(skill_id, false)):
		return false
	var cost := int(SKILLS[skill_id].get("cost", 1))
	if skill_points < cost:
		return false
	skill_points -= cost
	unlocked_skills[skill_id] = true
	skill_unlocked.emit(skill_id)
	_emit_state()
	return true

func spend_attribute_point(attribute_id: String) -> bool:
	if not ATTRIBUTES.has(attribute_id) or attribute_points <= 0:
		return false
	attributes[attribute_id] = int(attributes.get(attribute_id, 0)) + 1
	attribute_points -= 1
	attribute_upgraded.emit(attribute_id)
	_emit_state()
	return true

func has_skill(skill_id: String) -> bool:
	return bool(unlocked_skills.get(skill_id, false))

func get_state() -> Dictionary:
	return {
		"level": level,
		"current_experience": current_experience,
		"experience_required": experience_required(),
		"total_experience": total_experience,
		"skill_points": skill_points,
		"attribute_points": attribute_points,
		"unlocked_skills": unlocked_skills.duplicate(true),
		"attributes": attributes.duplicate(true),
		"inventory": inventory.duplicate(true),
	}

func to_save_data() -> Dictionary:
	return get_state()

func restore(data: Dictionary) -> void:
	level = clampi(int(data.get("level", 1)), 1, MAX_LEVEL)
	total_experience = maxi(0, int(data.get("total_experience", data.get("experience", 0))))
	current_experience = maxi(0, int(data.get("current_experience", 0)))
	skill_points = maxi(0, int(data.get("skill_points", 0)))
	attribute_points = maxi(0, int(data.get("attribute_points", 0)))
	var stored_skills: Variant = data.get("unlocked_skills", {})
	if stored_skills is Dictionary:
		unlocked_skills = stored_skills.duplicate(true)
	for attribute_id: String in ATTRIBUTES:
		attributes[attribute_id] = clampi(int(data.get("attributes", {}).get(attribute_id, 0)), 0, 30)
	for item_id: String in ITEM_KEYS:
		inventory[item_id] = maxi(0, int(data.get("inventory", {}).get(item_id, 0)))
	if not data.has("level"):
		_rebuild_level_from_total_experience()
	else:
		current_experience = mini(current_experience, experience_required())
	_emit_state()
	inventory_changed.emit(inventory.duplicate(true))

func _rebuild_level_from_total_experience() -> void:
	level = 1
	current_experience = total_experience
	while level < MAX_LEVEL and current_experience >= experience_required():
		current_experience -= experience_required()
		level += 1

func _emit_state() -> void:
	progression_changed.emit(get_state())
''', encoding="utf-8")
    print("PLAYER_PROGRESSION_SYSTEM_CREATED")


def patch_player() -> None:
    path = ROOT / "scripts/player/player_controller.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "signal defeated\n", "signal defeated\nsignal progression_changed(state: Dictionary)\nsignal inventory_changed(items: Dictionary)\n", "player progression signals")
    source = replace_once(source, "var rift_power: RiftTransformationSystem\n", "var rift_power: RiftTransformationSystem\nvar progression: PlayerProgression\n", "player progression component state")
    source = replace_once(
        source,
        '''\trift_power.gauge_changed.connect(_on_rift_gauge_changed)
\trift_power.form_changed.connect(_on_transformation_changed)
\thealth_changed.emit(health, max_health)
''',
        '''\trift_power.gauge_changed.connect(_on_rift_gauge_changed)
\trift_power.form_changed.connect(_on_transformation_changed)
\tprogression = PlayerProgression.new()
\tprogression.name = "PlayerProgression"
\tadd_child(progression)
\tprogression.progression_changed.connect(_on_progression_changed)
\tprogression.inventory_changed.connect(_on_inventory_changed)
\tprogression.leveled_up.connect(_on_progression_level_up)
\tprogression.skill_unlocked.connect(_on_progression_skill_unlocked)
\t_apply_progression_effects()
\thealth_changed.emit(health, max_health)
''',
        "attach progression subsystem",
    )
    source = replace_once(source, '''\tdodge_time = 0.22
\tdodge_invulnerability_timer = 0.18
\tdodge_cooldown = 0.75
''', '''\tdodge_time = 0.22
\tdodge_invulnerability_timer = 0.22 if has_progression_skill("swift_step") else 0.18
\tdodge_cooldown = 0.62 if has_progression_skill("swift_step") else 0.75
''', "swift step upgrade effect")
    source = replace_once(source, '''\tdamage *= form_bonus
''', '''\tdamage *= form_bonus * (1.0 + float(progression.attributes.get("might", 0)) * 0.04)
\tif has_progression_skill("weapon_edge"):
\t\tdamage *= 1.12
''', "might and weapon mastery damage effects")
    source = replace_once(source, '''\t\t_add_rift_energy(9.0 if heavy else 6.0)
''', '''\t\t_add_rift_energy(9.0 if heavy else 6.0)
\t\tif has_progression_skill("combo_flow"):
\t\t\tstamina = minf(max_stamina, stamina + 2.0)
\t\t\tstamina_changed.emit(stamina, max_stamina)
''', "combo flow hit refund")
    source = replace_once(source, '''\tif blocking:
\t\tvar guard_cost := amount * 1.25
\t\tif stamina >= guard_cost:
\t\t\tstamina -= guard_cost
\t\t\tamount *= 0.28
''', '''\tif blocking:
\t\tvar guard_cost := amount * (1.0 if has_progression_skill("iron_guard") else 1.25)
\t\tif stamina >= guard_cost:
\t\t\tstamina -= guard_cost
\t\t\tamount *= 0.20 if has_progression_skill("iron_guard") else 0.28
''', "iron guard mitigation effect")
    source = replace_once(source, '''func _add_rift_energy(amount: float) -> void:
\tif rift_power != null:
\t\trift_power.add_energy(amount)
''', '''func _add_rift_energy(amount: float) -> void:
\tif rift_power != null:
\t\tvar focus_bonus := 1.0 + float(progression.attributes.get("focus", 0)) * 0.04
\t\tvar resonance_bonus := 1.2 if has_progression_skill("rift_resonance") else 1.0
\t\trift_power.add_energy(amount * focus_bonus * resonance_bonus)

func grant_progression_reward(experience_amount: int, item_rewards: Dictionary = {}) -> void:
\tif progression == null:
\t\treturn
\tprogression.grant_reward(experience_amount, item_rewards)
\texperience = progression.total_experience

func restore_progression(data: Dictionary) -> void:
\tif progression == null:
\t\treturn
\tprogression.restore(data)
\texperience = progression.total_experience
\t_apply_progression_effects()

func has_progression_skill(skill_id: String) -> bool:
\treturn progression != null and progression.has_skill(skill_id)

func unlock_progression_skill(skill_id: String) -> bool:
\tif progression == null or not progression.unlock_skill(skill_id):
\t\treturn false
\tif skill_id == "awakening_surge" and rift_power != null:
\t\trift_power.duration_bonus = 0.18
\tfeedback_requested.emit(GameLocale.t("skill_unlocked") + " " + GameLocale.t("skill_" + skill_id))
\treturn true

func upgrade_progression_attribute(attribute_id: String) -> bool:
\tif progression == null or not progression.spend_attribute_point(attribute_id):
\t\treturn false
\t_apply_progression_effects()
\tif attribute_id == "vitality":
\t\thealth = minf(max_health, health + 12.0)
\t\thealth_changed.emit(health, max_health)
\tfeedback_requested.emit(GameLocale.t("attribute_upgraded") + " " + GameLocale.t("attribute_" + attribute_id))
\treturn true

func _apply_progression_effects() -> void:
\tif progression == null:
\t\treturn
\tvar vitality := int(progression.attributes.get("vitality", 0))
\tvar agility := int(progression.attributes.get("agility", 0))
\tmax_health = 100.0 + float(vitality) * 12.0
\tmax_stamina = 100.0 + float(agility) * 6.0
\twalk_speed = 4.5 + float(agility) * 0.12
\tsprint_speed = 7.2 + float(agility) * 0.18
\tjump_velocity = 8.0 + float(agility) * 0.08
\thealth = minf(health, max_health)
\tstamina = minf(stamina, max_stamina)
\tif rift_power != null:
\t\trift_power.duration_bonus = 0.18 if has_progression_skill("awakening_surge") else 0.0

func _on_progression_changed(state: Dictionary) -> void:
\texperience = int(state.get("total_experience", experience))
\tprogression_changed.emit(state)

func _on_inventory_changed(items: Dictionary) -> void:
\tinventory_changed.emit(items)

func _on_progression_level_up(new_level: int) -> void:
\tfeedback_requested.emit(GameLocale.t("level_up") + " " + str(new_level))

func _on_progression_skill_unlocked(_skill_id: String) -> void:
\t_apply_progression_effects()
''', "progression player public API and attribute effects")
    path.write_text(source, encoding="utf-8")
    print("PLAYER_COMBAT_AND_PROGRESSION_INTEGRATED")


def patch_transformation() -> None:
    path = ROOT / "scripts/systems/rift_transformation_system.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "var remaining_duration: float = 0.0\n", "var remaining_duration: float = 0.0\nvar duration_bonus: float = 0.0\n", "transformation duration bonus")
    source = replace_once(source, "remaining_duration = FORM_DURATIONS[active_form]\n", "remaining_duration = FORM_DURATIONS[active_form] * (1.0 + clampf(duration_bonus, 0.0, 0.5))\n", "progression transformation duration")
    path.write_text(source, encoding="utf-8")
    print("TRANSFORMATION_MASTERY_DURATION_BONUS_APPLIED")


def patch_saving() -> None:
    path = ROOT / "scripts/systems/save_manager.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(
        source,
        "region_completed: bool = false, unlocked_forms: int = 0, rift_energy: float = 0.0) -> bool:",
        "region_completed: bool = false, unlocked_forms: int = 0, rift_energy: float = 0.0, progression_data: Dictionary = {}) -> bool:",
        "save manager progression parameter",
    )
    source = replace_once(source, 'data.set_value("progress", "rift_energy", clampf(rift_energy, 0.0, 100.0))\n', 'data.set_value("progress", "rift_energy", clampf(rift_energy, 0.0, 100.0))\n\tdata.set_value("progression", "data", progression_data.duplicate(true))\n', "save manager progression payload")
    source = replace_once(source, 'data.set_value("meta", "save_version", 2)', 'data.set_value("meta", "save_version", 3)', "save version migration")
    source = replace_once(source, '"rift_energy": clampf(float(data.get_value("progress", "rift_energy", 0.0)), 0.0, 100.0),\n', '"rift_energy": clampf(float(data.get_value("progress", "rift_energy", 0.0)), 0.0, 100.0),\n\t\t"progression": data.get_value("progression", "data", {}),\n', "load progression payload")
    path.write_text(source, encoding="utf-8")
    print("PROGRESSION_SAVE_MIGRATION_VERSION_3_APPLIED")


def patch_hud() -> None:
    path = ROOT / "scripts/ui/mobile_hud.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "signal save_pressed\n", "signal save_pressed\nsignal skill_unlock_requested(skill_id: String)\nsignal attribute_upgrade_requested(attribute_id: String)\n", "HUD progression interactions")
    source = replace_once(source, "var extra_action_panel: PanelContainer\n", "var extra_action_panel: PanelContainer\nvar progression_label: Label\nvar experience_bar: ProgressBar\nvar inventory_label: Label\nvar skill_panel: PanelContainer\nvar skill_points_label: Label\nvar attribute_points_label: Label\nvar skill_buttons: Dictionary = {}\nvar attribute_buttons: Dictionary = {}\n", "HUD progression state")
    source = replace_once(source, "info_panel.offset_bottom = 166", "info_panel.offset_bottom = 222", "expanded information panel height")
    source = replace_once(source, "info_column.add_child(rift_energy_bar)\n", '''info_column.add_child(rift_energy_bar)
\tprogression_label = Label.new()
\tprogression_label.name = "ProgressionLabel"
\tprogression_label.add_theme_font_size_override("font_size", 12)
\tinfo_column.add_child(progression_label)
\texperience_bar = ProgressBar.new()
\texperience_bar.name = "ExperienceBar"
\texperience_bar.custom_minimum_size = Vector2(270, 10)
\texperience_bar.max_value = 100
\texperience_bar.value = 0
\texperience_bar.show_percentage = false
\tinfo_column.add_child(experience_bar)
\tinventory_label = Label.new()
\tinventory_label.name = "InventoryLabel"
\tinventory_label.add_theme_font_size_override("font_size", 11)
\tinventory_label.add_theme_color_override("font_color", Color(0.82, 0.88, 0.75))
\tinfo_column.add_child(inventory_label)
''', "HUD experience and material display")
    source = replace_once(source, "objective_label.offset_top = 180\n\tobjective_label.offset_right = 430\n\tobjective_label.offset_bottom = 230", "objective_label.offset_top = 235\n\tobjective_label.offset_right = 430\n\tobjective_label.offset_bottom = 285", "objective spacing beneath progression HUD")
    source = replace_once(source, '''\troot.add_child(save_button)

\t# Right thumb moves the hero; the left thumb owns a compact combat cluster.
''', '''\troot.add_child(save_button)

\tvar skills_button := _action_button(GameLocale.t("skills"), "skills", Vector2(90, 48))
\tskills_button.name = "SkillsButton"
\tskills_button.anchor_left = 1.0
\tskills_button.anchor_top = 0.0
\tskills_button.anchor_right = 1.0
\tskills_button.anchor_bottom = 0.0
\tskills_button.offset_left = -308
\tskills_button.offset_top = 18
\tskills_button.offset_right = -214
\tskills_button.offset_bottom = 68
\troot.add_child(skills_button)
\t_build_progression_panel(root)

\t# Right thumb moves the hero; the left thumb owns a compact combat cluster.
''', "HUD skills entry point")
    source = replace_once(source, "func _combat_panel_style() -> StyleBoxFlat:\n", '''func _build_progression_panel(root: Control) -> void:
\tskill_panel = PanelContainer.new()
\tskill_panel.name = "ProgressionPanel"
\tskill_panel.anchor_left = 0.5
\tskill_panel.anchor_top = 0.5
\tskill_panel.anchor_right = 0.5
\tskill_panel.anchor_bottom = 0.5
\tskill_panel.offset_left = -245
\tskill_panel.offset_top = -245
\tskill_panel.offset_right = 245
\tskill_panel.offset_bottom = 245
\tskill_panel.visible = false
\tskill_panel.add_theme_stylebox_override("panel", _combat_panel_style())
\troot.add_child(skill_panel)
\tvar scroll := ScrollContainer.new()
\tscroll.name = "ProgressionScroll"
\tscroll.custom_minimum_size = Vector2(450, 440)
\tskill_panel.add_child(scroll)
\tvar column := VBoxContainer.new()
\tcolumn.name = "ProgressionColumn"
\tcolumn.add_theme_constant_override("separation", 9)
\tscroll.add_child(column)
\tvar title := Label.new()
\ttitle.text = GameLocale.t("skills")
\ttitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
\ttitle.add_theme_font_size_override("font_size", 21)
\tcolumn.add_child(title)
\tskill_points_label = Label.new()
\tskill_points_label.name = "SkillPointsLabel"
\tcolumn.add_child(skill_points_label)
\tvar skill_grid := GridContainer.new()
\tskill_grid.name = "SkillButtons"
\tskill_grid.columns = 2
\tskill_grid.add_theme_constant_override("h_separation", 8)
\tskill_grid.add_theme_constant_override("v_separation", 8)
\tcolumn.add_child(skill_grid)
\tvar skill_ids: Array[String] = ["combo_flow", "weapon_edge", "rift_resonance", "awakening_surge", "iron_guard", "swift_step"]
\tfor skill_id: String in skill_ids:
\t\tvar skill_button := Button.new()
\t\tskill_button.name = "Skill_" + skill_id
\t\tskill_button.custom_minimum_size = Vector2(205, 50)
\t\tskill_button.text = GameLocale.t("skill_" + skill_id) + " · 1 SP"
\t\tskill_button.pressed.connect(func() -> void: skill_unlock_requested.emit(skill_id))
\t\tskill_grid.add_child(skill_button)
\t\tskill_buttons[skill_id] = skill_button
\tvar attribute_title := Label.new()
\tattribute_title.text = GameLocale.t("attributes")
\tattribute_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
\tcolumn.add_child(attribute_title)
\tattribute_points_label = Label.new()
\tattribute_points_label.name = "AttributePointsLabel"
\tcolumn.add_child(attribute_points_label)
\tvar attribute_grid := GridContainer.new()
\tattribute_grid.name = "AttributeButtons"
\tattribute_grid.columns = 2
\tattribute_grid.add_theme_constant_override("h_separation", 8)
\tattribute_grid.add_theme_constant_override("v_separation", 8)
\tcolumn.add_child(attribute_grid)
\tvar attribute_ids: Array[String] = ["might", "vitality", "agility", "focus"]
\tfor attribute_id: String in attribute_ids:
\t\tvar attribute_button := Button.new()
\t\tattribute_button.name = "Attribute_" + attribute_id
\t\tattribute_button.custom_minimum_size = Vector2(205, 44)
\t\tattribute_button.text = GameLocale.t("attribute_" + attribute_id) + " +1"
\t\tattribute_button.pressed.connect(func() -> void: attribute_upgrade_requested.emit(attribute_id))
\t\tattribute_grid.add_child(attribute_button)
\t\tattribute_buttons[attribute_id] = attribute_button
\tvar close_button := Button.new()
\tclose_button.name = "CloseProgression"
\tclose_button.text = GameLocale.t("close")
\tclose_button.pressed.connect(func() -> void: skill_panel.visible = false)
\tcolumn.add_child(close_button)

func update_progression(state: Dictionary) -> void:
\tif progression_label != null:
\t\tprogression_label.text = GameLocale.t("level") + " " + str(state.get("level", 1)) + "  ·  " + GameLocale.t("skill_points_short") + " " + str(state.get("skill_points", 0))
\tif experience_bar != null:
\t\texperience_bar.max_value = maxi(1, int(state.get("experience_required", 100)))
\t\texperience_bar.value = int(state.get("current_experience", 0))
\tif skill_points_label != null:
\t\tskill_points_label.text = GameLocale.t("skill_points") + ": " + str(state.get("skill_points", 0))
\tif attribute_points_label != null:
\t\tattribute_points_label.text = GameLocale.t("attribute_points") + ": " + str(state.get("attribute_points", 0))
\tvar unlocked: Dictionary = state.get("unlocked_skills", {})
\tfor skill_id: String in skill_buttons.keys():
\t\tvar button: Button = skill_buttons[skill_id]
\t\tvar has_skill := bool(unlocked.get(skill_id, false))
\t\tbutton.text = GameLocale.t("skill_" + skill_id) + (" ✓" if has_skill else " · 1 SP")
\t\tbutton.disabled = has_skill or int(state.get("skill_points", 0)) < 1
\tvar ranks: Dictionary = state.get("attributes", {})
\tfor attribute_id: String in attribute_buttons.keys():
\t\tvar button: Button = attribute_buttons[attribute_id]
\t\tbutton.text = GameLocale.t("attribute_" + attribute_id) + "  +" + str(ranks.get(attribute_id, 0)) + "  ↑"
\t\tbutton.disabled = int(state.get("attribute_points", 0)) < 1

func update_inventory(items: Dictionary) -> void:
\tif inventory_label == null:
\t\treturn
\tinventory_label.text = GameLocale.t("inventory") + "  ◆ " + str(items.get("rift_shard", 0)) + "  ◈ " + str(items.get("verdant_essence", 0)) + "  ✦ " + str(items.get("forest_herb", 0))

func _combat_panel_style() -> StyleBoxFlat:
''', "progression panel construction and refresh")
    source = replace_once(source, '''\tmatch action:
\t\t"menu": menu_pressed.emit()
\t\t"save": save_pressed.emit()
\t\t"interact": interaction_pressed.emit()
''', '''\tmatch action:
\t\t"menu": menu_pressed.emit()
\t\t"save": save_pressed.emit()
\t\t"skills":
\t\t\tif skill_panel != null:
\t\t\t\tskill_panel.visible = not skill_panel.visible
\t\t\tif extra_action_panel != null:
\t\t\t\textra_action_panel.visible = false
\t\t"interact": interaction_pressed.emit()
''', "skills panel toggle action")
    path.write_text(source, encoding="utf-8")
    print("MOBILE_PROGRESSION_HUD_AND_SKILL_PANEL_APPLIED")


def patch_locale() -> None:
    path = ROOT / "scripts/systems/game_locale.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(
        source,
        '"ctrl_guard": "حراسة", "ctrl_parry": "صد", "ctrl_lock": "قفل", "ctrl_transform": "تحول", "ctrl_special": "انفجار",\n',
        '"ctrl_guard": "حراسة", "ctrl_parry": "صد", "ctrl_lock": "قفل", "ctrl_transform": "تحول", "ctrl_special": "انفجار",\n\t\t"level": "مستوى", "skill_points": "نقاط المهارة", "skill_points_short": "م.م", "attribute_points": "نقاط السمات", "attributes": "السمات", "skills": "المهارات", "inventory": "الموارد",\n\t\t"rift_shard": "شظية الصدع", "verdant_essence": "جوهر الغابة", "forest_herb": "عشبة الغابة", "level_up": "ارتقيت إلى المستوى", "skill_unlocked": "تم فتح المهارة:", "attribute_upgraded": "تم تحسين السمة:",\n\t\t"skill_combo_flow": "تدفق القتال", "skill_weapon_edge": "حد السلاح", "skill_rift_resonance": "رنين الصدع", "skill_awakening_surge": "اندفاع الاستيقاظ", "skill_iron_guard": "الحارس الفولاذي", "skill_swift_step": "الخطوة الخاطفة",\n\t\t"attribute_might": "القوة", "attribute_vitality": "الحيوية", "attribute_agility": "الرشاقة", "attribute_focus": "التركيز",\n',
        "Arabic progression localization",
    )
    source = replace_once(
        source,
        '"ctrl_guard": "Guard", "ctrl_parry": "Parry", "ctrl_lock": "Lock", "ctrl_transform": "Awaken", "ctrl_special": "Burst",\n',
        '"ctrl_guard": "Guard", "ctrl_parry": "Parry", "ctrl_lock": "Lock", "ctrl_transform": "Awaken", "ctrl_special": "Burst",\n\t\t"level": "Level", "skill_points": "Skill Points", "skill_points_short": "SP", "attribute_points": "Attribute Points", "attributes": "Attributes", "skills": "Skills", "inventory": "Materials",\n\t\t"rift_shard": "Rift Shard", "verdant_essence": "Verdant Essence", "forest_herb": "Forest Herb", "level_up": "Level up!", "skill_unlocked": "Skill unlocked:", "attribute_upgraded": "Attribute improved:",\n\t\t"skill_combo_flow": "Combat Flow", "skill_weapon_edge": "Weapon Edge", "skill_rift_resonance": "Rift Resonance", "skill_awakening_surge": "Awakening Surge", "skill_iron_guard": "Iron Guard", "skill_swift_step": "Swift Step",\n\t\t"attribute_might": "Might", "attribute_vitality": "Vitality", "attribute_agility": "Agility", "attribute_focus": "Focus",\n',
        "English progression localization",
    )
    path.write_text(source, encoding="utf-8")
    print("PROGRESSION_AND_INVENTORY_LOCALIZATION_APPLIED")


def patch_world() -> None:
    path = ROOT / "scripts/world/verdant_reach.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, '''\tplayer.defeated.connect(_on_player_defeated)
''', '''\tplayer.defeated.connect(_on_player_defeated)
\tplayer.progression_changed.connect(_on_player_progression_changed)
\tplayer.inventory_changed.connect(_on_player_inventory_changed)
''', "world progression signal connections")
    source = replace_once(source, '''\tif saved.has("experience"):
\t\tplayer.experience = maxi(0, int(saved["experience"]))
\tplayer.restore_transformation(int(saved.get("unlocked_forms", 0)), float(saved.get("rift_energy", 0.0)))
''', '''\tif saved.has("progression") and saved["progression"] is Dictionary:
\t\tplayer.restore_progression(saved["progression"])
\telse:
\t\tplayer.restore_progression({"total_experience": int(saved.get("experience", 0))})
\tplayer.restore_transformation(int(saved.get("unlocked_forms", 0)), float(saved.get("rift_energy", 0.0)))
''', "restore progression and legacy XP")
    source = replace_once(source, '''\thud.update_rift_energy(player.rift_power.energy, RiftTransformationSystem.MAX_ENERGY, player.rift_power.active_form, player.rift_power.highest_unlocked_form)
''', '''\thud.update_rift_energy(player.rift_power.energy, RiftTransformationSystem.MAX_ENERGY, player.rift_power.active_form, player.rift_power.highest_unlocked_form)
\thud.update_progression(player.progression.get_state())
\thud.update_inventory(player.progression.inventory)
\thud.skill_unlock_requested.connect(_on_skill_unlock_requested)
\thud.attribute_upgrade_requested.connect(_on_attribute_upgrade_requested)
''', "initial progression HUD state and panel callbacks")
    source = replace_once(source, '''\t\t\tplayer.experience += 20
\t\t\tplayer.unlock_transformation(1)
''', '''\t\t\tplayer.grant_progression_reward(20, {"rift_shard": 1, "verdant_essence": 2})
\t\t\tplayer.unlock_transformation(1)
''', "region completion progression reward")
    source = replace_once(source, '''\t\t\tplayer.experience += 20
\t\t\tif is_instance_valid(training_enemy):
''', '''\t\t\tplayer.grant_progression_reward(20, {"forest_herb": 1})
\t\t\tif is_instance_valid(training_enemy):
''', "shrine discovery reward")
    source = replace_once(source, '''\t\tplayer.global_position, player.health, player.experience, shrine_awakened,
\t\tenemy_defeated, region_completed, player.rift_power.highest_unlocked_form, player.rift_power.energy
''', '''\t\tplayer.global_position, player.health, player.experience, shrine_awakened,
\t\tenemy_defeated, region_completed, player.rift_power.highest_unlocked_form, player.rift_power.energy,
\t\tplayer.progression.to_save_data()
''', "persist progression data with save")
    source = replace_once(source, '''func _on_player_defeated() -> void:
''', '''func _on_player_progression_changed(state: Dictionary) -> void:
\tif is_instance_valid(hud):
\t\thud.update_progression(state)

func _on_player_inventory_changed(items: Dictionary) -> void:
\tif is_instance_valid(hud):
\t\thud.update_inventory(items)

func _on_skill_unlock_requested(skill_id: String) -> void:
\tif player.unlock_progression_skill(skill_id):
\t\tif is_instance_valid(hud):
\t\t\thud.show_message(GameLocale.t("skill_unlocked") + " " + GameLocale.t("skill_" + skill_id))
\telse:
\t\tif is_instance_valid(hud):
\t\t\thud.show_message(GameLocale.t("skill_points") + ": " + str(player.progression.skill_points))

func _on_attribute_upgrade_requested(attribute_id: String) -> void:
\tif player.upgrade_progression_attribute(attribute_id):
\t\tif is_instance_valid(hud):
\t\t\thud.show_message(GameLocale.t("attribute_upgraded") + " " + GameLocale.t("attribute_" + attribute_id))
\telse:
\t\tif is_instance_valid(hud):
\t\t\thud.show_message(GameLocale.t("attribute_points") + ": " + str(player.progression.attribute_points))

func _on_player_defeated() -> void:
''', "progression panel upgrade handlers")
    source = replace_once(source, '''func _on_field_enemy_defeated() -> void:
\tplayer.experience += 14
\tplayer.rift_power.add_energy(14.0)
''', '''func _on_field_enemy_defeated() -> void:
\tplayer.grant_progression_reward(14, {"rift_shard": 1, "verdant_essence": 1})
\tplayer.rift_power.add_energy(14.0)
''', "field enemy experience and loot reward")
    source = replace_once(source, '''func _on_enemy_defeated() -> void:
\tenemy_defeated = true
\tplayer.experience += 35
\tplayer.rift_power.add_energy(18.0)
''', '''func _on_enemy_defeated() -> void:
\tenemy_defeated = true
\tplayer.grant_progression_reward(35, {"rift_shard": 2, "verdant_essence": 2})
\tplayer.rift_power.add_energy(18.0)
''', "guardian experience and rare loot reward")
    path.write_text(source, encoding="utf-8")
    print("VERDANT_REACH_REWARDS_AUTOSAVE_AND_SKILL_PANEL_WIRED")


def patch_legacy_structure_tests() -> None:
    path = ROOT / "tests/test_project_structure.py"
    if not path.is_file():
        raise SystemExit("Legacy project structure test suite is missing.")
    source = path.read_text(encoding="utf-8")
    old_version = "        self.assertIn('save_version\", 2', save_manager)\n"
    new_version = "        self.assertIn('save_version\", 3', save_manager)\n        self.assertIn('progression_data.duplicate(true)', save_manager)\n"
    source = replace_once(source, old_version, new_version, "save version 3 regression expectations")
    old_xp = "        self.assertIn('player.experience = maxi(0, int(saved[\"experience\"]))', world)\n"
    new_xp = "        self.assertIn('player.restore_progression({\"total_experience\": int(saved.get(\"experience\", 0))})', world)\n        self.assertIn(\"player.progression.to_save_data()\", world)\n"
    source = replace_once(source, old_xp, new_xp, "legacy experience migration regression expectations")
    path.write_text(source, encoding="utf-8")
    print("LEGACY_STRUCTURE_TESTS_UPDATED_FOR_VERSION_3_PROGRESSION_MIGRATION")


def patch_smoke_test() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    if "PROGRESSION_SMOKE_OK" in source:
        print("PROGRESSION_SMOKE_ALREADY_APPLIED")
        return
    anchor = '''\tprint("LOCK_ON_SMOKE_OK: camera-prioritized target, visible ring, light/heavy hit detection, guard, dodge invulnerability and parry counter.")
'''
    if anchor not in source:
        raise SystemExit("Could not locate target-lock smoke completion marker.")
    block = anchor + '''\tif player.progression == null or player.progression.level != 1 or player.progression.skill_points != 0:
\t\tpush_error("The player progression subsystem did not start with a valid level-one state.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar starting_experience: int = player.progression.current_experience
\tplayer.grant_progression_reward(250 - starting_experience, {"rift_shard": 2, "verdant_essence": 1})
\tif player.progression.level != 3 or player.progression.current_experience != 5 or player.progression.skill_points != 2 or player.progression.attribute_points != 2:
\t\tpush_error("Experience rewards did not advance levels and award skill/attribute points with XP carry-over.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not player.unlock_progression_skill("swift_step") or not player.has_progression_skill("swift_step"):
\t\tpush_error("Spending a skill point did not unlock the Swift Step mobility skill.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not player.upgrade_progression_attribute("vitality") or not is_equal_approx(player.max_health, 112.0):
\t\tpush_error("Spending an attribute point did not improve vitality and maximum health.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar progression_snapshot: Dictionary = player.progression.to_save_data()
\tvar restored_progression := PlayerProgression.new()
\tinstance.add_child(restored_progression)
\trestored_progression.restore(progression_snapshot)
\tif restored_progression.level != 3 or not restored_progression.has_skill("swift_step") or int(restored_progression.inventory.get("rift_shard", 0)) != 2 or int(restored_progression.attributes.get("vitality", 0)) != 1:
\t\tpush_error("Saved level, unlocked skill, attribute rank or materials did not restore correctly.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar progression_panel := hud.get_node_or_null("HUDRoot/ProgressionPanel")
\tvar skill_buttons := hud.get_node_or_null("HUDRoot/ProgressionPanel/ProgressionScroll/ProgressionColumn/SkillButtons")
\tvar attribute_buttons := hud.get_node_or_null("HUDRoot/ProgressionPanel/ProgressionScroll/ProgressionColumn/AttributeButtons")
\tif progression_panel == null or skill_buttons == null or skill_buttons.get_child_count() != 6 or attribute_buttons == null or attribute_buttons.get_child_count() != 4:
\t\tpush_error("The six-branch skill panel or four attribute upgrade controls are incomplete.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\thud.update_progression(player.progression.get_state())
\thud.update_inventory(player.progression.inventory)
\tvar skills_toggle := hud.get_node_or_null("HUDRoot/SkillsButton")
\tif skills_toggle == null:
\t\tpush_error("The progression screen cannot be opened from the mobile HUD.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tprogression_panel.visible = true
\tif not progression_panel.visible or not skill_buttons.get_node("Skill_swift_step").disabled:
\t\tpush_error("The unlocked skill state was not reflected in the progression panel.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tprogression_panel.visible = false
\tprint("PROGRESSION_SMOKE_OK: XP, level-ups, points, six skill branches, attribute upgrades, loot inventory, save/restore and mobile progression UI.")
'''
    source = source.replace(anchor, block, 1)
    path.write_text(source, encoding="utf-8")
    print("PROGRESSION_AND_INVENTORY_GODOT_SMOKE_APPLIED")


def main() -> None:
    required = [
        ROOT / "scripts/player/player_controller.gd",
        ROOT / "scripts/systems/rift_transformation_system.gd",
        ROOT / "scripts/systems/save_manager.gd",
        ROOT / "scripts/ui/mobile_hud.gd",
        ROOT / "scripts/systems/game_locale.gd",
        ROOT / "scripts/world/verdant_reach.gd",
        ROOT / "tests/godot_smoke.gd",
    ]
    if not all(path.is_file() for path in required):
        raise SystemExit("One or more progression integration source files are missing.")
    create_progression_system()
    patch_player()
    patch_transformation()
    patch_saving()
    patch_hud()
    patch_locale()
    patch_world()
    patch_legacy_structure_tests()
    patch_smoke_test()


if __name__ == "__main__":
    main()
