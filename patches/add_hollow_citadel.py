#!/usr/bin/env python3
"""Add Hollow Citadel, the fifth region and final story encounter."""
from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FILES: dict[str, str] = {}

FILES["scripts/world/citadel_guard.gd"] = r'''class_name CitadelGuard
extends TrainingEnemy

func _ready() -> void:
	max_health = 245.0
	move_speed = 2.35
	super._ready()

func _build_character() -> void:
	super._build_character()
	var obsidian: StandardMaterial3D = StandardMaterial3D.new()
	obsidian.albedo_color = Color(0.055, 0.055, 0.095)
	obsidian.metallic = 0.72
	obsidian.roughness = 0.34
	var rune: StandardMaterial3D = StandardMaterial3D.new()
	rune.albedo_color = Color(0.62, 0.18, 0.88)
	rune.emission_enabled = true
	rune.emission = Color(0.43, 0.06, 0.82)
	rune.emission_energy_multiplier = 2.8
	for child: Node in get_children():
		var mesh_part: MeshInstance3D = child as MeshInstance3D
		if mesh_part == null:
			continue
		if mesh_part == visual_head or mesh_part == weakpoint_core:
			mesh_part.material_override = rune
		else:
			mesh_part.material_override = obsidian
	var shoulder_spike: MeshInstance3D = MeshInstance3D.new()
	shoulder_spike.name = "CitadelGuardShoulderSpine"
	var spike_mesh: PrismMesh = PrismMesh.new()
	spike_mesh.size = Vector3(0.34, 0.9, 0.28)
	shoulder_spike.mesh = spike_mesh
	shoulder_spike.position = Vector3(0.48, 1.52, 0.02)
	shoulder_spike.rotation.z = -0.32
	shoulder_spike.material_override = rune
	add_child(shoulder_spike)
'''

FILES["scripts/world/rift_lancer.gd"] = r'''class_name RiftLancer
extends RiftStalker

func _build_character() -> void:
	super._build_character()
	var void_armor: StandardMaterial3D = StandardMaterial3D.new()
	void_armor.albedo_color = Color(0.075, 0.055, 0.12)
	void_armor.metallic = 0.62
	void_armor.roughness = 0.36
	var rift_edge: StandardMaterial3D = StandardMaterial3D.new()
	rift_edge.albedo_color = Color(0.76, 0.26, 0.98)
	rift_edge.emission_enabled = true
	rift_edge.emission = Color(0.48, 0.08, 0.95)
	rift_edge.emission_energy_multiplier = 3.0
	var previous_eye_material: StandardMaterial3D = eye_material
	for child: Node in get_children():
		var mesh_part: MeshInstance3D = child as MeshInstance3D
		if mesh_part == null:
			continue
		mesh_part.material_override = rift_edge if mesh_part.material_override == previous_eye_material else void_armor
	eye_material = rift_edge
	var lance: MeshInstance3D = MeshInstance3D.new()
	lance.name = "RiftLancerSpear"
	var lance_mesh: CylinderMesh = CylinderMesh.new()
	lance_mesh.top_radius = 0.018
	lance_mesh.bottom_radius = 0.11
	lance_mesh.height = 2.9
	lance.mesh = lance_mesh
	lance.position = Vector3(0.52, 1.18, -0.12)
	lance.rotation.z = -0.28
	lance.material_override = rift_edge
	add_child(lance)
'''

FILES["scripts/world/rift_sovereign.gd"] = r'''class_name RiftSovereign
extends TrainingEnemy

func _ready() -> void:
	max_health = 1250.0
	move_speed = 1.72
	super._ready()

func _build_character() -> void:
	super._build_character()
	var sovereign_plate: StandardMaterial3D = StandardMaterial3D.new()
	sovereign_plate.albedo_color = Color(0.035, 0.025, 0.075)
	sovereign_plate.metallic = 0.82
	sovereign_plate.roughness = 0.25
	var sovereign_glow: StandardMaterial3D = StandardMaterial3D.new()
	sovereign_glow.albedo_color = Color(0.69, 0.28, 1.0)
	sovereign_glow.emission_enabled = true
	sovereign_glow.emission = Color(0.43, 0.06, 0.96)
	sovereign_glow.emission_energy_multiplier = 3.8
	for child: Node in get_children():
		var part: MeshInstance3D = child as MeshInstance3D
		if part == null or part == weakpoint_core or part == attack_telegraph:
			continue
		part.material_override = sovereign_plate
	if visual_head != null:
		visual_head.material_override = sovereign_glow
	if weakpoint_material != null:
		weakpoint_material.albedo_color = Color(0.72, 0.28, 1.0)
		weakpoint_material.emission = Color(0.48, 0.08, 1.0)
		weakpoint_material.emission_energy_multiplier = 2.4
	for side: float in [-1.0, 1.0]:
		var crown: MeshInstance3D = MeshInstance3D.new()
		crown.name = "SovereignVoidCrown_%s" % str(side)
		var crown_mesh: PrismMesh = PrismMesh.new()
		crown_mesh.size = Vector3(0.42, 1.65, 0.26)
		crown.mesh = crown_mesh
		crown.position = Vector3(side * 0.52, 2.45, 0.02)
		crown.rotation.z = side * -0.27
		crown.material_override = sovereign_glow
		add_child(crown)
	var mantle: MeshInstance3D = MeshInstance3D.new()
	mantle.name = "SovereignMantleCore"
	var mantle_mesh: BoxMesh = BoxMesh.new()
	mantle_mesh.size = Vector3(1.05, 1.18, 0.16)
	mantle.mesh = mantle_mesh
	mantle.position = Vector3(0.0, 1.45, 0.42)
	mantle.material_override = sovereign_plate
	add_child(mantle)
	var chest_rune: MeshInstance3D = MeshInstance3D.new()
	chest_rune.name = "SovereignHeartRune"
	var rune_mesh: PrismMesh = PrismMesh.new()
	rune_mesh.size = Vector3(0.46, 0.82, 0.22)
	chest_rune.mesh = rune_mesh
	chest_rune.position = Vector3(0.0, 1.25, -0.54)
	chest_rune.material_override = sovereign_glow
	add_child(chest_rune)

func _choose_attack_pattern(distance: float) -> String:
	if boss_phase == 1:
		return "rift_cleave" if distance <= 5.2 else "void_lances"
	if boss_phase == 2:
		return "singularity" if attack_sequence % 2 == 0 else "void_lances"
	return "singularity" if attack_sequence % 2 == 0 else "rift_cleave"

func _begin_boss_attack(pattern: String) -> void:
	current_attack = pattern
	var warning_color: Color = Color(0.66, 0.26, 1.0)
	var windup: float = 0.92
	var radius: float = 5.8
	var damage: float = 23.0
	if pattern == "rift_cleave":
		windup = 0.88 if boss_phase == 1 else 0.68
		radius = 5.8
		damage = 24.0 + float(boss_phase - 1) * 4.0
		var arc: BoxMesh = BoxMesh.new()
		arc.size = Vector3(5.0, 0.10, 5.2)
		attack_telegraph.mesh = arc
		attack_telegraph.position = Vector3(0.0, 0.085, -2.7)
		attack_telegraph.rotation = Vector3.ZERO
		warning_color = Color(0.84, 0.32, 1.0)
	elif pattern == "void_lances":
		windup = 1.02 if boss_phase == 1 else 0.78
		radius = 11.5
		damage = 22.0 + float(boss_phase - 1) * 3.5
		var lane: BoxMesh = BoxMesh.new()
		lane.size = Vector3(2.5, 0.085, 11.0)
		attack_telegraph.mesh = lane
		attack_telegraph.position = Vector3(0.0, 0.085, -5.4)
		attack_telegraph.rotation = Vector3.ZERO
		warning_color = Color(0.50, 0.25, 1.0)
	else:
		current_attack = "singularity"
		windup = 1.20 if boss_phase == 2 else 1.05
		radius = 8.2
		damage = 31.0 if boss_phase == 2 else 36.0
		var ring: TorusMesh = TorusMesh.new()
		ring.inner_radius = 0.72
		ring.outer_radius = 0.98
		ring.rings = 10
		ring.ring_segments = 40
		attack_telegraph.mesh = ring
		attack_telegraph.position = Vector3(0.0, 0.085, 0.0)
		attack_telegraph.rotation = Vector3.ZERO
		warning_color = Color(0.92, 0.42, 1.0)
	current_attack_radius = radius
	current_attack_damage = damage
	attack_windup = windup
	attack_telegraph.scale = Vector3.ONE * (radius / 1.8)
	attack_telegraph.visible = true
	var warning: StandardMaterial3D = attack_telegraph.material_override as StandardMaterial3D
	if warning != null:
		warning.albedo_color = warning_color
		warning.emission = warning_color
		warning.emission_energy_multiplier = 3.8
	if weakpoint_material != null:
		weakpoint_material.emission_energy_multiplier = 0.24

func _resolve_boss_attack() -> void:
	attack_telegraph.visible = false
	var hit: bool = false
	if is_instance_valid(target):
		var offset: Vector3 = target.global_position - global_position
		var distance: float = offset.length()
		var horizontal: Vector3 = offset
		horizontal.y = 0.0
		var forward: Vector3 = Vector3(sin(rotation.y), 0.0, cos(rotation.y))
		var in_attack: bool = distance <= current_attack_radius
		if current_attack == "rift_cleave":
			in_attack = horizontal.length() <= 5.8 and horizontal.length() > 0.1
			in_attack = in_attack and forward.dot(horizontal.normalized()) >= 0.16
		elif current_attack == "void_lances":
			in_attack = horizontal.length() <= 11.5 and horizontal.length() > 0.1
			in_attack = in_attack and forward.dot(horizontal.normalized()) >= 0.72
		if in_attack and target.has_method("receive_damage"):
			target.call("receive_damage", current_attack_damage, global_position)
			hit = true
	attack_cooldown = 1.72 if boss_phase == 1 else (1.38 if boss_phase == 2 else 1.12)
	boss_exposure_timer = 1.60 if not hit else 0.95
	attack_sequence += 1
	current_attack = ""
	_refresh_weakpoint_visual()

func _refresh_weakpoint_visual() -> void:
	if weakpoint_material == null:
		return
	if boss_exposure_timer > 0.0:
		weakpoint_material.albedo_color = Color(0.92, 0.78, 1.0)
		weakpoint_material.emission = Color(0.78, 0.40, 1.0)
		weakpoint_material.emission_energy_multiplier = 4.8
	elif boss_phase == 3:
		weakpoint_material.albedo_color = Color(0.72, 0.30, 1.0)
		weakpoint_material.emission = Color(0.58, 0.12, 1.0)
		weakpoint_material.emission_energy_multiplier = 3.8
	elif boss_phase == 2:
		weakpoint_material.albedo_color = Color(0.56, 0.23, 0.91)
		weakpoint_material.emission = Color(0.44, 0.09, 0.88)
		weakpoint_material.emission_energy_multiplier = 2.8
	else:
		weakpoint_material.albedo_color = Color(0.40, 0.16, 0.75)
		weakpoint_material.emission = Color(0.34, 0.06, 0.72)
		weakpoint_material.emission_energy_multiplier = 1.8

func receive_damage(amount: float) -> void:
	if health <= 0.0 or amount <= 0.0:
		return
	var vulnerability: float = 1.72 if boss_exposure_timer > 0.0 else 1.0
	var applied: float = amount * vulnerability
	RiftCombatFX.spawn_impact(get_parent(), global_position + Vector3(0.0, 1.3, 0.0), Color(0.72, 0.30, 1.0), clampf(applied / 30.0, 0.7, 1.9))
	health = maxf(0.0, health - applied)
	if amount >= 28.0:
		stagger_time = 0.52
		_cancel_boss_attack()
	health_changed.emit(health, max_health)
	_update_boss_phase()
	if health <= 0.0:
		RiftCombatFX.spawn_defeat(get_parent(), global_position + Vector3(0.0, 1.0, 0.0), Color(0.74, 0.30, 1.0))
		attack_telegraph.visible = false
		defeated.emit()
		queue_free()
'''

FILES["scripts/world/hollow_citadel_region.gd"] = r'''class_name HollowCitadelRegion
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
var seals: Array[VerdantDiscovery] = []
var resources: Array[VerdantResourceNode] = []
var discoveries: Dictionary = {}
var chest_opened: bool = false
var boss_is_defeated: bool = false
var secret_chamber_count: int = 2
var floating_island_count: int = 3
var built: bool = false

func _locale_text(key: String) -> String:
	var locale_node: Node = get_node_or_null("/root/GameLocale")
	return str(locale_node.call("t", key)) if locale_node != null else key

func _box_piece(parent: Node3D, node_name: String, at: Vector3, size: Vector3, material: Material, collision: bool = true) -> MeshInstance3D:
	var mesh_node: MeshInstance3D = MeshInstance3D.new()
	mesh_node.name = node_name
	var box_mesh: BoxMesh = BoxMesh.new()
	box_mesh.size = size
	mesh_node.mesh = box_mesh
	mesh_node.position = at
	mesh_node.material_override = material
	mesh_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mesh_node)
	if collision:
		var body: StaticBody3D = StaticBody3D.new()
		body.name = node_name + "_CollisionBody"
		body.position = at
		var shape_node: CollisionShape3D = CollisionShape3D.new()
		var box_shape: BoxShape3D = BoxShape3D.new()
		box_shape.size = size
		shape_node.shape = box_shape
		body.add_child(shape_node)
		parent.add_child(body)
	return mesh_node

func _cylinder_piece(parent: Node3D, node_name: String, at: Vector3, radius: float, height: float, material: Material, collision: bool = true) -> MeshInstance3D:
	var mesh_node: MeshInstance3D = MeshInstance3D.new()
	mesh_node.name = node_name
	var cylinder_mesh: CylinderMesh = CylinderMesh.new()
	cylinder_mesh.top_radius = radius * 0.82
	cylinder_mesh.bottom_radius = radius
	cylinder_mesh.height = height
	cylinder_mesh.radial_segments = 10
	mesh_node.mesh = cylinder_mesh
	mesh_node.position = at
	mesh_node.material_override = material
	mesh_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mesh_node)
	if collision:
		var body: StaticBody3D = StaticBody3D.new()
		body.name = node_name + "_CollisionBody"
		body.position = at
		var shape_node: CollisionShape3D = CollisionShape3D.new()
		var cylinder_shape: CylinderShape3D = CylinderShape3D.new()
		cylinder_shape.radius = radius
		cylinder_shape.height = height
		shape_node.shape = cylinder_shape
		body.add_child(shape_node)
		parent.add_child(body)
	return mesh_node

func _add_stair(parent: Node3D, name_value: String, at: Vector3, size: Vector3, material: Material) -> void:
	_box_piece(parent, name_value, at, size, material, true)

func build(target: Node3D, defeated: bool, cache_opened: bool, saved_discoveries: Dictionary, saved_resources: Dictionary) -> void:
	if built:
		return
	built = true
	player_target = target
	boss_is_defeated = defeated
	chest_opened = cache_opened
	discoveries = saved_discoveries.duplicate(true)
	_build_void_ground()
	_build_citadel_causeway()
	_build_floating_isles()
	_build_fortress()
	_spawn_final_altar()
	_build_secret_chambers()
	_build_rift_obelisks()
	_spawn_guide()
	_spawn_return_portal()
	_spawn_seals()
	_spawn_resources(saved_resources)
	_spawn_cache()
	_spawn_enemies()
	if not boss_is_defeated:
		_spawn_boss()
	_spawn_void_shards()

func set_active(value: bool) -> void:
	visible = value
	process_mode = Node.PROCESS_MODE_INHERIT if value else Node.PROCESS_MODE_DISABLED
	set_process(value)
	set_physics_process(value)
	if value:
		for enemy: Node3D in enemies:
			if not is_instance_valid(enemy):
				continue
			if enemy is TrainingEnemy:
				(enemy as TrainingEnemy).activated = true
			elif enemy.has_method("activate_against"):
				enemy.call("activate_against", player_target)

func activate_boss() -> bool:
	if boss_is_defeated or not is_instance_valid(boss) or boss.activated:
		return false
	boss.activated = true
	return true

func _build_void_ground() -> void:
	var ground: MeshInstance3D = MeshInstance3D.new()
	ground.name = "HollowCitadelRiftstoneGround"
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2(132.0, 132.0)
	plane.subdivide_width = 3
	plane.subdivide_depth = 3
	ground.mesh = plane
	var stone: StandardMaterial3D = StandardMaterial3D.new()
	stone.albedo_color = Color(0.035, 0.032, 0.065)
	stone.metallic = 0.32
	stone.roughness = 0.84
	ground.material_override = stone
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ground)
	var body: StaticBody3D = StaticBody3D.new()
	body.name = "HollowCitadelGroundCollision"
	var collision: CollisionShape3D = CollisionShape3D.new()
	var shape: BoxShape3D = BoxShape3D.new()
	shape.size = Vector3(132.0, 0.75, 132.0)
	collision.shape = shape
	collision.position.y = -0.38
	body.add_child(collision)
	add_child(body)
	for index: int in range(13):
		var crack: MeshInstance3D = MeshInstance3D.new()
		crack.name = "VoidGroundCrack_%02d" % index
		var crack_mesh: BoxMesh = BoxMesh.new()
		crack_mesh.size = Vector3(0.35 + float(index % 3) * 0.16, 0.035, 8.0 + float(index % 4) * 2.2)
		crack.mesh = crack_mesh
		crack.position = Vector3(-48.0 + float(index % 5) * 23.0, 0.026, -44.0 + float(index / 5) * 42.0)
		crack.rotation.y = deg_to_rad(float(index * 19 % 65) - 30.0)
		var glow: StandardMaterial3D = StandardMaterial3D.new()
		glow.albedo_color = Color(0.25, 0.07, 0.36)
		glow.emission_enabled = true
		glow.emission = Color(0.40, 0.08, 0.75)
		glow.emission_energy_multiplier = 0.8
		crack.material_override = glow
		crack.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(crack)

func _build_citadel_causeway() -> void:
	var path: Node3D = Node3D.new()
	path.name = "RiftstoneProcessionalCauseway"
	add_child(path)
	var path_material: StandardMaterial3D = StandardMaterial3D.new()
	path_material.albedo_color = Color(0.11, 0.09, 0.15)
	path_material.metallic = 0.48
	path_material.roughness = 0.56
	var rune_material: StandardMaterial3D = StandardMaterial3D.new()
	rune_material.albedo_color = Color(0.52, 0.18, 0.78)
	rune_material.emission_enabled = true
	rune_material.emission = Color(0.36, 0.05, 0.82)
	rune_material.emission_energy_multiplier = 1.9
	_box_piece(path, "CitadelEntryBridgeDeck", Vector3(0.0, 0.22, 18.0), Vector3(10.0, 0.55, 34.0), path_material, true)
	for side: float in [-1.0, 1.0]:
		for index: int in range(7):
			_cylinder_piece(path, "CausewayRunePillar_%s_%02d" % [str(side), index], Vector3(side * 5.1, 1.2, 32.0 - float(index) * 5.4), 0.42, 2.4, path_material, true)
			var rune: MeshInstance3D = MeshInstance3D.new()
			var rune_mesh: BoxMesh = BoxMesh.new()
			rune_mesh.size = Vector3(0.15, 0.68, 0.15)
			rune.mesh = rune_mesh
			rune.position = Vector3(side * 5.1, 1.25, 32.0 - float(index) * 5.4)
			rune.material_override = rune_material
			rune.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			path.add_child(rune)

func _build_floating_isles() -> void:
	var isles: Node3D = Node3D.new()
	isles.name = "FloatingRiftRuins"
	add_child(isles)
	var basalt: StandardMaterial3D = StandardMaterial3D.new()
	basalt.albedo_color = Color(0.075, 0.065, 0.12)
	basalt.metallic = 0.48
	basalt.roughness = 0.55
	var edge: StandardMaterial3D = StandardMaterial3D.new()
	edge.albedo_color = Color(0.38, 0.12, 0.58)
	edge.emission_enabled = true
	edge.emission = Color(0.32, 0.06, 0.70)
	edge.emission_energy_multiplier = 1.6
	var centers: Array[Vector3] = [Vector3(-34.0, 4.2, -5.0), Vector3(34.0, 4.2, -5.0), Vector3(0.0, 4.5, -57.0)]
	for index: int in range(centers.size()):
		var center: Vector3 = centers[index]
		_cylinder_piece(isles, "FloatingRiftIsland_%02d" % index, center, 8.0, 1.45, basalt, true)
		_cylinder_piece(isles, "FloatingIslandRiftBand_%02d" % index, center + Vector3(0.0, -0.1, 0.0), 8.25, 0.24, edge, false)
		var underside: MeshInstance3D = MeshInstance3D.new()
		var underside_mesh: PrismMesh = PrismMesh.new()
		underside_mesh.size = Vector3(9.8, 4.2, 9.8)
		underside.mesh = underside_mesh
		underside.position = center + Vector3(0.0, -2.35, 0.0)
		underside.rotation.y = deg_to_rad(float(index * 27))
		underside.material_override = basalt
		underside.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		isles.add_child(underside)
	# Broad, collision-backed steps make all three floating ruins reachable on mobile controls.
	for index: int in range(7):
		var rise: float = 0.42 + float(index) * 0.57
		_add_stair(isles, "WestFloatingStair_%02d" % index, Vector3(-14.0 - float(index) * 2.45, rise, -5.0), Vector3(4.6, 0.58, 7.0), basalt)
		_add_stair(isles, "EastFloatingStair_%02d" % index, Vector3(14.0 + float(index) * 2.45, rise, -5.0), Vector3(4.6, 0.58, 7.0), basalt)
		_add_stair(isles, "NorthFloatingStair_%02d" % index, Vector3(0.0, rise, -34.0 - float(index) * 2.65), Vector3(7.0, 0.58, 4.6), basalt)
	for side: float in [-1.0, 1.0]:
		_cylinder_piece(isles, "FloatingIslandCrown_%s" % str(side), Vector3(side * 34.0, 5.3, -5.0), 1.2, 2.1, edge, false)

func _build_fortress() -> void:
	var fortress: Node3D = Node3D.new()
	fortress.name = "HollowCitadelFortress"
	add_child(fortress)
	var obsidian: StandardMaterial3D = StandardMaterial3D.new()
	obsidian.albedo_color = Color(0.065, 0.055, 0.092)
	obsidian.metallic = 0.58
	obsidian.roughness = 0.48
	var trim: StandardMaterial3D = StandardMaterial3D.new()
	trim.albedo_color = Color(0.24, 0.12, 0.35)
	trim.metallic = 0.72
	trim.roughness = 0.32
	var rift: StandardMaterial3D = StandardMaterial3D.new()
	rift.albedo_color = Color(0.54, 0.20, 0.82)
	rift.emission_enabled = true
	rift.emission = Color(0.38, 0.07, 0.88)
	rift.emission_energy_multiplier = 2.4
	# A large, traversable outer keep with open entry arches and four collision-backed towers.
	_box_piece(fortress, "CitadelWestCurtainWall", Vector3(-26.0, 6.5, -20.0), Vector3(2.2, 13.0, 48.0), obsidian, true)
	_box_piece(fortress, "CitadelEastCurtainWall", Vector3(26.0, 6.5, -20.0), Vector3(2.2, 13.0, 48.0), obsidian, true)
	_box_piece(fortress, "CitadelNorthCurtainWall", Vector3(0.0, 6.5, -44.0), Vector3(54.0, 13.0, 2.2), obsidian, true)
	_box_piece(fortress, "CitadelSouthCurtainWall", Vector3(0.0, 6.5, 4.0), Vector3(54.0, 13.0, 2.2), obsidian, true)
	for side_x: float in [-1.0, 1.0]:
		for side_z: float in [-1.0, 1.0]:
			var tower_at: Vector3 = Vector3(side_x * 25.0, 9.0, -20.0 + side_z * 23.0)
			_cylinder_piece(fortress, "CitadelCornerTower_%s_%s" % [str(side_x), str(side_z)], tower_at, 3.4, 18.0, trim, true)
			_cylinder_piece(fortress, "CitadelTowerCrown_%s_%s" % [str(side_x), str(side_z)], tower_at + Vector3(0.0, 9.2, 0.0), 3.75, 0.38, rift, false)
	# Raised inner keep and central hall.
	_box_piece(fortress, "CitadelMainHallFloor", Vector3(0.0, 0.28, -23.0), Vector3(40.0, 0.55, 34.0), obsidian, true)
	_box_piece(fortress, "CitadelMainHallWestWall", Vector3(-20.0, 5.8, -23.0), Vector3(1.5, 11.0, 34.0), trim, true)
	_box_piece(fortress, "CitadelMainHallEastWall", Vector3(20.0, 5.8, -23.0), Vector3(1.5, 11.0, 34.0), trim, true)
	_box_piece(fortress, "CitadelMainHallNorthWall", Vector3(0.0, 5.8, -40.0), Vector3(40.0, 11.0, 1.5), trim, true)
	_box_piece(fortress, "CitadelMainHallSouthWallLeft", Vector3(-13.0, 5.8, -6.0), Vector3(14.0, 11.0, 1.5), trim, true)
	_box_piece(fortress, "CitadelMainHallSouthWallRight", Vector3(13.0, 5.8, -6.0), Vector3(14.0, 11.0, 1.5), trim, true)
	_box_piece(fortress, "CitadelMainHallLintel", Vector3(0.0, 10.8, -6.0), Vector3(12.0, 1.3, 1.7), rift, true)
	_box_piece(fortress, "CitadelInnerSanctumFloor", Vector3(0.0, 0.62, -27.0), Vector3(25.0, 0.28, 22.0), trim, true)
	for index: int in range(18):
		var crenel_x: float = -24.0 + float(index) * 2.8
		_box_piece(fortress, "CitadelNorthBattlement_%02d" % index, Vector3(crenel_x, 13.5, -44.0), Vector3(1.0, 1.4, 1.8), trim, true)
	# Tall central arch and energy ribs.
	for side: float in [-1.0, 1.0]:
		_cylinder_piece(fortress, "CitadelSanctumPillar_%s" % str(side), Vector3(side * 7.2, 4.4, -32.5), 1.0, 8.5, obsidian, true)
		_cylinder_piece(fortress, "CitadelSanctumRuneBand_%s" % str(side), Vector3(side * 7.2, 6.4, -32.5), 1.12, 0.38, rift, false)
	_box_piece(fortress, "CitadelSanctumLintel", Vector3(0.0, 8.2, -32.5), Vector3(16.5, 1.6, 2.4), rift, true)
	for index: int in range(8):
		var rune_tile: MeshInstance3D = MeshInstance3D.new()
		rune_tile.name = "CitadelFloorRune_%02d" % index
		var tile_mesh: BoxMesh = BoxMesh.new()
		tile_mesh.size = Vector3(0.22, 0.06, 6.8)
		rune_tile.mesh = tile_mesh
		rune_tile.position = Vector3(-16.0 + float(index) * 4.55, 0.61, -23.0)
		rune_tile.material_override = rift
		rune_tile.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fortress.add_child(rune_tile)
	# The final boss arena is open from the south so the third-person camera remains readable.
	var arena: MeshInstance3D = MeshInstance3D.new()
	arena.name = "RiftSovereignArenaFloor"
	var arena_mesh: CylinderMesh = CylinderMesh.new()
	arena_mesh.top_radius = 10.8
	arena_mesh.bottom_radius = 11.5
	arena_mesh.height = 0.62
	arena.mesh = arena_mesh
	arena.position = Vector3(0.0, 0.76, -27.0)
	arena.material_override = obsidian
	arena.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fortress.add_child(arena)
	var arena_body: StaticBody3D = StaticBody3D.new()
	arena_body.name = "RiftSovereignArenaCollision"
	arena_body.position = arena.position
	var arena_collision: CollisionShape3D = CollisionShape3D.new()
	var arena_shape: CylinderShape3D = CylinderShape3D.new()
	arena_shape.radius = 10.8
	arena_shape.height = 0.62
	arena_collision.shape = arena_shape
	arena_body.add_child(arena_collision)
	fortress.add_child(arena_body)
	# Dark banners give the tall walls a readable silhouette without heavy cloth simulation.
	for side: float in [-1.0, 1.0]:
		for index: int in range(3):
			var banner: MeshInstance3D = MeshInstance3D.new()
			banner.name = "CitadelRiftBanner_%s_%02d" % [str(side), index]
			var banner_mesh: PlaneMesh = PlaneMesh.new()
			banner_mesh.size = Vector2(2.8, 6.0)
			banner.mesh = banner_mesh
			banner.position = Vector3(side * 20.9, 6.5, -13.0 - float(index) * 10.0)
			var banner_material: StandardMaterial3D = StandardMaterial3D.new()
			banner_material.albedo_color = Color(0.11, 0.035, 0.16, 0.92)
			banner_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			banner_material.roughness = 0.72
			banner.material_override = banner_material
			banner.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			fortress.add_child(banner)
	# Faint floating shards mark the broken skyward edges of the keep.
	for index: int in range(12):
		var shard: MeshInstance3D = MeshInstance3D.new()
		shard.name = "CitadelFloatingArchitectureShard_%02d" % index
		var shard_mesh: PrismMesh = PrismMesh.new()
		shard_mesh.size = Vector3(1.2 + float(index % 3) * 0.6, 1.9 + float(index % 4) * 0.45, 1.1)
		shard.mesh = shard_mesh
		shard.position = Vector3(-38.0 + float(index % 6) * 15.0, 5.8 + float(index % 3) * 2.3, -52.0 + float(index / 6) * 45.0)
		shard.rotation = Vector3(0.18 * float(index % 3), 0.3 * float(index), 0.22 * float(index % 4))
		shard.material_override = trim if index % 2 == 0 else rift
		shard.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fortress.add_child(shard)

func _build_secret_chambers() -> void:
	var chambers: Node3D = Node3D.new()
	chambers.name = "CitadelSecretChambers"
	add_child(chambers)
	var dark_stone: StandardMaterial3D = StandardMaterial3D.new()
	dark_stone.albedo_color = Color(0.045, 0.04, 0.075)
	dark_stone.metallic = 0.46
	dark_stone.roughness = 0.62
	var glow: StandardMaterial3D = StandardMaterial3D.new()
	glow.albedo_color = Color(0.62, 0.22, 0.9)
	glow.emission_enabled = true
	glow.emission = Color(0.42, 0.07, 0.82)
	glow.emission_energy_multiplier = 2.1
	for side: float in [-1.0, 1.0]:
		var origin: Vector3 = Vector3(side * 43.0, 0.0, 22.0)
		_box_piece(chambers, "SecretChamberFloor_%s" % str(side), origin + Vector3(0.0, 0.16, 0.0), Vector3(15.0, 0.32, 15.0), dark_stone, true)
		_box_piece(chambers, "SecretChamberBackWall_%s" % str(side), origin + Vector3(0.0, 3.4, -7.2), Vector3(15.0, 6.8, 0.6), dark_stone, true)
		for wall_side: float in [-1.0, 1.0]:
			_box_piece(chambers, "SecretChamberSideWall_%s_%s" % [str(side), str(wall_side)], origin + Vector3(wall_side * 7.2, 3.4, 0.0), Vector3(0.6, 6.8, 15.0), dark_stone, true)
		_cylinder_piece(chambers, "SecretChamberRiftLamp_%s" % str(side), origin + Vector3(0.0, 2.7, -4.8), 0.42, 1.8, glow, false)

func _build_rift_obelisks() -> void:
	var obelisks: Node3D = Node3D.new()
	obelisks.name = "HollowCitadelRiftObelisks"
	add_child(obelisks)
	var obsidian: StandardMaterial3D = StandardMaterial3D.new()
	obsidian.albedo_color = Color(0.07, 0.055, 0.11)
	obsidian.metallic = 0.52
	var violet: StandardMaterial3D = StandardMaterial3D.new()
	violet.albedo_color = Color(0.64, 0.24, 0.94)
	violet.emission_enabled = true
	violet.emission = Color(0.38, 0.06, 0.90)
	violet.emission_energy_multiplier = 2.8
	for index: int in range(9):
		var at: Vector3 = Vector3(-47.0 + float(index % 5) * 23.5, 2.8, -12.0 - float(index / 5) * 22.0)
		_cylinder_piece(obelisks, "RiftObelisk_%02d" % index, at, 0.68, 5.6, obsidian, true)
		var rune: MeshInstance3D = MeshInstance3D.new()
		rune.name = "RiftObeliskRune_%02d" % index
		var rune_mesh: PrismMesh = PrismMesh.new()
		rune_mesh.size = Vector3(0.42, 1.85, 0.32)
		rune.mesh = rune_mesh
		rune.position = at + Vector3(0.0, 0.25, -0.58)
		rune.material_override = violet
		rune.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		obelisks.add_child(rune)

func _spawn_final_altar() -> void:
	boss_altar = Node3D.new()
	boss_altar.name = "RiftSovereignAltar"
	boss_altar.position = Vector3(0.0, 0.0, -36.0)
	boss_altar.add_to_group("world_interactables")
	var obsidian: StandardMaterial3D = StandardMaterial3D.new()
	obsidian.albedo_color = Color(0.055, 0.04, 0.085)
	obsidian.metallic = 0.78
	obsidian.roughness = 0.30
	var violet: StandardMaterial3D = StandardMaterial3D.new()
	violet.albedo_color = Color(0.67, 0.25, 0.96)
	violet.emission_enabled = true
	violet.emission = Color(0.45, 0.08, 0.92)
	violet.emission_energy_multiplier = 3.2
	_cylinder_piece(boss_altar, "SovereignAltarLowerPlinth", Vector3(0.0, 0.42, 0.0), 2.25, 0.84, obsidian, false)
	_cylinder_piece(boss_altar, "SovereignAltarUpperPlinth", Vector3(0.0, 0.92, 0.0), 1.72, 0.20, violet, false)
	var heart: MeshInstance3D = MeshInstance3D.new()
	heart.name = "SovereignAltarHeart"
	var heart_mesh: PrismMesh = PrismMesh.new()
	heart_mesh.size = Vector3(0.78, 1.32, 0.68)
	heart.mesh = heart_mesh
	heart.position = Vector3(0.0, 1.95, -0.12)
	heart.material_override = violet
	heart.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	boss_altar.add_child(heart)
	var label: Label3D = Label3D.new()
	label.name = "RiftSovereignAltarLabel"
	label.text = _locale_text("citadel_final_altar")
	label.position.y = 3.05
	label.font_size = 23
	label.outline_size = 5
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	boss_altar.add_child(label)
	add_child(boss_altar)

func _spawn_guide() -> void:
	guide = VerdantVillageNPC.new()
	guide.name = "CitadelArchivist"
	guide.configure("elder", _locale_text("citadel_guide_name"), Color(0.13, 0.10, 0.20), Color(0.67, 0.30, 0.91))
	guide.position = Vector3(0.0, 0.0, 32.0)
	add_child(guide)

func _spawn_return_portal() -> void:
	return_portal = Node3D.new()
	return_portal.name = "HollowCitadelReturnPortal"
	return_portal.position = Vector3(0.0, 0.0, 52.0)
	return_portal.add_to_group("world_interactables")
	var portal_material: StandardMaterial3D = StandardMaterial3D.new()
	portal_material.albedo_color = Color(0.55, 0.22, 0.83)
	portal_material.emission_enabled = true
	portal_material.emission = Color(0.36, 0.05, 0.82)
	portal_material.emission_energy_multiplier = 3.2
	for side: float in [-1.0, 1.0]:
		_cylinder_piece(return_portal, "CitadelReturnPillar_%s" % str(side), Vector3(side * 1.1, 1.65, 0.0), 0.20, 3.3, portal_material, false)
	var ring: MeshInstance3D = MeshInstance3D.new()
	ring.name = "CitadelReturnRing"
	var ring_mesh: TorusMesh = TorusMesh.new()
	ring_mesh.inner_radius = 0.82
	ring_mesh.outer_radius = 0.98
	ring.mesh = ring_mesh
	ring.rotation.x = deg_to_rad(90.0)
	ring.position.y = 1.65
	ring.material_override = portal_material
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return_portal.add_child(ring)
	var label: Label3D = Label3D.new()
	label.text = _locale_text("citadel_return_portal")
	label.position.y = 3.6
	label.font_size = 22
	label.outline_size = 5
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	return_portal.add_child(label)
	add_child(return_portal)

func _spawn_seals() -> void:
	var entries: Array[Dictionary] = [
		{"id": "citadel_sigil_west", "at": Vector3(-34.0, 5.0, -5.0), "title": "citadel_sigil_west", "message": "citadel_sigil_west_found", "xp": 54},
		{"id": "citadel_sigil_east", "at": Vector3(34.0, 5.0, -5.0), "title": "citadel_sigil_east", "message": "citadel_sigil_east_found", "xp": 54},
		{"id": "citadel_sigil_sky", "at": Vector3(0.0, 5.2, -57.0), "title": "citadel_sigil_sky", "message": "citadel_sigil_sky_found", "xp": 72}
	]
	for entry: Dictionary in entries:
		var seal: VerdantDiscovery = VerdantDiscovery.new()
		var id: String = str(entry["id"])
		seal.name = "Discovery_" + id
		seal.configure(id, str(entry["title"]), str(entry["message"]), Color(0.68, 0.28, 0.96), int(entry["xp"]), {"void_sigil": 1, "rift_steel": 1})
		seal.position = entry["at"]
		add_child(seal)
		seals.append(seal)
		if bool(discoveries.get(id, false)):
			seal.restore_claimed()

func _spawn_resources(saved_resources: Dictionary) -> void:
	var spots: Array[Vector3] = [Vector3(-43.0, 0.0, -13.0), Vector3(44.0, 0.0, -12.0), Vector3(0.0, 0.0, 43.0)]
	for index: int in range(spots.size()):
		var id: String = "CitadelRiftSteel_%02d" % (index + 1)
		if bool(saved_resources.get(id, false)):
			continue
		var node: VerdantResourceNode = VerdantResourceNode.new()
		node.name = id
		node.resource_id = "rift_steel"
		node.resource_amount = 1
		node.experience_reward = 22
		node.position = spots[index]
		add_child(node)
		resources.append(node)
		var shard: MeshInstance3D = MeshInstance3D.new()
		shard.name = "RiftSteelShard"
		var shard_mesh: PrismMesh = PrismMesh.new()
		shard_mesh.size = Vector3(0.42, 1.1, 0.34)
		shard.mesh = shard_mesh
		shard.position = Vector3(0.0, 0.75, 0.0)
		var material: StandardMaterial3D = StandardMaterial3D.new()
		material.albedo_color = Color(0.60, 0.30, 0.82)
		material.emission_enabled = true
		material.emission = Color(0.35, 0.06, 0.80)
		material.emission_energy_multiplier = 2.0
		shard.material_override = material
		shard.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(shard)

func _spawn_cache() -> void:
	chest = VerdantTreasureChest.new()
	chest.name = "RiftglassCache"
	chest.position = Vector3(45.0, 0.0, 28.0)
	chest.configure(180, {"rift_steel": 3, "void_sigil": 2, "rift_shard": 8})
	add_child(chest)
	if chest_opened:
		chest.restore_opened()

func _spawn_enemies() -> void:
	var guard_script: Script = load("res://scripts/world/citadel_guard.gd") as Script
	var lancer_script: Script = load("res://scripts/world/rift_lancer.gd") as Script
	var guard_positions: Array[Vector3] = [Vector3(-16.0, 0.0, -13.0), Vector3(16.0, 0.0, -13.0)]
	if guard_script != null:
		for at: Vector3 in guard_positions:
			var guard: TrainingEnemy = guard_script.new() as TrainingEnemy
			if guard == null:
				continue
			guard.name = "CitadelGuard_%02d" % (enemies.size() + 1)
			guard.position = at
			guard.target = player_target
			guard.activated = false
			guard.add_to_group("hollow_citadel_enemies")
			add_child(guard)
			guard.defeated.connect(func() -> void: enemy_defeated.emit())
			enemies.append(guard)
	if lancer_script != null:
		for at: Vector3 in [Vector3(-42.0, 0.0, 7.0), Vector3(42.0, 0.0, 7.0)]:
			var lancer: RiftStalker = lancer_script.new() as RiftStalker
			if lancer == null:
				continue
			lancer.name = "RiftLancer_%02d" % (enemies.size() + 1)
			lancer.position = at
			lancer.target = player_target
			lancer.activated = false
			lancer.add_to_group("hollow_citadel_enemies")
			add_child(lancer)
			lancer.defeated.connect(func() -> void: enemy_defeated.emit())
			enemies.append(lancer)

func _spawn_boss() -> void:
	var boss_script: Script = load("res://scripts/world/rift_sovereign.gd") as Script
	if boss_script == null:
		push_error("Hollow Citadel could not load the Rift Sovereign script.")
		return
	boss = boss_script.new() as TrainingEnemy
	if boss == null:
		push_error("Rift Sovereign did not inherit TrainingEnemy.")
		return
	boss.name = "RiftSovereign"
	boss.position = Vector3(0.0, 0.12, -27.0)
	boss.target = player_target
	boss.activated = false
	boss.add_to_group("hollow_citadel_enemies")
	add_child(boss)
	boss.health_changed.connect(func(current: float, maximum: float) -> void: boss_health_changed.emit(current, maximum))
	boss.phase_changed.connect(func(phase: int) -> void: boss_phase_changed.emit(phase))
	boss.defeated.connect(_on_boss_fell)

func _on_boss_fell() -> void:
	boss_is_defeated = true
	boss_defeated.emit()

func _spawn_void_shards() -> void:
	var particles: GPUParticles3D = GPUParticles3D.new()
	particles.name = "HollowCitadelVoidShards"
	particles.amount = 72
	particles.lifetime = 5.8
	particles.preprocess = 1.0
	particles.explosiveness = 0.0
	particles.emitting = true
	particles.visibility_aabb = AABB(Vector3(-60.0, -5.0, -60.0), Vector3(120.0, 24.0, 120.0))
	var process_material: ParticleProcessMaterial = ParticleProcessMaterial.new()
	process_material.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process_material.emission_box_extents = Vector3(52.0, 7.0, 52.0)
	process_material.direction = Vector3(0.1, 0.22, 0.15)
	process_material.spread = 55.0
	process_material.gravity = Vector3(0.0, 0.015, 0.0)
	process_material.initial_velocity_min = 0.12
	process_material.initial_velocity_max = 0.5
	process_material.scale_min = 0.65
	process_material.scale_max = 1.25
	particles.process_material = process_material
	var shard_mesh: SphereMesh = SphereMesh.new()
	shard_mesh.radius = 0.05
	shard_mesh.height = 0.10
	var shard_material: StandardMaterial3D = StandardMaterial3D.new()
	shard_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shard_material.albedo_color = Color(0.72, 0.40, 0.96, 0.82)
	shard_mesh.material = shard_material
	particles.draw_pass_1 = shard_mesh
	add_child(particles)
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
    source = replace_once(source,
        '"bog_reed", "mire_amber", "drowned_core"]',
        '"bog_reed", "mire_amber", "drowned_core", "rift_steel", "void_sigil", "rift_signet"]',
        "Hollow Citadel inventory keys")
    source = replace_once(source,
        '"bog_reed": 0, "mire_amber": 0, "drowned_core": 0}',
        '"bog_reed": 0, "mire_amber": 0, "drowned_core": 0, "rift_steel": 0, "void_sigil": 0, "rift_signet": 0}',
        "Hollow Citadel inventory defaults")
    path.write_text(source, encoding="utf-8")

def patch_locale() -> None:
    path = ROOT / "scripts/systems/game_locale.gd"
    source = path.read_text(encoding="utf-8")
    arabic = '''"hollow_citadel_gate": "بوابة قلعة الصدع", "hollow_citadel_locked": "اهزمي حارس المستنقع أولاً لفتح طريق قلعة الصدع.", "hollow_citadel_entered": "دخلتِ قلعة الصدع. ابحثي عن الأختام الثلاثة قبل مواجهة السيّد.", "hollow_citadel_returned": "عدتِ إلى المستنقع الغارق.",
		"hollow_citadel_objective": "استكشفي الحصن المحطم، واكتشفي الأختام الثلاثة، ثم واجهي سيّد الصدع.", "citadel_return_portal": "العودة إلى المستنقع الغارق", "citadel_final_altar": "عرش سيّد الصدع",
		"citadel_boss_locked": "الأختام الثلاثة لم تكتمل بعد. ابحثي في الجزر العائمة والغرف السرية.", "citadel_boss_activated": "استيقظ سيّد الصدع! راقبي الشقوق والضربات الفراغية.", "citadel_boss_already_defeated": "سقط سيّد الصدع. انتهت المواجهة الأخيرة.",
		"boss_rift_sovereign": "سيّد الصدع", "citadel_boss_phase_two": "سيّد الصدع: شقوق العالم!", "citadel_boss_phase_three": "سيّد الصدع: التفرد المطلق!", "citadel_boss_defeated": "هُزم سيّد الصدع! اكتملت هيئة سيادة الصدع النهائية.",
		"hollow_citadel_unlocked_msg": "انفتح طريق قلعة الصدع. ابحثي عن الأختام الثلاثة في الحصن.",
		"citadel_guide_name": "أرشيفية الصدع سَايلا", "citadel_guide_offer": "أنا سايلا، آخر حارسات الأرشيف. أعيدي تفعيل الأختام الثلاثة كي ينكشف عرش السيّد.", "citadel_guide_objective": "مهمة سايلا: اكتشفي أختام الصدع الثلاثة", "citadel_guide_need": "ما زالت أختام الصدع ناقصة. المتبقي:", "citadel_guide_reward": "اكتملت الأختام! أصبح عرش الصدع مكشوفاً.", "citadel_guide_complete": "اكتملت مهمة الأختام الثلاثة!", "citadel_guide_thanks": "لقد أعدتِ ذاكرة الحصن. مصير العالم بين يديكِ.",
		"citadel_sigil_west": "الختم الغربي", "citadel_sigil_west_found": "استيقظ الختم الغربي وأضاء أحد مسارات القلعة.", "citadel_sigil_east": "الختم الشرقي", "citadel_sigil_east_found": "استيقظ الختم الشرقي وعاد جزء من ذاكرة الحصن.", "citadel_sigil_sky": "ختم السماء المكسورة", "citadel_sigil_sky_found": "استيقظ ختم السماء وأصبح عرش السيّد قابلاً للوصول.",
		"rift_steel": "فولاذ الصدع", "void_sigil": "ختم الفراغ", "rift_signet": "شارة سيادة الصدع", "weather_rift_storm": "عاصفة الصدع", "weather_void_ash": "رماد الفراغ",
		'''
    source = replace_once(source, '"drowned_core": "قلب الأعماق",', arabic + '"drowned_core": "قلب الأعماق",', "Arabic Hollow Citadel locale")
    english = '''"hollow_citadel_gate": "Gate to Hollow Citadel", "hollow_citadel_locked": "Defeat the Drowned Warden first to open the Hollow Citadel path.", "hollow_citadel_entered": "You entered Hollow Citadel. Find the three seals before facing the Sovereign.", "hollow_citadel_returned": "You returned to Drowned Mire.",
		"hollow_citadel_objective": "Explore the broken fortress, uncover its three seals and confront the Rift Sovereign.", "citadel_return_portal": "Return to Drowned Mire", "citadel_final_altar": "Rift Sovereign Throne",
		"citadel_boss_locked": "The three seals are not complete. Search the floating isles and secret chambers.", "citadel_boss_activated": "The Rift Sovereign awakens! Watch the rift cleaves and void strikes.", "citadel_boss_already_defeated": "The Rift Sovereign has fallen. The final confrontation is over.",
		"boss_rift_sovereign": "Rift Sovereign", "citadel_boss_phase_two": "Rift Sovereign: World Fracture!", "citadel_boss_phase_three": "Rift Sovereign: Absolute Singularity!", "citadel_boss_defeated": "The Rift Sovereign is defeated! The final Rift Sovereign form is complete.",
		"hollow_citadel_unlocked_msg": "The path to Hollow Citadel is open. Find the three seals within the fortress.",
		"citadel_guide_name": "Saela the Rift Archivist", "citadel_guide_offer": "I am Saela, last keeper of the archive. Restore the three seals to reveal the Sovereign's throne.", "citadel_guide_objective": "Saela's Request: Discover the three Rift Seals", "citadel_guide_need": "The Rift Seals are still incomplete. Remaining:", "citadel_guide_reward": "All seals are restored! The Rift throne is revealed.", "citadel_guide_complete": "The three-seal quest is complete!", "citadel_guide_thanks": "You have restored the fortress memory. The world's fate is yours.",
		"citadel_sigil_west": "Western Seal", "citadel_sigil_west_found": "The western seal awakens and lights one of the citadel paths.", "citadel_sigil_east": "Eastern Seal", "citadel_sigil_east_found": "The eastern seal awakens and restores part of the fortress memory.", "citadel_sigil_sky": "Broken Sky Seal", "citadel_sigil_sky_found": "The sky seal awakens and reveals the Sovereign's throne.",
		"rift_steel": "Rift Steel", "void_sigil": "Void Sigil", "rift_signet": "Rift Sovereign Signet", "weather_rift_storm": "Rift Storm", "weather_void_ash": "Void Ash",
		'''
    source = replace_once(source, '"drowned_core": "Drowned Core",', english + '"drowned_core": "Drowned Core",', "English Hollow Citadel locale")
    path.write_text(source, encoding="utf-8")

def patch_atmosphere() -> None:
    path = ROOT / "scripts/systems/world_atmosphere.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source,
        'const WEATHER_TYPES: Array[String] = ["clear", "mist", "rain", "storm", "snow", "blizzard", "mire_fog", "spore_drift"]',
        'const WEATHER_TYPES: Array[String] = ["clear", "mist", "rain", "storm", "snow", "blizzard", "mire_fog", "spore_drift", "rift_storm", "void_ash"]',
        "Rift Citadel weather ids")
    source = replace_once(source, "var spore_particles: GPUParticles3D\n", "var spore_particles: GPUParticles3D\nvar rift_particles: GPUParticles3D\n", "Rift Citadel particle state")
    source = replace_once(source, "\tadd_child(spore_particles)\n", '''\tadd_child(spore_particles)
	rift_particles = GPUParticles3D.new()
	rift_particles.name = "HollowCitadelRiftParticles"
	rift_particles.amount = 82
	rift_particles.lifetime = 6.0
	rift_particles.preprocess = 1.0
	rift_particles.explosiveness = 0.0
	rift_particles.emitting = false
	var rift_process := ParticleProcessMaterial.new()
	rift_process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	rift_process.emission_box_extents = Vector3(30.0, 8.0, 30.0)
	rift_process.direction = Vector3(0.12, 0.18, 0.08)
	rift_process.spread = 40.0
	rift_process.gravity = Vector3(0.0, -0.02, 0.0)
	rift_process.initial_velocity_min = 0.10
	rift_process.initial_velocity_max = 0.55
	rift_process.scale_min = 0.55
	rift_process.scale_max = 1.25
	rift_particles.process_material = rift_process
	var rift_shard := SphereMesh.new()
	rift_shard.radius = 0.055
	rift_shard.height = 0.11
	var rift_material := StandardMaterial3D.new()
	rift_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rift_material.albedo_color = Color(0.68, 0.32, 0.95, 0.85)
	rift_shard.material = rift_material
	rift_particles.draw_pass_1 = rift_shard
	rift_particles.visibility_aabb = AABB(Vector3(-32.0, -8.0, -32.0), Vector3(64.0, 24.0, 64.0))
	add_child(rift_particles)
''', "Rift Citadel particle builder")
    source = replace_once(source,
        '''\t\tif spore_particles != null:
\t\t\tspore_particles.global_position = follow_target.global_position + Vector3(0.0, 4.5, 0.0)
''',
        '''\t\tif spore_particles != null:
\t\t\tspore_particles.global_position = follow_target.global_position + Vector3(0.0, 4.5, 0.0)
		if rift_particles != null:
			rift_particles.global_position = follow_target.global_position + Vector3(0.0, 7.0, 0.0)
''', "follow player with rift particles")
    source = replace_once(source,
        'region_style = style if ["verdant", "ember", "frost", "mire"].has(style) else "verdant"',
        'region_style = style if ["verdant", "ember", "frost", "mire", "citadel"].has(style) else "verdant"',
        "allow citadel atmosphere style")
    source = replace_once(source,
        '''\telif region_style == "mire" and weather_id in ["snow", "blizzard"]:
\t\tweather_id = "mire_fog"
\telif region_style != "frost" and region_style != "mire" and weather_id in ["snow", "blizzard", "mire_fog", "spore_drift"]:
\t\tweather_id = "clear"
''',
        '''\telif region_style == "mire" and weather_id in ["snow", "blizzard", "rift_storm", "void_ash"]:
		weather_id = "mire_fog"
	elif region_style == "citadel" and weather_id in ["snow", "blizzard", "mire_fog", "spore_drift", "rain", "storm"]:
		weather_id = "rift_storm"
	elif region_style != "frost" and region_style != "mire" and region_style != "citadel" and weather_id in ["snow", "blizzard", "mire_fog", "spore_drift", "rift_storm", "void_ash"]:
		weather_id = "clear"
''', "citadel biome weather transition")
    mire_cycle = '''\tif region_style == "mire":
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
'''
    source = replace_once(source, mire_cycle, mire_cycle + '''\tif region_style == "citadel":
		if roll < 0.18:
			set_weather("clear")
		elif roll < 0.38:
			set_weather("mist")
		elif roll < 0.72:
			set_weather("rift_storm")
		else:
			set_weather("void_ash")
		return
''', "citadel weather cycle")
    mire_palette = '''\telif region_style == "mire":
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
    source = replace_once(source, mire_palette, mire_palette + '''\telif region_style == "citadel":
		night_top = Color(0.006, 0.004, 0.025)
		day_top = Color(0.12, 0.07, 0.22)
		night_horizon = Color(0.035, 0.012, 0.075)
		day_horizon = Color(0.32, 0.16, 0.48)
		night_ground = Color(0.008, 0.006, 0.02)
		day_ground = Color(0.075, 0.045, 0.12)
		night_haze = Color(0.06, 0.015, 0.10)
		day_haze = Color(0.25, 0.12, 0.36)
		night_sun = Color(0.42, 0.20, 0.78)
		day_sun = Color(0.72, 0.48, 0.96)
		night_ambient = Color(0.17, 0.09, 0.32)
		day_ambient = Color(0.38, 0.24, 0.52)
''', "citadel day-night palette")
    source = replace_once(source,
        'var weather_dimming := 0.56 if weather_id in ["storm", "blizzard"] else (0.72 if weather_id == "rain" else (0.82 if weather_id == "snow" else 1.0))',
        'var weather_dimming := 0.48 if weather_id in ["storm", "blizzard", "rift_storm"] else (0.66 if weather_id == "void_ash" else (0.72 if weather_id == "rain" else (0.82 if weather_id == "snow" else 1.0)))',
        "citadel weather daylight dimming")
    source = replace_once(source,
        '''\tif spore_particles != null and region_style != "mire":
\t\tspore_particles.emitting = false
''',
        '''\tif spore_particles != null and region_style != "mire":
		spore_particles.emitting = false
	if rift_particles != null and region_style != "citadel":
		rift_particles.emitting = false
''', "disable rift particles outside citadel")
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
    source = replace_once(source, mire_weather, mire_weather + '''\tif region_style == "citadel":
		if snow_particles != null:
			snow_particles.emitting = false
		if rain_particles != null:
			rain_particles.emitting = false
		if spore_particles != null:
			spore_particles.emitting = false
		if rift_particles != null:
			rift_particles.emitting = weather_id == "rift_storm" or weather_id == "void_ash"
			rift_particles.amount = 115 if weather_id == "rift_storm" else 78
		world_environment.fog_enabled = weather_id != "clear"
		match weather_id:
			"mist":
				world_environment.fog_density = 0.014
			"rift_storm":
				world_environment.fog_density = 0.020
			"void_ash":
				world_environment.fog_density = 0.017
			_:
				world_environment.fog_density = 0.002
		world_environment.fog_light_color = Color(0.22, 0.10, 0.34)
		_apply_day_night()
		return
''', "citadel weather rendering")
    path.write_text(source, encoding="utf-8")

def patch_world() -> None:
    path = ROOT / "scripts/world/verdant_reach.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source,
        'var hollow_placeholder: bool = false\n' if 'var hollow_placeholder: bool = false\n' in source else 'var mire_guide_quest_state: String = "not_started"\n',
        'var mire_guide_quest_state: String = "not_started"\n'
        'var hollow_citadel_region: Node3D\n'
        'var hollow_citadel_gate: Node3D\n'
        'var hollow_citadel_unlocked: bool = false\n'
        'var hollow_citadel_boss_defeated: bool = false\n'
        'var in_hollow_citadel: bool = false\n'
        'var hollow_citadel_return_position: Vector3 = Vector3(828.0, 0.12, -48.0)\n'
        'var hollow_citadel_quest_state: String = "not_started"\n',
        "Hollow Citadel world state")
    source = replace_once(source,
        '\t_spawn_drowned_mire(saved.get("quests", {}))\n',
        '\t_spawn_drowned_mire(saved.get("quests", {}))\n\t_spawn_hollow_citadel(saved.get("quests", {}))\n',
        "spawn Hollow Citadel after Drowned Mire")
    source = replace_once(source,
        '\tmire_guide_quest_state = str(saved_quests.get("mire_guide_quest", "not_started"))\n',
        '\tmire_guide_quest_state = str(saved_quests.get("mire_guide_quest", "not_started"))\n'
        '\tin_hollow_citadel = bool(saved_quests.get("in_hollow_citadel", false))\n'
        '\thollow_citadel_unlocked = bool(saved_quests.get("hollow_citadel_unlocked", false)) or drowned_mire_boss_defeated\n'
        '\thollow_citadel_boss_defeated = bool(saved_quests.get("hollow_citadel_boss_defeated", false))\n'
        '\thollow_citadel_quest_state = str(saved_quests.get("hollow_citadel_quest", "not_started"))\n'
        '\tvar citadel_return: Variant = saved_quests.get("hollow_citadel_return_position", hollow_citadel_return_position)\n'
        '\tif citadel_return is Vector3:\n'
        '\t\thollow_citadel_return_position = citadel_return\n',
        "load Hollow Citadel save state")
    source = replace_once(source,
        '''\tif in_drowned_mire:
\t\tin_frostveil = false
\t\tin_ember_scar = false
''',
        '''\tif in_hollow_citadel:
		in_drowned_mire = false
		in_frostveil = false
		in_ember_scar = false
		in_root_dungeon = false
	elif in_drowned_mire:
		in_frostveil = false
		in_ember_scar = false
''', "make loaded Hollow Citadel the exclusive active region")
    mire_style_anchor = '''\tif in_drowned_mire and world_atmosphere != null:
\t\tworld_atmosphere.set_region_style("mire")
'''
    mire_style_count = source.count(mire_style_anchor)
    if mire_style_count != 2:
        raise SystemExit(f"Expected two Drowned Mire atmosphere anchors in the region builders; found {mire_style_count}.")
    source = source.replace(mire_style_anchor, mire_style_anchor + '''\tif in_hollow_citadel and world_atmosphere != null:
\t\tworld_atmosphere.set_region_style("citadel")
''')
    builder = '''func _spawn_hollow_citadel(saved_quests: Dictionary = {}) -> void:
	var saved_discoveries: Variant = saved_quests.get("discovered_landmarks", {})
	var saved_chests: Variant = saved_quests.get("opened_chests", {})
	var saved_resources: Variant = saved_quests.get("collected_resources", {})
	var discovery_state: Dictionary = saved_discoveries if saved_discoveries is Dictionary else {}
	var chest_state: Dictionary = saved_chests if saved_chests is Dictionary else {}
	var resource_state: Dictionary = saved_resources if saved_resources is Dictionary else {}
	hollow_citadel_unlocked = hollow_citadel_unlocked or drowned_mire_boss_defeated
	var citadel_script: Script = load("res://scripts/world/hollow_citadel_region.gd") as Script
	if citadel_script == null:
		push_error("Could not load Hollow Citadel region script.")
		return
	hollow_citadel_region = citadel_script.new() as Node3D
	if hollow_citadel_region == null:
		push_error("Hollow Citadel script did not create a Node3D.")
		return
	hollow_citadel_region.name = "HollowCitadelRegion"
	hollow_citadel_region.position = Vector3(1170.0, 0.0, 0.0)
	add_child(hollow_citadel_region)
	hollow_citadel_region.call("build", player, hollow_citadel_boss_defeated, bool(chest_state.get("RiftglassCache", false)), discovery_state, resource_state)
	hollow_citadel_region.connect("enemy_defeated", Callable(self, "_on_hollow_citadel_enemy_defeated"))
	hollow_citadel_region.connect("boss_health_changed", Callable(self, "_on_citadel_boss_health_changed"))
	hollow_citadel_region.connect("boss_phase_changed", Callable(self, "_on_citadel_boss_phase_changed"))
	hollow_citadel_region.connect("boss_defeated", Callable(self, "_on_citadel_boss_defeated"))
	hollow_citadel_region.call("set_active", in_hollow_citadel)
	hollow_citadel_gate = _create_root_portal("HollowCitadelGate", Vector3(828.0, 0.0, -48.0), _locale_text("hollow_citadel_gate"), Color(0.66, 0.27, 0.95))
	if in_hollow_citadel and world_atmosphere != null:
		world_atmosphere.set_region_style("citadel")
	var citadel_boss: Variant = hollow_citadel_region.get("boss")
	if citadel_boss is TrainingEnemy:
		_on_citadel_boss_health_changed((citadel_boss as TrainingEnemy).health, (citadel_boss as TrainingEnemy).max_health)

'''
    source = replace_once(source, 'func _enter_ember_scar() -> void:\n', builder + 'func _enter_ember_scar() -> void:\n', "Hollow Citadel builder insertion")
    transitions = '''func _enter_hollow_citadel() -> void:
	if not hollow_citadel_unlocked or not drowned_mire_boss_defeated:
		if is_instance_valid(hud):
			hud.show_message(_locale_text("hollow_citadel_locked"))
		return
	if in_hollow_citadel or hollow_citadel_region == null:
		return
	hollow_citadel_return_position = player.global_position
	in_hollow_citadel = true
	in_drowned_mire = false
	in_frostveil = false
	in_ember_scar = false
	in_root_dungeon = false
	player.velocity = Vector3.ZERO
	if drowned_mire_region != null:
		drowned_mire_region.call("set_active", false)
	hollow_citadel_region.global_position = Vector3(1170.0, 0.0, 0.0)
	hollow_citadel_region.call("set_active", true)
	player.global_position = hollow_citadel_region.global_position + Vector3(0.0, 0.16, 42.0)
	if world_atmosphere != null:
		world_atmosphere.set_region_style("citadel")
	if is_instance_valid(hud):
		hud.show_message(_locale_text("hollow_citadel_entered"))
		_update_hollow_citadel_objective()
	_save_progress(false)

func _leave_hollow_citadel() -> void:
	if not in_hollow_citadel:
		return
	in_hollow_citadel = false
	in_drowned_mire = true
	player.velocity = Vector3.ZERO
	hollow_citadel_region.call("set_active", false)
	if drowned_mire_region != null:
		drowned_mire_region.call("set_active", true)
	player.global_position = hollow_citadel_return_position
	if world_atmosphere != null:
		world_atmosphere.set_region_style("mire")
	if is_instance_valid(hud):
		hud.show_message(_locale_text("hollow_citadel_returned"))
	_save_progress(false)

func _activate_hollow_boss() -> void:
	if hollow_citadel_boss_defeated:
		hud.show_message(_locale_text("citadel_boss_already_defeated"))
		return
	var seal_ids: Array[String] = ["citadel_sigil_west", "citadel_sigil_east", "citadel_sigil_sky"]
	var found_count: int = 0
	for seal_id: String in seal_ids:
		if bool(discovered_landmarks.get(seal_id, false)):
			found_count += 1
	if found_count < 3 or hollow_citadel_quest_state != "completed":
		hud.show_message(_locale_text("citadel_boss_locked") + " " + str(found_count) + " / 3")
		_update_hollow_citadel_objective()
		return
	if hollow_citadel_region != null and bool(hollow_citadel_region.call("activate_boss")):
		hud.show_message(_locale_text("citadel_boss_activated"))
		var citadel_boss: Variant = hollow_citadel_region.get("boss")
		if citadel_boss is TrainingEnemy:
			hud.update_enemy_health((citadel_boss as TrainingEnemy).health, (citadel_boss as TrainingEnemy).max_health, _locale_text("boss_rift_sovereign"))
		_save_progress(false)
	else:
		hud.show_message(_locale_text("citadel_boss_activated"))

'''
    source = replace_once(source, 'func _spawn_hud() -> void:\n', transitions + 'func _spawn_hud() -> void:\n', "Hollow Citadel transitions insertion")
    source = replace_once(source,
        '''\tif in_drowned_mire:
\t\tif drowned_mire_boss_defeated:
''',
        '''\tif in_hollow_citadel:
		if hollow_citadel_boss_defeated:
			hud.set_objective(_locale_text("citadel_boss_already_defeated"))
		else:
			_update_hollow_citadel_objective()
	elif in_drowned_mire:
		if drowned_mire_boss_defeated:
''', "Hollow Citadel HUD objective")
    source = replace_once(source,
        '''\telif drowned_mire_region != null and nearest == drowned_mire_region.get("guide"):
\t\t_interact_mire_guide()
''',
        '''\telif drowned_mire_region != null and nearest == drowned_mire_region.get("guide"):
		_interact_mire_guide()
	elif nearest == hollow_citadel_gate:
		_enter_hollow_citadel()
	elif hollow_citadel_region != null and nearest == hollow_citadel_region.get("return_portal"):
		_leave_hollow_citadel()
	elif hollow_citadel_region != null and nearest == hollow_citadel_region.get("boss_altar"):
		_activate_hollow_boss()
	elif hollow_citadel_region != null and nearest == hollow_citadel_region.get("guide"):
		_interact_hollow_guide()
''', "Hollow Citadel interaction routes")
    source = replace_once(source,
        '''\t\t\tdiscovered_landmarks[discovery.discovery_id] = true
\t\t\tplayer.grant_progression_reward(discovery.experience_reward, discovery.item_rewards)
''',
        '''\t\t\tdiscovered_landmarks[discovery.discovery_id] = true
\t\t\tplayer.grant_progression_reward(discovery.experience_reward, discovery.item_rewards)
\t\t\tif in_hollow_citadel and discovery.discovery_id.begins_with("citadel_sigil_"):
\t\t\t\t_update_hollow_citadel_objective()
''', "update citadel quest when a seal discovery is claimed")
    quest_functions = '''func _interact_hollow_guide() -> void:
	match hollow_citadel_quest_state:
		"not_started":
			hollow_citadel_quest_state = "active"
			hud.show_message(_locale_text("citadel_guide_offer"))
			_update_hollow_citadel_objective()
			_save_progress(false)
		"active":
			_update_hollow_citadel_objective()
		"completed":
			hud.show_message(_locale_text("citadel_guide_thanks"))

func _update_hollow_citadel_objective() -> void:
	if not is_instance_valid(hud) or player == null:
		return
	var ids: Array[String] = ["citadel_sigil_west", "citadel_sigil_east", "citadel_sigil_sky"]
	var found: int = 0
	for seal_id: String in ids:
		if bool(discovered_landmarks.get(seal_id, false)):
			found += 1
	if hollow_citadel_quest_state == "active" and found >= 3:
		hollow_citadel_quest_state = "completed"
		player.grant_progression_reward(160, {"rift_steel": 3, "void_sigil": 2})
		hud.show_message(_locale_text("citadel_guide_reward"))
		hud.set_objective(_locale_text("citadel_guide_complete"))
		_save_progress(false)
	elif hollow_citadel_quest_state == "active":
		hud.set_objective(_locale_text("citadel_guide_objective") + "  " + str(found) + " / 3")
	else:
		hud.set_objective(_locale_text("hollow_citadel_objective") + "  " + str(found) + " / 3")

'''
    source = replace_once(source, 'func _save_progress(show_feedback: bool = true) -> void:\n', quest_functions + 'func _save_progress(show_feedback: bool = true) -> void:\n', "Hollow Citadel guide quest functions")
    source = replace_once(source,
        '''\t\t\t"mire_guide_quest": mire_guide_quest_state
''',
        '''\t\t\t"mire_guide_quest": mire_guide_quest_state,
			"in_hollow_citadel": in_hollow_citadel,
			"hollow_citadel_return_position": hollow_citadel_return_position,
			"hollow_citadel_unlocked": hollow_citadel_unlocked,
			"hollow_citadel_boss_defeated": hollow_citadel_boss_defeated,
			"hollow_citadel_quest": hollow_citadel_quest_state
''', "save Hollow Citadel state")
    callbacks = '''func _on_hollow_citadel_enemy_defeated() -> void:
	player.grant_progression_reward(38, {"rift_steel": 1, "void_sigil": 1, "rift_shard": 2})
	player.rift_power.add_energy(22.0)
	if is_instance_valid(hud):
		hud.show_message(_locale_text("field_enemy_down"))
	_save_progress(false)

func _on_citadel_boss_health_changed(current: float, maximum: float) -> void:
	if is_instance_valid(hud):
		hud.update_enemy_health(current, maximum, _locale_text("boss_rift_sovereign"))

func _on_citadel_boss_phase_changed(phase: int) -> void:
	if not is_instance_valid(hud):
		return
	if phase == 2:
		hud.show_message(_locale_text("citadel_boss_phase_two"))
	elif phase == 3:
		hud.show_message(_locale_text("citadel_boss_phase_three"))

func _on_citadel_boss_defeated() -> void:
	if hollow_citadel_boss_defeated:
		return
	hollow_citadel_boss_defeated = true
	player.grant_progression_reward(260, {"rift_signet": 1, "void_sigil": 4, "rift_steel": 5})
	player.unlock_transformation(4)
	player.rift_power.add_energy(RiftTransformationSystem.MAX_ENERGY)
	if is_instance_valid(hud):
		hud.show_message(_locale_text("citadel_boss_defeated") + " " + _locale_text("transformation_unlocked"))
		hud.set_objective(_locale_text("citadel_boss_already_defeated"))
	_save_progress(false)

'''
    source = replace_once(source, 'func _return_to_menu() -> void:\n', callbacks + 'func _return_to_menu() -> void:\n', "Hollow Citadel boss callbacks")
    # The fourth form is reserved for the final boss, not the Drowned Warden.
    old_drowned_callback = '''\tdrowned_mire_boss_defeated = true
\tdrowned_mire_unlocked = true
\tplayer.grant_progression_reward(125, {"drowned_core": 1, "mire_amber": 4, "bog_reed": 3})
\tplayer.unlock_transformation(4)
\tplayer.rift_power.add_energy(RiftTransformationSystem.MAX_ENERGY)
\tif is_instance_valid(hud):
\t\thud.show_message(_locale_text("mire_boss_defeated") + " " + _locale_text("transformation_unlocked"))
\t\thud.set_objective(_locale_text("mire_boss_already_defeated"))
'''
    new_drowned_callback = '''\tdrowned_mire_boss_defeated = true
\tdrowned_mire_unlocked = true
\thollow_citadel_unlocked = true
\tplayer.grant_progression_reward(145, {"drowned_core": 1, "mire_amber": 4, "bog_reed": 3, "rift_steel": 1})
\tplayer.rift_power.add_energy(36.0)
\tif is_instance_valid(hud):
\t\thud.show_message(_locale_text("mire_boss_defeated") + " " + _locale_text("hollow_citadel_unlocked_msg"))
\t\thud.set_objective(_locale_text("hollow_citadel_unlocked_msg"))
'''
    source = replace_once(source, old_drowned_callback, new_drowned_callback, "reserve final form for the Rift Sovereign")
    path.write_text(source, encoding="utf-8")

def patch_drowned_tests_and_smoke() -> None:
    frost_test_path = ROOT / "tests/test_frostveil_region.py"
    frost_test = frost_test_path.read_text(encoding="utf-8")
    frost_test = replace_once(
        frost_test,
        '["verdant", "ember", "frost", "mire"]',
        '["verdant", "ember", "frost", "mire", "citadel"]',
        "Frostveil atmosphere supports the fifth citadel biome",
    )
    frost_test_path.write_text(frost_test, encoding="utf-8")
    smoke_path = ROOT / "tests/godot_smoke.gd"
    smoke = smoke_path.read_text(encoding="utf-8")
    smoke = replace_once(smoke,
        '''\tif locked_mire_gate == null or bool(instance.get("drowned_mire_unlocked")) or bool(instance.get("frostveil_boss_defeated")):
''',
        '''\tif locked_mire_gate == null or bool(instance.get("drowned_mire_unlocked")) or bool(instance.get("frostveil_boss_defeated")):
''',
        "preserve Drowned gate lock check")
    locked_hollow = '''\tvar locked_hollow_gate: Node3D = instance.get_node_or_null("HollowCitadelGate") as Node3D
	if locked_hollow_gate == null or bool(instance.get("hollow_citadel_unlocked")) or bool(instance.get("drowned_mire_boss_defeated")):
		push_error("Hollow Citadel must remain locked until the Drowned Warden is defeated.")
		instance.queue_free()
		quit(1)
		return
	var locked_hollow_position: Vector3 = player.global_position
	player.global_position = locked_hollow_gate.global_position
	instance.call("_handle_interaction")
	if bool(instance.get("in_hollow_citadel")) or bool(instance.get("hollow_citadel_unlocked")):
		push_error("Hollow Citadel gate opened before the Drowned Warden victory.")
		instance.queue_free()
		quit(1)
		return
	player.global_position = locked_hollow_position
	print("LOCKED_HOLLOW_CITADEL_GATE_SMOKE_OK: access denied before Drowned Warden defeat.")
'''
    smoke = replace_once(smoke, '\tvar locked_frost_gate := instance.get_node_or_null("FrostveilGate") as Node3D\n', locked_hollow + '\tvar locked_frost_gate := instance.get_node_or_null("FrostveilGate") as Node3D\n', "locked Hollow Citadel gate smoke")
    old_reward = '''\tif not bool(instance.get("drowned_mire_boss_defeated")) or player.rift_power.highest_unlocked_form < 4 or int(player.progression.inventory.get("drowned_core", 0)) < 1:
\t\tpush_error("Drowned Warden defeat did not persist, award the Drowned Core and unlock the fourth form.")
'''
    new_reward = '''\tif not bool(instance.get("drowned_mire_boss_defeated")) or not bool(instance.get("hollow_citadel_unlocked")) or player.rift_power.highest_unlocked_form < 3 or int(player.progression.inventory.get("drowned_core", 0)) < 1:
		push_error("Drowned Warden defeat did not persist, award the Drowned Core and unlock Hollow Citadel while reserving form four.")
'''
    smoke = replace_once(smoke, old_reward, new_reward, "Drowned boss final-form progression smoke")
    smoke = replace_once(smoke,
        'print("DROWNED_WARDEN_REWARD_SMOKE_OK: three boss phases, mud/venom attacks, Drowned Core reward, saved victory and form-four unlock.")',
        'print("DROWNED_WARDEN_REWARD_SMOKE_OK: three boss phases, mud/venom attacks, Drowned Core reward, saved victory and Hollow Citadel unlock; final form remains locked.")',
        "Drowned reward smoke description")
    # Insert the complete final-region progression after the Drowned boss victory and before its cache/return flow.
    hollow_smoke = '''\tvar hollow_region: Node3D = instance.get_node_or_null("HollowCitadelRegion") as Node3D
	var hollow_gate: Node3D = instance.get_node_or_null("HollowCitadelGate") as Node3D
	if hollow_region == null or hollow_gate == null or int(hollow_region.get("floating_island_count")) < 3 or int(hollow_region.get("secret_chamber_count")) < 2 or hollow_region.get("guide") == null or hollow_region.get("boss_altar") == null or hollow_region.get("return_portal") == null:
		push_error("Hollow Citadel lacks its fortress, floating isles, secret chambers, guide, altar or return portal.")
		instance.queue_free()
		quit(1)
		return
	if not bool(instance.get("hollow_citadel_unlocked")) or player.rift_power.highest_unlocked_form != 3:
		push_error("Drowned Warden should unlock Hollow Citadel but keep the final form locked.")
		instance.queue_free()
		quit(1)
		return
	player.global_position = hollow_gate.global_position
	var hollow_return_position: Vector3 = player.global_position
	instance.call("_handle_interaction")
	if not bool(instance.get("in_hollow_citadel")) or not hollow_region.visible or mire_region.visible or ember_atmosphere.region_style != "citadel" or player.global_position.distance_to(hollow_region.global_position) > 50.0:
		push_error("Hollow Citadel gate did not transition from Drowned Mire or apply its rift atmosphere.")
		instance.queue_free()
		quit(1)
		return
	var citadel_enemies: Array = hollow_region.get("enemies")
	var active_citadel_guard_count: int = 0
	for citadel_enemy in citadel_enemies:
		if citadel_enemy is TrainingEnemy and (citadel_enemy as TrainingEnemy).activated:
			active_citadel_guard_count += 1
	if active_citadel_guard_count < 2:
		push_error("Hollow Citadel TrainingEnemy guards were not activated on region entry.")
		instance.queue_free()
		quit(1)
		return
	ember_atmosphere.set_weather("rift_storm")
	var rift_particles: Variant = ember_atmosphere.get("rift_particles")
	if rift_particles == null or not bool(rift_particles.get("emitting")):
		push_error("Hollow Citadel rift storm did not emit its visual particle system.")
		instance.queue_free()
		quit(1)
		return
	var citadel_guide: Node3D = hollow_region.get("guide") as Node3D
	player.global_position = citadel_guide.global_position
	instance.call("_handle_interaction")
	if str(instance.get("hollow_citadel_quest_state")) != "active":
		push_error("Saela's three-seal quest did not start.")
		instance.queue_free()
		quit(1)
		return
	var citadel_altar: Node3D = hollow_region.get("boss_altar") as Node3D
	player.global_position = citadel_altar.global_position
	instance.call("_handle_interaction")
	var citadel_boss: Variant = hollow_region.get("boss")
	if citadel_boss == null or bool((citadel_boss as TrainingEnemy).activated):
		push_error("Rift Sovereign must remain sealed before the three Citadel Sigils are found.")
		instance.queue_free()
		quit(1)
		return
	var citadel_seals: Array = hollow_region.get("seals")
	var citadel_seal_ids: Array[String] = []
	for seal_node in citadel_seals:
		if seal_node is VerdantDiscovery:
			citadel_seal_ids.append((seal_node as VerdantDiscovery).discovery_id)
	for required_seal_id: String in ["citadel_sigil_west", "citadel_sigil_east", "citadel_sigil_sky"]:
		if not citadel_seal_ids.has(required_seal_id):
			push_error("Hollow Citadel is missing a required Rift Seal: " + required_seal_id)
			instance.queue_free()
			quit(1)
			return
	for citadel_seal in citadel_seals:
		if not is_instance_valid(citadel_seal):
			continue
		player.global_position = (citadel_seal as Node3D).global_position
		instance.call("_handle_interaction")
	if str(instance.get("hollow_citadel_quest_state")) != "completed":
		push_error("Saela's three-seal quest did not complete after restoring all Citadel Sigils.")
		instance.queue_free()
		quit(1)
		return
	player.global_position = citadel_altar.global_position
	instance.call("_handle_interaction")
	if not bool((citadel_boss as TrainingEnemy).activated):
		push_error("Restoring the three seals did not awaken the Rift Sovereign.")
		instance.queue_free()
		quit(1)
		return
	(citadel_boss as TrainingEnemy).receive_damage(450.0)
	if (citadel_boss as TrainingEnemy).boss_phase != 2:
		push_error("The Rift Sovereign did not enter its second phase.")
		instance.queue_free()
		quit(1)
		return
	(citadel_boss as TrainingEnemy).receive_damage(450.0)
	if (citadel_boss as TrainingEnemy).boss_phase != 3:
		push_error("The Rift Sovereign did not enter its final singularity phase.")
		instance.queue_free()
		quit(1)
		return
	(citadel_boss as TrainingEnemy).receive_damage(99999.0)
	if not bool(instance.get("hollow_citadel_boss_defeated")) or player.rift_power.highest_unlocked_form < 4 or int(player.progression.inventory.get("rift_signet", 0)) < 1:
		push_error("The final boss did not persist victory, award the Rift Signet and unlock the Rift Sovereign form.")
		instance.queue_free()
		quit(1)
		return
	print("HOLLOW_CITADEL_SMOKE_OK: fifth region gate, rift atmosphere, 3 reachable floating ruins, fortress keep, secret chambers, Saela quest and three restored sigils.")
	print("RIFT_SOVEREIGN_REWARD_SMOKE_OK: three final boss phases, unique rift attacks, Rift Signet reward, saved victory and ultimate form-four unlock.")
	var citadel_cache: VerdantTreasureChest = hollow_region.get("chest") as VerdantTreasureChest
	player.global_position = citadel_cache.global_position
	instance.call("_handle_interaction")
	if not citadel_cache.opened or not bool(instance.get("opened_chests").get("RiftglassCache", false)):
		push_error("Riftglass Cache did not open and persist.")
		instance.queue_free()
		quit(1)
		return
	var citadel_portal: Node3D = hollow_region.get("return_portal") as Node3D
	player.global_position = citadel_portal.global_position
	instance.call("_handle_interaction")
	if bool(instance.get("in_hollow_citadel")) or not bool(instance.get("in_drowned_mire")) or hollow_region.visible or not mire_region.visible or ember_atmosphere.region_style != "mire" or not player.global_position.is_equal_approx(hollow_return_position):
		push_error("Hollow Citadel return portal did not restore Drowned Mire and the saved gate position.")
		instance.queue_free()
		quit(1)
		return
	instance.call("_save_progress", false)
	var citadel_save: Dictionary = save_manager.call("load_game")
	var saved_citadel_quests: Dictionary = citadel_save.get("quests", {})
	if not bool(saved_citadel_quests.get("hollow_citadel_boss_defeated", false)) or str(saved_citadel_quests.get("hollow_citadel_quest", "")) != "completed":
		push_error("Hollow Citadel victory and three-seal quest did not persist in the save.")
		instance.queue_free()
		quit(1)
		return
'''
    smoke = replace_once(smoke, '\tvar mire_chest: VerdantTreasureChest = mire_region.get("chest") as VerdantTreasureChest\n', hollow_smoke + '\tvar mire_chest: VerdantTreasureChest = mire_region.get("chest") as VerdantTreasureChest\n', "Hollow Citadel full gameplay smoke insertion")
    smoke = smoke.replace(
        'SMOKE_TEST_OK: connected Verdant Reach, Ember Scar, Frostveil and Drowned Mire regions, four regional bosses, quests, snow/volcanic/mire weather, progression, equipment, save flow and four unique transformation cinematics.',
        'SMOKE_TEST_OK: all five connected regions, five regional bosses, three-seal final quest, rift/frozen/volcanic/mire weather, progression, equipment, save flow and four transformation cinematics.'
    )
    smoke_path.write_text(smoke, encoding="utf-8")
    # Update the Drowned Mire test: its boss opens the final region, not the final transformation.
    drowned_test_path = ROOT / "tests/test_drowned_mire_region.py"
    drowned_test = drowned_test_path.read_text(encoding="utf-8")
    drowned_test = replace_once(drowned_test,
        '''        self.assertIn("player.unlock_transformation(4)", world)
''',
        '''        drowned_callback = world.split("func _on_drowned_boss_defeated() -> void:", 1)[1].split("func _on_hollow_citadel_enemy_defeated", 1)[0]
        self.assertIn("hollow_citadel_unlocked = true", drowned_callback)
        self.assertNotIn("unlock_transformation(4)", drowned_callback)
        self.assertIn("player.unlock_transformation(4)", world)
''', "Drowned progression reserves ultimate form for final boss")
    drowned_test_path.write_text(drowned_test, encoding="utf-8")

def create_tests() -> None:
    test_path = ROOT / "tests/test_hollow_citadel.py"
    test_path.write_text('''"""Regression coverage for the final Hollow Citadel region."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class HollowCitadelTests(unittest.TestCase):
    def test_region_has_fortress_keep_floating_ruins_and_secret_chambers(self):
        region = (ROOT / "scripts/world/hollow_citadel_region.gd").read_text(encoding="utf-8")
        for marker in ("HollowCitadelRiftstoneGround", "HollowCitadelFortress", "FloatingRiftRuins", "RiftstoneProcessionalCauseway", "CitadelMainHallFloor", "CitadelSecretChambers", "RiftSovereignArenaFloor", "CitadelRiftBanner_"):
            self.assertIn(marker, region)

    def test_floating_islands_have_collision_and_walkable_steps(self):
        region = (ROOT / "scripts/world/hollow_citadel_region.gd").read_text(encoding="utf-8")
        for marker in ("FloatingRiftIsland_", "WestFloatingStair_", "EastFloatingStair_", "NorthFloatingStair_", "FloatingIslandCrown_"):
            self.assertIn(marker, region)
        self.assertIn("cylinder_shape.height = height", region)
        self.assertIn("if enemy is TrainingEnemy:", region)
        self.assertIn("(enemy as TrainingEnemy).activated = true", region)

    def test_three_persistent_seals_and_secret_chambers_are_real_content(self):
        region = (ROOT / "scripts/world/hollow_citadel_region.gd").read_text(encoding="utf-8")
        for marker in ("citadel_sigil_west", "citadel_sigil_east", "citadel_sigil_sky", "VerdantDiscovery.new()", "RiftglassCache", "secret_chamber_count: int = 2"):
            self.assertIn(marker, region)

    def test_discovery_rewards_are_granted_exactly_once(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        discovery_branch = world.split("elif nearest is VerdantDiscovery:", 1)[1].split("func _handle_shrine_interaction", 1)[0]
        self.assertEqual(discovery_branch.count("player.grant_progression_reward(discovery.experience_reward, discovery.item_rewards)"), 1)

    def test_five_region_gate_and_final_form_progression_are_in_order(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        drowned_callback = world.split("func _on_drowned_boss_defeated() -> void:", 1)[1].split("func _on_hollow_citadel_enemy_defeated", 1)[0]
        final_callback = world.split("func _on_citadel_boss_defeated() -> void:", 1)[1].split("func _return_to_menu()", 1)[0]
        self.assertIn("not hollow_citadel_unlocked or not drowned_mire_boss_defeated", world)
        self.assertIn("hollow_citadel_unlocked = true", drowned_callback)
        self.assertNotIn("unlock_transformation(4)", drowned_callback)
        self.assertIn("player.unlock_transformation(4)", final_callback)
        self.assertIn("hollow_citadel_boss_defeated", world)

    def test_citadel_boss_has_three_unique_attack_patterns(self):
        boss = (ROOT / "scripts/world/rift_sovereign.gd").read_text(encoding="utf-8")
        for marker in ("rift_cleave", "void_lances", "singularity", "func _choose_attack_pattern", "func _resolve_boss_attack"):
            self.assertIn(marker, boss)

    def test_citadel_uses_its_own_biome_and_weather(self):
        atmosphere = (ROOT / "scripts/systems/world_atmosphere.gd").read_text(encoding="utf-8")
        for marker in ('"citadel"', '"rift_storm"', '"void_ash"', "HollowCitadelRiftParticles", 'region_style == "citadel"'):
            self.assertIn(marker, atmosphere)

    def test_arabic_and_english_citadel_localization_is_present(self):
        locale = (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8")
        for key in ("hollow_citadel_gate", "boss_rift_sovereign", "citadel_guide_offer", "citadel_sigil_west_found", "weather_rift_storm", "rift_signet"):
            self.assertGreaterEqual(locale.count(f'"{key}"'), 2)

    def test_smoke_checks_final_seals_boss_ultimate_form_and_return_save(self):
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        for marker in ("LOCKED_HOLLOW_CITADEL_GATE_SMOKE_OK", "HOLLOW_CITADEL_SMOKE_OK", "RIFT_SOVEREIGN_REWARD_SMOKE_OK", "citadel_sigil_west", "citadel_sigil_east", "citadel_sigil_sky", "hollow_citadel_boss_defeated", "SMOKE_TEST_OK: all five connected regions"):
            self.assertIn(marker, smoke)


if __name__ == "__main__":
    unittest.main()
''', encoding="utf-8")

def main() -> None:
    write_files()
    patch_progression()
    patch_locale()
    patch_atmosphere()
    patch_world()
    patch_drowned_tests_and_smoke()
    create_tests()
    print("HOLLOW_CITADEL_FINAL_REGION_PATCH_APPLIED")

if __name__ == "__main__":
    main()
