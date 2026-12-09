"""Replace primitive forest props with real Quaternius GLBs and spatial MultiMesh batches."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "scripts" / "world" / "verdant_reach.gd"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


TOP_LEVEL = r'''
# Production environment art: Quaternius Stylized Nature MegaKit Standard (CC0).
const QUATERNIUS_NATURE_ROOT: String = "res://assets/world/quaternius/nature/"
const NATURE_BATCH_CELL_SIZE: float = 36.0
const NATURE_TREE_VARIANTS: Array[String] = [
	"CommonTree_1.glb", "CommonTree_2.glb", "CommonTree_3.glb",
	"Pine_1.glb", "Pine_2.glb", "TwistedTree_1.glb",
	"TwistedTree_2.glb", "DeadTree_1.glb"
]
const NATURE_ROCK_VARIANTS: Array[String] = [
	"Rock_Medium_1.glb", "Rock_Medium_2.glb", "RockPath_Round_Small_1.glb"
]
var _nature_asset_profiles: Dictionary = {}
var _nature_batch_transforms: Dictionary = {}
var _nature_batch_assets: Dictionary = {}
var _nature_batch_cells: Dictionary = {}
var _nature_collision_body: StaticBody3D
var _production_tree_count: int = 0
var _production_rock_count: int = 0
var _procedural_tree_fallback_count: int = 0
var _procedural_rock_fallback_count: int = 0
var _production_nature_instance_count: int = 0
'''

TREE_WRAPPER = r'''func _spawn_tree(at: Vector3, scale_value: float, rng: RandomNumberGenerator) -> void:
	var roll: float = rng.randf()
	var asset_name: String = "CommonTree_1.glb"
	if roll < 0.19:
		asset_name = "CommonTree_1.glb"
	elif roll < 0.37:
		asset_name = "CommonTree_2.glb"
	elif roll < 0.54:
		asset_name = "CommonTree_3.glb"
	elif roll < 0.68:
		asset_name = "Pine_1.glb"
	elif roll < 0.80:
		asset_name = "Pine_2.glb"
	elif roll < 0.90:
		asset_name = "TwistedTree_1.glb"
	elif roll < 0.96:
		asset_name = "TwistedTree_2.glb"
	else:
		asset_name = "DeadTree_1.glb"
	var profile: Dictionary = _get_nature_asset_profile(asset_name)
	var source_height: float = float(profile.get("height", 0.0))
	if source_height <= 0.01 or profile.is_empty():
		_procedural_tree_fallback_count += 1
		_spawn_tree_procedural_fallback(at, scale_value, rng)
		return
	var target_height: float = rng.randf_range(4.8, 7.0) * scale_value
	var model_scale: float = target_height / source_height
	var yaw: float = rng.randf_range(-PI, PI)
	var model_transform := Transform3D(
		Basis.from_euler(Vector3(0.0, yaw, 0.0)).scaled(Vector3.ONE * model_scale),
		at
	)
	_queue_nature_instance(asset_name, model_transform)
	_add_nature_tree_collision(at, yaw, target_height)
	_production_tree_count += 1

'''

ROCK_WRAPPER = r'''func _spawn_rock(at: Vector3, scale_value: float, rng: RandomNumberGenerator) -> void:
	var asset_name: String = NATURE_ROCK_VARIANTS[rng.randi_range(0, NATURE_ROCK_VARIANTS.size() - 1)]
	var profile: Dictionary = _get_nature_asset_profile(asset_name)
	var source_height: float = float(profile.get("height", 0.0))
	if source_height <= 0.01 or profile.is_empty():
		_procedural_rock_fallback_count += 1
		_spawn_rock_procedural_fallback(at, scale_value, rng)
		return
	var target_height: float = rng.randf_range(0.85, 1.55) * scale_value
	if asset_name == "RockPath_Round_Small_1.glb":
		target_height *= 0.72
	var model_scale: float = target_height / source_height
	var yaw: float = rng.randf_range(-PI, PI)
	var model_transform := Transform3D(
		Basis.from_euler(Vector3(rng.randf_range(-0.08, 0.08), yaw, rng.randf_range(-0.08, 0.08))).scaled(Vector3.ONE * model_scale),
		at
	)
	_queue_nature_instance(asset_name, model_transform)
	_add_nature_rock_collision(at, target_height)
	_production_rock_count += 1

'''

HELPERS = r'''
func _spawn_nature_detail_scatter(rng: RandomNumberGenerator) -> void:
	var scatter_specs: Array[Dictionary] = [
		{"file": "Bush_Common.glb", "count": 46, "min_height": 0.78, "max_height": 1.34},
		{"file": "Bush_Common_Flowers.glb", "count": 24, "min_height": 0.78, "max_height": 1.18},
		{"file": "Fern_1.glb", "count": 76, "min_height": 0.42, "max_height": 0.86},
		{"file": "Flower_3_Group.glb", "count": 44, "min_height": 0.45, "max_height": 0.78},
		{"file": "Flower_4_Group.glb", "count": 36, "min_height": 0.45, "max_height": 0.78},
		{"file": "Grass_Common_Short.glb", "count": 220, "min_height": 0.16, "max_height": 0.32},
		{"file": "Mushroom_Common.glb", "count": 24, "min_height": 0.30, "max_height": 0.58},
		{"file": "RockPath_Round_Small_1.glb", "count": 34, "min_height": 0.38, "max_height": 0.68}
	]
	for spec: Dictionary in scatter_specs:
		var asset_name: String = str(spec["file"])
		var profile: Dictionary = _get_nature_asset_profile(asset_name)
		var source_height: float = float(profile.get("height", 0.0))
		if source_height <= 0.01:
			continue
		for index in range(int(spec["count"])):
			var x: float = rng.randf_range(-66.0, 66.0)
			var z: float = rng.randf_range(-66.0, 66.0)
			if not _is_nature_scatter_position_open(x, z):
				continue
			var target_height: float = rng.randf_range(float(spec["min_height"]), float(spec["max_height"]))
			var model_scale: float = target_height / source_height
			var yaw: float = rng.randf_range(-PI, PI)
			var model_transform := Transform3D(
				Basis.from_euler(Vector3(0.0, yaw, 0.0)).scaled(Vector3.ONE * model_scale),
				Vector3(x, 0.0, z)
			)
			_queue_nature_instance(asset_name, model_transform)

func _is_nature_scatter_position_open(x: float, z: float) -> bool:
	# Keep the river corridor, main road, hamlet and shrine approach readable.
	if absf(x) < 4.1:
		return false
	if x < -12.0 and x > -22.0 and z > -54.0 and z < 45.0:
		return false
	if x >= 19.0 and x <= 50.0 and z >= 5.0 and z <= 36.0:
		return false
	if x > -7.0 and x < 8.0 and z > -22.0 and z < -12.0:
		return false
	return true

func _get_nature_asset_profile(asset_name: String) -> Dictionary:
	if _nature_asset_profiles.has(asset_name):
		return _nature_asset_profiles[asset_name] as Dictionary
	var packed_scene: PackedScene = load(QUATERNIUS_NATURE_ROOT + asset_name) as PackedScene
	if packed_scene == null:
		push_warning("Missing Quaternius nature asset: " + asset_name)
		return {}
	var preview: Node3D = packed_scene.instantiate() as Node3D
	if preview == null:
		push_warning("Quaternius nature GLB root is not Node3D: " + asset_name)
		return {}
	add_child(preview)
	var parts: Array[Dictionary] = []
	var bounds := AABB()
	var has_bounds: bool = false
	var mesh_nodes: Array[Node] = preview.find_children("*", "MeshInstance3D", true, false)
	for candidate: Node in mesh_nodes:
		var mesh_node: MeshInstance3D = candidate as MeshInstance3D
		if mesh_node == null or mesh_node.mesh == null:
			continue
		var local_transform: Transform3D = _nature_relative_transform(preview, mesh_node)
		var transformed_bounds: AABB = local_transform * mesh_node.get_aabb()
		if not has_bounds:
			bounds = transformed_bounds
			has_bounds = true
		else:
			bounds = bounds.merge(transformed_bounds)
		var materials: Array[Material] = []
		for surface_index in range(mesh_node.mesh.get_surface_count()):
			var surface_material: Material = mesh_node.get_surface_override_material(surface_index)
			if surface_material == null:
				surface_material = mesh_node.mesh.surface_get_material(surface_index)
			materials.append(surface_material)
		var mesh_copy: Mesh = mesh_node.mesh.duplicate(true) as Mesh
		if mesh_copy is ArrayMesh:
			for surface_index in range(materials.size()):
				if materials[surface_index] != null:
					(mesh_copy as ArrayMesh).surface_set_material(surface_index, materials[surface_index])
		parts.append({
			"mesh": mesh_copy,
			"transform": local_transform,
			"material_override": mesh_node.material_override,
			"materials": materials,
			"cast_shadow": mesh_node.cast_shadow
		})
	preview.queue_free()
	if not has_bounds or parts.is_empty() or bounds.size.y <= 0.01:
		push_warning("Quaternius asset has no usable mesh bounds: " + asset_name)
		return {}
	var profile := {"parts": parts, "height": bounds.size.y, "bounds": bounds}
	_nature_asset_profiles[asset_name] = profile
	return profile

func _nature_relative_transform(root_node: Node3D, leaf_node: Node3D) -> Transform3D:
	var chain: Array[Transform3D] = []
	var current: Node = leaf_node
	while current != root_node:
		if not (current is Node3D):
			return Transform3D.IDENTITY
		chain.append((current as Node3D).transform)
		current = current.get_parent()
		if current == null:
			return Transform3D.IDENTITY
	var result := Transform3D.IDENTITY
	for index in range(chain.size() - 1, -1, -1):
		result = result * chain[index]
	return result

func _queue_nature_instance(asset_name: String, world_transform: Transform3D) -> void:
	var cell_x: int = clampi(int(floor((world_transform.origin.x + 72.0) / NATURE_BATCH_CELL_SIZE)), 0, 3)
	var cell_z: int = clampi(int(floor((world_transform.origin.z + 72.0) / NATURE_BATCH_CELL_SIZE)), 0, 3)
	var key: String = "%s|%d|%d" % [asset_name, cell_x, cell_z]
	if not _nature_batch_transforms.has(key):
		_nature_batch_transforms[key] = []
		_nature_batch_assets[key] = asset_name
		_nature_batch_cells[key] = Vector2i(cell_x, cell_z)
	var instances: Array = _nature_batch_transforms[key]
	instances.append(world_transform)
	_nature_batch_transforms[key] = instances
	_production_nature_instance_count += 1

func _flush_nature_batches() -> void:
	var batch_keys: Array = _nature_batch_transforms.keys()
	batch_keys.sort()
	for key_variant: Variant in batch_keys:
		var key: String = str(key_variant)
		var asset_name: String = str(_nature_batch_assets[key])
		var profile: Dictionary = _get_nature_asset_profile(asset_name)
		if profile.is_empty():
			continue
		var cell: Vector2i = _nature_batch_cells[key] as Vector2i
		var instances: Array = _nature_batch_transforms[key]
		var parts: Array = profile["parts"]
		for part_index in range(parts.size()):
			var part: Dictionary = parts[part_index]
			var source_mesh: Mesh = part["mesh"] as Mesh
			if source_mesh == null:
				continue
			var multimesh := MultiMesh.new()
			multimesh.transform_format = MultiMesh.TRANSFORM_3D
			multimesh.mesh = source_mesh
			multimesh.instance_count = instances.size()
			multimesh.custom_aabb = AABB(
				Vector3(float(cell.x) * NATURE_BATCH_CELL_SIZE - 74.0, -3.0, float(cell.y) * NATURE_BATCH_CELL_SIZE - 74.0),
				Vector3(NATURE_BATCH_CELL_SIZE + 4.0, 36.0, NATURE_BATCH_CELL_SIZE + 4.0)
			)
			var local_transform: Transform3D = part["transform"] as Transform3D
			for instance_index in range(instances.size()):
				var base_transform: Transform3D = instances[instance_index] as Transform3D
				multimesh.set_instance_transform(instance_index, base_transform * local_transform)
			var batch := MultiMeshInstance3D.new()
			batch.name = "Quaternius_" + asset_name.get_basename() + "_Cell_%d_%d_Part_%d" % [cell.x, cell.y, part_index]
			batch.multimesh = multimesh
			batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if bool(part.get("cast_shadow", true)) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var override_material: Material = part.get("material_override") as Material
			if override_material != null:
				batch.material_override = override_material
			batch.add_to_group("production_nature_batches")
			batch.set_meta("nature_asset", asset_name)
			batch.set_meta("nature_instance_count", instances.size())
			add_child(batch)
	print(
		"PRODUCTION_NATURE_BATCHES_READY batches=", get_tree().get_nodes_in_group("production_nature_batches").size(),
		" instances=", _production_nature_instance_count,
		" trees=", _production_tree_count,
		" rocks=", _production_rock_count,
		" procedural_fallbacks=", _procedural_tree_fallback_count + _procedural_rock_fallback_count
	)

func _ensure_nature_collision_body() -> StaticBody3D:
	if is_instance_valid(_nature_collision_body):
		return _nature_collision_body
	_nature_collision_body = StaticBody3D.new()
	_nature_collision_body.name = "NatureCollisionBodies"
	_nature_collision_body.collision_layer = 1
	_nature_collision_body.collision_mask = 1
	add_child(_nature_collision_body)
	return _nature_collision_body

func _add_nature_tree_collision(at: Vector3, yaw: float, target_height: float) -> void:
	var collision := CollisionShape3D.new()
	collision.name = "QuaterniusTreeCollider"
	var shape := CapsuleShape3D.new()
	shape.radius = clampf(target_height * 0.065, 0.22, 0.43)
	shape.height = maxf(target_height * 0.52, shape.radius * 2.0)
	collision.shape = shape
	collision.transform = Transform3D(
		Basis.from_euler(Vector3(0.0, yaw, 0.0)),
		at + Vector3(0.0, shape.height * 0.38, 0.0)
	)
	_ensure_nature_collision_body().add_child(collision)

func _add_nature_rock_collision(at: Vector3, target_height: float) -> void:
	var collision := CollisionShape3D.new()
	collision.name = "QuaterniusRockCollider"
	var shape := SphereShape3D.new()
	shape.radius = maxf(target_height * 0.32, 0.18)
	collision.shape = shape
	collision.position = at + Vector3(0.0, target_height * 0.18, 0.0)
	_ensure_nature_collision_body().add_child(collision)
'''


def main() -> None:
    source = WORLD.read_text(encoding="utf-8")
    if "PRODUCTION_NATURE_BATCH_PIPELINE" in source:
        print("PRODUCTION_NATURE_INTEGRATION_ALREADY_APPLIED")
        return

    source = replace_once(
        source,
        'var ember_scar_return_position: Vector3 = Vector3(50.0, 0.12, -22.0)\n',
        'var ember_scar_return_position: Vector3 = Vector3(50.0, 0.12, -22.0)\n'
        + TOP_LEVEL.replace("# Production environment", "# PRODUCTION_NATURE_BATCH_PIPELINE — Quaternius CC0 environment assets"),
        "nature pipeline state",
    )
    source = replace_once(
        source,
        'func _spawn_tree(at: Vector3, scale_value: float, rng: RandomNumberGenerator) -> void:\n',
        'func _spawn_tree_procedural_fallback(at: Vector3, scale_value: float, rng: RandomNumberGenerator) -> void:\n',
        "procedural tree fallback",
    )
    source = replace_once(
        source,
        'func _spawn_rock(at: Vector3, scale_value: float, rng: RandomNumberGenerator) -> void:\n',
        'func _spawn_rock_procedural_fallback(at: Vector3, scale_value: float, rng: RandomNumberGenerator) -> void:\n',
        "procedural rock fallback",
    )
    source = replace_once(
        source,
        '\t_spawn_forest_motes()\n',
        '\t_spawn_forest_motes()\n'
        '\t_spawn_nature_detail_scatter(rng)\n'
        '\t_flush_nature_batches()\n',
        "forest nature batch flush",
    )
    source = replace_once(
        source,
        'func _spawn_tree_procedural_fallback(at: Vector3, scale_value: float, rng: RandomNumberGenerator) -> void:\n',
        TREE_WRAPPER + 'func _spawn_tree_procedural_fallback(at: Vector3, scale_value: float, rng: RandomNumberGenerator) -> void:\n',
        "tree wrapper insertion",
    )
    source = replace_once(
        source,
        'func _spawn_rock_procedural_fallback(at: Vector3, scale_value: float, rng: RandomNumberGenerator) -> void:\n',
        ROCK_WRAPPER + 'func _spawn_rock_procedural_fallback(at: Vector3, scale_value: float, rng: RandomNumberGenerator) -> void:\n',
        "rock wrapper insertion",
    )
    # Keep lightweight procedural ground cover as a low-cost fill layer; the
    # authored GLB plants now provide the visible large shapes and variety.
    source = replace_once(source, '\tfor index in range(1050):\n', '\tfor index in range(620):\n', "grass fill density")
    source = replace_once(source, '\tfor index in range(125):\n', '\tfor index in range(48):\n', "flower fill density")
    source += "\n" + HELPERS + "\n"
    WORLD.write_text(source, encoding="utf-8")
    print("PRODUCTION_NATURE_BATCH_PIPELINE_APPLIED")


if __name__ == "__main__":
    main()
