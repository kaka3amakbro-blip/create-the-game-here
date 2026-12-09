#!/usr/bin/env python3
"""Add a functional herbalist side quest, collectible forest resources and one-time treasure chests."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, name: str) -> str:
    if new in source:
        return source
    if old not in source:
        raise SystemExit(f"Missing expected section for {name}; refusing a partial edit.")
    return source.replace(old, new, 1)


def create_resource_node() -> None:
    path = ROOT / "scripts/world/verdant_resource_node.gd"
    path.write_text(r'''class_name VerdantResourceNode
extends Node3D

@export var resource_id: String = "forest_herb"
@export_range(1, 5) var resource_amount: int = 1
@export var experience_reward: int = 5

var collected: bool = false
var glow_orb: MeshInstance3D
var bob_time: float = 0.0
var home_y: float = 0.0

func _ready() -> void:
	add_to_group("world_interactables")
	home_y = position.y
	_build_plant()

func _process(delta: float) -> void:
	if collected:
		return
	bob_time += delta
	rotation.y += delta * 0.35
	position.y = home_y + sin(bob_time * 1.8) * 0.055
	if glow_orb != null:
		glow_orb.scale = Vector3.ONE * (1.0 + sin(bob_time * 2.6) * 0.08)

func collect_for_player(player: Node) -> bool:
	if collected or player == null or player.get("progression") == null:
		return false
	collected = true
	player.call("grant_progression_reward", experience_reward, {resource_id: resource_amount})
	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(self, "scale", Vector3.ZERO, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	tween.tween_property(self, "rotation:z", deg_to_rad(38.0), 0.22)
	tween.chain().tween_callback(queue_free)
	return true

func _build_plant() -> void:
	var stem := MeshInstance3D.new()
	var stem_mesh := CylinderMesh.new()
	stem_mesh.top_radius = 0.035
	stem_mesh.bottom_radius = 0.06
	stem_mesh.height = 0.58
	stem.mesh = stem_mesh
	stem.position.y = 0.31
	var stem_material := StandardMaterial3D.new()
	stem_material.albedo_color = Color(0.16, 0.39, 0.21)
	stem_material.roughness = 0.88
	stem.material_override = stem_material
	stem.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(stem)

	for side: float in [-1.0, 1.0]:
		var leaf := MeshInstance3D.new()
		var leaf_mesh := SphereMesh.new()
		leaf_mesh.radius = 0.18
		leaf_mesh.height = 0.28
		leaf_mesh.radial_segments = 8
		leaf_mesh.rings = 4
		leaf.mesh = leaf_mesh
		leaf.position = Vector3(side * 0.14, 0.30 + side * 0.055, 0.0)
		leaf.rotation.z = deg_to_rad(side * -36.0)
		leaf.scale = Vector3(1.2, 0.55, 0.58)
		var leaf_material := StandardMaterial3D.new()
		leaf_material.albedo_color = Color(0.21, 0.62, 0.32) if side < 0.0 else Color(0.36, 0.73, 0.37)
		leaf_material.roughness = 0.74
		leaf.material_override = leaf_material
		leaf.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(leaf)

	glow_orb = MeshInstance3D.new()
	glow_orb.name = "ResourceGlow"
	var orb_mesh := SphereMesh.new()
	orb_mesh.radius = 0.105
	orb_mesh.height = 0.21
	orb_mesh.radial_segments = 8
	orb_mesh.rings = 4
	glow_orb.mesh = orb_mesh
	glow_orb.position = Vector3(0.0, 0.68, 0.0)
	var glow_material := StandardMaterial3D.new()
	glow_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow_material.albedo_color = Color(0.56, 1.0, 0.55, 0.94)
	glow_material.emission_enabled = true
	glow_material.emission = Color(0.19, 1.0, 0.26)
	glow_material.emission_energy_multiplier = 2.2
	glow_orb.material_override = glow_material
	glow_orb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(glow_orb)
''', encoding="utf-8")
    print("VERDANT_GLOWING_RESOURCE_NODE_CREATED")


def create_treasure_chest() -> None:
    path = ROOT / "scripts/world/verdant_treasure_chest.gd"
    path.write_text(r'''class_name VerdantTreasureChest
extends Node3D

@export var experience_reward: int = 12
var loot: Dictionary = {"rift_shard": 1, "verdant_essence": 1}
var opened: bool = false
var lid: Node3D
var glow: MeshInstance3D

func _ready() -> void:
	add_to_group("world_interactables")
	_build_chest()

func configure(reward_xp: int, reward_items: Dictionary) -> void:
	experience_reward = maxi(0, reward_xp)
	loot = reward_items.duplicate(true)

func restore_opened() -> void:
	opened = true
	if lid != null:
		lid.rotation.x = deg_to_rad(-72.0)
	if glow != null:
		glow.visible = false

func open_for_player(player: Node) -> bool:
	if opened or player == null or player.get("progression") == null:
		return false
	opened = true
	if lid != null:
		var tween := create_tween()
		tween.tween_property(lid, "rotation", Vector3(deg_to_rad(-72.0), 0.0, 0.0), 0.48).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if glow != null:
		glow.visible = false
	player.call("grant_progression_reward", experience_reward, loot)
	return true

func _build_chest() -> void:
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.22, 0.105, 0.047)
	wood.roughness = 0.8
	var dark_wood := StandardMaterial3D.new()
	dark_wood.albedo_color = Color(0.105, 0.055, 0.035)
	dark_wood.roughness = 0.9
	var gold := StandardMaterial3D.new()
	gold.albedo_color = Color(0.82, 0.57, 0.19)
	gold.metallic = 0.74
	gold.roughness = 0.28
	gold.emission_enabled = true
	gold.emission = Color(0.2, 0.09, 0.018)
	gold.emission_energy_multiplier = 0.45

	var base := MeshInstance3D.new()
	var base_mesh := BoxMesh.new()
	base_mesh.size = Vector3(1.1, 0.64, 0.76)
	base.mesh = base_mesh
	base.position.y = 0.34
	base.material_override = wood
	base.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(base)

	for z_side: float in [-0.39, 0.39]:
		var band := MeshInstance3D.new()
		var band_mesh := BoxMesh.new()
		band_mesh.size = Vector3(1.16, 0.65, 0.045)
		band.mesh = band_mesh
		band.position = Vector3(0.0, 0.34, z_side)
		band.material_override = gold
		band.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(band)

	for x_side: float in [-0.54, 0.54]:
		var trim := MeshInstance3D.new()
		var trim_mesh := BoxMesh.new()
		trim_mesh.size = Vector3(0.05, 0.68, 0.82)
		trim.mesh = trim_mesh
		trim.position = Vector3(x_side, 0.34, 0.0)
		trim.material_override = gold
		trim.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(trim)

	lid = Node3D.new()
	lid.name = "ChestLidPivot"
	lid.position = Vector3(0.0, 0.65, -0.36)
	add_child(lid)
	var lid_mesh := MeshInstance3D.new()
	var curved_box := BoxMesh.new()
	curved_box.size = Vector3(1.1, 0.22, 0.76)
	lid_mesh.mesh = curved_box
	lid_mesh.position = Vector3(0.0, 0.0, 0.36)
	lid_mesh.material_override = wood
	lid_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	lid.add_child(lid_mesh)

	var latch := MeshInstance3D.new()
	var latch_mesh := BoxMesh.new()
	latch_mesh.size = Vector3(0.17, 0.23, 0.075)
	latch.mesh = latch_mesh
	latch.position = Vector3(0.0, -0.03, 0.76)
	latch.material_override = gold
	latch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	lid.add_child(latch)

	var foot := MeshInstance3D.new()
	var foot_mesh := BoxMesh.new()
	foot_mesh.size = Vector3(1.2, 0.08, 0.84)
	foot.mesh = foot_mesh
	foot.position.y = 0.05
	foot.material_override = dark_wood
	foot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(foot)

	glow = MeshInstance3D.new()
	glow.name = "ChestReadyGlow"
	var glow_mesh := SphereMesh.new()
	glow_mesh.radius = 0.11
	glow_mesh.height = 0.22
	glow.mesh = glow_mesh
	glow.position = Vector3(0.0, 1.0, 0.0)
	var glow_material := StandardMaterial3D.new()
	glow_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow_material.albedo_color = Color(1.0, 0.75, 0.27)
	glow_material.emission_enabled = true
	glow_material.emission = Color(1.0, 0.46, 0.07)
	glow_material.emission_energy_multiplier = 2.0
	glow.material_override = glow_material
	glow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(glow)
''', encoding="utf-8")
    print("VERDANT_ONE_TIME_TREASURE_CHEST_CREATED")


def create_herbalist() -> None:
    path = ROOT / "scripts/world/verdant_herbalist.gd"
    path.write_text(r'''class_name VerdantHerbalist
extends Node3D

var idle_time: float = 0.0
var body: MeshInstance3D
var nameplate: Label3D

func _ready() -> void:
	add_to_group("world_interactables")
	_build_herbalist()

func _process(delta: float) -> void:
	idle_time += delta
	if body != null:
		body.position.y = 0.98 + sin(idle_time * 1.35) * 0.025

func _build_herbalist() -> void:
	var robe := StandardMaterial3D.new()
	robe.albedo_color = Color(0.22, 0.34, 0.25)
	robe.roughness = 0.88
	var trim := StandardMaterial3D.new()
	trim.albedo_color = Color(0.69, 0.54, 0.28)
	trim.metallic = 0.18
	var skin := StandardMaterial3D.new()
	skin.albedo_color = Color(0.68, 0.46, 0.31)
	skin.roughness = 0.88
	var hood_material := StandardMaterial3D.new()
	hood_material.albedo_color = Color(0.13, 0.22, 0.19)
	hood_material.roughness = 0.92

	body = MeshInstance3D.new()
	body.name = "HerbalistRobe"
	var robe_mesh := CapsuleMesh.new()
	robe_mesh.radius = 0.38
	robe_mesh.height = 1.34
	body.mesh = robe_mesh
	body.position.y = 0.98
	body.material_override = robe
	body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(body)

	var cloak := MeshInstance3D.new()
	var cloak_mesh := SphereMesh.new()
	cloak_mesh.radius = 0.47
	cloak_mesh.height = 1.34
	cloak.mesh = cloak_mesh
	cloak.position = Vector3(0.0, 0.96, 0.11)
	cloak.scale = Vector3(1.0, 1.2, 0.62)
	cloak.material_override = hood_material
	cloak.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(cloak)

	var head := MeshInstance3D.new()
	var head_mesh := SphereMesh.new()
	head_mesh.radius = 0.25
	head_mesh.height = 0.5
	head_mesh.radial_segments = 10
	head_mesh.rings = 6
	head.mesh = head_mesh
	head.position.y = 1.82
	head.material_override = skin
	head.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(head)

	var hood := MeshInstance3D.new()
	var hood_mesh := SphereMesh.new()
	hood_mesh.radius = 0.285
	hood_mesh.height = 0.48
	hood.mesh = hood_mesh
	hood.position = Vector3(0.0, 1.91, 0.055)
	hood.scale = Vector3(1.0, 0.85, 0.9)
	hood.material_override = hood_material
	hood.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(hood)

	var belt := MeshInstance3D.new()
	var belt_mesh := TorusMesh.new()
	belt_mesh.inner_radius = 0.31
	belt_mesh.outer_radius = 0.36
	belt.mesh = belt_mesh
	belt.position.y = 0.83
	belt.rotation.x = deg_to_rad(90.0)
	belt.material_override = trim
	belt.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(belt)

	var satchel := MeshInstance3D.new()
	var bag_mesh := BoxMesh.new()
	bag_mesh.size = Vector3(0.32, 0.38, 0.22)
	satchel.mesh = bag_mesh
	satchel.position = Vector3(0.39, 0.88, 0.10)
	satchel.rotation.z = deg_to_rad(-12.0)
	satchel.material_override = trim
	satchel.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(satchel)

	var staff := MeshInstance3D.new()
	var staff_mesh := CylinderMesh.new()
	staff_mesh.top_radius = 0.035
	staff_mesh.bottom_radius = 0.055
	staff_mesh.height = 2.12
	staff.mesh = staff_mesh
	staff.position = Vector3(-0.54, 1.02, 0.0)
	staff.rotation.z = deg_to_rad(-8.0)
	var staff_material := StandardMaterial3D.new()
	staff_material.albedo_color = Color(0.23, 0.14, 0.075)
	staff_material.roughness = 0.95
	staff.material_override = staff_material
	staff.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(staff)

	var staff_crystal := MeshInstance3D.new()
	var crystal_mesh := SphereMesh.new()
	crystal_mesh.radius = 0.13
	crystal_mesh.height = 0.26
	staff_crystal.mesh = crystal_mesh
	staff_crystal.position = Vector3(-0.54, 2.12, 0.0)
	var crystal_material := StandardMaterial3D.new()
	crystal_material.albedo_color = Color(0.36, 0.95, 0.7)
	crystal_material.emission_enabled = true
	crystal_material.emission = Color(0.1, 0.8, 0.48)
	crystal_material.emission_energy_multiplier = 1.55
	staff_crystal.material_override = crystal_material
	staff_crystal.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(staff_crystal)

	nameplate = Label3D.new()
	nameplate.name = "HerbalistNameplate"
	nameplate.text = "Aerin"
	nameplate.position.y = 2.45
	nameplate.font_size = 30
	nameplate.outline_size = 5
	nameplate.modulate = Color(0.92, 0.83, 0.58)
	nameplate.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	add_child(nameplate)
''', encoding="utf-8")
    print("VERDANT_HERBALIST_NPC_VISUAL_CREATED")


def patch_progression() -> None:
    path = ROOT / "scripts/systems/player_progression.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, '''func grant_reward(experience_amount: int, item_rewards: Dictionary = {}) -> void:
''', '''func remove_item(item_id: String, amount: int = 1) -> bool:
	if not ITEM_KEYS.has(item_id) or amount <= 0:
		return false
	var available := int(inventory.get(item_id, 0))
	if available < amount:
		return false
	inventory[item_id] = available - amount
	inventory_changed.emit(inventory.duplicate(true))
	_emit_state()
	return true

func grant_reward(experience_amount: int, item_rewards: Dictionary = {}) -> void:
''', "consume quest materials from inventory")
    path.write_text(source, encoding="utf-8")
    print("PROGRESSION_INVENTORY_MATERIAL_CONSUMPTION_ADDED")


def patch_save_manager() -> None:
    path = ROOT / "scripts/systems/save_manager.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "atmosphere_data: Dictionary = {}) -> bool:", "atmosphere_data: Dictionary = {}, quest_data: Dictionary = {}) -> bool:", "save quest data parameter")
    source = replace_once(source, 'data.set_value("world", "atmosphere", atmosphere_data.duplicate(true))\n', 'data.set_value("world", "atmosphere", atmosphere_data.duplicate(true))\n\tdata.set_value("quests", "state", quest_data.duplicate(true))\n', "persist quest state")
    source = replace_once(source, 'data.set_value("meta", "save_version", 4)', 'data.set_value("meta", "save_version", 5)', "save version 5 quest migration")
    source = replace_once(source, '"atmosphere": data.get_value("world", "atmosphere", {}),\n', '"atmosphere": data.get_value("world", "atmosphere", {}),\n\t\t"quests": data.get_value("quests", "state", {}),\n', "load quest state")
    path.write_text(source, encoding="utf-8")
    print("SAVE_VERSION_5_QUEST_STATE_PERSISTENCE_APPLIED")


def patch_world() -> None:
    path = ROOT / "scripts/world/verdant_reach.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "var world_atmosphere: WorldAtmosphere\n", "var world_atmosphere: WorldAtmosphere\nvar herbalist: VerdantHerbalist\nvar herbalist_quest_state: String = \"not_started\"\nvar opened_chests: Dictionary = {}\nvar collected_resources: Dictionary = {}\n", "side quest world state")
    source = replace_once(source, '''	_spawn_shrine()
	_spawn_hud()
''', '''	_spawn_shrine()
	_spawn_world_interactables(saved.get("quests", {}))
	_spawn_hud()
''', "spawn NPC chests and collectible resources")
    source = replace_once(source, "func _spawn_hud() -> void:\n", '''func _spawn_world_interactables(saved_quests: Dictionary = {}) -> void:
	herbalist_quest_state = str(saved_quests.get("herbalist", "not_started"))
	var stored_chests: Variant = saved_quests.get("opened_chests", {})
	var stored_resources: Variant = saved_quests.get("collected_resources", {})
	opened_chests = stored_chests.duplicate(true) if stored_chests is Dictionary else {}
	collected_resources = stored_resources.duplicate(true) if stored_resources is Dictionary else {}
	if not ["not_started", "active", "completed"].has(herbalist_quest_state):
		herbalist_quest_state = "not_started"
	herbalist = VerdantHerbalist.new()
	herbalist.name = "ElderAerin"
	herbalist.position = Vector3(-4.6, 0.0, 4.8)
	add_child(herbalist)

	var herb_positions: Array[Vector3] = [
		Vector3(3.8, 0.0, 1.9),
		Vector3(7.1, 0.0, 7.4),
		Vector3(-8.0, 0.0, -3.2),
		Vector3(13.2, 0.0, -8.5),
		Vector3(-13.4, 0.0, 8.5),
	]
	for index: int in range(herb_positions.size()):
		var herb := VerdantResourceNode.new()
		herb.name = "VerdantHerb_%02d" % (index + 1)
		if bool(collected_resources.get(herb.name, false)):
			continue
		herb.position = herb_positions[index]
		herb.resource_id = "forest_herb"
		herb.resource_amount = 1
		herb.experience_reward = 5
		add_child(herb)

	var first_chest := VerdantTreasureChest.new()
	first_chest.name = "RuinsTreasureChest_A"
	first_chest.position = Vector3(-7.0, 0.0, -17.6)
	first_chest.configure(14, {"rift_shard": 2, "verdant_essence": 1})
	add_child(first_chest)
	if bool(opened_chests.get(first_chest.name, false)):
		first_chest.restore_opened()

	var second_chest := VerdantTreasureChest.new()
	second_chest.name = "RuinsTreasureChest_B"
	second_chest.position = Vector3(7.0, 0.0, -17.6)
	second_chest.configure(18, {"rift_shard": 1, "verdant_essence": 2})
	add_child(second_chest)
	if bool(opened_chests.get(second_chest.name, false)):
		second_chest.restore_opened()

func _spawn_hud() -> void:
''', "spawn functional exploration content")
    source = replace_once(source, '''	if region_completed:
		hud.set_objective(GameLocale.t("region_complete"))
	elif enemy_defeated:
''', '''	if herbalist_quest_state == "active":
		_update_herbalist_objective()
	elif herbalist_quest_state == "completed":
		hud.set_objective(GameLocale.t("sidequest_complete"))
	elif region_completed:
		hud.set_objective(GameLocale.t("region_complete"))
	elif enemy_defeated:
''', "restore side quest objective in HUD")
    start = source.find("func _handle_interaction() -> void:\n")
    end = source.find("func _save_progress(show_feedback: bool = true) -> void:\n", start)
    if start < 0 or end < 0:
        raise SystemExit("Could not locate world interaction handler section.")
    new_handler = '''func _handle_interaction() -> void:
	var nearest: Node3D
	var nearest_distance: float = 3.65
	for candidate: Node in get_tree().get_nodes_in_group("world_interactables"):
		if not candidate is Node3D or not is_instance_valid(candidate):
			continue
		var candidate_node := candidate as Node3D
		var distance := player.global_position.distance_to(candidate_node.global_position)
		if distance < nearest_distance:
			nearest_distance = distance
			nearest = candidate_node
	var shrine_distance := player.global_position.distance_to(shrine_position)
	if shrine_distance <= 3.8 and shrine_distance <= nearest_distance:
		_handle_shrine_interaction()
	elif nearest == herbalist:
		_interact_herbalist()
	elif nearest is VerdantResourceNode:
		var resource_node := nearest as VerdantResourceNode
		var collected_resource_name := resource_node.name
		if resource_node.collect_for_player(player):
			collected_resources[collected_resource_name] = true
			if resource_node.resource_id == "forest_herb" and herbalist_quest_state == "active":
				_update_herbalist_objective()
			hud.show_message(GameLocale.t("resource_collected") + " " + GameLocale.t(resource_node.resource_id))
			_save_progress(false)
	elif nearest is VerdantTreasureChest:
		var chest := nearest as VerdantTreasureChest
		var chest_name := chest.name
		if chest.open_for_player(player):
			opened_chests[chest_name] = true
			hud.show_message(GameLocale.t("chest_opened"))
			_save_progress(false)
		else:
			hud.show_message(GameLocale.t("chest_empty"))
	else:
		hud.show_message(GameLocale.t("interaction_hint"))

func _handle_shrine_interaction() -> void:
	if enemy_defeated and not region_completed:
		region_completed = true
		player.grant_progression_reward(20, {"rift_shard": 1, "verdant_essence": 2})
		player.unlock_transformation(1)
		player.rift_power.add_energy(RiftTransformationSystem.MAX_ENERGY)
		hud.set_objective(GameLocale.t("region_complete"))
		hud.show_message(GameLocale.t("region_reward") + "  " + GameLocale.t("transformation_unlocked"))
		_save_progress(false)
	elif not shrine_awakened:
		shrine_awakened = true
		player.grant_progression_reward(20, {"forest_herb": 1})
		if is_instance_valid(training_enemy):
			training_enemy.activated = true
		_activate_field_enemies()
		hud.set_objective(GameLocale.t("defeat_guardian"))
		hud.show_message(GameLocale.t("shrine_found"))
		_save_progress(false)
	else:
		hud.show_message(GameLocale.t("saved"))

func _interact_herbalist() -> void:
	match herbalist_quest_state:
		"not_started":
			herbalist_quest_state = "active"
			hud.show_message(GameLocale.t("herbalist_quest_offer"))
			_update_herbalist_objective()
			_save_progress(false)
		"active":
			var herbs := int(player.progression.inventory.get("forest_herb", 0))
			if herbs < 3:
				hud.show_message(GameLocale.t("herbalist_quest_need") + " " + str(3 - herbs))
				_update_herbalist_objective()
				return
			if player.progression.remove_item("forest_herb", 3):
				herbalist_quest_state = "completed"
				player.grant_progression_reward(65, {"rift_shard": 2, "verdant_essence": 3})
				hud.show_message(GameLocale.t("herbalist_quest_reward"))
				hud.set_objective(GameLocale.t("sidequest_complete"))
				_save_progress(false)
		"completed":
			hud.show_message(GameLocale.t("herbalist_quest_thanks"))

func _update_herbalist_objective() -> void:
	if not is_instance_valid(hud) or player == null:
		return
	var herbs := int(player.progression.inventory.get("forest_herb", 0))
	hud.set_objective(GameLocale.t("herbalist_quest_objective") + "  " + str(mini(herbs, 3)) + " / 3")

'''
    source = source[:start] + new_handler + source[end:]
    source = replace_once(
        source,
        "world_atmosphere.get_state() if world_atmosphere != null else {}\n\t)",
        "world_atmosphere.get_state() if world_atmosphere != null else {},\n\t\t{\"herbalist\": herbalist_quest_state, \"opened_chests\": opened_chests.duplicate(true), \"collected_resources\": collected_resources.duplicate(true)}\n\t)",
        "persist herbalist quest progress with autosave",
    )
    path.write_text(source, encoding="utf-8")
    print("VERDANT_REACH_HERBALIST_QUEST_CHESTS_AND_GATHERING_WIRED")


def patch_locale() -> None:
    path = ROOT / "scripts/systems/game_locale.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(
        source,
        '"rift_shard": "شظية الصدع",',
        '"npc_herbalist_name": "العشّابة آرين", "herbalist_quest_offer": "أنا آرين، حارسة أعشاب الغابة. اجمعي ثلاث أعشاب خضراء وسأكافئك.", "herbalist_quest_objective": "مهمة آرين: اجمعي الأعشاب", "herbalist_quest_need": "ما زلت أحتاج إلى أعشاب إضافية. المتبقي:", "herbalist_quest_reward": "أحسنتِ! أخذتُ الأعشاب. هذه مكافأتكِ.", "herbalist_quest_thanks": "لقد أنقذتِ مخزون الغابة. شكراً لكِ.", "sidequest_complete": "اكتملت المهمة الجانبية: أعشاب آرين.", "resource_collected": "تم جمع:", "chest_opened": "فُتح الصندوق! حصلتِ على الغنائم.", "chest_empty": "هذا الصندوق فارغ.", "interaction_hint": "اقتربي من شخصية أو مورد أو صندوق ثم اضغطي تفاعل.",\n\t\t"rift_shard": "شظية الصدع",',
        "Arabic Verdant Reach quest and interaction strings",
    )
    source = replace_once(
        source,
        '"rift_shard": "Rift Shard",',
        '"npc_herbalist_name": "Aerin the Herbalist", "herbalist_quest_offer": "I am Aerin, keeper of the forest herbs. Bring me three Verdant Herbs and I will reward you.", "herbalist_quest_objective": "Aerin’s Request: Gather Verdant Herbs", "herbalist_quest_need": "I still need more herbs. Remaining:", "herbalist_quest_reward": "Well done! These herbs will heal the grove. Take your reward.", "herbalist_quest_thanks": "You have restored my stores. Thank you, friend.", "sidequest_complete": "Side quest complete: Aerin’s Herbs.", "resource_collected": "Collected:", "chest_opened": "Chest opened! The treasure is yours.", "chest_empty": "This chest has already been emptied.", "interaction_hint": "Move close to a character, resource or chest, then press Interact.",\n\t\t"rift_shard": "Rift Shard",',
        "English Verdant Reach quest and interaction strings",
    )
    path.write_text(source, encoding="utf-8")
    print("VERDANT_EXPLORATION_LOCALIZATION_APPLIED")


def patch_legacy_tests() -> None:
    path = ROOT / "tests/test_project_structure.py"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, 'self.assertIn(\'save_version", 4\', save_manager)', 'self.assertIn(\'save_version", 5\', save_manager)', "save version 5 project structure expectation")
    source = replace_once(source, 'self.assertIn(\'atmosphere_data.duplicate(true)\', save_manager)', 'self.assertIn(\'quest_data.duplicate(true)\', save_manager)', "persist quest state project structure expectation")
    path.write_text(source, encoding="utf-8")
    print("LEGACY_SAVE_TESTS_UPDATED_TO_VERSION_5")


def patch_smoke_test() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    if "VERDANT_QUEST_SMOKE_OK" in source:
        print("VERDANT_QUEST_SMOKE_ALREADY_APPLIED")
        return
    anchor = '''\tprint("ATMOSPHERE_SMOKE_OK: day/night clock, dawn-to-night periods, mist, rain, storm, HUD readout and save/restore.")
'''
    if anchor not in source:
        raise SystemExit("Could not find the atmosphere smoke completion marker.")
    block = anchor + '''	var world_interactables := instance.get_tree().get_nodes_in_group("world_interactables")
	if instance.get_node_or_null("ElderAerin") == null:
		push_error("The Verdant Herbalist NPC did not spawn in the region.")
		instance.queue_free()
		quit(1)
		return
	var resource_nodes: Array[VerdantResourceNode] = []
	var treasure_chests: Array[VerdantTreasureChest] = []
	for interactable: Node in world_interactables:
		if interactable is VerdantResourceNode:
			resource_nodes.append(interactable as VerdantResourceNode)
		elif interactable is VerdantTreasureChest:
			treasure_chests.append(interactable as VerdantTreasureChest)
	if resource_nodes.size() < 5 or treasure_chests.size() != 2:
		push_error("The region did not spawn its five herb nodes and two treasure chests.")
		instance.queue_free()
		quit(1)
		return
	var original_player_position: Vector3 = player.global_position
	var herb_name: String = resource_nodes[0].name
	var herb_before: int = int(player.progression.inventory.get("forest_herb", 0))
	player.global_position = resource_nodes[0].global_position
	instance.call("_handle_interaction")
	await process_frame
	if int(player.progression.inventory.get("forest_herb", 0)) != herb_before + 1 or not bool(instance.get("collected_resources").get(herb_name, false)):
		push_error("Interacting with a glowing herb did not collect and record it.")
		instance.queue_free()
		quit(1)
		return
	var chest_name: String = treasure_chests[0].name
	var shards_before_chest: int = int(player.progression.inventory.get("rift_shard", 0))
	var xp_before_chest: int = player.progression.total_experience
	player.global_position = treasure_chests[0].global_position
	instance.call("_handle_interaction")
	if not treasure_chests[0].opened or int(player.progression.inventory.get("rift_shard", 0)) != shards_before_chest + 2 or player.progression.total_experience <= xp_before_chest:
		push_error("The first chest did not grant its configured treasure.")
		instance.queue_free()
		quit(1)
		return
	var xp_after_chest: int = player.progression.total_experience
	instance.call("_handle_interaction")
	if player.progression.total_experience != xp_after_chest:
		push_error("An opened treasure chest granted its reward more than once.")
		instance.queue_free()
		quit(1)
		return
	player.global_position = (instance.get_node("ElderAerin") as Node3D).global_position
	instance.call("_handle_interaction")
	if str(instance.get("herbalist_quest_state")) != "active":
		push_error("Talking to Aerin did not accept the herb-gathering side quest.")
		instance.queue_free()
		quit(1)
		return
	player.progression.add_item("forest_herb", 3)
	var xp_before_quest: int = player.progression.total_experience
	var shards_before_quest: int = int(player.progression.inventory.get("rift_shard", 0))
	instance.call("_handle_interaction")
	if str(instance.get("herbalist_quest_state")) != "completed" or int(player.progression.inventory.get("forest_herb", 0)) != herb_before + 1 or player.progression.total_experience < xp_before_quest + 65 or int(player.progression.inventory.get("rift_shard", 0)) != shards_before_quest + 2:
		push_error("Aerin did not consume the requested herbs and grant the one-time side quest rewards.")
		instance.queue_free()
		quit(1)
		return
	var xp_after_quest: int = player.progression.total_experience
	instance.call("_handle_interaction")
	if player.progression.total_experience != xp_after_quest:
		push_error("The completed herbalist quest granted its reward more than once.")
		instance.queue_free()
		quit(1)
		return
	player.global_position = original_player_position
	instance.call("_save_progress", false)
	var save_manager := root.get_node_or_null("SaveManager")
	if save_manager == null:
		push_error("SaveManager autoload is unavailable from the smoke-test root.")
		instance.queue_free()
		quit(1)
		return
	var quest_save: Dictionary = save_manager.call("load_game")
	var saved_quests: Dictionary = quest_save.get("quests", {})
	if str(saved_quests.get("herbalist", "")) != "completed" or not bool(saved_quests.get("opened_chests", {}).get(chest_name, false)) or not bool(saved_quests.get("collected_resources", {}).get(herb_name, false)):
		push_error("The completed quest, opened chest and collected resource were not all persisted.")
		instance.queue_free()
		quit(1)
		return
	print("VERDANT_QUEST_SMOKE_OK: Aerin NPC, nearest-target interaction, herb gathering, one-time treasure, three-herb turn-in, XP/material reward and persistent quest/chest/resource state.")
'''
    block = block.replace("herbalist_quest_not_available(instance)", 'instance.get_node_or_null("ElderAerin") == null')
    source = source.replace(anchor, block, 1)
    path.write_text(source, encoding="utf-8")
    print("VERDANT_QUEST_CONTENT_GODOT_SMOKE_APPLIED")


def main() -> None:
    required = [
        ROOT / "scripts/world/verdant_reach.gd",
        ROOT / "scripts/systems/player_progression.gd",
        ROOT / "scripts/systems/save_manager.gd",
        ROOT / "scripts/systems/game_locale.gd",
        ROOT / "tests/godot_smoke.gd",
        ROOT / "tests/test_project_structure.py",
    ]
    if not all(path.is_file() for path in required):
        raise SystemExit("A required Verdant Reach exploration source file is missing.")
    create_resource_node()
    create_treasure_chest()
    create_herbalist()
    patch_progression()
    patch_save_manager()
    patch_world()
    patch_locale()
    patch_legacy_tests()
    patch_smoke_test()


if __name__ == "__main__":
    main()
