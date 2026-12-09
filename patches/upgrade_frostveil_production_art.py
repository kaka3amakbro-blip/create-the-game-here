"""Upgrade Frostveil's forest with pinned Quaternius CC0 glTF nature models."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGION = ROOT / "scripts/world/frostveil_region.gd"

HELPERS = r'''const PRODUCTION_FROST_NATURE_ROOT: String = "res://assets/world/quaternius/nature/"

func _add_frost_nature_asset(parent: Node3D, asset_name: String, at: Vector3, scale_value: float, tint: Color) -> Node3D:
	var packed: PackedScene = load(PRODUCTION_FROST_NATURE_ROOT + asset_name) as PackedScene
	if packed == null:
		push_warning("Frostveil nature asset could not be loaded: " + asset_name)
		return null
	var instance: Node3D = packed.instantiate() as Node3D
	if instance == null:
		return null
	instance.name = asset_name.trim_suffix(".gltf")
	instance.position = at
	instance.scale = Vector3.ONE * scale_value
	for child: Node in instance.find_children("*", "MeshInstance3D", true, false):
		var mesh_instance: MeshInstance3D = child as MeshInstance3D
		if mesh_instance == null or mesh_instance.mesh == null:
			continue
		mesh_instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for surface_index: int in range(mesh_instance.mesh.get_surface_count()):
			var source_material: Material = mesh_instance.get_active_material(surface_index)
			if source_material is StandardMaterial3D:
				var frost_material: StandardMaterial3D = (source_material as StandardMaterial3D).duplicate() as StandardMaterial3D
				frost_material.albedo_color = frost_material.albedo_color.lerp(tint, 0.28)
				frost_material.roughness = maxf(frost_material.roughness, 0.72)
				mesh_instance.set_surface_override_material(surface_index, frost_material)
	parent.add_child(instance)
	return instance

func _add_snow_cap(parent: Node3D, at: Vector3, radius: float, height: float) -> void:
	var cap: MeshInstance3D = MeshInstance3D.new()
	cap.name = "NaturalSnowCap"
	var cap_mesh: CylinderMesh = CylinderMesh.new()
	cap_mesh.top_radius = 0.015
	cap_mesh.bottom_radius = radius
	cap_mesh.height = height
	cap_mesh.radial_segments = 7
	cap.mesh = cap_mesh
	cap.position = at
	var cap_material: StandardMaterial3D = StandardMaterial3D.new()
	cap_material.albedo_color = Color(0.78, 0.91, 0.98)
	cap_material.roughness = 0.94
	cap.material_override = cap_material
	cap.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(cap)

func _build_snowy_forest() -> void:
	var forest: Node3D = Node3D.new()
	forest.name = "WhisperpineForest"
	add_child(forest)
	var locations: Array[Vector3] = [
		Vector3(-43.0, 0.0, -34.0), Vector3(-34.0, 0.0, -41.0), Vector3(-26.0, 0.0, -34.0),
		Vector3(35.0, 0.0, -39.0), Vector3(45.0, 0.0, -27.0), Vector3(39.0, 0.0, -17.0),
		Vector3(-43.0, 0.0, 12.0), Vector3(-39.0, 0.0, 29.0), Vector3(-31.0, 0.0, 40.0),
		Vector3(39.0, 0.0, 13.0), Vector3(44.0, 0.0, 28.0), Vector3(34.0, 0.0, 40.0),
		Vector3(-18.0, 0.0, -43.0), Vector3(18.0, 0.0, -45.0), Vector3(-48.0, 0.0, -2.0),
		Vector3(49.0, 0.0, 0.0), Vector3(-48.0, 0.0, 43.0), Vector3(48.0, 0.0, -47.0),
		Vector3(-8.0, 0.0, -51.0), Vector3(8.0, 0.0, 51.0), Vector3(-51.0, 0.0, 18.0), Vector3(51.0, 0.0, -9.0)
	]
	var tree_assets: Array[String] = ["Pine_1.gltf", "Pine_2.gltf", "CommonTree_2.gltf", "TwistedTree_1.gltf", "DeadTree_1.gltf"]
	var random: RandomNumberGenerator = RandomNumberGenerator.new()
	random.seed = 481729
	var production_tree_count: int = 0
	for index: int in range(locations.size()):
		var asset_name: String = tree_assets[index % tree_assets.size()]
		var tree_scale: float = random.randf_range(2.05, 2.85)
		var tree: Node3D = _add_frost_nature_asset(forest, asset_name, locations[index], tree_scale, Color(0.56, 0.75, 0.88))
		if tree == null:
			continue
		production_tree_count += 1
		var trunk_body: StaticBody3D = StaticBody3D.new()
		trunk_body.name = "FrostTreeTrunkCollision_%02d" % index
		var trunk_collision: CollisionShape3D = CollisionShape3D.new()
		var trunk_shape: CylinderShape3D = CylinderShape3D.new()
		trunk_shape.radius = 0.25
		trunk_shape.height = 2.8
		trunk_collision.shape = trunk_shape
		trunk_collision.position.y = 1.4
		trunk_body.add_child(trunk_collision)
		tree.add_child(trunk_body)
		if index % 2 == 0:
			_add_snow_cap(forest, locations[index] + Vector3(0.0, 4.2 * tree_scale / 2.4, 0.0), 1.25 * tree_scale / 2.4, 0.48)
	var detail_spots: Array[Vector3] = [
		Vector3(-29.0, 0.0, -22.0), Vector3(-37.0, 0.0, -12.0), Vector3(31.0, 0.0, -24.0),
		Vector3(43.0, 0.0, -4.0), Vector3(-45.0, 0.0, 35.0), Vector3(31.0, 0.0, 34.0),
		Vector3(-13.0, 0.0, -39.0), Vector3(13.0, 0.0, 42.0), Vector3(-50.0, 0.0, -22.0),
		Vector3(49.0, 0.0, 20.0), Vector3(-34.0, 0.0, 48.0), Vector3(26.0, 0.0, 49.0)
	]
	for index: int in range(detail_spots.size()):
		var asset_name: String = "Rock_Medium_1.gltf" if index % 3 == 0 else ("Bush_Common.gltf" if index % 3 == 1 else "Fern_1.gltf")
		var detail_scale: float = random.randf_range(0.72, 1.18)
		_add_frost_nature_asset(forest, asset_name, detail_spots[index], detail_scale, Color(0.69, 0.84, 0.94))
	print("FROSTVEIL_PRODUCTION_NATURE_READY trees=", production_tree_count, " details=", detail_spots.size())
'''


def replace_function(source: str, function_name: str, replacement: str, next_function: str) -> str:
    start = source.find(f"func {function_name}(")
    if start < 0:
        raise SystemExit(f"Missing function {function_name}.")
    end = source.find(f"func {next_function}(", start)
    if end < 0:
        raise SystemExit(f"Missing next function {next_function} after {function_name}.")
    return source[:start] + replacement + "\n\n" + source[end:]


def main() -> None:
    source = REGION.read_text(encoding="utf-8")
    if "const PRODUCTION_FROST_NATURE_ROOT" not in source:
        constant = 'const PRODUCTION_FROST_NATURE_ROOT: String = "res://assets/world/quaternius/nature/"\n\n'
        source = source.replace("var built: bool = false\n", "var built: bool = false\n\n" + constant, 1)
    helper_start = HELPERS.index("func _add_frost_nature_asset")
    helper_end = HELPERS.index("func _build_snowy_forest")
    helpers = HELPERS[helper_start:helper_end]
    if "func _add_frost_nature_asset" not in source:
        marker = "func _build_snowfield() -> void:\n"
        if source.count(marker) != 1:
            raise SystemExit("Could not find a unique Frostveil world-build insertion point.")
        source = source.replace(marker, helpers + marker, 1)
    forest_start = HELPERS.index("func _build_snowy_forest")
    forest_function = HELPERS[forest_start:].rstrip()
    source = replace_function(source, "_build_snowy_forest", forest_function, "_build_frozen_village")
    REGION.write_text(source, encoding="utf-8")
    print("FROSTVEIL_PRODUCTION_NATURE_ART_UPGRADE_OK")


if __name__ == "__main__":
    main()
