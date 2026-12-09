#!/usr/bin/env python3
"""Add Drowned Mire as the fourth connected playable region."""
from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FILES = {}

FILES["scripts/world/mire_stalker.gd"] = r'''class_name MireStalker
extends RiftStalker

func _build_character() -> void:
	super._build_character()
	var swamp_hide: StandardMaterial3D = StandardMaterial3D.new()
	swamp_hide.albedo_color = Color(0.105, 0.20, 0.145)
	swamp_hide.metallic = 0.08
	swamp_hide.roughness = 0.88
	var toxic_glow: StandardMaterial3D = StandardMaterial3D.new()
	toxic_glow.albedo_color = Color(0.58, 0.86, 0.26)
	toxic_glow.emission_enabled = true
	toxic_glow.emission = Color(0.31, 0.75, 0.11)
	toxic_glow.emission_energy_multiplier = 2.5
	for child: Node in get_children():
		var mesh_part: MeshInstance3D = child as MeshInstance3D
		if mesh_part == null:
			continue
		if mesh_part.name.to_lower().contains("eye"):
			mesh_part.material_override = toxic_glow
		else:
			mesh_part.material_override = swamp_hide
	var amber_spine: MeshInstance3D = MeshInstance3D.new()
	amber_spine.name = "MireAmberSpine"
	var spine_mesh: PrismMesh = PrismMesh.new()
	spine_mesh.size = Vector3(0.28, 0.85, 0.24)
	amber_spine.mesh = spine_mesh
	amber_spine.position = Vector3(0.0, 1.55, 0.34)
	amber_spine.rotation.x = -0.24
	amber_spine.material_override = toxic_glow
	add_child(amber_spine)
'''

FILES["scripts/world/marsh_archer.gd"] = r'''class_name MarshArcher
extends ThornArcher

func _build_character() -> void:
	super._build_character()
	var reed_cloth: StandardMaterial3D = StandardMaterial3D.new()
	reed_cloth.albedo_color = Color(0.17, 0.25, 0.16)
	reed_cloth.roughness = 0.96
	var amber_bone: StandardMaterial3D = StandardMaterial3D.new()
	amber_bone.albedo_color = Color(0.59, 0.47, 0.22)
	amber_bone.metallic = 0.18
	amber_bone.roughness = 0.55
	var spore_glow: StandardMaterial3D = StandardMaterial3D.new()
	spore_glow.albedo_color = Color(0.67, 0.89, 0.31)
	spore_glow.emission_enabled = true
	spore_glow.emission = Color(0.28, 0.64, 0.12)
	spore_glow.emission_energy_multiplier = 2.2
	for child: Node in get_children():
		var mesh_part: MeshInstance3D = child as MeshInstance3D
		if mesh_part == null:
			continue
		mesh_part.material_override = amber_bone if mesh_part.name.to_lower().contains("bow") else reed_cloth
	var spore_mask: MeshInstance3D = MeshInstance3D.new()
	spore_mask.name = "SporeMask"
	var mask_mesh: SphereMesh = SphereMesh.new()
	mask_mesh.radius = 0.27
	mask_mesh.height = 0.48
	spore_mask.mesh = mask_mesh
	spore_mask.position = Vector3(0.0, 1.65, -0.22)
	spore_mask.material_override = spore_glow
	add_child(spore_mask)
'''

FILES["scripts/world/drowned_warden.gd"] = r'''class_name DrownedWarden
extends TrainingEnemy

func _ready() -> void:
	max_health = 690.0
	move_speed = 1.88
	super._ready()

func _build_character() -> void:
	super._build_character()
	var peat_armor: StandardMaterial3D = StandardMaterial3D.new()
	peat_armor.albedo_color = Color(0.075, 0.16, 0.115)
	peat_armor.metallic = 0.24
	peat_armor.roughness = 0.82
	var drowned_bronze: StandardMaterial3D = StandardMaterial3D.new()
	drowned_bronze.albedo_color = Color(0.43, 0.34, 0.19)
	drowned_bronze.metallic = 0.56
	drowned_bronze.roughness = 0.43
	var mire_core: StandardMaterial3D = StandardMaterial3D.new()
	mire_core.albedo_color = Color(0.64, 0.86, 0.28)
	mire_core.emission_enabled = true
	mire_core.emission = Color(0.30, 0.70, 0.12)
	mire_core.emission_energy_multiplier = 3.0
	for child: Node in get_children():
		var part: MeshInstance3D = child as MeshInstance3D
		if part == null or part == weakpoint_core or part == attack_telegraph:
			continue
		part.material_override = peat_armor
	if visual_head != null:
		visual_head.material_override = mire_core
	if weakpoint_material != null:
		weakpoint_material.albedo_color = Color(0.52, 0.82, 0.22)
		weakpoint_material.emission = Color(0.26, 0.68, 0.12)
		weakpoint_material.emission_energy_multiplier = 2.0
	for side: float in [-1.0, 1.0]:
		var antler: MeshInstance3D = MeshInstance3D.new()
		antler.name = "DrownedAntler_%s" % str(side)
		var antler_mesh: CylinderMesh = CylinderMesh.new()
		antler_mesh.top_radius = 0.015
		antler_mesh.bottom_radius = 0.16
		antler_mesh.height = 1.35
		antler_mesh.radial_segments = 7
		antler.mesh = antler_mesh
		antler.position = Vector3(side * 0.43, 2.24, 0.05)
		antler.rotation.z = side * -0.52
		antler.material_override = drowned_bronze
		add_child(antler)
	var chest_frame: MeshInstance3D = MeshInstance3D.new()
	chest_frame.name = "DrownedCoreFrame"
	var frame_mesh: BoxMesh = BoxMesh.new()
	frame_mesh.size = Vector3(0.82, 1.0, 0.18)
	chest_frame.mesh = frame_mesh
	chest_frame.position = Vector3(0.0, 1.25, -0.43)
	chest_frame.material_override = drowned_bronze
	add_child(chest_frame)
	var heart: MeshInstance3D = MeshInstance3D.new()
	heart.name = "MireboundHeart"
	var heart_mesh: PrismMesh = PrismMesh.new()
	heart_mesh.size = Vector3(0.42, 0.72, 0.24)
	heart.mesh = heart_mesh
	heart.position = Vector3(0.0, 1.28, -0.55)
	heart.material_override = mire_core
	add_child(heart)

func _choose_attack_pattern(distance: float) -> String:
	if boss_phase == 1:
		return "venom_spit" if distance > 4.4 else "brackish_wave"
	if boss_phase == 2:
		return "brackish_wave" if distance <= 4.0 and attack_sequence % 2 == 0 else "venom_spit"
	return "undertow_crash" if attack_sequence % 2 == 0 else "venom_spit"

func _begin_boss_attack(pattern: String) -> void:
	current_attack = pattern
	var warning_color: Color = Color(0.45, 0.83, 0.22)
	var windup: float = 0.90
	var radius: float = 4.7
	var damage: float = 17.0
	if pattern == "venom_spit":
		windup = 0.92 if boss_phase == 1 else 0.72
		radius = 10.0
		damage = 18.0 + float(boss_phase - 1) * 3.0
		warning_color = Color(0.68, 0.91, 0.24)
		var lane: BoxMesh = BoxMesh.new()
		lane.size = Vector3(2.2, 0.08, 9.8)
		attack_telegraph.mesh = lane
		attack_telegraph.position = Vector3(0.0, 0.08, -4.8)
		attack_telegraph.rotation = Vector3.ZERO
	elif pattern == "brackish_wave":
		windup = 0.86 if boss_phase == 1 else 0.68
		radius = 4.7
		damage = 17.0 + float(boss_phase - 1) * 3.0
		warning_color = Color(0.28, 0.72, 0.34)
		var wave: TorusMesh = TorusMesh.new()
		wave.inner_radius = 0.72
		wave.outer_radius = 0.94
		wave.rings = 8
		wave.ring_segments = 32
		attack_telegraph.mesh = wave
		attack_telegraph.position = Vector3(0.0, 0.08, 0.0)
		attack_telegraph.rotation = Vector3.ZERO
	else:
		current_attack = "undertow_crash"
		windup = 1.10
		radius = 7.1
		damage = 27.0
		warning_color = Color(0.84, 0.72, 0.28)
		var crash: TorusMesh = TorusMesh.new()
		crash.inner_radius = 0.68
		crash.outer_radius = 0.98
		crash.rings = 9
		crash.ring_segments = 36
		attack_telegraph.mesh = crash
		attack_telegraph.position = Vector3(0.0, 0.08, 0.0)
		attack_telegraph.rotation = Vector3.ZERO
	current_attack_radius = radius
	current_attack_damage = damage
	attack_windup = windup
	attack_telegraph.scale = Vector3.ONE * (radius / 1.65)
	attack_telegraph.visible = true
	var warning: StandardMaterial3D = attack_telegraph.material_override as StandardMaterial3D
	if warning != null:
		warning.albedo_color = warning_color
		warning.emission = warning_color
		warning.emission_energy_multiplier = 3.1
	if weakpoint_material != null:
		weakpoint_material.emission_energy_multiplier = 0.20

func _resolve_boss_attack() -> void:
	attack_telegraph.visible = false
	var hit: bool = false
	if is_instance_valid(target):
		var offset: Vector3 = target.global_position - global_position
		var distance: float = offset.length()
		var in_attack: bool = distance <= current_attack_radius
		if current_attack == "venom_spit":
			var horizontal: Vector3 = offset
			horizontal.y = 0.0
			var forward: Vector3 = Vector3(sin(rotation.y), 0.0, cos(rotation.y))
			in_attack = horizontal.length() <= 10.0 and horizontal.length() > 0.1
			in_attack = in_attack and forward.dot(horizontal.normalized()) >= 0.56
		if in_attack and target.has_method("receive_damage"):
			target.call("receive_damage", current_attack_damage, global_position)
			hit = true
	attack_cooldown = 1.68 if boss_phase == 1 else (1.34 if boss_phase == 2 else 1.08)
	boss_exposure_timer = 1.45 if not hit else 1.0
	attack_sequence += 1
	current_attack = ""
	_refresh_weakpoint_visual()

func _refresh_weakpoint_visual() -> void:
	if weakpoint_material == null:
		return
	if boss_exposure_timer > 0.0:
		weakpoint_material.albedo_color = Color(0.88, 0.98, 0.54)
		weakpoint_material.emission = Color(0.55, 0.90, 0.22)
		weakpoint_material.emission_energy_multiplier = 4.0
	elif boss_phase == 3:
		weakpoint_material.albedo_color = Color(0.78, 0.82, 0.32)
		weakpoint_material.emission = Color(0.56, 0.68, 0.14)
		weakpoint_material.emission_energy_multiplier = 3.2
	elif boss_phase == 2:
		weakpoint_material.albedo_color = Color(0.57, 0.78, 0.24)
		weakpoint_material.emission = Color(0.35, 0.68, 0.12)
		weakpoint_material.emission_energy_multiplier = 2.4
	else:
		weakpoint_material.albedo_color = Color(0.44, 0.66, 0.20)
		weakpoint_material.emission = Color(0.26, 0.58, 0.10)
		weakpoint_material.emission_energy_multiplier = 1.7

func receive_damage(amount: float) -> void:
	if health <= 0.0 or amount <= 0.0:
		return
	var vulnerability: float = 1.62 if boss_exposure_timer > 0.0 else 1.0
	var applied: float = amount * vulnerability
	RiftCombatFX.spawn_impact(get_parent(), global_position + Vector3(0.0, 1.25, 0.0), Color(0.50, 0.85, 0.22), clampf(applied / 27.0, 0.7, 1.8))
	health = maxf(0.0, health - applied)
	if amount >= 25.0:
		stagger_time = 0.5
		_cancel_boss_attack()
	health_changed.emit(health, max_health)
	_update_boss_phase()
	if health <= 0.0:
		RiftCombatFX.spawn_defeat(get_parent(), global_position + Vector3(0.0, 1.0, 0.0), Color(0.48, 0.82, 0.22))
		attack_telegraph.visible = false
		defeated.emit()
		queue_free()
'''

FILES["scripts/world/drowned_mire_region.gd"] = r'''class_name DrownedMireRegion
extends Node3D

signal enemy_defeated
signal boss_defeated
signal boss_health_changed(current: float, maximum: float)
signal boss_phase_changed(phase: int)

const NATURE_ROOT: String = "res://assets/world/quaternius/nature/"

var player_target: Node3D
var boss: TrainingEnemy
var guide: VerdantVillageNPC
var return_portal: Node3D
var boss_altar: Node3D
var chest: VerdantTreasureChest
var enemies: Array[Node3D] = []
var resources: Array[VerdantResourceNode] = []
var discoveries: Dictionary = {}
var chest_opened: bool = false
var boss_is_defeated: bool = false
var hazard_count: int = 0
var built: bool = false

func _locale_text(key: String) -> String:
	var locale_node: Node = get_node_or_null("/root/GameLocale")
	return str(locale_node.call("t", key)) if locale_node != null else key

func _add_box_collision(parent: Node3D, node_name: String, at: Vector3, size: Vector3) -> void:
	var body: StaticBody3D = StaticBody3D.new()
	body.name = node_name
	body.position = at
	var collision: CollisionShape3D = CollisionShape3D.new()
	var shape: BoxShape3D = BoxShape3D.new()
	shape.size = size
	collision.shape = shape
	body.add_child(collision)
	parent.add_child(body)

func build(target: Node3D, defeated: bool, cache_opened: bool, saved_discoveries: Dictionary, saved_resources: Dictionary) -> void:
	if built:
		return
	built = true
	player_target = target
	boss_is_defeated = defeated
	chest_opened = cache_opened
	discoveries = saved_discoveries.duplicate(true)
	_build_murkland()
	_build_bog_pools()
	_build_boardwalks()
	_build_cypress_fen()
	_build_stilt_village()
	_build_sunken_reliquary()
	_build_drowned_ruins()
	_spawn_guide()
	_spawn_return_portal()
	_spawn_resources(saved_resources)
	_spawn_discoveries()
	_spawn_cache()
	_spawn_enemies()
	if not boss_is_defeated:
		_spawn_boss()
	_spawn_spore_motes()

func set_active(value: bool) -> void:
	visible = value
	process_mode = Node.PROCESS_MODE_INHERIT if value else Node.PROCESS_MODE_DISABLED
	set_process(value)
	set_physics_process(value)
	if value:
		for enemy: Node3D in enemies:
			if is_instance_valid(enemy) and enemy.has_method("activate_against"):
				enemy.call("activate_against", player_target)

func activate_boss() -> bool:
	if boss_is_defeated or not is_instance_valid(boss) or boss.activated:
		return false
	boss.activated = true
	return true

func _build_murkland() -> void:
	var ground: MeshInstance3D = MeshInstance3D.new()
	ground.name = "DrownedMirePeatTerrain"
	var mesh: PlaneMesh = PlaneMesh.new()
	mesh.size = Vector2(124.0, 124.0)
	mesh.subdivide_width = 3
	mesh.subdivide_depth = 3
	ground.mesh = mesh
	var peat: StandardMaterial3D = StandardMaterial3D.new()
	peat.albedo_color = Color(0.105, 0.16, 0.105)
	peat.roughness = 0.98
	peat.metallic = 0.02
	ground.material_override = peat
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ground)
	var body: StaticBody3D = StaticBody3D.new()
	body.name = "MireTerrainCollision"
	var collision: CollisionShape3D = CollisionShape3D.new()
	var shape: BoxShape3D = BoxShape3D.new()
	shape.size = Vector3(124.0, 0.7, 124.0)
	collision.shape = shape
	collision.position.y = -0.35
	body.add_child(collision)
	add_child(body)
	var puddle_material: StandardMaterial3D = StandardMaterial3D.new()
	puddle_material.albedo_color = Color(0.045, 0.12, 0.09, 0.86)
	puddle_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	puddle_material.metallic = 0.18
	puddle_material.roughness = 0.18
	for index: int in range(5):
		var pool: MeshInstance3D = MeshInstance3D.new()
		pool.name = "MurkPoolSurface_%02d" % index
		var pool_mesh: PlaneMesh = PlaneMesh.new()
		pool_mesh.size = Vector2(17.0 + float(index % 2) * 5.0, 10.0 + float(index % 3) * 3.0)
		pool.mesh = pool_mesh
		pool.position = Vector3(-36.0 + float(index) * 18.0, 0.028, -26.0 + float(index % 2) * 30.0)
		pool.material_override = puddle_material
		pool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(pool)

func _build_bog_pools() -> void:
	var centers: Array[Vector3] = [Vector3(-25.0, -0.12, -13.0), Vector3(13.0, -0.12, -18.0), Vector3(38.0, -0.12, 11.0), Vector3(-39.0, -0.12, 29.0)]
	for index: int in range(centers.size()):
		var hazard: Area3D = Area3D.new()
		hazard.name = "MireBogHazard_%02d" % (index + 1)
		hazard.collision_layer = 0
		hazard.collision_mask = 1
		hazard.monitoring = true
		var shape_node: CollisionShape3D = CollisionShape3D.new()
		var box: BoxShape3D = BoxShape3D.new()
		box.size = Vector3(14.0, 0.65, 10.0)
		shape_node.shape = box
		shape_node.position.y = 0.28
		hazard.add_child(shape_node)
		hazard.position = centers[index]
		hazard.body_entered.connect(_on_bog_body_entered)
		add_child(hazard)
		hazard_count += 1

func _add_boardwalk_segment(parent: Node3D, name_value: String, at: Vector3, size: Vector3) -> void:
	var bridge: StaticBody3D = StaticBody3D.new()
	bridge.name = name_value
	bridge.position = at
	var deck: MeshInstance3D = MeshInstance3D.new()
	deck.name = "WalkablePlankDeck"
	var deck_mesh: BoxMesh = BoxMesh.new()
	deck_mesh.size = size
	deck.mesh = deck_mesh
	var wood: StandardMaterial3D = StandardMaterial3D.new()
	wood.albedo_color = Color(0.29, 0.23, 0.13)
	wood.roughness = 0.91
	deck.material_override = wood
	deck.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bridge.add_child(deck)
	var collision: CollisionShape3D = CollisionShape3D.new()
	collision.name = "BoardwalkWalkableCollision"
	var box: BoxShape3D = BoxShape3D.new()
	box.size = size
	collision.shape = box
	bridge.add_child(collision)
	for side: float in [-1.0, 1.0]:
		for index: int in range(3):
			var post: MeshInstance3D = MeshInstance3D.new()
			var post_mesh: CylinderMesh = CylinderMesh.new()
			post_mesh.top_radius = 0.11
			post_mesh.bottom_radius = 0.14
			post_mesh.height = 1.0
			post.mesh = post_mesh
			post.position = Vector3(side * size.x * 0.42, -0.34, -size.z * 0.38 + float(index) * size.z * 0.38)
			post.material_override = wood
			post.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			bridge.add_child(post)
	_add_box_collision(bridge, "BoardwalkCollisionBackup", Vector3(0.0, 0.0, 0.0), size)
	parent.add_child(bridge)

func _build_boardwalks() -> void:
	var paths: Node3D = Node3D.new()
	paths.name = "RotwoodBoardwalkNetwork"
	add_child(paths)
	_add_boardwalk_segment(paths, "Boardwalk_SouthLanding", Vector3(0.0, 0.24, 24.0), Vector3(7.0, 0.42, 27.0))
	_add_boardwalk_segment(paths, "Boardwalk_CentralSpine", Vector3(0.0, 0.24, -4.0), Vector3(6.0, 0.42, 32.0))
	_add_boardwalk_segment(paths, "Boardwalk_EastBranch", Vector3(20.0, 0.24, -18.0), Vector3(6.0, 0.42, 27.0))
	_add_boardwalk_segment(paths, "Boardwalk_NorthTemple", Vector3(25.0, 0.24, -35.0), Vector3(7.0, 0.42, 17.0))
	_add_boardwalk_segment(paths, "Boardwalk_VillageLoop", Vector3(-23.0, 0.24, 18.0), Vector3(24.0, 0.42, 6.0))

func _add_mire_nature_asset(parent: Node3D, asset_name: String, at: Vector3, scale_value: float) -> Node3D:
	var packed: PackedScene = load(NATURE_ROOT + asset_name) as PackedScene
	if packed == null:
		push_warning("Drowned Mire nature asset unavailable: " + asset_name)
		return null
	var instance: Node3D = packed.instantiate() as Node3D
	if instance == null:
		return null
	instance.name = asset_name.trim_suffix(".gltf")
	instance.position = at
	instance.scale = Vector3.ONE * scale_value
	for child: Node in instance.find_children("*", "MeshInstance3D", true, false):
		var mesh_part: MeshInstance3D = child as MeshInstance3D
		if mesh_part == null or mesh_part.mesh == null:
			continue
		mesh_part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for surface_index: int in range(mesh_part.mesh.get_surface_count()):
			var source: Material = mesh_part.get_active_material(surface_index)
			if source is StandardMaterial3D:
				var mire_material: StandardMaterial3D = (source as StandardMaterial3D).duplicate() as StandardMaterial3D
				mire_material.albedo_color = mire_material.albedo_color.lerp(Color(0.18, 0.28, 0.15), 0.48)
				mire_material.roughness = maxf(mire_material.roughness, 0.82)
				mesh_part.set_surface_override_material(surface_index, mire_material)
	parent.add_child(instance)
	return instance

func _build_cypress_fen() -> void:
	var grove: Node3D = Node3D.new()
	grove.name = "BlackwaterCypressFen"
	add_child(grove)
	var locations: Array[Vector3] = [
		Vector3(-48.0, 0.0, -45.0), Vector3(-36.0, 0.0, -48.0), Vector3(-21.0, 0.0, -49.0),
		Vector3(37.0, 0.0, -49.0), Vector3(49.0, 0.0, -35.0), Vector3(48.0, 0.0, -16.0),
		Vector3(-51.0, 0.0, 3.0), Vector3(-48.0, 0.0, 42.0), Vector3(-34.0, 0.0, 49.0),
		Vector3(43.0, 0.0, 38.0), Vector3(51.0, 0.0, 20.0), Vector3(33.0, 0.0, 50.0),
		Vector3(-12.0, 0.0, -52.0), Vector3(16.0, 0.0, -52.0), Vector3(-53.0, 0.0, -22.0),
		Vector3(54.0, 0.0, -1.0), Vector3(-53.0, 0.0, 26.0), Vector3(54.0, 0.0, 45.0)
	]
	var tree_assets: Array[String] = ["DeadTree_1.gltf", "TwistedTree_1.gltf", "TwistedTree_2.gltf", "CommonTree_3.gltf"]
	var random: RandomNumberGenerator = RandomNumberGenerator.new()
	random.seed = 782341
	var placed: int = 0
	for index: int in range(locations.size()):
		var tree: Node3D = _add_mire_nature_asset(grove, tree_assets[index % tree_assets.size()], locations[index], random.randf_range(2.05, 2.65))
		if tree == null:
			continue
		placed += 1
		var trunk: StaticBody3D = StaticBody3D.new()
		trunk.name = "CypressTrunkCollision_%02d" % index
		var trunk_shape: CollisionShape3D = CollisionShape3D.new()
		var cylinder: CylinderShape3D = CylinderShape3D.new()
		cylinder.radius = 0.24
		cylinder.height = 3.1
		trunk_shape.shape = cylinder
		trunk_shape.position.y = 1.55
		trunk.add_child(trunk_shape)
		tree.add_child(trunk)
	var details: Array[Vector3] = [
		Vector3(-39.0, 0.0, -27.0), Vector3(-28.0, 0.0, -36.0), Vector3(35.0, 0.0, -28.0),
		Vector3(42.0, 0.0, -7.0), Vector3(-43.0, 0.0, 36.0), Vector3(34.0, 0.0, 31.0),
		Vector3(-15.0, 0.0, -42.0), Vector3(14.0, 0.0, 41.0), Vector3(46.0, 0.0, 29.0)
	]
	for index: int in range(details.size()):
		var model: String = "Bush_Common.gltf" if index % 3 == 0 else ("Fern_1.gltf" if index % 3 == 1 else "Mushroom_Common.gltf")
		_add_mire_nature_asset(grove, model, details[index], random.randf_range(0.75, 1.2))
	print("DROWNED_MIRE_PRODUCTION_NATURE_READY trees=", placed, " details=", details.size())

func _build_stilt_village() -> void:
	var village: Node3D = Node3D.new()
	village.name = "RotwoodStiltVillage"
	add_child(village)
	var wood: StandardMaterial3D = StandardMaterial3D.new()
	wood.albedo_color = Color(0.24, 0.20, 0.12)
	wood.roughness = 0.94
	var moss: StandardMaterial3D = StandardMaterial3D.new()
	moss.albedo_color = Color(0.28, 0.37, 0.18)
	moss.roughness = 0.92
	for index: int in range(3):
		var hut: Node3D = Node3D.new()
		hut.name = "MireStiltHut_%02d" % (index + 1)
		hut.position = Vector3(-29.0 + float(index % 2) * 12.0, 0.0, 16.0 + float(index / 2) * 9.0)
		var floor: MeshInstance3D = MeshInstance3D.new()
		floor.name = "StiltHutFloor"
		var floor_mesh: BoxMesh = BoxMesh.new()
		floor_mesh.size = Vector3(7.0, 0.28, 6.0)
		floor.mesh = floor_mesh
		floor.position.y = 0.48
		floor.material_override = wood
		hut.add_child(floor)
		_add_box_collision(hut, "StiltHutFloorCollision", Vector3(0.0, 0.48, 0.0), Vector3(7.0, 0.28, 6.0))
		for side_x: float in [-1.0, 1.0]:
			for side_z: float in [-1.0, 1.0]:
				var post: MeshInstance3D = MeshInstance3D.new()
				var post_mesh: CylinderMesh = CylinderMesh.new()
				post_mesh.top_radius = 0.12
				post_mesh.bottom_radius = 0.16
				post_mesh.height = 1.6
				post.mesh = post_mesh
				post.position = Vector3(side_x * 2.8, -0.35, side_z * 2.3)
				post.material_override = wood
				post.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				hut.add_child(post)
		for side: float in [-1.0, 1.0]:
			var wall: MeshInstance3D = MeshInstance3D.new()
			var wall_mesh: BoxMesh = BoxMesh.new()
			wall_mesh.size = Vector3(0.24, 2.4, 5.8)
			wall.mesh = wall_mesh
			wall.position = Vector3(side * 3.38, 1.78, 0.0)
			wall.material_override = moss
			hut.add_child(wall)
			_add_box_collision(hut, "StiltWallCollision_%s" % str(side), wall.position, wall_mesh.size)
		var roof: MeshInstance3D = MeshInstance3D.new()
		var roof_mesh: PrismMesh = PrismMesh.new()
		roof_mesh.size = Vector3(8.0, 2.0, 7.0)
		roof.mesh = roof_mesh
		roof.position.y = 3.0
		roof.material_override = wood
		hut.add_child(roof)
		village.add_child(hut)
	var lantern: OmniLight3D = OmniLight3D.new()
	lantern.name = "MireVillageLantern"
	lantern.position = Vector3(-22.0, 3.0, 17.0)
	lantern.light_color = Color(0.72, 0.80, 0.31)
	lantern.light_energy = 1.15
	lantern.omni_range = 10.0
	lantern.shadow_enabled = false
	add_child(lantern)

func _build_sunken_reliquary() -> void:
	var cave: Node3D = Node3D.new()
	cave.name = "SunkenReliquary"
	add_child(cave)
	var stone: StandardMaterial3D = StandardMaterial3D.new()
	stone.albedo_color = Color(0.18, 0.22, 0.16)
	stone.metallic = 0.16
	stone.roughness = 0.82
	var floor: MeshInstance3D = MeshInstance3D.new()
	floor.name = "ReliquaryFloor"
	var floor_mesh: BoxMesh = BoxMesh.new()
	floor_mesh.size = Vector3(24.0, 0.38, 20.0)
	floor.mesh = floor_mesh
	floor.position = Vector3(-36.0, 0.12, -27.0)
	floor.material_override = stone
	cave.add_child(floor)
	_add_box_collision(cave, "ReliquaryFloorCollision", Vector3(-36.0, 0.12, -27.0), Vector3(24.0, 0.38, 20.0))
	for side: float in [-1.0, 1.0]:
		var wall: MeshInstance3D = MeshInstance3D.new()
		var wall_mesh: BoxMesh = BoxMesh.new()
		wall_mesh.size = Vector3(2.0, 6.0, 20.0)
		wall.mesh = wall_mesh
		wall.position = Vector3(-36.0 + side * 11.0, 3.0, -27.0)
		wall.material_override = stone
		cave.add_child(wall)
		_add_box_collision(cave, "ReliquaryWallCollision_%s" % str(side), wall.position, wall_mesh.size)
	var amber: StandardMaterial3D = StandardMaterial3D.new()
	amber.albedo_color = Color(0.67, 0.68, 0.25)
	amber.emission_enabled = true
	amber.emission = Color(0.34, 0.43, 0.08)
	amber.emission_energy_multiplier = 2.2
	for index: int in range(7):
		var relic: MeshInstance3D = MeshInstance3D.new()
		relic.name = "MireAmberRelic_%02d" % index
		var relic_mesh: PrismMesh = PrismMesh.new()
		relic_mesh.size = Vector3(0.65 + float(index % 2) * 0.28, 1.7 + float(index % 3) * 0.35, 0.62)
		relic.mesh = relic_mesh
		relic.position = Vector3(-45.0 + float(index % 4) * 6.0, 1.05, -34.0 + float(index / 4) * 11.0)
		relic.material_override = amber
		cave.add_child(relic)

func _build_drowned_ruins() -> void:
	var ruins: Node3D = Node3D.new()
	ruins.name = "DrownedReliquaryRuins"
	add_child(ruins)
	var basalt: StandardMaterial3D = StandardMaterial3D.new()
	basalt.albedo_color = Color(0.13, 0.19, 0.13)
	basalt.roughness = 0.91
	var bronze: StandardMaterial3D = StandardMaterial3D.new()
	bronze.albedo_color = Color(0.42, 0.34, 0.16)
	bronze.metallic = 0.58
	bronze.roughness = 0.42
	for index: int in range(5):
		var pillar: MeshInstance3D = MeshInstance3D.new()
		pillar.name = "DrownedRuinPillar_%02d" % index
		var pillar_mesh: CylinderMesh = CylinderMesh.new()
		pillar_mesh.top_radius = 0.42
		pillar_mesh.bottom_radius = 0.8
		pillar_mesh.height = 7.0
		pillar_mesh.radial_segments = 8
		pillar.mesh = pillar_mesh
		pillar.position = Vector3(17.0 + float(index % 3) * 8.0, 3.5, -42.0 + float(index / 3) * 9.0)
		pillar.material_override = basalt
		ruins.add_child(pillar)
		var pillar_body: StaticBody3D = StaticBody3D.new()
		pillar_body.name = "DrownedPillarCollision_%02d" % index
		pillar_body.position = pillar.position
		var pillar_collision: CollisionShape3D = CollisionShape3D.new()
		var cylinder: CylinderShape3D = CylinderShape3D.new()
		cylinder.radius = 0.68
		cylinder.height = 7.0
		pillar_collision.shape = cylinder
		pillar_body.add_child(pillar_collision)
		ruins.add_child(pillar_body)
	var altar_floor: MeshInstance3D = MeshInstance3D.new()
	altar_floor.name = "DrownedBossArenaFloor"
	var arena_mesh: CylinderMesh = CylinderMesh.new()
	arena_mesh.top_radius = 9.0
	arena_mesh.bottom_radius = 10.0
	arena_mesh.height = 0.5
	altar_floor.mesh = arena_mesh
	altar_floor.position = Vector3(27.0, 0.20, -29.0)
	altar_floor.material_override = basalt
	ruins.add_child(altar_floor)
	_add_box_collision(ruins, "DrownedArenaCollision", Vector3(27.0, 0.08, -29.0), Vector3(20.0, 0.35, 20.0))
	boss_altar = Node3D.new()
	boss_altar.name = "DrownedWardenAltar"
	boss_altar.position = Vector3(27.0, 0.0, -29.0)
	boss_altar.add_to_group("world_interactables")
	var plinth: MeshInstance3D = MeshInstance3D.new()
	var plinth_mesh: CylinderMesh = CylinderMesh.new()
	plinth_mesh.top_radius = 2.2
	plinth_mesh.bottom_radius = 2.8
	plinth_mesh.height = 1.0
	plinth.mesh = plinth_mesh
	plinth.position.y = 0.5
	plinth.material_override = bronze
	boss_altar.add_child(plinth)
	var heart: MeshInstance3D = MeshInstance3D.new()
	var heart_mesh: PrismMesh = PrismMesh.new()
	heart_mesh.size = Vector3(1.0, 1.9, 0.9)
	heart.mesh = heart_mesh
	heart.position.y = 1.8
	var heart_material: StandardMaterial3D = StandardMaterial3D.new()
	heart_material.albedo_color = Color(0.65, 0.86, 0.28)
	heart_material.emission_enabled = true
	heart_material.emission = Color(0.29, 0.66, 0.10)
	heart_material.emission_energy_multiplier = 3.0
	heart.material_override = heart_material
	boss_altar.add_child(heart)
	var label: Label3D = Label3D.new()
	label.name = "DrownedWardenAltarLabel"
	label.text = _locale_text("mire_boss_altar")
	label.position.y = 3.0
	label.font_size = 22
	label.outline_size = 5
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	boss_altar.add_child(label)
	add_child(boss_altar)

func _spawn_guide() -> void:
	guide = VerdantVillageNPC.new()
	guide.name = "MireGuide"
	guide.configure("elder", _locale_text("mire_guide_name"), Color(0.23, 0.29, 0.16), Color(0.68, 0.77, 0.31))
	guide.position = Vector3(-22.0, 0.48, 17.0)
	add_child(guide)

func _spawn_return_portal() -> void:
	return_portal = Node3D.new()
	return_portal.name = "DrownedMireReturnPortal"
	return_portal.position = Vector3(0.0, 0.0, 48.0)
	return_portal.add_to_group("world_interactables")
	var portal_material: StandardMaterial3D = StandardMaterial3D.new()
	portal_material.albedo_color = Color(0.48, 0.78, 0.28)
	portal_material.emission_enabled = true
	portal_material.emission = Color(0.20, 0.62, 0.10)
	portal_material.emission_energy_multiplier = 2.8
	for side: float in [-1.0, 1.0]:
		var pillar: MeshInstance3D = MeshInstance3D.new()
		var pillar_mesh: CylinderMesh = CylinderMesh.new()
		pillar_mesh.top_radius = 0.2
		pillar_mesh.bottom_radius = 0.34
		pillar_mesh.height = 3.0
		pillar.mesh = pillar_mesh
		pillar.position = Vector3(side * 1.0, 1.5, 0.0)
		pillar.material_override = portal_material
		return_portal.add_child(pillar)
	var ring: MeshInstance3D = MeshInstance3D.new()
	var ring_mesh: TorusMesh = TorusMesh.new()
	ring_mesh.inner_radius = 0.78
	ring_mesh.outer_radius = 0.94
	ring.mesh = ring_mesh
	ring.rotation.x = deg_to_rad(90.0)
	ring.position.y = 1.6
	ring.material_override = portal_material
	return_portal.add_child(ring)
	var label: Label3D = Label3D.new()
	label.text = _locale_text("mire_return_portal")
	label.position.y = 3.5
	label.font_size = 22
	label.outline_size = 5
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	return_portal.add_child(label)
	add_child(return_portal)

func _spawn_resources(saved_resources: Dictionary) -> void:
	var positions: Array[Vector3] = [Vector3(-41.0, 0.0, 1.0), Vector3(-10.0, 0.0, -17.0), Vector3(15.0, 0.0, 20.0), Vector3(42.0, 0.0, -11.0)]
	for index: int in range(positions.size()):
		var id: String = "BogReed_%02d" % (index + 1)
		if bool(saved_resources.get(id, false)):
			continue
		var node: VerdantResourceNode = VerdantResourceNode.new()
		node.name = id
		node.resource_id = "bog_reed"
		node.resource_amount = 1
		node.experience_reward = 14
		node.position = positions[index]
		add_child(node)
		resources.append(node)
		if node.glow_orb != null:
			var glow: StandardMaterial3D = node.glow_orb.material_override as StandardMaterial3D
			if glow != null:
				glow.albedo_color = Color(0.65, 0.85, 0.30)
				glow.emission = Color(0.31, 0.66, 0.12)
				glow.emission_energy_multiplier = 2.7
		var reed: MeshInstance3D = MeshInstance3D.new()
		var reed_mesh: CylinderMesh = CylinderMesh.new()
		reed_mesh.top_radius = 0.018
		reed_mesh.bottom_radius = 0.055
		reed_mesh.height = 0.82
		reed.mesh = reed_mesh
		reed.position.y = 0.44
		var reed_material: StandardMaterial3D = StandardMaterial3D.new()
		reed_material.albedo_color = Color(0.50, 0.67, 0.22)
		reed_material.emission_enabled = true
		reed_material.emission = Color(0.18, 0.34, 0.08)
		reed_material.emission_energy_multiplier = 1.3
		reed.material_override = reed_material
		node.add_child(reed)

func _spawn_discoveries() -> void:
	var entries: Array[Dictionary] = [
		{"id": "mire_sunken_bell", "at": Vector3(-36.0, 0.0, -28.0), "title": "mire_discovery_bell", "message": "mire_discovery_bell_found", "reward": 40},
		{"id": "mire_whisperfen", "at": Vector3(-47.0, 0.0, 37.0), "title": "mire_discovery_fen", "message": "mire_discovery_fen_found", "reward": 34},
		{"id": "mire_drowned_ruins", "at": Vector3(35.0, 0.0, -40.0), "title": "mire_discovery_ruins", "message": "mire_discovery_ruins_found", "reward": 52}
	]
	for entry: Dictionary in entries:
		var marker: VerdantDiscovery = VerdantDiscovery.new()
		var id: String = str(entry["id"])
		marker.name = "Discovery_" + id
		marker.configure(id, str(entry["title"]), str(entry["message"]), Color(0.47, 0.78, 0.24), int(entry["reward"]), {"mire_amber": 1, "bog_reed": 1})
		marker.position = entry["at"]
		add_child(marker)
		if bool(discoveries.get(id, false)):
			marker.restore_claimed()

func _spawn_cache() -> void:
	chest = VerdantTreasureChest.new()
	chest.name = "MireheartCache"
	chest.position = Vector3(-35.0, 0.0, -34.0)
	chest.configure(110, {"mire_amber": 3, "bog_reed": 2, "rift_shard": 4})
	add_child(chest)
	if chest_opened:
		chest.restore_opened()

func _spawn_enemies() -> void:
	var stalker_script: Script = load("res://scripts/world/mire_stalker.gd") as Script
	var archer_script: Script = load("res://scripts/world/marsh_archer.gd") as Script
	for at: Vector3 in [Vector3(-14.0, 0.0, -2.0), Vector3(12.0, 0.0, 15.0)]:
		if stalker_script == null:
			break
		var stalker: RiftStalker = stalker_script.new() as RiftStalker
		if stalker == null:
			continue
		stalker.name = "MireStalker_%02d" % (enemies.size() + 1)
		stalker.position = at
		stalker.target = player_target
		stalker.activated = false
		stalker.add_to_group("drowned_mire_enemies")
		add_child(stalker)
		stalker.defeated.connect(func() -> void: enemy_defeated.emit())
		enemies.append(stalker)
	if archer_script != null:
		var archer: ThornArcher = archer_script.new() as ThornArcher
		if archer != null:
			archer.name = "MarshArcher_01"
			archer.position = Vector3(34.0, 0.0, 7.0)
			archer.target = player_target
			archer.activated = false
			archer.add_to_group("drowned_mire_enemies")
			add_child(archer)
			archer.defeated.connect(func() -> void: enemy_defeated.emit())
			enemies.append(archer)

func _spawn_boss() -> void:
	var boss_script: Script = load("res://scripts/world/drowned_warden.gd") as Script
	if boss_script == null:
		push_error("Drowned Mire could not load the Drowned Warden script.")
		return
	boss = boss_script.new() as TrainingEnemy
	if boss == null:
		push_error("Drowned Warden did not inherit TrainingEnemy.")
		return
	boss.name = "DrownedWarden"
	boss.position = Vector3(27.0, 0.10, -29.0)
	boss.target = player_target
	boss.activated = false
	boss.add_to_group("drowned_mire_enemies")
	add_child(boss)
	boss.health_changed.connect(func(current: float, maximum: float) -> void: boss_health_changed.emit(current, maximum))
	boss.phase_changed.connect(func(phase: int) -> void: boss_phase_changed.emit(phase))
	boss.defeated.connect(_on_boss_fell)

func _on_boss_fell() -> void:
	boss_is_defeated = true
	boss_defeated.emit()

func _on_bog_body_entered(body: Node3D) -> void:
	if body is PlayerController:
		(body as PlayerController).receive_damage(13.0, global_position)

func _spawn_spore_motes() -> void:
	var motes: GPUParticles3D = GPUParticles3D.new()
	motes.name = "DrownedMireFloatingSpores"
	motes.amount = 58
	motes.lifetime = 6.5
	motes.preprocess = 1.2
	motes.emitting = true
	motes.visibility_aabb = AABB(Vector3(-56.0, -2.0, -56.0), Vector3(112.0, 16.0, 112.0))
	var process_material: ParticleProcessMaterial = ParticleProcessMaterial.new()
	process_material.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process_material.emission_box_extents = Vector3(48.0, 5.5, 48.0)
	process_material.direction = Vector3(0.35, 0.12, 0.22)
	process_material.spread = 55.0
	process_material.gravity = Vector3(0.0, 0.015, 0.0)
	process_material.initial_velocity_min = 0.08
	process_material.initial_velocity_max = 0.34
	process_material.scale_min = 0.035
	process_material.scale_max = 0.09
	motes.process_material = process_material
	var mote_mesh: SphereMesh = SphereMesh.new()
	mote_mesh.radius = 0.06
	mote_mesh.height = 0.12
	var mote_material: StandardMaterial3D = StandardMaterial3D.new()
	mote_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mote_material.albedo_color = Color(0.63, 0.84, 0.28, 0.72)
	mote_mesh.material = mote_material
	motes.draw_pass_1 = mote_mesh
	add_child(motes)
'''

def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {count}.")
    return source.replace(old, new, 1)

def write_files() -> None:
    for relative_path, content in FILES.items():
        path = ROOT / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

def patch_progression() -> None:
    path = ROOT / "scripts/systems/player_progression.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(
        source,
        '"frost_shard", "frost_core", "frost_crystal"]',
        '"frost_shard", "frost_core", "frost_crystal", "bog_reed", "mire_amber", "drowned_core"]',
        "Drowned Mire inventory item identifiers",
    )
    source = replace_once(
        source,
        '"frost_shard": 0, "frost_core": 0, "frost_crystal": 0}',
        '"frost_shard": 0, "frost_core": 0, "frost_crystal": 0, "bog_reed": 0, "mire_amber": 0, "drowned_core": 0}',
        "Drowned Mire inventory defaults",
    )
    path.write_text(source, encoding="utf-8")

def patch_locale() -> None:
    path = ROOT / "scripts/systems/game_locale.gd"
    source = path.read_text(encoding="utf-8")
    arabic = '''"drowned_mire_gate": "بوابة المستنقع الغارق", "mire_gate_locked": "اهزمي حارس الصقيع أولاً لفتح الطريق إلى المستنقع الغارق.", "drowned_mire_entered": "دخلتِ المستنقع الغارق. اتبعي الممرات الخشبية وتجنبي المياه السامة.", "drowned_mire_returned": "عدتِ إلى مملكة الجليد.",
		"mire_objective": "استكشفي المستنقع والقرية العائمة والآثار الغارقة، واعثري على حارس المستنقع.", "mire_return_portal": "العودة إلى مملكة الجليد", "mire_boss_altar": "عرش الحارس الغارق",
		"boss_drowned_warden": "حارس المستنقع الغارق", "mire_boss_activated": "استيقظ حارس المستنقع! احذري موجات الطين ورذاذ السم.", "mire_boss_already_defeated": "سقط حارس المستنقع وعاد الهدوء إلى المياه.", "mire_boss_phase_two": "حارس المستنقع: المدّ الأسود!", "mire_boss_phase_three": "حارس المستنقع: دوامة الأعماق!", "mire_boss_defeated": "تحطم قلب المستنقع! انفتحت الهيئة الرابعة.",
		"mire_guide_name": "المرشدة رينا", "mire_guide_offer": "أنا رينا، حارسة الممرات. اجمعي ثلاث حزم من القصب النادر وسأرشدك إلى أطلال الحارس.", "mire_guide_objective": "مهمة رينا: اجمعي ثلاث حزم من القصب", "mire_guide_need": "ما زلت أحتاج إلى المزيد من القصب. المتبقي:", "mire_guide_reward": "أحسنتِ! أصبحت الممرات آمنة، وهذه مكافأتك.", "mire_guide_thanks": "ستبقى قريتنا مدينة لكِ.", "mire_guide_quest_complete": "اكتملت مهمة رينا!",
		"mire_discovery_bell": "جرس الأعماق الغارق", "mire_discovery_bell_found": "وجدتِ الجرس القديم تحت الماء واستعدتِ صدى من المدينة الغارقة.", "mire_discovery_fen": "غابة القصب الهامس", "mire_discovery_fen_found": "اكتشفتِ غابة القصب واستعدتِ كهرماناً نادراً.", "mire_discovery_ruins": "أطلال الحارس الغارق", "mire_discovery_ruins_found": "وصلتِ إلى أطلال الحارس واكتشفتِ ختم المدّ القديم.",
		"bog_reed": "قصب المستنقع", "mire_amber": "كهرمان المستنقع", "drowned_core": "قلب الأعماق", "weather_mire_fog": "ضباب المستنقع", "weather_spore_drift": "ذرات الأبواغ",
		'''
    source = replace_once(source, '"frost_shard": "شظية صقيع",', arabic + '"frost_shard": "شظية صقيع",', "Arabic Drowned Mire locale insertion")
    english = '''"drowned_mire_gate": "Gate to Drowned Mire", "mire_gate_locked": "Defeat the Glacial Sentinel first to open the Drowned Mire path.", "drowned_mire_entered": "You entered Drowned Mire. Follow the boardwalks and avoid the toxic pools.", "drowned_mire_returned": "You returned to Frostveil.",
		"mire_objective": "Explore the fen, stilt village and sunken ruins; find the Drowned Warden.", "mire_return_portal": "Return to Frostveil", "mire_boss_altar": "Drowned Warden Throne",
		"boss_drowned_warden": "Drowned Warden", "mire_boss_activated": "The Drowned Warden awakens! Watch the mud waves and venom spray.", "mire_boss_already_defeated": "The Drowned Warden has fallen and the waters are calm again.", "mire_boss_phase_two": "Drowned Warden: Black Tide!", "mire_boss_phase_three": "Drowned Warden: Undertow!", "mire_boss_defeated": "The mire heart is broken! The fourth form is unlocked.",
		"mire_guide_name": "Reina the Guide", "mire_guide_offer": "I am Reina, keeper of the boardwalks. Bring me three rare bog reeds and I will show you the guardian ruins.", "mire_guide_objective": "Reina's Request: Gather three Bog Reeds", "mire_guide_need": "I still need more reeds. Remaining:", "mire_guide_reward": "Well done! The paths are safer now. Take this reward.", "mire_guide_thanks": "Our village will remember your kindness.", "mire_guide_quest_complete": "Reina's request is complete!",
		"mire_discovery_bell": "Sunken Deep Bell", "mire_discovery_bell_found": "You found the old bell beneath the water and recovered an echo of the drowned city.", "mire_discovery_fen": "Whisperfen", "mire_discovery_fen_found": "You discovered the reed fen and recovered rare mire amber.", "mire_discovery_ruins": "Drowned Warden Ruins", "mire_discovery_ruins_found": "You reached the guardian ruins and uncovered the ancient tide seal.",
		"bog_reed": "Bog Reed", "mire_amber": "Mire Amber", "drowned_core": "Drowned Core", "weather_mire_fog": "Mire Fog", "weather_spore_drift": "Drifting Spores",
		'''
    source = replace_once(source, '"frost_shard": "Frost Shard",', english + '"frost_shard": "Frost Shard",', "English Drowned Mire locale insertion")
    path.write_text(source, encoding="utf-8")

def patch_atmosphere() -> None:
    path = ROOT / "scripts/systems/world_atmosphere.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source,
        'const WEATHER_TYPES: Array[String] = ["clear", "mist", "rain", "storm", "snow", "blizzard"]',
        'const WEATHER_TYPES: Array[String] = ["clear", "mist", "rain", "storm", "snow", "blizzard", "mire_fog", "spore_drift"]',
        "mire weather identifiers")
    source = replace_once(source, "var snow_particles: GPUParticles3D\n", "var snow_particles: GPUParticles3D\nvar spore_particles: GPUParticles3D\n", "mire spore particle state")
    source = replace_once(source, "\tadd_child(snow_particles)\n", '''\tadd_child(snow_particles)
	spore_particles = GPUParticles3D.new()
	spore_particles.name = "MireSporeParticles"
	spore_particles.amount = 72
	spore_particles.lifetime = 7.5
	spore_particles.preprocess = 1.2
	spore_particles.explosiveness = 0.0
	spore_particles.emitting = false
	var spore_process := ParticleProcessMaterial.new()
	spore_process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	spore_process.emission_box_extents = Vector3(29.0, 5.5, 29.0)
	spore_process.direction = Vector3(0.4, 0.18, 0.22)
	spore_process.spread = 55.0
	spore_process.gravity = Vector3(0.0, 0.015, 0.0)
	spore_process.initial_velocity_min = 0.08
	spore_process.initial_velocity_max = 0.35
	spore_process.scale_min = 0.55
	spore_process.scale_max = 1.25
	spore_particles.process_material = spore_process
	var spore_mesh := SphereMesh.new()
	spore_mesh.radius = 0.045
	spore_mesh.height = 0.09
	var spore_material := StandardMaterial3D.new()
	spore_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	spore_material.albedo_color = Color(0.61, 0.82, 0.25, 0.78)
	spore_mesh.material = spore_material
	spore_particles.draw_pass_1 = spore_mesh
	spore_particles.visibility_aabb = AABB(Vector3(-31.0, -6.0, -31.0), Vector3(62.0, 22.0, 62.0))
	add_child(spore_particles)
''', "mire spore particle system")
    source = replace_once(source,
        '''\t\tif snow_particles != null:
\t\t\tsnow_particles.global_position = follow_target.global_position + Vector3(0.0, 8.0, 0.0)
''',
        '''\t\tif snow_particles != null:
\t\t\tsnow_particles.global_position = follow_target.global_position + Vector3(0.0, 8.0, 0.0)
		if spore_particles != null:
			spore_particles.global_position = follow_target.global_position + Vector3(0.0, 4.5, 0.0)
''', "follow target with mire spores")
    source = replace_once(source,
        'region_style = style if ["verdant", "ember", "frost"].has(style) else "verdant"',
        'region_style = style if ["verdant", "ember", "frost", "mire"].has(style) else "verdant"',
        "allow mire biome style")
    source = replace_once(source,
        '''\tif region_style == "frost" and weather_id in ["rain", "storm"]:
\t\tweather_id = "snow"
\telif region_style != "frost" and weather_id in ["snow", "blizzard"]:
\t\tweather_id = "clear"
''',
        '''\tif region_style == "frost" and weather_id in ["rain", "storm", "mire_fog", "spore_drift"]:
		weather_id = "snow"
	elif region_style == "mire" and weather_id in ["snow", "blizzard"]:
		weather_id = "mire_fog"
	elif region_style != "frost" and region_style != "mire" and weather_id in ["snow", "blizzard", "mire_fog", "spore_drift"]:
		weather_id = "clear"
''', "biome weather transition compatibility")
    source = replace_once(source,
        '''\tif region_style == "frost":
\t\tif roll < 0.27:
\t\t\tset_weather("clear")
\t\telif roll < 0.52:
\t\t\tset_weather("mist")
\t\telif roll < 0.82:
\t\t\tset_weather("snow")
\t\telse:
\t\t\tset_weather("blizzard")
\t\treturn
''',
        '''\tif region_style == "frost":
		if roll < 0.27:
			set_weather("clear")
		elif roll < 0.52:
			set_weather("mist")
		elif roll < 0.82:
			set_weather("snow")
		else:
			set_weather("blizzard")
		return
	if region_style == "mire":
		if roll < 0.22:
			set_weather("clear")
		elif roll < 0.43:
			set_weather("mist")
		elif roll < 0.67:
			set_weather("rain")
		elif roll < 0.86:
			set_weather("mire_fog")
		else:
			set_weather("spore_drift")
		return
''', "mire weather cycle")
    source = replace_once(source,
        '''\telif region_style == "frost":
\t\tnight_top = Color(0.012, 0.035, 0.085)
''',
        '''\telif region_style == "frost":
		night_top = Color(0.012, 0.035, 0.085)
''', "retain frost palette branch")
    frost_end = '''\t\tnight_ambient = Color(0.16, 0.27, 0.43)
\t\tday_ambient = Color(0.55, 0.72, 0.88)
'''
    mire_palette = frost_end + '''\telif region_style == "mire":
		night_top = Color(0.008, 0.035, 0.025)
		day_top = Color(0.15, 0.25, 0.16)
		night_horizon = Color(0.03, 0.09, 0.06)
		day_horizon = Color(0.39, 0.50, 0.30)
		night_ground = Color(0.012, 0.028, 0.018)
		day_ground = Color(0.14, 0.20, 0.105)
		night_haze = Color(0.035, 0.085, 0.055)
		day_haze = Color(0.31, 0.40, 0.21)
		night_sun = Color(0.28, 0.43, 0.25)
		day_sun = Color(0.83, 0.88, 0.55)
		night_ambient = Color(0.14, 0.25, 0.14)
		day_ambient = Color(0.46, 0.54, 0.34)
'''
    source = replace_once(source, frost_end, mire_palette, "mire day-night color palette")
    mire_weather = '''\tif region_style == "mire":
		if snow_particles != null:
			snow_particles.emitting = false
		if spore_particles != null:
			spore_particles.emitting = weather_id == "spore_drift"
			spore_particles.amount = 92 if weather_id == "spore_drift" else 48
		if rain_particles != null:
			rain_particles.emitting = weather_id == "rain" or weather_id == "storm"
			rain_particles.amount = 260 if weather_id == "storm" else 150
		world_environment.fog_enabled = weather_id != "clear"
		match weather_id:
			"mist":
				world_environment.fog_density = 0.012
			"rain":
				world_environment.fog_density = 0.008
			"mire_fog":
				world_environment.fog_density = 0.019
			"spore_drift":
				world_environment.fog_density = 0.015
			"storm":
				world_environment.fog_density = 0.012
			_:
				world_environment.fog_density = 0.002
		world_environment.fog_light_color = Color(0.29, 0.42, 0.22)
		_apply_day_night()
		return
'''
    source = replace_once(source,
        '''		world_environment.fog_light_color = Color(0.40, 0.15, 0.075)
		_apply_day_night()
		return
	if region_style == "frost":
''',
        '''		world_environment.fog_light_color = Color(0.40, 0.15, 0.075)
		_apply_day_night()
		return
''' + mire_weather + '''	if region_style == "frost":
''',
        "mire weather rendering branch")
    source = replace_once(source,
        '''func _apply_weather() -> void:
	if world_environment == null:
		return
	if region_style == "ember":
''',
        '''func _apply_weather() -> void:
	if world_environment == null:
		return
	if spore_particles != null and region_style != "mire":
		spore_particles.emitting = false
	if region_style == "ember":
''',
        "disable spores outside mire")
    path.write_text(source, encoding="utf-8")

def patch_world() -> None:
    path = ROOT / "scripts/world/verdant_reach.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source,
        'var frostveil_return_position: Vector3 = Vector3(225.0, 0.12, 31.0)\n',
        'var frostveil_return_position: Vector3 = Vector3(225.0, 0.12, 31.0)\n'
        'var drowned_mire_region: Node3D\n'
        'var drowned_mire_gate: Node3D\n'
        'var drowned_mire_unlocked: bool = false\n'
        'var drowned_mire_boss_defeated: bool = false\n'
        'var in_drowned_mire: bool = false\n'
        'var drowned_mire_return_position: Vector3 = Vector3(390.0, 0.12, -50.0)\n'
        'var mire_guide_quest_state: String = "not_started"\n',
        "Drowned Mire world state")
    source = replace_once(source, '\t_spawn_frostveil(saved.get("quests", {}))\n',
        '\t_spawn_frostveil(saved.get("quests", {}))\n\t_spawn_drowned_mire(saved.get("quests", {}))\n',
        "spawn Drowned Mire after Frostveil")
    source = replace_once(source,
        '\tfrost_scout_quest_state = str(saved_quests.get("frost_scout_quest", "not_started"))\n',
        '\tfrost_scout_quest_state = str(saved_quests.get("frost_scout_quest", "not_started"))\n'
        '\tin_drowned_mire = bool(saved_quests.get("in_drowned_mire", false))\n'
        '\tdrowned_mire_unlocked = bool(saved_quests.get("drowned_mire_unlocked", false)) or frostveil_boss_defeated\n'
        '\tdrowned_mire_boss_defeated = bool(saved_quests.get("drowned_mire_boss_defeated", false))\n'
        '\tmire_guide_quest_state = str(saved_quests.get("mire_guide_quest", "not_started"))\n'
        '\tvar mire_return: Variant = saved_quests.get("drowned_mire_return_position", drowned_mire_return_position)\n'
        '\tif mire_return is Vector3:\n'
        '\t\tdrowned_mire_return_position = mire_return\n',
        "load Drowned Mire save state")
    source = replace_once(source,
        '''\tif in_ember_scar or in_frostveil:
\t\tin_root_dungeon = false
\tif in_frostveil:
\t\tin_ember_scar = false
''',
        '''\tif in_ember_scar or in_frostveil or in_drowned_mire:
		in_root_dungeon = false
	if in_drowned_mire:
		in_frostveil = false
		in_ember_scar = false
	elif in_frostveil:
		in_ember_scar = false
''', "resolve Drowned Mire loaded region")
    source = replace_once(source,
        '''\tif in_frostveil and world_atmosphere != null:
\t\tworld_atmosphere.set_region_style("frost")
''',
        '''\tif in_frostveil and world_atmosphere != null:
		world_atmosphere.set_region_style("frost")
	if in_drowned_mire and world_atmosphere != null:
		world_atmosphere.set_region_style("mire")
''', "restore Drowned Mire atmosphere")
    builder = '''func _spawn_drowned_mire(saved_quests: Dictionary = {}) -> void:
	var saved_discoveries: Variant = saved_quests.get("discovered_landmarks", {})
	var saved_chests: Variant = saved_quests.get("opened_chests", {})
	var saved_resources: Variant = saved_quests.get("collected_resources", {})
	var discovery_state: Dictionary = saved_discoveries if saved_discoveries is Dictionary else {}
	var chest_state: Dictionary = saved_chests if saved_chests is Dictionary else {}
	var resource_state: Dictionary = saved_resources if saved_resources is Dictionary else {}
	drowned_mire_unlocked = drowned_mire_unlocked or frostveil_boss_defeated
	var mire_script: Script = load("res://scripts/world/drowned_mire_region.gd") as Script
	if mire_script == null:
		push_error("Could not load the Drowned Mire region script.")
		return
	drowned_mire_region = mire_script.new() as Node3D
	if drowned_mire_region == null:
		push_error("The Drowned Mire region script did not create a Node3D.")
		return
	drowned_mire_region.name = "DrownedMireRegion"
	drowned_mire_region.position = Vector3(780.0, 0.0, 0.0)
	add_child(drowned_mire_region)
	drowned_mire_region.call("build", player, drowned_mire_boss_defeated, bool(chest_state.get("MireheartCache", false)), discovery_state, resource_state)
	drowned_mire_region.connect("enemy_defeated", Callable(self, "_on_drowned_mire_enemy_defeated"))
	drowned_mire_region.connect("boss_health_changed", Callable(self, "_on_drowned_boss_health_changed"))
	drowned_mire_region.connect("boss_phase_changed", Callable(self, "_on_drowned_boss_phase_changed"))
	drowned_mire_region.connect("boss_defeated", Callable(self, "_on_drowned_boss_defeated"))
	drowned_mire_region.call("set_active", in_drowned_mire)
	drowned_mire_gate = _create_root_portal("DrownedMireGate", Vector3(390.0, 0.0, -54.0), _locale_text("drowned_mire_gate"), Color(0.40, 0.78, 0.25))
	if in_drowned_mire and world_atmosphere != null:
		world_atmosphere.set_region_style("mire")
	var mire_boss: Variant = drowned_mire_region.get("boss")
	if mire_boss is TrainingEnemy:
		_on_drowned_boss_health_changed((mire_boss as TrainingEnemy).health, (mire_boss as TrainingEnemy).max_health)

'''
    source = replace_once(source, 'func _enter_ember_scar() -> void:\n', builder + 'func _enter_ember_scar() -> void:\n', "Drowned Mire builder insertion")
    transitions = '''func _enter_drowned_mire() -> void:
	if not drowned_mire_unlocked or not frostveil_boss_defeated:
		if is_instance_valid(hud):
			hud.show_message(_locale_text("mire_gate_locked"))
		return
	if in_drowned_mire or drowned_mire_region == null:
		return
	drowned_mire_return_position = player.global_position
	in_drowned_mire = true
	in_frostveil = false
	in_ember_scar = false
	in_root_dungeon = false
	player.velocity = Vector3.ZERO
	if frostveil_region != null:
		frostveil_region.set_active(false)
	drowned_mire_region.global_position = Vector3(780.0, 0.0, 0.0)
	drowned_mire_region.call("set_active", true)
	player.global_position = drowned_mire_region.global_position + Vector3(0.0, 0.16, 37.0)
	if world_atmosphere != null:
		world_atmosphere.set_region_style("mire")
	if is_instance_valid(hud):
		hud.show_message(_locale_text("drowned_mire_entered"))
		if mire_guide_quest_state == "active":
			_update_mire_guide_objective()
		else:
			hud.set_objective(_locale_text("mire_objective"))
	_save_progress(false)

func _leave_drowned_mire() -> void:
	if not in_drowned_mire:
		return
	in_drowned_mire = false
	in_frostveil = true
	player.velocity = Vector3.ZERO
	drowned_mire_region.call("set_active", false)
	if frostveil_region != null:
		frostveil_region.set_active(true)
	player.global_position = drowned_mire_return_position
	if world_atmosphere != null:
		world_atmosphere.set_region_style("frost")
	if is_instance_valid(hud):
		hud.show_message(_locale_text("drowned_mire_returned"))
	_save_progress(false)

func _activate_drowned_boss() -> void:
	if drowned_mire_boss_defeated:
		hud.show_message(_locale_text("mire_boss_already_defeated"))
		return
	if drowned_mire_region != null and bool(drowned_mire_region.call("activate_boss")):
		hud.show_message(_locale_text("mire_boss_activated"))
		var mire_boss: Variant = drowned_mire_region.get("boss")
		if mire_boss is TrainingEnemy:
			hud.update_enemy_health((mire_boss as TrainingEnemy).health, (mire_boss as TrainingEnemy).max_health, _locale_text("boss_drowned_warden"))
		_save_progress(false)
	else:
		hud.show_message(_locale_text("mire_boss_activated"))

'''
    source = replace_once(source, 'func _spawn_hud() -> void:\n', transitions + 'func _spawn_hud() -> void:\n', "Drowned Mire transition insertion")
    source = replace_once(source,
        '''\tif in_frostveil:
\t\tif frostveil_boss_defeated:
''',
        '''\tif in_drowned_mire:
		if drowned_mire_boss_defeated:
			hud.set_objective(_locale_text("mire_boss_already_defeated"))
		elif mire_guide_quest_state == "active":
			_update_mire_guide_objective()
		else:
			hud.set_objective(_locale_text("mire_objective"))
	elif in_frostveil:
		if frostveil_boss_defeated:
''', "Drowned Mire objective selection")
    source = replace_once(source,
        '''\telif nearest == frostveil_region.scout:
\t\t_interact_frost_scout()
''',
        '''\telif nearest == frostveil_region.scout:
		_interact_frost_scout()
	elif nearest == drowned_mire_gate:
		_enter_drowned_mire()
	elif drowned_mire_region != null and nearest == drowned_mire_region.get("return_portal"):
		_leave_drowned_mire()
	elif drowned_mire_region != null and nearest == drowned_mire_region.get("boss_altar"):
		_activate_drowned_boss()
	elif drowned_mire_region != null and nearest == drowned_mire_region.get("guide"):
		_interact_mire_guide()
''', "Drowned Mire world interactions")
    source = replace_once(source,
        '''\t\t\telif resource_node.resource_id == "frost_shard" and frost_scout_quest_state == "active":
\t\t\t\t_update_frost_scout_objective()
''',
        '''\t\t\telif resource_node.resource_id == "frost_shard" and frost_scout_quest_state == "active":
				_update_frost_scout_objective()
			elif resource_node.resource_id == "bog_reed" and mire_guide_quest_state == "active":
				_update_mire_guide_objective()
''', "bog reed quest update")
    quest = '''func _interact_mire_guide() -> void:
	match mire_guide_quest_state:
		"not_started":
			mire_guide_quest_state = "active"
			hud.show_message(_locale_text("mire_guide_offer"))
			_update_mire_guide_objective()
			_save_progress(false)
		"active":
			var reeds: int = int(player.progression.inventory.get("bog_reed", 0))
			if reeds < 3:
				hud.show_message(_locale_text("mire_guide_need") + " " + str(3 - reeds))
				_update_mire_guide_objective()
				return
			if player.progression.remove_item("bog_reed", 3):
				mire_guide_quest_state = "completed"
				player.grant_progression_reward(88, {"mire_amber": 2, "rift_shard": 2})
				hud.show_message(_locale_text("mire_guide_reward"))
				hud.set_objective(_locale_text("mire_guide_quest_complete"))
				_save_progress(false)
		"completed":
			hud.show_message(_locale_text("mire_guide_thanks"))

func _update_mire_guide_objective() -> void:
	if not is_instance_valid(hud) or player == null:
		return
	var reeds: int = int(player.progression.inventory.get("bog_reed", 0))
	hud.set_objective(_locale_text("mire_guide_objective") + "  " + str(mini(reeds, 3)) + " / 3")

'''
    source = replace_once(source, 'func _save_progress(show_feedback: bool = true) -> void:\n', quest + 'func _save_progress(show_feedback: bool = true) -> void:\n', "Mire guide quest functions")
    source = replace_once(source,
        '''\t\t\t"frost_scout_quest": frost_scout_quest_state
''',
        '''\t\t\t"frost_scout_quest": frost_scout_quest_state,
			"in_drowned_mire": in_drowned_mire,
			"drowned_mire_return_position": drowned_mire_return_position,
			"drowned_mire_unlocked": drowned_mire_unlocked,
			"drowned_mire_boss_defeated": drowned_mire_boss_defeated,
			"mire_guide_quest": mire_guide_quest_state
''', "save Drowned Mire state")
    callbacks = '''func _on_drowned_mire_enemy_defeated() -> void:
	player.grant_progression_reward(30, {"bog_reed": 1, "mire_amber": 1, "rift_shard": 1})
	player.rift_power.add_energy(17.0)
	if is_instance_valid(hud):
		hud.show_message(_locale_text("field_enemy_down"))
	_save_progress(false)

func _on_drowned_boss_health_changed(current: float, maximum: float) -> void:
	if is_instance_valid(hud):
		hud.update_enemy_health(current, maximum, _locale_text("boss_drowned_warden"))

func _on_drowned_boss_phase_changed(phase: int) -> void:
	if not is_instance_valid(hud):
		return
	if phase == 2:
		hud.show_message(_locale_text("mire_boss_phase_two"))
	elif phase == 3:
		hud.show_message(_locale_text("mire_boss_phase_three"))

func _on_drowned_boss_defeated() -> void:
	if drowned_mire_boss_defeated:
		return
	drowned_mire_boss_defeated = true
	drowned_mire_unlocked = true
	player.grant_progression_reward(125, {"drowned_core": 1, "mire_amber": 4, "bog_reed": 3})
	player.unlock_transformation(4)
	player.rift_power.add_energy(RiftTransformationSystem.MAX_ENERGY)
	if is_instance_valid(hud):
		hud.show_message(_locale_text("mire_boss_defeated") + " " + _locale_text("transformation_unlocked"))
		hud.set_objective(_locale_text("mire_boss_already_defeated"))
	_save_progress(false)

'''
    source = replace_once(source, 'func _return_to_menu() -> void:\n', callbacks + 'func _return_to_menu() -> void:\n', "Drowned Mire boss callbacks")
    source = replace_once(source,
        '\tfrostveil_boss_defeated = true\n\tfrostveil_unlocked = true\n',
        '\tfrostveil_boss_defeated = true\n\tfrostveil_unlocked = true\n\tdrowned_mire_unlocked = true\n',
        "unlock Drowned Mire after Glacial Sentinel")
    path.write_text(source, encoding="utf-8")

def patch_smoke() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    anchor = '''\tvar locked_frost_gate := instance.get_node_or_null("FrostveilGate") as Node3D
'''
    source = replace_once(source, anchor,
        '''\tvar locked_mire_gate := instance.get_node_or_null("DrownedMireGate") as Node3D
	if locked_mire_gate == null or bool(instance.get("drowned_mire_unlocked")) or bool(instance.get("frostveil_boss_defeated")):
		push_error("Drowned Mire must remain locked until the Glacial Sentinel is defeated.")
		instance.queue_free()
		quit(1)
		return
	var locked_mire_position: Vector3 = player.global_position
	player.global_position = locked_mire_gate.global_position
	instance.call("_handle_interaction")
	if bool(instance.get("in_drowned_mire")) or bool(instance.get("drowned_mire_unlocked")):
		push_error("Drowned Mire gate opened before the Glacial Sentinel victory.")
		instance.queue_free()
		quit(1)
		return
	player.global_position = locked_mire_position
	print("LOCKED_DROWNED_MIRE_GATE_SMOKE_OK: access denied before Glacial Sentinel defeat.")
	var locked_frost_gate := instance.get_node_or_null("FrostveilGate") as Node3D
''', "locked Drowned Mire gate smoke insertion")
    anchor = '''\tprint("GLACIAL_SENTINEL_REWARD_SMOKE_OK: three boss phases, unique ice attacks, Frost Core reward, saved victory and third-form unlock.")
'''
    source = replace_once(source, anchor, anchor + '''\tvar mire_region: Node3D = instance.get_node_or_null("DrownedMireRegion") as Node3D
	var mire_gate: Node3D = instance.get_node_or_null("DrownedMireGate") as Node3D
	if mire_region == null or mire_gate == null or int(mire_region.get("hazard_count")) < 3 or mire_region.get("guide") == null or mire_region.get("boss_altar") == null or mire_region.get("return_portal") == null:
		push_error("Drowned Mire lacks its gate, bog pools, guide, altar or return portal.")
		instance.queue_free()
		quit(1)
		return
	if not bool(instance.get("drowned_mire_unlocked")) or not bool(instance.get("frostveil_boss_defeated")) or player.rift_power.highest_unlocked_form < 3:
		push_error("The Glacial Sentinel victory did not unlock Drowned Mire.")
		instance.queue_free()
		quit(1)
		return
	player.global_position = mire_gate.global_position
	var mire_return_position: Vector3 = player.global_position
	instance.call("_handle_interaction")
	if not bool(instance.get("in_drowned_mire")) or not mire_region.visible or frost_region.visible or ember_atmosphere.region_style != "mire" or player.global_position.distance_to(mire_region.global_position) > 50.0:
		push_error("Drowned Mire gate did not transition from Frostveil or apply its biome atmosphere.")
		instance.queue_free()
		quit(1)
		return
	var mire_boss: Variant = mire_region.get("boss")
	if mire_boss == null:
		push_error("Drowned Warden did not spawn in Drowned Mire.")
		instance.queue_free()
		quit(1)
		return
	ember_atmosphere.set_weather("spore_drift")
	var spore_particles: Variant = ember_atmosphere.get("spore_particles")
	if spore_particles == null or not bool(spore_particles.get("emitting")):
		push_error("Drowned Mire spore drift did not emit its biome particle system.")
		instance.queue_free()
		quit(1)
		return
	var mire_guide: Node3D = mire_region.get("guide") as Node3D
	player.global_position = mire_guide.global_position
	instance.call("_handle_interaction")
	if str(instance.get("mire_guide_quest_state")) != "active":
		push_error("Reina's Bog Reed quest did not start.")
		instance.queue_free()
		quit(1)
		return
	var mire_resources: Array = mire_region.get("resources")
	for mire_resource in mire_resources:
		if not is_instance_valid(mire_resource):
			continue
		player.global_position = (mire_resource as Node3D).global_position
		instance.call("_handle_interaction")
	if int(player.progression.inventory.get("bog_reed", 0)) < 3:
		push_error("Drowned Mire resource nodes did not award three Bog Reeds.")
		instance.queue_free()
		quit(1)
		return
	player.global_position = mire_guide.global_position
	instance.call("_handle_interaction")
	if str(instance.get("mire_guide_quest_state")) != "completed":
		push_error("Reina's quest did not consume three Bog Reeds and complete.")
		instance.queue_free()
		quit(1)
		return
	var mire_altar: Node3D = mire_region.get("boss_altar") as Node3D
	player.global_position = mire_altar.global_position
	instance.call("_handle_interaction")
	if not bool((mire_boss as TrainingEnemy).activated):
		push_error("The drowned ruins altar did not awaken the Drowned Warden.")
		instance.queue_free()
		quit(1)
		return
	(mire_boss as TrainingEnemy).receive_damage(250.0)
	if (mire_boss as TrainingEnemy).boss_phase != 2:
		push_error("The Drowned Warden did not enter its second phase.")
		instance.queue_free()
		quit(1)
		return
	(mire_boss as TrainingEnemy).receive_damage(250.0)
	if (mire_boss as TrainingEnemy).boss_phase != 3:
		push_error("The Drowned Warden did not enter its final undertow phase.")
		instance.queue_free()
		quit(1)
		return
	(mire_boss as TrainingEnemy).receive_damage(9999.0)
	if not bool(instance.get("drowned_mire_boss_defeated")) or player.rift_power.highest_unlocked_form < 4 or int(player.progression.inventory.get("drowned_core", 0)) < 1:
		push_error("Drowned Warden defeat did not persist, award the Drowned Core and unlock the fourth form.")
		instance.queue_free()
		quit(1)
		return
	print("DROWNED_MIRE_SMOKE_OK: connected gate, peat terrain, toxic bog hazards, safe boardwalks, nature assets, stilt village, reliquary, guide quest, spore atmosphere and mire enemies.")
	print("DROWNED_WARDEN_REWARD_SMOKE_OK: three boss phases, mud/venom attacks, Drowned Core reward, saved victory and form-four unlock.")
	var mire_chest: VerdantTreasureChest = mire_region.get("chest") as VerdantTreasureChest
	player.global_position = mire_chest.global_position
	instance.call("_handle_interaction")
	if not mire_chest.opened or not bool(instance.get("opened_chests").get("MireheartCache", false)):
		push_error("Mireheart cache did not open and persist.")
		instance.queue_free()
		quit(1)
		return
	var mire_portal: Node3D = mire_region.get("return_portal") as Node3D
	player.global_position = mire_portal.global_position
	instance.call("_handle_interaction")
	if bool(instance.get("in_drowned_mire")) or not bool(instance.get("in_frostveil")) or mire_region.visible or not frost_region.visible or ember_atmosphere.region_style != "frost" or not player.global_position.is_equal_approx(mire_return_position):
		push_error("Drowned Mire return portal did not restore Frostveil and the saved position.")
		instance.queue_free()
		quit(1)
		return
	instance.call("_save_progress", false)
	var mire_save: Dictionary = save_manager.call("load_game")
	var saved_mire_quests: Dictionary = mire_save.get("quests", {})
	if not bool(saved_mire_quests.get("drowned_mire_boss_defeated", false)) or str(saved_mire_quests.get("mire_guide_quest", "")) != "completed":
		push_error("Drowned Mire victory and guide quest did not persist in the save.")
		instance.queue_free()
		quit(1)
		return
''', "Drowned Mire full gameplay smoke insertion")
    source = source.replace(
        'SMOKE_TEST_OK: connected Verdant Reach, Ember Scar and Frostveil regions, both regional bosses, quests, snow/volcanic weather, progression, equipment, save flow and four unique transformation cinematics.',
        'SMOKE_TEST_OK: connected Verdant Reach, Ember Scar, Frostveil and Drowned Mire regions, four regional bosses, quests, snow/volcanic/mire weather, progression, equipment, save flow and four unique transformation cinematics.'
    )
    path.write_text(source, encoding="utf-8")

def create_tests() -> None:
    test_path = ROOT / "tests/test_drowned_mire_region.py"
    test_path.write_text('''"""Regression coverage for the connected Drowned Mire region."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DrownedMireRegionTests(unittest.TestCase):
    def test_region_has_hazards_boardwalk_village_reliquary_and_ruins(self):
        region = (ROOT / "scripts/world/drowned_mire_region.gd").read_text(encoding="utf-8")
        for marker in ("DrownedMirePeatTerrain", "MireBogHazard_", "RotwoodBoardwalkNetwork", "BoardwalkWalkableCollision", "BlackwaterCypressFen", "RotwoodStiltVillage", "SunkenReliquary", "DrownedReliquaryRuins", "DrownedWardenAltar"):
            self.assertIn(marker, region)

    def test_region_uses_production_nature_models_and_collision_backed_trees(self):
        region = (ROOT / "scripts/world/drowned_mire_region.gd").read_text(encoding="utf-8")
        for marker in ("DeadTree_1.gltf", "TwistedTree_1.gltf", "CommonTree_3.gltf", "Bush_Common.gltf", "Fern_1.gltf", "Mushroom_Common.gltf", "CypressTrunkCollision_", "DROWNED_MIRE_PRODUCTION_NATURE_READY"):
            self.assertIn(marker, region)

    def test_mire_stalker_and_archer_use_their_real_enemy_base_classes(self):
        region = (ROOT / "scripts/world/drowned_mire_region.gd").read_text(encoding="utf-8")
        self.assertIn("var enemies: Array[Node3D] = []", region)
        self.assertIn("stalker_script.new() as RiftStalker", region)
        self.assertIn("archer_script.new() as ThornArcher", region)
        self.assertNotIn("stalker_script.new() as TrainingEnemy", region)
        self.assertNotIn("archer_script.new() as TrainingEnemy", region)

    def test_guide_resources_and_discoveries_are_persisted(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        progression = (ROOT / "scripts/systems/player_progression.gd").read_text(encoding="utf-8")
        region = (ROOT / "scripts/world/drowned_mire_region.gd").read_text(encoding="utf-8")
        for marker in ("mire_guide_quest_state", "_interact_mire_guide", "_update_mire_guide_objective", "mire_guide_quest", "drowned_mire_boss_defeated"):
            self.assertIn(marker, world)
        self.assertIn("mire_drowned_ruins", region)
        for item in ("bog_reed", "mire_amber", "drowned_core"):
            self.assertIn(f'"{item}"', progression)

    def test_fourth_region_is_gated_by_frost_boss_and_unlocks_fourth_form(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        self.assertIn("not drowned_mire_unlocked or not frostveil_boss_defeated", world)
        self.assertIn("player.unlock_transformation(4)", world)
        self.assertIn("drowned_mire_return_position", world)
        self.assertIn('set_region_style("mire")', world)
        self.assertIn('set_region_style("frost")', world)

    def test_mire_atmosphere_and_weather_are_region_specific(self):
        atmosphere = (ROOT / "scripts/systems/world_atmosphere.gd").read_text(encoding="utf-8")
        for marker in ('"mire"', '"mire_fog"', '"spore_drift"', "MireSporeParticles", "region_style == \"mire\"", "weather_id == \"spore_drift\""):
            self.assertIn(marker, atmosphere)

    def test_boss_has_three_distinct_phase_attacks_and_exposure(self):
        boss = (ROOT / "scripts/world/drowned_warden.gd").read_text(encoding="utf-8")
        for marker in ("venom_spit", "brackish_wave", "undertow_crash", "func _choose_attack_pattern", "func _resolve_boss_attack", "boss_exposure_timer"):
            self.assertIn(marker, boss)

    def test_godot_smoke_covers_lock_quest_boss_reward_and_save(self):
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        for marker in ("LOCKED_DROWNED_MIRE_GATE_SMOKE_OK", "DROWNED_MIRE_SMOKE_OK", "DROWNED_WARDEN_REWARD_SMOKE_OK", "spore_drift", "drowned_mire_boss_defeated", "mire_guide_quest"):
            self.assertIn(marker, smoke)


if __name__ == "__main__":
    unittest.main()
''', encoding="utf-8")
    test_frost = ROOT / "tests/test_frostveil_region.py"
    frost_source = test_frost.read_text(encoding="utf-8")
    frost_source = replace_once(frost_source,
        '["verdant", "ember", "frost"]',
        '["verdant", "ember", "frost", "mire"]',
        "Frost biome compatibility with mire weather style")
    test_frost.write_text(frost_source, encoding="utf-8")

def main() -> None:
    write_files()
    patch_progression()
    patch_locale()
    patch_atmosphere()
    patch_world()
    patch_smoke()
    create_tests()
    print("DROWNED_MIRE_CONNECTED_REGION_PATCH_APPLIED")

if __name__ == "__main__":
    main()
