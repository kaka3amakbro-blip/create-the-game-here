extends SceneTree

const HERO_PATH := "res://assets/vendor/quaternius/night-striker.glb"
const ANIMATION_PATH := "res://assets/vendor/quaternius/universal-animation-library.glb"

func _initialize() -> void:
	call_deferred("_run_probe")

func _run_probe() -> void:
	var hero_metrics := await _inspect_scene(HERO_PATH, "HERO")
	if hero_metrics.is_empty():
		quit(1)
		return
	if int(hero_metrics.get("meshes", 0)) < 1:
		push_error("Imported hero contains no renderable meshes.")
		quit(1)
		return
	if int(hero_metrics.get("skeletons", 0)) < 1 or int(hero_metrics.get("bones", 0)) < 12:
		push_error("Imported hero does not expose a usable humanoid skeleton.")
		quit(1)
		return

	var animation_metrics := await _inspect_scene(ANIMATION_PATH, "ANIMATION_LIBRARY")
	if animation_metrics.is_empty():
		quit(1)
		return
	if int(animation_metrics.get("skeletons", 0)) < 1:
		push_error("Animation library has no humanoid skeleton.")
		quit(1)
		return
	if int(animation_metrics.get("animations", 0)) < 20:
		push_error("Animation library contains fewer than 20 imported clips.")
		quit(1)
		return

	print("QUALITY_ASSET_PROBE_OK")
	quit(0)

func _inspect_scene(path: String, label: String) -> Dictionary:
	var packed := load(path) as PackedScene
	if packed == null:
		push_error("Could not load imported asset scene: " + path)
		return {}
	var instance := packed.instantiate()
	root.add_child(instance)
	await process_frame
	var metrics := {
		"meshes": 0,
		"skeletons": 0,
		"bones": 0,
		"animation_players": 0,
		"animations": 0,
		"animation_names": [],
		"bone_names": []
	}
	_walk(instance, metrics)
	print(
		"QUALITY_ASSET_PROBE ", label,
		" meshes=", metrics["meshes"],
		" skeletons=", metrics["skeletons"],
		" bones=", metrics["bones"],
		" animation_players=", metrics["animation_players"],
		" animations=", metrics["animations"]
	)
	print("QUALITY_ASSET_BONES ", label, " ", metrics["bone_names"])
	print("QUALITY_ASSET_ANIMATIONS ", label, " ", metrics["animation_names"])
	instance.queue_free()
	await process_frame
	return metrics

func _walk(node: Node, metrics: Dictionary) -> void:
	if node is MeshInstance3D:
		metrics["meshes"] = int(metrics["meshes"]) + 1
	elif node is Skeleton3D:
		metrics["skeletons"] = int(metrics["skeletons"]) + 1
		metrics["bones"] = int(metrics["bones"]) + node.get_bone_count()
		var names: Array = metrics["bone_names"]
		for index in range(mini(node.get_bone_count(), 18)):
			names.append(node.get_bone_name(index))
	elif node is AnimationPlayer:
		metrics["animation_players"] = int(metrics["animation_players"]) + 1
		var names: Array = metrics["animation_names"]
		for animation_name in node.get_animation_list():
			names.append(str(animation_name))
		metrics["animations"] = int(metrics["animations"]) + node.get_animation_list().size()
	for child in node.get_children():
		_walk(child, metrics)
