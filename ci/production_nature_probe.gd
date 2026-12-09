extends SceneTree



func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var nature_files: Array[String] = [
		"Bush_Common.gltf",
		"Bush_Common_Flowers.gltf",
		"CommonTree_1.gltf",
		"CommonTree_2.gltf",
		"CommonTree_3.gltf",
		"DeadTree_1.gltf",
		"Fern_1.gltf",
		"Flower_3_Group.gltf",
		"Flower_4_Group.gltf",
		"Grass_Common_Short.gltf",
		"Mushroom_Common.gltf",
		"Pine_1.gltf",
		"Pine_2.gltf",
		"RockPath_Round_Small_1.gltf",
		"Rock_Medium_1.gltf",
		"Rock_Medium_2.gltf",
		"TwistedTree_1.gltf",
		"TwistedTree_2.gltf"
	]
	for filename in nature_files:
		var path := "res://assets/world/quaternius/nature/" + filename
		var packed := load(path) as PackedScene
		if packed == null:
			push_error("Could not load Quaternius nature scene: " + filename)
			quit(1)
			return
		var instance := packed.instantiate() as Node3D
		if instance == null:
			push_error("Nature GLB scene root is not Node3D: " + filename)
			quit(1)
			return
		root.add_child(instance)
		await process_frame
		var mesh_count := 0
		var total_surfaces := 0
		var max_height := 0.0
		for child in instance.find_children("*", "MeshInstance3D", true, false):
			var mesh_instance := child as MeshInstance3D
			if mesh_instance == null or mesh_instance.mesh == null:
				continue
			mesh_count += 1
			total_surfaces += mesh_instance.mesh.get_surface_count()
			max_height = maxf(max_height, mesh_instance.get_aabb().size.y)
		if mesh_count == 0 or total_surfaces == 0 or max_height <= 0.001:
			push_error("Quaternius nature asset has no renderable surfaces or bounds: " + filename)
			quit(1)
			return
		print("NATURE_GLTF_IMPORT_OK ", filename, " mesh_nodes=", mesh_count, " surfaces=", total_surfaces, " max_local_height=", max_height)
		instance.queue_free()
		await process_frame

	print("PRODUCTION_NATURE_ASSET_PROBE_OK: 18 licensed GLB nature assets imported with renderable meshes.")
	quit(0)
