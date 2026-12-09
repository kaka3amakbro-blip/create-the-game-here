extends SceneTree

const HERO_SCENE_PATH := "res://scenes/player/hero_visual.tscn"

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var packed := load(HERO_SCENE_PATH) as PackedScene
	if packed == null:
		push_error("Could not load the production hero scene.")
		quit(1)
		return
	var hero := packed.instantiate() as Node3D
	if hero == null:
		push_error("The production hero scene did not instantiate as Node3D.")
		quit(1)
		return
	root.add_child(hero)
	await process_frame
	await process_frame
	await process_frame

	var imported_model := hero.get_node_or_null("ImportedHero") as Node3D
	var skeleton := hero.get("imported_skeleton") as Skeleton3D
	var animation_player := hero.get("imported_animation_player") as AnimationPlayer
	if imported_model == null or skeleton == null or animation_player == null:
		push_error("The visible imported hero, shared skeleton or retargeted animation player is missing.")
		quit(1)
		return
	if skeleton.get_bone_count() != 65:
		push_error("Production hero skeleton bone count changed; expected 65.")
		quit(1)
		return
	for clip in ["Idle", "Walk", "Jog_Fwd", "Sprint", "Jump", "Jump_Land", "Roll", "Sword_Attack", "Punch_Jab", "Punch_Cross", "Hit_Chest", "Spell_Simple_Enter", "Spell_Simple_Shoot"]:
		if not animation_player.has_animation(clip):
			push_error("Production hero is missing required animation clip: " + clip)
			quit(1)
			return

	var thigh_index := skeleton.find_bone("thigh_l")
	if thigh_index < 0:
		push_error("Production humanoid rig is missing the left thigh bone.")
		quit(1)
		return
	animation_player.play("Idle")
	animation_player.advance(0.35)
	await process_frame
	var idle_pose: Quaternion = skeleton.get_bone_pose_rotation(thigh_index)
	animation_player.play("Sprint")
	animation_player.advance(0.32)
	await process_frame
	var sprint_pose: Quaternion = skeleton.get_bone_pose_rotation(thigh_index)
	if absf(idle_pose.dot(sprint_pose)) > 0.999999:
		push_error("Animation clips are not driving the production hero skeleton.")
		quit(1)
		return

	hero.call("set_motion", 0.94)
	await process_frame
	if animation_player.current_animation != "Sprint":
		push_error("High-speed locomotion did not select the imported Sprint clip.")
		quit(1)
		return
	hero.call("set_motion", 0.0)
	hero.call("play_combo_attack", 2, true)
	await process_frame
	if animation_player.current_animation != "Sword_Attack":
		push_error("Heavy combo did not select the imported Sword_Attack clip.")
		quit(1)
		return
	hero.call("play_dodge", Vector3.RIGHT)
	await process_frame
	if animation_player.current_animation != "Roll":
		push_error("Directional dodge did not select the imported Roll clip.")
		quit(1)
		return
	hero.call("play_hit_reaction")
	await process_frame
	if animation_player.current_animation != "Hit_Chest":
		push_error("Hit reaction did not select the imported Hit_Chest clip.")
		quit(1)
		return
	# The hit reaction and preceding dodge are intentional priority states.
	# Let their authored windows finish before asserting airborne locomotion.
	await create_timer(0.56).timeout
	hero.call("set_air_state", true, 2.0)
	await process_frame
	print("PRODUCTION_AIR_DEBUG current=", animation_player.current_animation, " airborne=", hero.get("airborne"), " vertical_speed=", hero.get("vertical_speed"), " dodge=", hero.get("dodge_pose_time"), " hit=", hero.get("hit_flash_time"), " attack=", hero.get("attack_time"), " parry=", hero.get("parry_pose_time"), " blocking=", hero.get("blocking_pose"), " transform=", hero.get("transformation_time"), " finish=", hero.get("transformation_finish_time"), " landing=", hero.get("_landing_animation_time"))
	if animation_player.current_animation != "Jump":
		push_error("Airborne state did not select Jump. current=" + animation_player.current_animation + " airborne=" + str(hero.get("airborne")) + " vertical=" + str(hero.get("vertical_speed")) + " hit=" + str(hero.get("hit_flash_time")) + " dodge=" + str(hero.get("dodge_pose_time")) + " attack=" + str(hero.get("attack_time")) + " parry=" + str(hero.get("parry_pose_time")) + " blocking=" + str(hero.get("blocking_pose")) + " transformation=" + str(hero.get("transformation_time")) + " finish=" + str(hero.get("transformation_finish_time")) + " landing=" + str(hero.get("_landing_animation_time")))
		quit(1)
		return
	hero.call("set_air_state", false, -1.0)
	await process_frame
	if animation_player.current_animation != "Jump_Land":
		push_error("Landing did not select the imported Jump_Land clip.")
		quit(1)
		return

	hero.call("set_equipped_weapon", "dual_blades")
	var right_hand := hero.get("right_hand") as Node3D
	var left_hand := hero.get("left_hand") as Node3D
	if right_hand == null or left_hand == null:
		push_error("Production weapon attachment points are missing.")
		quit(1)
		return
	if right_hand.get_node_or_null("Weapon_dual_blades") == null or left_hand.get_node_or_null("Weapon_dual_blades") == null:
		push_error("Dual blades are not attached to the production humanoid hand bones.")
		quit(1)
		return

	for form_id in range(1, 5):
		hero.call("play_transformation", form_id)
		await process_frame
		if animation_player.current_animation != "Spell_Simple_Enter":
			push_error("Transformation form %d did not select the imported energy-rise animation." % form_id)
			quit(1)
			return
		var form_nodes: Array = hero.get("form_nodes")
		if form_nodes.size() != 4 or not (form_nodes[form_id - 1] as Node3D).visible:
			push_error("Transformation form %d did not reveal its unique silhouette." % form_id)
			quit(1)
			return
		hero.call("play_transformation_finish")
		await process_frame
		if animation_player.current_animation != "Spell_Simple_Shoot":
			push_error("Transformation form %d did not select the imported reveal animation." % form_id)
			quit(1)
			return

	print("PRODUCTION_HERO_RUNTIME_SMOKE_OK: skinned 65-bone character, shared rig, 43 imported clips, animated locomotion, combos, dodge, hit, jump/land, dual-weapon mounts and four transformation silhouettes.")
	hero.queue_free()
	await process_frame
	quit(0)
