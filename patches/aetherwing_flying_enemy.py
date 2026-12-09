#!/usr/bin/env python3
"""Add a genuinely flying, magical Aetherwing enemy and runtime coverage."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "scripts/world/verdant_reach.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"
AETHERWING = ROOT / "scripts/world/aetherwing_caster.gd"
SHARD = ROOT / "scripts/world/aether_shard.gd"

AETHER_SHARD_SOURCE = '''class_name AetherShard
extends Area3D

@export var speed: float = 12.0
@export var damage: float = 7.5
@export var lifetime: float = 3.2

var direction: Vector3 = Vector3.FORWARD
var remaining_lifetime: float = 3.2


func _ready() -> void:
	add_to_group("aether_shards")
	collision_layer = 0
	collision_mask = 1
	monitoring = true
	monitorable = false
	body_entered.connect(_on_body_entered)
	remaining_lifetime = lifetime
	_build_visual()


func launch(origin: Vector3, destination: Vector3, hit_damage: float = 7.5) -> void:
	global_position = origin
	var travel: Vector3 = destination - origin
	direction = travel.normalized() if travel.length_squared() > 0.001 else Vector3.FORWARD
	damage = hit_damage


func _build_visual() -> void:
	var core := MeshInstance3D.new()
	core.name = "AetherShardCore"
	var sphere := SphereMesh.new()
	sphere.radius = 0.145
	sphere.height = 0.29
	sphere.radial_segments = 10
	sphere.rings = 5
	core.mesh = sphere
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = Color(0.50, 0.72, 1.0)
	material.emission_enabled = true
	material.emission = Color(0.35, 0.48, 1.0)
	material.emission_energy_multiplier = 3.6
	core.material_override = material
	add_child(core)

	var halo := MeshInstance3D.new()
	halo.name = "AetherShardHalo"
	var ring := TorusMesh.new()
	ring.inner_radius = 0.14
	ring.outer_radius = 0.19
	ring.rings = 8
	ring.ring_segments = 16
	halo.mesh = ring
	halo.rotation.x = deg_to_rad(64.0)
	var halo_material := StandardMaterial3D.new()
	halo_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	halo_material.albedo_color = Color(0.68, 0.86, 1.0)
	halo_material.emission_enabled = true
	halo_material.emission = Color(0.46, 0.66, 1.0)
	halo_material.emission_energy_multiplier = 2.2
	halo.material_override = halo_material
	add_child(halo)

	var collision := CollisionShape3D.new()
	var shape := SphereShape3D.new()
	shape.radius = 0.17
	collision.shape = shape
	add_child(collision)


func _physics_process(delta: float) -> void:
	remaining_lifetime -= delta
	if remaining_lifetime <= 0.0:
		queue_free()
		return
	global_position += direction * speed * delta


func _on_body_entered(body: Node3D) -> void:
	if body.is_in_group("player") and body.has_method("receive_damage"):
		body.call("receive_damage", damage, global_position)
	queue_free()
'''

AETHERWING_SOURCE = '''class_name AetherwingCaster
extends CharacterBody3D

signal health_changed(current: float, maximum: float)
signal defeated

const ATTACK_VOLLEY: int = 1
const ATTACK_GROUND_NOVA: int = 2

@export var max_health: float = 104.0
@export var flight_speed: float = 5.4
@export var attack_damage: float = 8.0
@export var hover_height: float = 4.35

var health: float = 104.0
var target: Node3D
var activated: bool = false
var attack_cooldown: float = 0.65
var attack_windup: float = 0.0
var attack_type: int = 0
var stagger_time: float = 0.0
var orbit_time: float = 0.0
var orbit_phase: float = 0.0
var locked_target_position: Vector3 = Vector3.ZERO
var body_visual: MeshInstance3D
var eye_material: StandardMaterial3D
var core_material: StandardMaterial3D
var attack_telegraph: MeshInstance3D
var telegraph_material: StandardMaterial3D
var orbiting_crystals: Array[MeshInstance3D] = []
var wing_nodes: Array[MeshInstance3D] = []


func _ready() -> void:
	add_to_group("enemies")
	collision_layer = 2
	collision_mask = 1
	health = max_health
	_build_character()
	_build_collision()
	_build_attack_telegraph()
	health_changed.emit(health, max_health)


func activate_against(player: Node3D) -> void:
	target = player
	activated = true
	orbit_phase = float(get_instance_id() % 628) * 0.01


func _build_character() -> void:
	var mantle := StandardMaterial3D.new()
	mantle.albedo_color = Color(0.095, 0.12, 0.26)
	mantle.metallic = 0.52
	mantle.roughness = 0.32
	mantle.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mantle.albedo_color.a = 0.92

	core_material = StandardMaterial3D.new()
	core_material.albedo_color = Color(0.36, 0.54, 1.0)
	core_material.metallic = 0.22
	core_material.roughness = 0.18
	core_material.emission_enabled = true
	core_material.emission = Color(0.28, 0.45, 1.0)
	core_material.emission_energy_multiplier = 2.2

	eye_material = StandardMaterial3D.new()
	eye_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	eye_material.albedo_color = Color(0.92, 0.88, 1.0)
	eye_material.emission_enabled = true
	eye_material.emission = Color(0.55, 0.65, 1.0)
	eye_material.emission_energy_multiplier = 2.8

	body_visual = MeshInstance3D.new()
	body_visual.name = "AetherwingSpectralMantle"
	var mantle_mesh := SphereMesh.new()
	mantle_mesh.radius = 0.46
	mantle_mesh.height = 1.05
	mantle_mesh.radial_segments = 12
	mantle_mesh.rings = 7
	body_visual.mesh = mantle_mesh
	body_visual.position.y = -0.06
	body_visual.scale = Vector3(0.78, 1.28, 0.8)
	body_visual.material_override = mantle
	body_visual.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(body_visual)

	var core := MeshInstance3D.new()
	core.name = "AetherHeart"
	var core_mesh := SphereMesh.new()
	core_mesh.radius = 0.29
	core_mesh.height = 0.58
	core_mesh.radial_segments = 12
	core_mesh.rings = 7
	core.mesh = core_mesh
	core.material_override = core_material
	core.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(core)

	var face := MeshInstance3D.new()
	face.name = "AetherMask"
	var mask_mesh := PrismMesh.new()
	mask_mesh.size = Vector3(0.46, 0.40, 0.20)
	face.mesh = mask_mesh
	face.position = Vector3(0.0, 0.24, -0.34)
	face.material_override = mantle
	face.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(face)

	for side: float in [-1.0, 1.0]:
		var eye := MeshInstance3D.new()
		var eye_mesh := SphereMesh.new()
		eye_mesh.radius = 0.052
		eye_mesh.height = 0.10
		eye.mesh = eye_mesh
		eye.position = Vector3(side * 0.105, 0.23, -0.445)
		eye.material_override = eye_material
		eye.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(eye)

		var wing := MeshInstance3D.new()
		wing.name = "AetherWing_%s" % ("Left" if side < 0.0 else "Right")
		var wing_mesh := PrismMesh.new()
		wing_mesh.size = Vector3(0.24, 0.95, 0.38)
		wing.mesh = wing_mesh
		wing.position = Vector3(side * 0.52, 0.12, 0.08)
		wing.rotation.z = side * -0.38
		wing.rotation.x = deg_to_rad(18.0)
		wing.material_override = core_material
		wing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(wing)
		wing_nodes.append(wing)

		var crystal := MeshInstance3D.new()
		crystal.name = "OrbitingAetherCrystal"
		var crystal_mesh := PrismMesh.new()
		crystal_mesh.size = Vector3(0.20, 0.46, 0.20)
		crystal.mesh = crystal_mesh
		crystal.position = Vector3(side * 0.88, 0.16, 0.0)
		crystal.rotation.z = side * 0.28
		crystal.material_override = core_material
		crystal.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(crystal)
		orbiting_crystals.append(crystal)

	var halo := MeshInstance3D.new()
	halo.name = "AetherHalo"
	var halo_mesh := TorusMesh.new()
	halo_mesh.inner_radius = 0.48
	halo_mesh.outer_radius = 0.56
	halo_mesh.rings = 18
	halo_mesh.ring_segments = 8
	halo.mesh = halo_mesh
	halo.position.y = 0.52
	halo.rotation.x = deg_to_rad(68.0)
	halo.material_override = eye_material
	halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(halo)


func _build_collision() -> void:
	var collision := CollisionShape3D.new()
	collision.name = "AetherwingCollision"
	var shape := SphereShape3D.new()
	shape.radius = 0.62
	collision.shape = shape
	collision.position.y = 0.02
	add_child(collision)


func _build_attack_telegraph() -> void:
	attack_telegraph = MeshInstance3D.new()
	attack_telegraph.name = "AetherAttackTelegraph"
	attack_telegraph.top_level = true
	attack_telegraph.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var ring := TorusMesh.new()
	ring.inner_radius = 0.58
	ring.outer_radius = 0.76
	ring.rings = 12
	ring.ring_segments = 28
	attack_telegraph.mesh = ring
	attack_telegraph.visible = false
	telegraph_material = StandardMaterial3D.new()
	telegraph_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	telegraph_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	telegraph_material.albedo_color = Color(0.48, 0.64, 1.0, 0.94)
	telegraph_material.emission_enabled = true
	telegraph_material.emission = Color(0.24, 0.42, 1.0)
	telegraph_material.emission_energy_multiplier = 2.5
	attack_telegraph.material_override = telegraph_material
	add_child(attack_telegraph)


func _process(delta: float) -> void:
	orbit_time += delta
	if body_visual != null:
		body_visual.position.y = -0.06 + sin(orbit_time * 2.6) * 0.12
	for index: int in range(wing_nodes.size()):
		var wing: MeshInstance3D = wing_nodes[index]
		if is_instance_valid(wing):
			var side: float = -1.0 if index == 0 else 1.0
			wing.rotation.z = side * -0.38 + sin(orbit_time * 9.0 + float(index) * PI) * 0.24
			wing.rotation.x = deg_to_rad(18.0) + cos(orbit_time * 9.0 + float(index) * PI) * 0.16
	for index: int in range(orbiting_crystals.size()):
		var crystal: MeshInstance3D = orbiting_crystals[index]
		if is_instance_valid(crystal):
			crystal.rotate_y(delta * (1.8 if index == 0 else -1.5))
			crystal.position.y = 0.16 + sin(orbit_time * 3.2 + float(index) * PI) * 0.16


func _physics_process(delta: float) -> void:
	attack_cooldown = maxf(0.0, attack_cooldown - delta)
	stagger_time = maxf(0.0, stagger_time - delta)

	if attack_windup > 0.0:
		attack_windup = maxf(0.0, attack_windup - delta)
		velocity = velocity.move_toward(Vector3.ZERO, 8.0 * delta)
		if attack_windup <= 0.0:
			attack_telegraph.visible = false
			_resolve_attack_window()
	elif activated and is_instance_valid(target):
		orbit_phase += delta * 0.52
		var orbit_radius: float = 6.8 + sin(orbit_phase * 1.35) * 2.2
		var orbit_goal := target.global_position + Vector3(
			cos(orbit_phase) * orbit_radius,
			hover_height + sin(orbit_phase * 1.35) * 0.42,
			sin(orbit_phase) * orbit_radius
		)
		var displacement := orbit_goal - global_position
		var desired_velocity := Vector3.ZERO
		if displacement.length() > 0.18:
			var speed := flight_speed * (0.55 if stagger_time > 0.0 else 1.0)
			desired_velocity = displacement.normalized() * minf(speed, displacement.length() * 1.5)
		velocity = velocity.move_toward(desired_velocity, 9.0 * delta)

		var facing := target.global_position - global_position
		facing.y = 0.0
		if facing.length_squared() > 0.01:
			rotation.y = lerp_angle(rotation.y, atan2(-facing.x, -facing.z), delta * 4.5)

		var horizontal_distance := Vector2(facing.x, facing.z).length()
		if stagger_time <= 0.0 and attack_cooldown <= 0.0:
			if horizontal_distance <= 5.5:
				_begin_ground_nova()
			elif horizontal_distance <= 16.0:
				_begin_aether_volley()
	else:
		velocity = velocity.move_toward(Vector3.ZERO, 7.0 * delta)

	move_and_slide()


func _begin_aether_volley() -> void:
	attack_type = ATTACK_VOLLEY
	attack_windup = 0.92
	locked_target_position = target.global_position + Vector3.UP * 0.82
	_show_attack_telegraph(false)
	if core_material != null:
		core_material.emission_energy_multiplier = 4.2


func _begin_ground_nova() -> void:
	attack_type = ATTACK_GROUND_NOVA
	attack_windup = 0.84
	locked_target_position = target.global_position
	locked_target_position.y += 0.08
	_show_attack_telegraph(true)
	if core_material != null:
		core_material.emission_energy_multiplier = 4.8


func _show_attack_telegraph(is_nova: bool) -> void:
	var ring := attack_telegraph.mesh as TorusMesh
	if is_nova:
		ring.inner_radius = 1.72
		ring.outer_radius = 1.95
		telegraph_material.albedo_color = Color(1.0, 0.34, 0.74, 0.94)
		telegraph_material.emission = Color(1.0, 0.12, 0.62)
		attack_telegraph.global_position = locked_target_position
	else:
		ring.inner_radius = 0.58
		ring.outer_radius = 0.76
		telegraph_material.albedo_color = Color(0.48, 0.68, 1.0, 0.94)
		telegraph_material.emission = Color(0.24, 0.42, 1.0)
		attack_telegraph.global_position = locked_target_position - Vector3.UP * 0.74
	attack_telegraph.visible = true


func _resolve_attack_window() -> void:
	match attack_type:
		ATTACK_VOLLEY:
			_fire_aether_volley()
			attack_cooldown = 2.35
		ATTACK_GROUND_NOVA:
			_fire_ground_nova()
			attack_cooldown = 2.8
	attack_type = 0
	if core_material != null:
		core_material.emission_energy_multiplier = 2.2


func _fire_aether_volley() -> void:
	var origin := global_position
	var central_direction := locked_target_position - origin
	central_direction.y += 0.18
	if central_direction.length_squared() < 0.01:
		central_direction = Vector3.FORWARD
	central_direction = central_direction.normalized()
	var side := Vector3.UP.cross(central_direction).normalized()
	if side.length_squared() < 0.01:
		side = Vector3.RIGHT
	for offset: float in [-0.66, 0.0, 0.66]:
		var destination := locked_target_position + side * offset
		_launch_aether_shard(origin, destination, 7.5)
	RiftCombatFX.spawn_impact(get_parent(), global_position, Color(0.44, 0.62, 1.0), 0.7)


func _fire_ground_nova() -> void:
	if is_instance_valid(target) and target.has_method("receive_damage"):
		var distance_to_mark := target.global_position.distance_to(locked_target_position)
		if distance_to_mark <= 2.2:
			target.call("receive_damage", attack_damage + 5.0, global_position)
	RiftCombatFX.spawn_impact(get_parent(), locked_target_position + Vector3.UP * 0.9, Color(1.0, 0.36, 0.78), 1.45)


func _launch_aether_shard(origin: Vector3, destination: Vector3, hit_damage: float) -> void:
	var shard_script := load("res://scripts/world/aether_shard.gd") as Script
	if shard_script == null:
		return
	var shard := shard_script.new() as Area3D
	if shard == null:
		return
	var projectile_parent: Node = get_tree().current_scene
	if projectile_parent == null:
		projectile_parent = get_parent()
	if projectile_parent == null:
		projectile_parent = self
	projectile_parent.add_child(shard)
	shard.call("launch", origin, destination, hit_damage)


func apply_knockback(direction: Vector3, strength: float = 3.4) -> void:
	if direction.length_squared() > 0.001:
		velocity += direction.normalized() * strength


func receive_damage(amount: float) -> void:
	if health <= 0.0 or amount <= 0.0:
		return
	RiftCombatFX.spawn_impact(get_parent(), global_position, Color(0.54, 0.72, 1.0), clampf(amount / 22.0, 0.65, 1.8))
	health = maxf(0.0, health - amount)
	if body_visual != null:
		var hit_tween := create_tween()
		hit_tween.tween_property(body_visual, "scale", Vector3(1.18, 0.84, 1.18), 0.055)
		hit_tween.tween_property(body_visual, "scale", Vector3.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if amount >= 18.0:
		stagger_time = 0.72
		attack_windup = 0.0
		attack_type = 0
		attack_telegraph.visible = false
		velocity += Vector3.UP * 1.3
		if core_material != null:
			core_material.emission_energy_multiplier = 1.2
	health_changed.emit(health, max_health)
	if health <= 0.0:
		RiftCombatFX.spawn_defeat(get_parent(), global_position, Color(0.54, 0.72, 1.0))
		defeated.emit()
		queue_free()
'''

def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor, found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    AETHER_SHARD_SOURCE_BLOCK = AETHER_SHARD_SOURCE
    AETHERWING_SOURCE_BLOCK = AETHERWING_SOURCE
    if not SHARD.exists() or SHARD.read_text(encoding="utf-8") != AETHER_SHARD_SOURCE_BLOCK:
        SHARD.write_text(AETHER_SHARD_SOURCE_BLOCK, encoding="utf-8")
    if not AETHERWING.exists() or AETHERWING.read_text(encoding="utf-8") != AETHERWING_SOURCE_BLOCK:
        AETHERWING.write_text(AETHERWING_SOURCE_BLOCK, encoding="utf-8")

    world = WORLD.read_text(encoding="utf-8")
    spawn_anchor = '\t\t\tarcher.defeated.connect(_on_field_enemy_defeated)\n'
    spawn_block = '''\tvar aetherwing_script: Script = load("res://scripts/world/aetherwing_caster.gd") as Script
\tif aetherwing_script != null:
\t\tvar aetherwing := aetherwing_script.new() as Node3D
\t\tif aetherwing != null:
\t\t\taetherwing.name = "RootVaultAetherwingCaster"
\t\t\taetherwing.position = Vector3(55.0, -13.72, 31.5)
\t\t\taetherwing.add_to_group("root_dungeon_enemies")
\t\t\tadd_child(aetherwing)
\t\t\taetherwing.call("activate_against", player)
\t\t\taetherwing.connect("health_changed", Callable(self, "_on_enemy_health_changed"))
\t\t\taetherwing.connect("defeated", Callable(self, "_on_field_enemy_defeated"))

'''
    world = replace_once(world, spawn_anchor, spawn_anchor + spawn_block, "Aetherwing Root Vault spawn integration")
    WORLD.write_text(world, encoding="utf-8")

    smoke = SMOKE.read_text(encoding="utf-8")
    dungeon_anchor = '''\tif not bool(instance.get("in_root_dungeon")) or player.global_position.y > -15.0 or instance.get_tree().get_nodes_in_group("root_dungeon_enemies").size() < 2:
\t\tpush_error("The root-vault entrance did not transport the player into the combat-ready dungeon.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    dungeon_replacement = '''\tvar spawned_aetherwing := instance.get_node_or_null("RootVaultAetherwingCaster") as CharacterBody3D
\tvar root_enemy_count: int = instance.get_tree().get_nodes_in_group("root_dungeon_enemies").size()
\tif not bool(instance.get("in_root_dungeon")) or player.global_position.y > -15.0 or root_enemy_count < 3 or spawned_aetherwing == null or spawned_aetherwing.global_position.y < player.global_position.y + 3.0:
\t\tpush_error("The Root Vault did not spawn its three ground enemies plus the distinct hovering Aetherwing caster.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    if dungeon_replacement not in smoke:
        smoke = replace_once(smoke, dungeon_anchor, dungeon_replacement, "live Aetherwing Root Vault spawn smoke")
        SMOKE.write_text(smoke, encoding="utf-8")
    marker = '\tprint("ENEMY_TELEGRAPH_SMOKE_OK: melee range warning, stagger cancellation, ranged impact marker and dodgeable fixed aim.")\n'
    runtime_test = '''\n\t# The Aetherwing is a flying magical role, not a recoloured ground stalker.
\tvar aetherwing_script := load("res://scripts/world/aetherwing_caster.gd") as Script
\tif aetherwing_script == null:
\t\tpush_error("The flying Aetherwing Caster script could not be loaded.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar aetherwing := aetherwing_script.new() as CharacterBody3D
\tif aetherwing == null:
\t\tpush_error("The Aetherwing did not instantiate as a 3D flying combatant.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\taetherwing.name = "AetherwingSmokeProbe"
\tinstance.add_child(aetherwing)
\taetherwing.global_position = player.global_position + Vector3(0.0, 4.35, -10.0)
\taetherwing.call("activate_against", player)
\taetherwing.set("attack_cooldown", 0.0)
\taetherwing.call("_physics_process", 0.016)
\tvar aether_telegraph := aetherwing.get_node_or_null("AetherAttackTelegraph") as MeshInstance3D
\tif aether_telegraph == null or not aether_telegraph.visible or int(aetherwing.get("attack_type")) != 1 or float(aetherwing.get("attack_windup")) <= 0.0 or aetherwing.global_position.y < player.global_position.y + 3.0:
\t\tpush_error("The flying caster did not hover above the player and telegraph its ranged aether volley.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\taetherwing.call("receive_damage", 24.0)
\tif aether_telegraph.visible or float(aetherwing.get("attack_windup")) > 0.0:
\t\tpush_error("A heavy stagger did not cancel the Aetherwing's charged spell.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\taetherwing.global_position = player.global_position + Vector3(0.0, 4.1, -4.0)
\taetherwing.set("stagger_time", 0.0)
\taetherwing.set("attack_cooldown", 0.0)
\taetherwing.call("_physics_process", 0.016)
\tif not aether_telegraph.visible or int(aetherwing.get("attack_type")) != 2 or not str(aetherwing.name).contains("Aetherwing"):
\t\tpush_error("The Aetherwing did not switch to its close-range ground nova telegraph.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar player_position_before_nova: Vector3 = player.global_position
\tvar player_health_before_nova: float = float(player.get("health"))
\tplayer.global_position += Vector3(3.4, 0.0, 0.0)
\taetherwing.call("_physics_process", 0.90)
\tif float(player.get("health")) < player_health_before_nova:
\t\tpush_error("The delayed ground nova hit the player after they dodged clear of the marked circle.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = player_position_before_nova
\taetherwing.set("locked_target_position", player.global_position + Vector3.UP * 0.82)
\taetherwing.call("_fire_aether_volley")
\tawait process_frame
\tvar aether_shards: Array[Node] = get_nodes_in_group("aether_shards")
\tif aether_shards.size() < 3:
\t\tpush_error("The Aetherwing's multi-projectile spell did not launch three real AetherShard projectiles.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tfor shard_node: Node in aether_shards:
\t\tshard_node.queue_free()
\t\taetherwing.queue_free()
\tprint("AETHERWING_FLYING_MAGIC_SMOKE_OK: true hover, ranged volley tell, interruptible windup, dodgeable ground nova and three live projectiles.")
'''
    if "AETHERWING_FLYING_MAGIC_SMOKE_OK" not in smoke:
        if smoke.count(marker) != 1:
            raise SystemExit(f"Expected exactly one enemy-telegraph runtime marker, found {smoke.count(marker)}.")
        smoke = smoke.replace(marker, marker + runtime_test, 1)
        SMOKE.write_text(smoke, encoding="utf-8")

    # Verify both new scripts, the real world spawn, and the runtime acceptance path.
    wing = AETHERWING.read_text(encoding="utf-8")
    shard = SHARD.read_text(encoding="utf-8")
    world_check = WORLD.read_text(encoding="utf-8")
    smoke_check = SMOKE.read_text(encoding="utf-8")
    for marker in (
        "wing_nodes.append(wing)",
        "wing.rotation.z = side * -0.38 + sin(orbit_time * 9.0 + float(index) * PI) * 0.24",
        "func _begin_aether_volley() -> void:",
        "func _begin_ground_nova() -> void:",
        "func _fire_aether_volley() -> void:",
        "func _fire_ground_nova() -> void:",
        "hover_height: float = 4.35",
        "var orbit_radius: float = 6.8 + sin(orbit_phase * 1.35) * 2.2",
        "cos(orbit_phase) * orbit_radius",
        "sin(orbit_phase) * orbit_radius",
        "orbit_goal",
        "attack_telegraph.visible = true",
        "stagger_time = 0.72",
    ):
        if marker not in wing:
            raise SystemExit(f"Missing Aetherwing role mechanic: {marker}")
    for marker in (
        'class_name AetherShard',
        'add_to_group("aether_shards")',
        'body.call("receive_damage", damage, global_position)',
    ):
        if marker not in shard:
            raise SystemExit(f"Missing AetherShard projectile behaviour: {marker}")
    for marker in (
        'load("res://scripts/world/aetherwing_caster.gd")',
        'aetherwing.position = Vector3(55.0, -13.72, 31.5)',
        'aetherwing.add_to_group("root_dungeon_enemies")',
        'aetherwing.connect("defeated", Callable(self, "_on_field_enemy_defeated"))',
    ):
        if marker not in world_check:
            raise SystemExit(f"Missing Root Vault flying enemy integration: {marker}")
    for marker in (
        "AETHERWING_FLYING_MAGIC_SMOKE_OK",
        "attack_windup",
        "aether_shards.size() < 3",
        "ground nova hit the player after they dodged clear",
    ):
        if marker not in smoke_check:
            raise SystemExit(f"Missing Aetherwing runtime acceptance condition: {marker}")
    print("AETHERWING_FLYING_MAGICAL_ENEMY_AND_DODGEABLE_ATTACKS_APPLIED")


if __name__ == "__main__":
    main()
