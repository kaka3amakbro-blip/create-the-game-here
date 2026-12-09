extends SceneTree

const NATURE_FILES := PackedStringArray([
	"Bush_Common.glb", "Bush_Common_Flowers.glb",
	"CommonTree_1.glb", "CommonTree_2.glb", "CommonTree_3.glb",
	"DeadTree_1.glb", "Fern_1.glb", "Flower_3_Group.glb",
	"Flower_4_Group.glb", "Grass_Common_Short.glb", "Mushroom_Common.glb",
	"Pine_1.glb", "Pine_2.glb", "RockPath_Round_Small_1.glb",
	"Rock_Medium_1.glb", "Rock_Medium_2.glb", "TwistedTree_1.glb",
	"TwistedTree_2.glb"
])

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	for filename in NATURE_FILES:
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
