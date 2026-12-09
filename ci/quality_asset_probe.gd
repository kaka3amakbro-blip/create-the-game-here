extends SceneTree

const HERO_PATH := "res://assets/vendor/quaternius/night-striker.glb"
const ANIMATION_PATH := "res://assets/vendor/quaternius/universal-animation-library.glb"
const CLIPS_TO_INSPECT := ["Idle", "Walk", "Jog_Fwd", "Sprint", "Jump", "Jump_Land", "Roll", "Sword_Attack", "Hit_Chest", "Death01"]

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
	if str(hero_metrics.get("bone_signature", "")) != str(animation_metrics.get("bone_signature", "")):
		push_error("Hero and animation library skeleton bone names/order differ.")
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
		"bone_names": [],
		"bone_signature": "",
		"skeleton_paths": [],
		"animation_player_paths": [],
		"animation_root_paths": [],
		"animation_tracks": []
	}
	_walk(instance, instance, metrics)
	metrics["bone_signature"] = "|".join(metrics["bone_names"])
	print(
		"QUALITY_ASSET_PROBE ", label,
		" meshes=", metrics["meshes"],
		" skeletons=", metrics["skeletons"],
		" bones=", metrics["bones"],
		" animation_players=", metrics["animation_players"],
		" animations=", metrics["animations"]
	)
	print("QUALITY_ASSET_TREE ", label, "\n", instance.get_tree_string_pretty())
	print("QUALITY_ASSET_SKELETON_PATHS ", label, " ", metrics["skeleton_paths"])
	print("QUALITY_ASSET_PLAYER_PATHS ", label, " ", metrics["animation_player_paths"])
	print("QUALITY_ASSET_ANIMATION_ROOTS ", label, " ", metrics["animation_root_paths"])
	print("QUALITY_ASSET_BONES ", label, " ", metrics["bone_names"])
	print("QUALITY_ASSET_ANIMATIONS ", label, " ", metrics["animation_names"])
	print("QUALITY_ASSET_TRACKS ", label, " ", metrics["animation_tracks"])
	instance.queue_free()
	await process_frame
	return metrics

func _walk(node: Node, scene_root: Node, metrics: Dictionary) -> void:
	if node is MeshInstance3D:
		metrics["meshes"] = int(metrics["meshes"]) + 1
	elif node is Skeleton3D:
		metrics["skeletons"] = int(metrics["skeletons"]) + 1
		metrics["bones"] = int(metrics["bones"]) + node.get_bone_count()
		var names: Array = metrics["bone_names"]
		for index in range(node.get_bone_count()):
			names.append(node.get_bone_name(index))
		var paths: Array = metrics["skeleton_paths"]
		paths.append(str(scene_root.get_path_to(node)))
	elif node is AnimationPlayer:
		metrics["animation_players"] = int(metrics["animation_players"]) + 1
		var player_paths: Array = metrics["animation_player_paths"]
		player_paths.append(str(scene_root.get_path_to(node)))
		var roots: Array = metrics["animation_root_paths"]
		roots.append(str(node.root_node))
		var names: Array = metrics["animation_names"]
		for animation_name in node.get_animation_list():
			names.append(str(animation_name))
		metrics["animations"] = int(metrics["animations"]) + node.get_animation_list().size()
		var track_dump: Array = metrics["animation_tracks"]
		for clip_name in CLIPS_TO_INSPECT:
			var animation := node.get_animation(clip_name)
			if animation == null:
				continue
			var tracks: Array[String] = []
			for track_index in range(animation.get_track_count()):
				tracks.append(str(animation.track_get_path(track_index)))
				if tracks.size() >= 14:
					break
			track_dump.append({
				"clip": clip_name,
				"length": animation.length,
				"tracks": tracks
			})
	for child in node.get_children():
		_walk(child, scene_root, metrics)
