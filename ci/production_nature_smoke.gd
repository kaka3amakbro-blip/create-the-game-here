extends SceneTree

const WORLD_SCENE := "res://scenes/world/verdant_reach.tscn"

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var packed := load(WORLD_SCENE) as PackedScene
	if packed == null:
		push_error("Could not load Verdant Reach for production nature smoke test.")
		quit(1)
		return
	var world := packed.instantiate() as Node3D
	if world == null:
		push_error("Verdant Reach did not instantiate as Node3D.")
		quit(1)
		return
	root.add_child(world)
	for frame in range(4):
		await process_frame

	var batches := world.get_tree().get_nodes_in_group("production_nature_batches")
	if batches.size() < 12:
		push_error("Expected at least 12 spatially culled production nature batches; got %d." % batches.size())
		quit(1)
		return

	var total_instances := 0
	var asset_names: Dictionary = {}
	for node in batches:
		var batch := node as MultiMeshInstance3D
		if batch == null or batch.multimesh == null or batch.multimesh.instance_count <= 0:
			push_error("Found an empty or invalid production nature batch.")
			quit(1)
			return
		total_instances += batch.multimesh.instance_count
		asset_names[str(batch.get_meta("nature_asset", ""))] = true
	if total_instances < 500:
		push_error("Expected at least 500 real nature instances; got %d." % total_instances)
		quit(1)
		return
	if asset_names.size() < 10:
		push_error("Expected at least 10 different Quaternius nature models; got %d." % asset_names.size())
		quit(1)
		return

	var collision_body := world.get_node_or_null("NatureCollisionBodies") as StaticBody3D
	if collision_body == null or collision_body.get_child_count() < 80:
		push_error("Tree and rock collision coverage is missing or incomplete.")
		quit(1)
		return
	if int(world.get("_procedural_tree_fallback_count")) > 0 or int(world.get("_procedural_rock_fallback_count")) > 0:
		push_error("Production forest unexpectedly used procedural tree/rock fallbacks.")
		quit(1)
		return

	print(
		"PRODUCTION_NATURE_RUNTIME_SMOKE_OK: batches=", batches.size(),
		" instances=", total_instances,
		" unique_assets=", asset_names.size(),
		" collision_shapes=", collision_body.get_child_count()
	)
	world.queue_free()
	await process_frame
	quit(0)
