#!/usr/bin/env python3
"""Add six distinct weapon classes, unlockable armor, upgrade materials and visible equipment."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, name: str) -> str:
    if new in source:
        return source
    if old not in source:
        raise SystemExit(f"Missing expected source section for {name}; refusing a partial patch.")
    return source.replace(old, new, 1)


def patch_progression() -> None:
    path = ROOT / "scripts/systems/player_progression.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, 'const ATTRIBUTES: Array[String] = ["might", "vitality", "agility", "focus"]\n', '''const WEAPONS: Dictionary = {
	"single_sword": {"damage": 1.0, "speed": 1.0, "reach": 0.0, "stamina": 1.0, "range": 2.3, "style": "melee", "combo_steps": 3, "energy_gain": 1.0, "unlock_cost": {}},
	"dual_blades": {"damage": 0.72, "speed": 1.36, "reach": -0.12, "stamina": 0.72, "range": 2.05, "style": "melee", "combo_steps": 4, "energy_gain": 0.9, "unlock_cost": {"verdant_essence": 3, "forest_herb": 2}},
	"greatsword": {"damage": 1.58, "speed": 0.62, "reach": 0.42, "stamina": 1.55, "range": 2.75, "style": "melee", "combo_steps": 2, "energy_gain": 1.25, "unlock_cost": {"rift_shard": 3, "verdant_essence": 2}},
	"spear": {"damage": 1.14, "speed": 0.86, "reach": 0.78, "stamina": 1.08, "range": 3.15, "style": "melee", "combo_steps": 3, "energy_gain": 1.05, "unlock_cost": {"verdant_essence": 4, "forest_herb": 1}},
	"bow": {"damage": 1.34, "speed": 0.74, "reach": 0.0, "stamina": 1.22, "range": 18.0, "style": "ranged", "combo_steps": 2, "energy_gain": 0.95, "unlock_cost": {"rift_shard": 2, "verdant_essence": 3}},
	"rift_blade": {"damage": 1.28, "speed": 1.02, "reach": 0.18, "stamina": 1.12, "range": 2.55, "style": "energy", "combo_steps": 3, "energy_gain": 1.55, "unlock_cost": {"rift_shard": 4, "verdant_essence": 3}}
}
const ARMORS: Dictionary = {
	"trail_leather": {"damage_reduction": 0.0, "max_health": 0, "max_stamina": 0, "speed": 1.02, "unlock_cost": {}},
	"groveguard": {"damage_reduction": 0.10, "max_health": 8, "max_stamina": 4, "speed": 1.0, "unlock_cost": {"verdant_essence": 3, "forest_herb": 2}},
	"rift_plate": {"damage_reduction": 0.17, "max_health": 22, "max_stamina": -8, "speed": 0.97, "unlock_cost": {"rift_shard": 4, "verdant_essence": 2}}
}
const ATTRIBUTES: Array[String] = ["might", "vitality", "agility", "focus"]
''', "weapon and armor catalog")
    source = replace_once(source, 'var inventory: Dictionary = {"rift_shard": 0, "verdant_essence": 0, "forest_herb": 0}\n', '''var inventory: Dictionary = {"rift_shard": 0, "verdant_essence": 0, "forest_herb": 0}
var unlocked_weapons: Dictionary = {"single_sword": true}
var equipped_weapon: String = "single_sword"
var weapon_levels: Dictionary = {"single_sword": 1}
var unlocked_armors: Dictionary = {"trail_leather": true}
var equipped_armor: String = "trail_leather"
var armor_levels: Dictionary = {"trail_leather": 1}
''', "persistent equipment state")
    methods = '''func _can_afford_materials(cost: Dictionary) -> bool:
	for item_id: Variant in cost.keys():
		if not ITEM_KEYS.has(str(item_id)) or int(inventory.get(str(item_id), 0)) < int(cost[item_id]):
			return false
	return true

func _spend_materials(cost: Dictionary) -> bool:
	if not _can_afford_materials(cost):
		return false
	for item_id: Variant in cost.keys():
		var key := str(item_id)
		inventory[key] = maxi(0, int(inventory.get(key, 0)) - int(cost[item_id]))
	inventory_changed.emit(inventory.duplicate(true))
	return true

func unlock_weapon(weapon_id: String) -> bool:
	if not WEAPONS.has(weapon_id) or bool(unlocked_weapons.get(weapon_id, false)):
		return false
	var cost: Dictionary = WEAPONS[weapon_id].get("unlock_cost", {})
	if not _spend_materials(cost):
		return false
	unlocked_weapons[weapon_id] = true
	weapon_levels[weapon_id] = 1
	_emit_state()
	return true

func equip_weapon(weapon_id: String) -> bool:
	if not bool(unlocked_weapons.get(weapon_id, false)) or not WEAPONS.has(weapon_id):
		return false
	equipped_weapon = weapon_id
	_emit_state()
	return true

func upgrade_weapon(weapon_id: String) -> bool:
	if not bool(unlocked_weapons.get(weapon_id, false)) or not WEAPONS.has(weapon_id):
		return false
	var rank := int(weapon_levels.get(weapon_id, 1))
	if rank >= 5:
		return false
	var cost := {"rift_shard": rank, "verdant_essence": rank + 1}
	if not _spend_materials(cost):
		return false
	weapon_levels[weapon_id] = rank + 1
	_emit_state()
	return true

func get_weapon_profile() -> Dictionary:
	var profile: Dictionary = WEAPONS.get(equipped_weapon, WEAPONS["single_sword"]).duplicate(true)
	var rank := clampi(int(weapon_levels.get(equipped_weapon, 1)), 1, 5)
	profile["damage"] = float(profile.get("damage", 1.0)) * (1.0 + float(rank - 1) * 0.09)
	profile["speed"] = float(profile.get("speed", 1.0)) * (1.0 + float(rank - 1) * 0.035)
	profile["stamina"] = maxf(0.58, float(profile.get("stamina", 1.0)) * (1.0 - float(rank - 1) * 0.035))
	profile["rank"] = rank
	return profile

func unlock_armor(armor_id: String) -> bool:
	if not ARMORS.has(armor_id) or bool(unlocked_armors.get(armor_id, false)):
		return false
	var cost: Dictionary = ARMORS[armor_id].get("unlock_cost", {})
	if not _spend_materials(cost):
		return false
	unlocked_armors[armor_id] = true
	armor_levels[armor_id] = 1
	_emit_state()
	return true

func equip_armor(armor_id: String) -> bool:
	if not bool(unlocked_armors.get(armor_id, false)) or not ARMORS.has(armor_id):
		return false
	equipped_armor = armor_id
	_emit_state()
	return true

func upgrade_armor(armor_id: String) -> bool:
	if not bool(unlocked_armors.get(armor_id, false)) or not ARMORS.has(armor_id):
		return false
	var rank := int(armor_levels.get(armor_id, 1))
	if rank >= 5:
		return false
	var cost := {"rift_shard": rank + 1, "verdant_essence": rank}
	if not _spend_materials(cost):
		return false
	armor_levels[armor_id] = rank + 1
	_emit_state()
	return true

func get_armor_profile() -> Dictionary:
	var profile: Dictionary = ARMORS.get(equipped_armor, ARMORS["trail_leather"]).duplicate(true)
	var rank := clampi(int(armor_levels.get(equipped_armor, 1)), 1, 5)
	profile["damage_reduction"] = minf(0.34, float(profile.get("damage_reduction", 0.0)) + float(rank - 1) * 0.025)
	profile["max_health"] = int(profile.get("max_health", 0)) + (rank - 1) * 4
	profile["max_stamina"] = int(profile.get("max_stamina", 0)) + (rank - 1) * 2
	profile["rank"] = rank
	return profile

'''
    source = replace_once(source, "func get_state() -> Dictionary:\n", methods + "func get_state() -> Dictionary:\n", "equipment operations")
    source = replace_once(source, '"inventory": inventory.duplicate(true),\n', '''"inventory": inventory.duplicate(true),
		"unlocked_weapons": unlocked_weapons.duplicate(true),
		"equipped_weapon": equipped_weapon,
		"weapon_levels": weapon_levels.duplicate(true),
		"unlocked_armors": unlocked_armors.duplicate(true),
		"equipped_armor": equipped_armor,
		"armor_levels": armor_levels.duplicate(true),
''', "serialize equipment in progression state")
    source = replace_once(source, '''	for item_id: String in ITEM_KEYS:
		inventory[item_id] = maxi(0, int(data.get("inventory", {}).get(item_id, 0)))
	if not data.has("level"):
''', '''	for item_id: String in ITEM_KEYS:
		inventory[item_id] = maxi(0, int(data.get("inventory", {}).get(item_id, 0)))
	var stored_weapons: Variant = data.get("unlocked_weapons", {"single_sword": true})
	var stored_weapon_levels: Variant = data.get("weapon_levels", {"single_sword": 1})
	var stored_armors: Variant = data.get("unlocked_armors", {"trail_leather": true})
	var stored_armor_levels: Variant = data.get("armor_levels", {"trail_leather": 1})
	unlocked_weapons = stored_weapons.duplicate(true) if stored_weapons is Dictionary else {"single_sword": true}
	weapon_levels = stored_weapon_levels.duplicate(true) if stored_weapon_levels is Dictionary else {"single_sword": 1}
	unlocked_armors = stored_armors.duplicate(true) if stored_armors is Dictionary else {"trail_leather": true}
	armor_levels = stored_armor_levels.duplicate(true) if stored_armor_levels is Dictionary else {"trail_leather": 1}
	unlocked_weapons["single_sword"] = true
	unlocked_armors["trail_leather"] = true
	equipped_weapon = str(data.get("equipped_weapon", "single_sword"))
	equipped_armor = str(data.get("equipped_armor", "trail_leather"))
	if not bool(unlocked_weapons.get(equipped_weapon, false)):
		equipped_weapon = "single_sword"
	if not bool(unlocked_armors.get(equipped_armor, false)):
		equipped_armor = "trail_leather"
	if not weapon_levels.has(equipped_weapon):
		weapon_levels[equipped_weapon] = 1
	if not armor_levels.has(equipped_armor):
		armor_levels[equipped_armor] = 1
	if not data.has("level"):
''', "restore unlocked gear and equipped loadout")
    path.write_text(source, encoding="utf-8")
    print("SIX_WEAPON_CLASSES_AND_THREE_ARMOR_SETS_ADDED")


def patch_player() -> None:
    path = ROOT / "scripts/player/player_controller.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, '''	var damage: float
	var stamina_cost: float
''', '''	var weapon_profile: Dictionary = progression.get_weapon_profile()
	var weapon_speed := maxf(0.45, float(weapon_profile.get("speed", 1.0)))
	var weapon_stamina := maxf(0.55, float(weapon_profile.get("stamina", 1.0)))
	var combo_steps := clampi(int(weapon_profile.get("combo_steps", 3)), 2, 4)
	var damage: float
	var stamina_cost: float
''', "read equipped weapon's combat profile")
    source = replace_once(source, '''		stamina_cost = 14.0
''', '''		stamina_cost = 14.0 * weapon_stamina
''', "heavy weapon stamina modifier")
    source = replace_once(source, '''		attack_cooldown = 0.74
''', '''		attack_cooldown = 0.74 / weapon_speed
''', "heavy weapon attack speed")
    source = replace_once(source, "var next_combo_step := 1 if combo_timer <= 0.0 else (combo_step % 3) + 1\n", "var next_combo_step := 1 if combo_timer <= 0.0 else (combo_step % combo_steps) + 1\n", "weapon-specific combo length")
    source = replace_once(source, "var combo_cost: Array[float] = [4.0, 5.0, 7.0]\n", "var combo_cost: Array[float] = [4.0, 5.0, 7.0, 8.0]\n", "four-hit dual blade stamina sequence")
    source = replace_once(source, "stamina_cost = combo_cost[next_combo_step - 1]\n", "stamina_cost = combo_cost[next_combo_step - 1] * weapon_stamina\n", "weapon-specific light combo stamina")
    source = replace_once(source, "var combo_damage: Array[float] = [16.0, 21.0, 28.0]\n", "var combo_damage: Array[float] = [16.0, 21.0, 28.0, 33.0]\n", "four-hit combo damage sequence")
    source = replace_once(source, "attack_cooldown = 0.30 if combo_step == 1 else (0.34 if combo_step == 2 else 0.46)\n", "attack_cooldown = (0.30 if combo_step == 1 else (0.34 if combo_step == 2 else (0.46 if combo_step == 3 else 0.50))) / weapon_speed\n", "weapon-specific light combo speed")
    source = replace_once(source, "damage *= form_bonus * (1.0 + float(progression.attributes.get(\"might\", 0)) * 0.04)\n", "damage *= form_bonus * (1.0 + float(progression.attributes.get(\"might\", 0)) * 0.04) * float(weapon_profile.get(\"damage\", 1.0))\n", "weapon and mastery damage multiplier")
    source = replace_once(source, '''	var sphere := SphereShape3D.new()
	var form_reach_bonus := 0.0 if rift_power == null else float(rift_power.active_form) * 0.12
	sphere.radius = (1.55 if heavy else (1.16 if combo_step < 3 else 1.28)) + form_reach_bonus
''', '''	if str(weapon_profile.get("style", "melee")) == "ranged":
		_perform_bow_attack(damage, attack_direction, float(weapon_profile.get("range", 18.0)), float(weapon_profile.get("energy_gain", 1.0)))
		return
	var sphere := SphereShape3D.new()
	var form_reach_bonus := 0.0 if rift_power == null else float(rift_power.active_form) * 0.12
	var weapon_reach_bonus := float(weapon_profile.get("reach", 0.0))
	sphere.radius = maxf(0.75, (1.55 if heavy else (1.16 if combo_step < 3 else 1.28)) + form_reach_bonus + weapon_reach_bonus * 0.48)
''', "weapon reach and ranged bow firing branch")
    source = replace_once(source, '''		_add_rift_energy(9.0 if heavy else 6.0)
''', '''		_add_rift_energy((9.0 if heavy else 6.0) * float(weapon_profile.get("energy_gain", 1.0)))
''', "weapon-specific energy generation")
    ranged = '''func _perform_bow_attack(damage: float, attack_direction: Vector3, weapon_range: float, energy_gain: float) -> void:
	var shot_origin := global_position + Vector3.UP * 1.3 + attack_direction * 0.38
	var shot_end := shot_origin + attack_direction * weapon_range
	var query := PhysicsRayQueryParameters3D.create(shot_origin, shot_end)
	query.collision_mask = 2
	query.collide_with_areas = false
	query.collide_with_bodies = true
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	var impact_point: Vector3 = hit.get("position", shot_end)
	var arrow := MeshInstance3D.new()
	arrow.name = "PlayerRiftArrow"
	var arrow_mesh := BoxMesh.new()
	arrow_mesh.size = Vector3(0.035, 0.035, 0.72)
	arrow.mesh = arrow_mesh
	var arrow_material := StandardMaterial3D.new()
	arrow_material.albedo_color = Color(0.75, 0.88, 0.73)
	arrow_material.metallic = 0.45
	arrow_material.emission_enabled = true
	arrow_material.emission = Color(0.18, 0.95, 0.66)
	arrow_material.emission_energy_multiplier = 0.8
	arrow.material_override = arrow_material
	arrow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(arrow)
	arrow.global_position = shot_origin
	if impact_point.distance_squared_to(shot_origin) > 0.01:
		arrow.look_at(impact_point, Vector3.UP)
	var arrow_tween := create_tween()
	arrow_tween.tween_property(arrow, "global_position", impact_point, 0.18)
	arrow_tween.tween_callback(arrow.queue_free)
	if not hit.is_empty():
		var target: Object = hit.get("collider")
		if target != null and target.has_method("receive_damage"):
			target.call("receive_damage", damage)
			if target.has_method("apply_knockback"):
				target.call("apply_knockback", attack_direction, 3.0)
			_add_rift_energy(5.0 * energy_gain)

'''
    source = replace_once(source, "func _toggle_block() -> void:\n", ranged + "func _toggle_block() -> void:\n", "real ranged bow attack function")
    source = replace_once(source, '''	if rift_power != null and rift_power.active_form > 0:
		amount *= 0.82
''', '''	if rift_power != null and rift_power.active_form > 0:
		amount *= 0.82
	if progression != null:
		var armor_profile: Dictionary = progression.get_armor_profile()
		amount *= 1.0 - clampf(float(armor_profile.get("damage_reduction", 0.0)), 0.0, 0.35)
''', "armor damage reduction")
    source = replace_once(source, '''	max_health = 100.0 + float(vitality) * 12.0
	max_stamina = 100.0 + float(agility) * 6.0
	walk_speed = 4.5 + float(agility) * 0.12
	sprint_speed = 7.2 + float(agility) * 0.18
''', '''	var armor_profile: Dictionary = progression.get_armor_profile()
	var armor_speed := float(armor_profile.get("speed", 1.0))
	max_health = 100.0 + float(vitality) * 12.0 + float(armor_profile.get("max_health", 0))
	max_stamina = maxf(65.0, 100.0 + float(agility) * 6.0 + float(armor_profile.get("max_stamina", 0)))
	walk_speed = (4.5 + float(agility) * 0.12) * armor_speed
	sprint_speed = (7.2 + float(agility) * 0.18) * armor_speed
''', "armor and attribute-derived player statistics")
    source = replace_once(source, '''	if rift_power != null:
		rift_power.duration_bonus = 0.18 if has_progression_skill("awakening_surge") else 0.0
''', '''	if rift_power != null:
		rift_power.duration_bonus = 0.18 if has_progression_skill("awakening_surge") else 0.0
	if visual != null:
		if visual.has_method("set_equipped_weapon"):
			visual.call("set_equipped_weapon", progression.equipped_weapon)
		if visual.has_method("set_equipped_armor"):
			visual.call("set_equipped_armor", progression.equipped_armor)
''', "refresh visible weapons and armor after equipment changes")
    source = replace_once(source, '''func _on_progression_changed(state: Dictionary) -> void:
	experience = int(state.get("total_experience", experience))
	progression_changed.emit(state)
''', '''func _on_progression_changed(state: Dictionary) -> void:
	experience = int(state.get("total_experience", experience))
	_apply_progression_effects()
	progression_changed.emit(state)
''', "apply equipment and stat updates on progression changes")
    path.write_text(source, encoding="utf-8")
    print("WEAPON_PROFILES_BOW_HITSCAN_AND_ARMOR_STATS_INTEGRATED")


def patch_hero_visual() -> None:
    path = ROOT / "scripts/player/hero_visual.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "var torso: MeshInstance3D\n", "var torso: MeshInstance3D\nvar left_pauldron: MeshInstance3D\nvar right_pauldron: MeshInstance3D\nvar weapon_root: Node3D\nvar offhand_weapon_root: Node3D\n", "equipment visual references")
    source = replace_once(source, '''	_add_sphere(self, 0.21, Vector3(-0.32, 1.78, 0), dark)
	_add_sphere(self, 0.21, Vector3(0.32, 1.78, 0), dark)

	left_arm = _build_arm(-1.0, dark, armor, glow)
''', '''	left_pauldron = _add_sphere(self, 0.21, Vector3(-0.32, 1.78, 0), dark)
	right_pauldron = _add_sphere(self, 0.21, Vector3(0.32, 1.78, 0), dark)

	left_arm = _build_arm(-1.0, dark, armor, glow)
''', "store shoulder armor meshes")
    source = replace_once(source, '''	_build_transformation_forms()

func _build_arm''', '''	_build_transformation_forms()
	set_equipped_weapon("single_sword")
	set_equipped_armor("trail_leather")

func set_equipped_weapon(weapon_id: String) -> void:
	if is_instance_valid(weapon_root):
		weapon_root.queue_free()
	if is_instance_valid(offhand_weapon_root):
		offhand_weapon_root.queue_free()
	weapon_root = _build_weapon_in_hand(right_arm, weapon_id, false)
	if weapon_id == "dual_blades":
		offhand_weapon_root = _build_weapon_in_hand(left_arm, weapon_id, true)

func _build_weapon_in_hand(parent: Node3D, weapon_id: String, offhand: bool) -> Node3D:
	var root := Node3D.new()
	root.name = "Weapon_" + weapon_id
	root.position = Vector3(0.0, -0.62, -0.075)
	root.rotation.z = -0.12 if not offhand else 0.12
	parent.add_child(root)
	var metal_color := Color(0.66, 0.78, 0.84)
	var energy_color := Color(0.15, 0.98, 0.76)
	if weapon_id == "rift_blade":
		metal_color = Color(0.35, 0.95, 0.86)
	elif weapon_id == "greatsword":
		metal_color = Color(0.78, 0.69, 0.54)
	elif weapon_id == "spear":
		metal_color = Color(0.79, 0.83, 0.76)
	var metal := _material(metal_color, 0.78, 0.24, energy_color if weapon_id == "rift_blade" else Color.BLACK)
	var grip_material := _material(Color(0.12, 0.075, 0.045), 0.12, 0.88)
	var gold := _material(Color(0.78, 0.56, 0.22), 0.74, 0.3)
	if weapon_id == "spear":
		var shaft := MeshInstance3D.new()
		var shaft_mesh := CylinderMesh.new()
		shaft_mesh.top_radius = 0.035
		shaft_mesh.bottom_radius = 0.052
		shaft_mesh.height = 1.8
		shaft.mesh = shaft_mesh
		shaft.position.y = 0.86
		shaft.material_override = grip_material
		root.add_child(shaft)
		var spear_head := MeshInstance3D.new()
		var head_mesh := CylinderMesh.new()
		head_mesh.top_radius = 0.0
		head_mesh.bottom_radius = 0.17
		head_mesh.height = 0.38
		spear_head.mesh = head_mesh
		spear_head.position.y = 1.92
		spear_head.material_override = metal
		root.add_child(spear_head)
		var collar := MeshInstance3D.new()
		var collar_mesh := TorusMesh.new()
		collar_mesh.inner_radius = 0.045
		collar_mesh.outer_radius = 0.075
		collar.mesh = collar_mesh
		collar.position.y = 1.66
		collar.rotation.x = deg_to_rad(90.0)
		collar.material_override = gold
		root.add_child(collar)
	elif weapon_id == "bow":
		var bow_curve := MeshInstance3D.new()
		var bow_mesh := TorusMesh.new()
		bow_mesh.inner_radius = 0.39
		bow_mesh.outer_radius = 0.44
		bow_curve.mesh = bow_mesh
		bow_curve.position.y = 0.56
		bow_curve.rotation.x = deg_to_rad(90.0)
		bow_curve.scale = Vector3(0.72, 1.0, 1.0)
		bow_curve.material_override = grip_material
		root.add_child(bow_curve)
		var string := MeshInstance3D.new()
		var string_mesh := CylinderMesh.new()
		string_mesh.top_radius = 0.012
		string_mesh.bottom_radius = 0.012
		string_mesh.height = 0.78
		string.mesh = string_mesh
		string.position = Vector3(0.0, 0.56, 0.0)
		string.material_override = gold
		root.add_child(string)
	else:
		var is_dual := weapon_id == "dual_blades"
		var is_great := weapon_id == "greatsword"
		var grip := MeshInstance3D.new()
		var grip_mesh := CylinderMesh.new()
		grip_mesh.top_radius = 0.042
		grip_mesh.bottom_radius = 0.05
		grip_mesh.height = 0.34
		grip.mesh = grip_mesh
		grip.position.y = 0.14
		grip.material_override = grip_material
		root.add_child(grip)
		var guard := MeshInstance3D.new()
		var guard_mesh := BoxMesh.new()
		guard_mesh.size = Vector3(0.38 if not is_great else 0.55, 0.065, 0.09)
		guard.mesh = guard_mesh
		guard.position.y = 0.35
		guard.material_override = gold
		root.add_child(guard)
		var blade := MeshInstance3D.new()
		var blade_mesh := BoxMesh.new()
		var blade_length := 0.70 if is_dual else (1.28 if is_great else 0.98)
		var blade_width := 0.105 if is_dual else (0.22 if is_great else 0.14)
		blade_mesh.size = Vector3(blade_width, blade_length, 0.055)
		blade.mesh = blade_mesh
		blade.position.y = 0.38 + blade_length * 0.5
		blade.material_override = metal
		root.add_child(blade)
		var tip := MeshInstance3D.new()
		var tip_mesh := PrismMesh.new()
		tip_mesh.size = Vector3(blade_width, 0.22, 0.055)
		tip.mesh = tip_mesh
		tip.position.y = 0.38 + blade_length + 0.08
		tip.material_override = metal
		root.add_child(tip)
	return root

func set_equipped_armor(armor_id: String) -> void:
	var armor_color := Color(0.12, 0.24, 0.29)
	var trim_color := Color(0.055, 0.085, 0.12)
	match armor_id:
		"groveguard":
			armor_color = Color(0.19, 0.42, 0.27)
			trim_color = Color(0.075, 0.18, 0.12)
		"rift_plate":
			armor_color = Color(0.25, 0.32, 0.43)
			trim_color = Color(0.10, 0.14, 0.24)
	var chest_material := _material(armor_color, 0.62, 0.34)
	var shoulder_material := _material(trim_color, 0.72, 0.3)
	if torso != null:
		torso.material_override = chest_material
	if left_pauldron != null:
		left_pauldron.material_override = shoulder_material
	if right_pauldron != null:
		right_pauldron.material_override = shoulder_material

func _build_arm''', "attach weapon and armor visual models")
    path.write_text(source, encoding="utf-8")
    print("VISIBLE_SWORD_DUAL_GREATSWORD_SPEAR_BOW_RIFT_BLADE_AND_ARMOR_MODELS_ADDED")


def patch_hud() -> None:
    path = ROOT / "scripts/ui/mobile_hud.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "signal attribute_upgrade_requested(attribute_id: String)\n", "signal attribute_upgrade_requested(attribute_id: String)\nsignal weapon_action_requested(weapon_id: String)\nsignal weapon_upgrade_requested(weapon_id: String)\nsignal armor_action_requested(armor_id: String)\nsignal armor_upgrade_requested(armor_id: String)\n", "equipment panel action signals")
    source = replace_once(source, "var atmosphere_label: Label\n", "var atmosphere_label: Label\nvar equipment_panel: PanelContainer\nvar weapon_action_buttons: Dictionary = {}\nvar weapon_upgrade_buttons: Dictionary = {}\nvar armor_action_buttons: Dictionary = {}\nvar armor_upgrade_buttons: Dictionary = {}\n", "equipment panel state")
    source = replace_once(source, '''	root.add_child(skills_button)
	_build_progression_panel(root)

	# Right thumb moves the hero; the left thumb owns a compact combat cluster.
''', '''	root.add_child(skills_button)
	_build_progression_panel(root)
	var equipment_button := _action_button(GameLocale.t("equipment"), "equipment", Vector2(90, 48))
	equipment_button.name = "EquipmentButton"
	equipment_button.anchor_left = 1.0
	equipment_button.anchor_top = 0.0
	equipment_button.anchor_right = 1.0
	equipment_button.anchor_bottom = 0.0
	equipment_button.offset_left = -410
	equipment_button.offset_top = 18
	equipment_button.offset_right = -316
	equipment_button.offset_bottom = 68
	root.add_child(equipment_button)
	_build_equipment_panel(root)

	# Right thumb moves the hero; the left thumb owns a compact combat cluster.
''', "equipment screen button")
    methods = '''func _build_equipment_panel(root: Control) -> void:
	equipment_panel = PanelContainer.new()
	equipment_panel.name = "EquipmentPanel"
	equipment_panel.anchor_left = 0.5
	equipment_panel.anchor_top = 0.5
	equipment_panel.anchor_right = 0.5
	equipment_panel.anchor_bottom = 0.5
	equipment_panel.offset_left = -255
	equipment_panel.offset_top = -260
	equipment_panel.offset_right = 255
	equipment_panel.offset_bottom = 260
	equipment_panel.visible = false
	equipment_panel.add_theme_stylebox_override("panel", _combat_panel_style())
	root.add_child(equipment_panel)
	var scroll := ScrollContainer.new()
	scroll.name = "EquipmentScroll"
	scroll.custom_minimum_size = Vector2(475, 500)
	equipment_panel.add_child(scroll)
	var column := VBoxContainer.new()
	column.name = "EquipmentColumn"
	column.add_theme_constant_override("separation", 8)
	scroll.add_child(column)
	var title := Label.new()
	title.text = GameLocale.t("equipment")
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 22)
	column.add_child(title)
	var weapon_heading := Label.new()
	weapon_heading.text = GameLocale.t("weapons")
	weapon_heading.add_theme_font_size_override("font_size", 17)
	column.add_child(weapon_heading)
	var weapon_ids: Array[String] = ["single_sword", "dual_blades", "greatsword", "spear", "bow", "rift_blade"]
	for weapon_id: String in weapon_ids:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		column.add_child(row)
		var action_button := Button.new()
		action_button.name = "WeaponAction_" + weapon_id
		action_button.custom_minimum_size = Vector2(286, 44)
		action_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		action_button.pressed.connect(func() -> void: weapon_action_requested.emit(weapon_id))
		row.add_child(action_button)
		weapon_action_buttons[weapon_id] = action_button
		var upgrade_button := Button.new()
		upgrade_button.name = "WeaponUpgrade_" + weapon_id
		upgrade_button.text = GameLocale.t("upgrade")
		upgrade_button.custom_minimum_size = Vector2(112, 44)
		upgrade_button.pressed.connect(func() -> void: weapon_upgrade_requested.emit(weapon_id))
		row.add_child(upgrade_button)
		weapon_upgrade_buttons[weapon_id] = upgrade_button
	var armor_heading := Label.new()
	armor_heading.text = GameLocale.t("armor")
	armor_heading.add_theme_font_size_override("font_size", 17)
	column.add_child(armor_heading)
	var armor_ids: Array[String] = ["trail_leather", "groveguard", "rift_plate"]
	for armor_id: String in armor_ids:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		column.add_child(row)
		var action_button := Button.new()
		action_button.name = "ArmorAction_" + armor_id
		action_button.custom_minimum_size = Vector2(286, 44)
		action_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		action_button.pressed.connect(func() -> void: armor_action_requested.emit(armor_id))
		row.add_child(action_button)
		armor_action_buttons[armor_id] = action_button
		var upgrade_button := Button.new()
		upgrade_button.name = "ArmorUpgrade_" + armor_id
		upgrade_button.text = GameLocale.t("upgrade")
		upgrade_button.custom_minimum_size = Vector2(112, 44)
		upgrade_button.pressed.connect(func() -> void: armor_upgrade_requested.emit(armor_id))
		row.add_child(upgrade_button)
		armor_upgrade_buttons[armor_id] = upgrade_button
	var close_button := Button.new()
	close_button.name = "CloseEquipment"
	close_button.text = GameLocale.t("close")
	close_button.pressed.connect(func() -> void: equipment_panel.visible = false)
	column.add_child(close_button)

func update_equipment(state: Dictionary) -> void:
	var unlocked_weapons: Dictionary = state.get("unlocked_weapons", {"single_sword": true})
	var weapon_levels_state: Dictionary = state.get("weapon_levels", {})
	var equipped_weapon_id := str(state.get("equipped_weapon", "single_sword"))
	for weapon_id: String in weapon_action_buttons.keys():
		var action_button: Button = weapon_action_buttons[weapon_id]
		var unlocked := bool(unlocked_weapons.get(weapon_id, false))
		var equipped := equipped_weapon_id == weapon_id
		var rank := int(weapon_levels_state.get(weapon_id, 1))
		action_button.text = GameLocale.t("weapon_" + weapon_id) + ("  ·  " + GameLocale.t("equipped") if equipped else ("  ·  " + GameLocale.t("equip") if unlocked else "  ·  " + GameLocale.t("unlock")))
		action_button.disabled = equipped
		var upgrade_button: Button = weapon_upgrade_buttons[weapon_id]
		upgrade_button.text = GameLocale.t("upgrade") + "  " + str(rank) + "/5"
		upgrade_button.disabled = not unlocked or rank >= 5
	var unlocked_armors: Dictionary = state.get("unlocked_armors", {"trail_leather": true})
	var armor_levels_state: Dictionary = state.get("armor_levels", {})
	var equipped_armor_id := str(state.get("equipped_armor", "trail_leather"))
	for armor_id: String in armor_action_buttons.keys():
		var action_button: Button = armor_action_buttons[armor_id]
		var unlocked := bool(unlocked_armors.get(armor_id, false))
		var equipped := equipped_armor_id == armor_id
		var rank := int(armor_levels_state.get(armor_id, 1))
		action_button.text = GameLocale.t("armor_" + armor_id) + ("  ·  " + GameLocale.t("equipped") if equipped else ("  ·  " + GameLocale.t("equip") if unlocked else "  ·  " + GameLocale.t("unlock")))
		action_button.disabled = equipped
		var upgrade_button: Button = armor_upgrade_buttons[armor_id]
		upgrade_button.text = GameLocale.t("upgrade") + "  " + str(rank) + "/5"
		upgrade_button.disabled = not unlocked or rank >= 5

'''
    source = replace_once(source, "func update_progression(state: Dictionary) -> void:\n", methods + "func update_progression(state: Dictionary) -> void:\n", "equipment panel construction and state refresh")
    source = replace_once(source, '''		"skills":
			if skill_panel != null:
				skill_panel.visible = not skill_panel.visible
			if extra_action_panel != null:
				extra_action_panel.visible = false
''', '''		"skills":
			if skill_panel != null:
				skill_panel.visible = not skill_panel.visible
			if equipment_panel != null:
				equipment_panel.visible = false
			if extra_action_panel != null:
				extra_action_panel.visible = false
		"equipment":
			if equipment_panel != null:
				equipment_panel.visible = not equipment_panel.visible
			if skill_panel != null:
				skill_panel.visible = false
			if extra_action_panel != null:
				extra_action_panel.visible = false
''', "toggle equipment modal from HUD")
    path.write_text(source, encoding="utf-8")
    print("MOBILE_EQUIPMENT_INVENTORY_UI_ADDED")


def patch_world() -> None:
    path = ROOT / "scripts/world/verdant_reach.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, '''	hud.attribute_upgrade_requested.connect(_on_attribute_upgrade_requested)
''', '''	hud.attribute_upgrade_requested.connect(_on_attribute_upgrade_requested)
	hud.weapon_action_requested.connect(_on_weapon_action_requested)
	hud.weapon_upgrade_requested.connect(_on_weapon_upgrade_requested)
	hud.armor_action_requested.connect(_on_armor_action_requested)
	hud.armor_upgrade_requested.connect(_on_armor_upgrade_requested)
	hud.update_equipment(player.progression.get_state())
''', "connect equipment HUD requests")
    source = replace_once(source, '''func _on_player_progression_changed(state: Dictionary) -> void:
	if is_instance_valid(hud):
		hud.update_progression(state)
''', '''func _on_player_progression_changed(state: Dictionary) -> void:
	if is_instance_valid(hud):
		hud.update_progression(state)
		hud.update_equipment(state)

func _on_weapon_action_requested(weapon_id: String) -> void:
	var success := player.progression.equip_weapon(weapon_id) if bool(player.progression.unlocked_weapons.get(weapon_id, false)) else player.progression.unlock_weapon(weapon_id)
	if success:
		hud.show_message(GameLocale.t("weapon") + ": " + GameLocale.t("weapon_" + weapon_id))
	else:
		hud.show_message(GameLocale.t("equipment_materials_missing"))

func _on_weapon_upgrade_requested(weapon_id: String) -> void:
	if player.progression.upgrade_weapon(weapon_id):
		hud.show_message(GameLocale.t("equipment_upgraded") + " " + GameLocale.t("weapon_" + weapon_id))
	else:
		hud.show_message(GameLocale.t("equipment_upgrade_failed"))

func _on_armor_action_requested(armor_id: String) -> void:
	var success := player.progression.equip_armor(armor_id) if bool(player.progression.unlocked_armors.get(armor_id, false)) else player.progression.unlock_armor(armor_id)
	if success:
		hud.show_message(GameLocale.t("armor") + ": " + GameLocale.t("armor_" + armor_id))
	else:
		hud.show_message(GameLocale.t("equipment_materials_missing"))

func _on_armor_upgrade_requested(armor_id: String) -> void:
	if player.progression.upgrade_armor(armor_id):
		hud.show_message(GameLocale.t("equipment_upgraded") + " " + GameLocale.t("armor_" + armor_id))
	else:
		hud.show_message(GameLocale.t("equipment_upgrade_failed"))
''', "world equipment purchase/equip/upgrade handlers")
    path.write_text(source, encoding="utf-8")
    print("WORLD_EQUIPMENT_REQUESTS_CONNECTED")


def patch_locale() -> None:
    path = ROOT / "scripts/systems/game_locale.gd"
    source = path.read_text(encoding="utf-8")
    ar = '"equipment": "المعدات", "weapons": "الأسلحة", "weapon": "السلاح", "armor": "الدرع", "upgrade": "ترقية", "equipped": "مجهّز", "equip": "تجهيز", "unlock": "فتح", "equipment_upgraded": "تمت الترقية:", "equipment_materials_missing": "المواد غير كافية لفتح هذا الغرض.", "equipment_upgrade_failed": "لا يمكن ترقية هذا الغرض الآن.",\n\t\t"weapon_single_sword": "السيف المنفرد", "weapon_dual_blades": "النصلان المزدوجان", "weapon_greatsword": "السيف العظيم", "weapon_spear": "الرمح", "weapon_bow": "القوس", "weapon_rift_blade": "نصل طاقة الصدع",\n\t\t"armor_trail_leather": "درع الرحّالة الجلدي", "armor_groveguard": "درع حارس الغابة", "armor_rift_plate": "صفائح الصدع",\n'
    en = '"equipment": "Equipment", "weapons": "Weapons", "weapon": "Weapon", "armor": "Armor", "upgrade": "Upgrade", "equipped": "Equipped", "equip": "Equip", "unlock": "Unlock", "equipment_upgraded": "Equipment upgraded:", "equipment_materials_missing": "You do not have the materials required.", "equipment_upgrade_failed": "This equipment cannot be upgraded now.",\n\t\t"weapon_single_sword": "Single Sword", "weapon_dual_blades": "Dual Blades", "weapon_greatsword": "Greatsword", "weapon_spear": "Spear", "weapon_bow": "Bow", "weapon_rift_blade": "Rift Energy Blade",\n\t\t"armor_trail_leather": "Trail Leather", "armor_groveguard": "Groveguard Armor", "armor_rift_plate": "Rift Plate",\n'
    source = replace_once(source, '"time_dawn": "الفجر",', ar + '"time_dawn": "الفجر",', "Arabic equipment strings")
    source = replace_once(source, '"time_dawn": "Dawn",', en + '"time_dawn": "Dawn",', "English equipment strings")
    path.write_text(source, encoding="utf-8")
    print("EQUIPMENT_ARABIC_ENGLISH_LOCALIZATION_ADDED")


def patch_tests() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    if "EQUIPMENT_SMOKE_OK" in source:
        print("EQUIPMENT_GODOT_SMOKE_ALREADY_APPLIED")
        return
    anchor = '''	print("PROGRESSION_SMOKE_OK: XP, level-ups, points, six skill branches, attribute upgrades, loot inventory, save/restore and mobile progression UI.")
'''
    if anchor not in source:
        raise SystemExit("Could not find progression smoke success marker.")
    block = anchor + '''	player.progression.add_item("rift_shard", 40)
	player.progression.add_item("verdant_essence", 40)
	player.progression.add_item("forest_herb", 20)
	if not player.progression.unlock_weapon("greatsword") or not player.progression.equip_weapon("greatsword"):
		push_error("The greatsword could not be unlocked and equipped with the required materials.")
		instance.queue_free()
		quit(1)
		return
	var greatsword_profile: Dictionary = player.progression.get_weapon_profile()
	if str(greatsword_profile.get("style", "")) != "melee" or float(greatsword_profile.get("damage", 0.0)) <= 1.5 or float(greatsword_profile.get("reach", 0.0)) < 0.4 or float(greatsword_profile.get("speed", 1.0)) >= 1.0:
		push_error("The greatsword does not provide its distinct heavy damage, longer reach and slower speed profile.")
		instance.queue_free()
		quit(1)
		return
	var greatsword_before_upgrade: float = float(greatsword_profile.get("damage", 0.0))
	if not player.progression.upgrade_weapon("greatsword") or float(player.progression.get_weapon_profile().get("damage", 0.0)) <= greatsword_before_upgrade:
		push_error("Upgrading the greatsword did not improve its real weapon statistics.")
		instance.queue_free()
		quit(1)
		return
	if not player.progression.unlock_weapon("bow") or not player.progression.equip_weapon("bow") or str(player.progression.get_weapon_profile().get("style", "")) != "ranged":
		push_error("The bow could not be unlocked or did not expose its ranged attack profile.")
		instance.queue_free()
		quit(1)
		return
	front_target.global_position = player.global_position + Vector3(0.0, 0.0, -8.0)
	front_target.health = front_target.max_health
	player.attack_cooldown = 0.0
	var bow_target_health_before: float = front_target.health
	player._attack(false)
	if front_target.health >= bow_target_health_before:
		push_error("The bow raycast did not hit a real enemy at range.")
		instance.queue_free()
		quit(1)
		return
	if not player.progression.unlock_armor("groveguard") or not player.progression.equip_armor("groveguard"):
		push_error("Groveguard armor could not be unlocked and equipped.")
		instance.queue_free()
		quit(1)
		return
	var groveguard_profile: Dictionary = player.progression.get_armor_profile()
	if float(groveguard_profile.get("damage_reduction", 0.0)) < 0.1 or int(groveguard_profile.get("max_health", 0)) < 8:
		push_error("Groveguard armor did not provide its defence and vitality bonuses.")
		instance.queue_free()
		quit(1)
		return
	var equipment_snapshot: Dictionary = player.progression.to_save_data()
	var equipment_restore := PlayerProgression.new()
	instance.add_child(equipment_restore)
	equipment_restore.restore(equipment_snapshot)
	if str(equipment_restore.equipped_weapon) != "bow" or str(equipment_restore.equipped_armor) != "groveguard" or int(equipment_restore.weapon_levels.get("greatsword", 0)) != 2:
		push_error("Equipped weapon, armor and upgrade ranks did not survive save/restore.")
		instance.queue_free()
		quit(1)
		return
	var equipment_panel := hud.get_node_or_null("HUDRoot/EquipmentPanel")
	var weapon_buttons := hud.get_node_or_null("HUDRoot/EquipmentPanel/EquipmentScroll/EquipmentColumn")
	if equipment_panel == null or weapon_buttons == null or hud.get_node_or_null("HUDRoot/EquipmentButton") == null:
		push_error("The equipment screen is missing from the mobile HUD.")
		instance.queue_free()
		quit(1)
		return
	hud.update_equipment(player.progression.get_state())
	var weapon_action_button := hud.get_node_or_null("HUDRoot/EquipmentPanel/EquipmentScroll/EquipmentColumn/WeaponAction_bow")
	var armor_action_button := hud.get_node_or_null("HUDRoot/EquipmentPanel/EquipmentScroll/EquipmentColumn/ArmorAction_groveguard")
	if weapon_action_button == null or armor_action_button == null or not weapon_action_button.disabled or not armor_action_button.disabled:
		push_error("The equipment panel did not display the equipped bow and armor state.")
		instance.queue_free()
		quit(1)
		return
	print("EQUIPMENT_SMOKE_OK: six weapon profiles, greatsword unlock/equip/upgrade, real ranged bow hit, armor defence, mobile equipment panel and persistent loadout.")
'''
    source = source.replace(anchor, block, 1)
    path.write_text(source, encoding="utf-8")
    print("WEAPON_ARMOR_GODOT_SMOKE_TEST_APPLIED")


def main() -> None:
    files = [
        ROOT / "scripts/systems/player_progression.gd",
        ROOT / "scripts/player/player_controller.gd",
        ROOT / "scripts/player/hero_visual.gd",
        ROOT / "scripts/ui/mobile_hud.gd",
        ROOT / "scripts/world/verdant_reach.gd",
        ROOT / "scripts/systems/game_locale.gd",
        ROOT / "tests/godot_smoke.gd",
    ]
    if not all(path.is_file() for path in files):
        raise SystemExit("A required weapon, armor or player equipment integration file is missing.")
    patch_progression()
    patch_player()
    patch_hero_visual()
    patch_hud()
    patch_world()
    patch_locale()
    patch_tests()


if __name__ == "__main__":
    main()
