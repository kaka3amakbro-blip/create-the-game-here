#!/usr/bin/env python3
"""Give each transformation a mechanically distinct signature ability and contextual HUD label."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = ROOT / "scripts/player/player_controller.gd"
HUD = ROOT / "scripts/ui/mobile_hud.gd"
WORLD = ROOT / "scripts/world/verdant_reach.gd"
LOCALE = ROOT / "scripts/systems/game_locale.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"

ABILITY_METHODS = r'''func _signature_aim_direction() -> Vector3:
	var direction: Vector3 = -visual.global_basis.z
	if is_instance_valid(locked_target):
		direction = locked_target.global_position - global_position
	direction.y = 0.0
	if direction.length_squared() < 0.001:
		direction = -camera_pivot.global_basis.z
		direction.y = 0.0
	return direction.normalized()


func _collect_signature_targets(center: Vector3, radius: float, limit: int = 32) -> Array[Node3D]:
	# Query the live enemy roster and each enemy's collision-shape centre.
	# This avoids stale physics broadphase transforms during touch-triggered signature attacks.
	var found: Array[Node3D] = []
	var enemies: Array[Node] = get_tree().get_nodes_in_group("enemies")
	var effective_radius_squared: float = pow(radius + 0.42, 2.0)
	for enemy_node: Node in enemies:
		var candidate := enemy_node as Node3D
		if not is_instance_valid(candidate) or candidate == self or not candidate.has_method("receive_damage"):
			continue
		var target_center: Vector3 = candidate.global_position + Vector3.UP * 0.9
		var collision_shape := candidate.find_child("CollisionShape3D", true, false) as CollisionShape3D
		if is_instance_valid(collision_shape):
			target_center = collision_shape.global_position
		if target_center.distance_squared_to(center) <= effective_radius_squared:
			found.append(candidate)
			if found.size() >= limit:
				break
	return found


func _apply_signature_damage(target: Node3D, damage: float, push_direction: Vector3, knockback: float) -> void:
	if not is_instance_valid(target) or not target.has_method("receive_damage"):
		return
	target.call("receive_damage", damage)
	_spawn_combat_hit_feedback(target, push_direction, true, damage)
	if target.has_method("apply_knockback"):
		var impulse := push_direction
		if impulse.length_squared() < 0.001:
			impulse = _signature_aim_direction()
		target.call("apply_knockback", impulse.normalized(), knockback)


func _spawn_signature_line(origin: Vector3, direction: Vector3, length: float, width: float, color: Color, node_name: String) -> void:
	var parent: Node = get_tree().current_scene if get_tree().current_scene != null else get_tree().root
	var line := MeshInstance3D.new()
	line.name = node_name
	var mesh := BoxMesh.new()
	mesh.size = Vector3(width, width, length)
	line.mesh = mesh
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var visible_color := color
	visible_color.a = 0.88
	material.albedo_color = visible_color
	material.emission_enabled = true
	material.emission = color
	material.emission_energy_multiplier = 3.2
	line.material_override = material
	line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(line)
	line.global_position = origin + direction * (length * 0.5)
	line.look_at(line.global_position + direction, Vector3.UP)
	var faded_color := visible_color
	faded_color.a = 0.0
	var fade := create_tween()
	fade.tween_property(material, "albedo_color", faded_color, 0.34)
	fade.tween_callback(line.queue_free)


func _spawn_earthbreaker_spikes(origin: Vector3, direction: Vector3) -> void:
	var parent: Node = get_tree().current_scene if get_tree().current_scene != null else get_tree().root
	var color := _form_energy_color(2)
	for distance: float in [2.35, 4.55, 6.75]:
		var spike := MeshInstance3D.new()
		spike.name = "EarthbreakerRiftSpike"
		var mesh := PrismMesh.new()
		mesh.size = Vector3(0.92, 1.8, 0.92)
		spike.mesh = mesh
		var material := StandardMaterial3D.new()
		material.albedo_color = color
		material.metallic = 0.25
		material.roughness = 0.36
		material.emission_enabled = true
		material.emission = color
		material.emission_energy_multiplier = 1.7
		spike.material_override = material
		spike.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(spike)
		spike.global_position = origin + direction * distance + Vector3.UP * 0.78
		spike.scale = Vector3(0.12, 0.12, 0.12)
		var tween := create_tween()
		tween.tween_property(spike, "scale", Vector3.ONE, 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tween.tween_interval(0.16)
		var faded_color := color
		faded_color.a = 0.0
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		tween.tween_property(material, "albedo_color", faded_color, 0.24)
		tween.tween_callback(spike.queue_free)


func _cast_rift_burst() -> void:
	var center := global_position + Vector3.UP * 1.15
	var targets := _collect_signature_targets(center, 5.95, 32)
	for target: Node3D in targets:
		var direction := target.global_position - global_position
		_apply_signature_damage(target, 51.0, direction, 7.2)
	_spawn_transformation_particles(1, true)
	_spawn_transformation_shockwave(1)
	_spawn_transformation_light(1)


func _cast_earthbreaker() -> void:
	var direction := _signature_aim_direction()
	var origin := global_position + Vector3.UP * 1.15
	var targets: Array[Node3D] = []
	var seen: Dictionary = {}
	for distance: float in [2.4, 4.65, 6.9]:
		for target: Node3D in _collect_signature_targets(origin + direction * distance, 1.82, 24):
			var id := target.get_instance_id()
			if not seen.has(id):
				seen[id] = true
				targets.append(target)
	for target: Node3D in targets:
		_apply_signature_damage(target, 68.0, direction + Vector3.UP * 0.18, 10.5)
	_spawn_earthbreaker_spikes(global_position, direction)
	_spawn_signature_line(origin, direction, 7.5, 0.62, _form_energy_color(2), "EarthbreakerShockTrail")
	_play_combat_sound("heavy_impact", 0.82)
	_apply_combat_camera_shake(0.34)
	_request_combat_hit_stop(0.052, 0.13)


func _cast_astral_spear() -> void:
	var direction := _signature_aim_direction()
	var origin := global_position + Vector3.UP * 1.22
	var targets: Array[Node3D] = []
	var seen: Dictionary = {}
	for distance: float in [2.4, 5.2, 8.0, 10.8, 13.6, 16.4]:
		for target: Node3D in _collect_signature_targets(origin + direction * distance, 0.92, 24):
			var id := target.get_instance_id()
			if not seen.has(id):
				seen[id] = true
				targets.append(target)
	for target: Node3D in targets:
		_apply_signature_damage(target, 84.0, direction + Vector3.UP * 0.08, 6.0)
	_spawn_signature_line(origin, direction, 18.0, 0.22, _form_energy_color(3), "AstralSpearPiercingBeam")
	_play_combat_sound("parry", 0.88)
	_apply_combat_camera_shake(0.22)
	_request_combat_hit_stop(0.035, 0.22)


func _spawn_void_detonation_flash(center: Vector3) -> void:
	var parent: Node = get_tree().current_scene if get_tree().current_scene != null else get_tree().root
	var flash := MeshInstance3D.new()
	flash.name = "VoidImpactDetonationFlash"
	var sphere := SphereMesh.new()
	sphere.radius = 0.56
	sphere.height = 1.12
	sphere.radial_segments = 12
	sphere.rings = 8
	flash.mesh = sphere
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_color = Color(0.70, 0.44, 1.0, 0.94)
	material.emission_enabled = true
	material.emission = Color(0.60, 0.22, 1.0)
	material.emission_energy_multiplier = 5.0
	flash.material_override = material
	flash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(flash)
	flash.global_position = center
	flash.scale = Vector3.ONE * 0.22
	var faded_color := material.albedo_color
	faded_color.a = 0.0
	var tween := create_tween()
	tween.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.tween_property(flash, "scale", Vector3.ONE * 5.2, 0.30)
	tween.parallel().tween_property(material, "albedo_color", faded_color, 0.30)
	tween.tween_callback(flash.queue_free)


func _cast_void_impact() -> void:
	var aim_point := locked_target.global_position if is_instance_valid(locked_target) else global_position + _signature_aim_direction() * 8.0
	var impact_center := aim_point + Vector3.UP * 0.22
	var parent: Node = get_tree().current_scene if get_tree().current_scene != null else get_tree().root
	var ring := MeshInstance3D.new()
	ring.name = "VoidImpactWarningRing"
	var ring_mesh := TorusMesh.new()
	ring_mesh.inner_radius = 0.38
	ring_mesh.outer_radius = 0.52
	ring_mesh.rings = 20
	ring_mesh.ring_segments = 36
	ring.mesh = ring_mesh
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_color = Color(0.58, 0.26, 0.96, 0.94)
	material.emission_enabled = true
	material.emission = Color(0.46, 0.16, 1.0)
	material.emission_energy_multiplier = 3.8
	ring.material_override = material
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(ring)
	ring.global_position = impact_center
	ring.scale = Vector3.ONE * 0.18
	var warning_tween := create_tween()
	warning_tween.tween_property(ring, "scale", Vector3.ONE * 6.2, 0.66).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	warning_tween.parallel().tween_property(material, "emission_energy_multiplier", 7.0, 0.48)

	await get_tree().create_timer(0.66, true, false, true).timeout
	if not is_inside_tree():
		if is_instance_valid(ring):
			ring.queue_free()
		return
	if is_instance_valid(ring):
		ring.queue_free()
	var targets := _collect_signature_targets(impact_center, 7.0, 48)
	for target: Node3D in targets:
		var radial_direction := target.global_position - impact_center
		_apply_signature_damage(target, 118.0, radial_direction, 9.5)
	_spawn_void_detonation_flash(impact_center)
	_play_combat_sound("heavy_impact", 0.72)
	_apply_combat_camera_shake(0.40)
	_request_combat_hit_stop(0.065, 0.10)
	_spawn_transformation_particles(4, true)


func _rift_burst() -> void:
	if transformation_cinematic or recovering_from_defeat:
		return
	if rift_power == null or rift_power.active_form <= 0:
		feedback_requested.emit(_locale_text("rift_burst_requires_form"))
		return
	var form := clampi(rift_power.active_form, 1, 4)
	var stamina_costs: Array[float] = [25.0, 30.0, 34.0, 40.0]
	var cooldowns: Array[float] = [3.8, 5.2, 6.4, 8.0]
	var cost: float = stamina_costs[form - 1]
	if rift_burst_cooldown > 0.0 or stamina < cost:
		feedback_requested.emit(_locale_text("rift_burst_not_ready"))
		return
	stamina = maxf(0.0, stamina - cost)
	stamina_changed.emit(stamina, max_stamina)
	rift_burst_cooldown = cooldowns[form - 1]
	match form:
		1: _cast_rift_burst()
		2: _cast_earthbreaker()
		3: _cast_astral_spear()
		4: _cast_void_impact()
	feedback_requested.emit(_locale_text("form_ability_used_" + str(form)))


'''

def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor, found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    player = PLAYER.read_text(encoding="utf-8")
    start = player.find("func _rift_burst() -> void:\n")
    end = player.find("func _add_rift_energy(amount: float) -> void:\n", start)
    if start < 0 or end < 0:
        raise SystemExit("Could not locate the existing Rift Burst ability block.")
    if "func _cast_earthbreaker() -> void:" not in player:
        player = player[:start] + ABILITY_METHODS + player[end:]
    # Keep the knockback direction explicitly typed for Godot's static analyzer.
    player = player.replace("var impulse := push_direction", "var impulse: Vector3 = push_direction")
    PLAYER.write_text(player, encoding="utf-8")

    hud = HUD.read_text(encoding="utf-8")
    if "func update_special_ability(active_form: int) -> void:" not in hud:
        hud = replace_once(
            hud,
            "func update_enemy_health(current: float, maximum: float, display_name: String = \"\") -> void:\n",
            '''func update_special_ability(active_form: int) -> void:
	var button := find_child("Secondary_Special", true, false) as Button
	if button == null:
		return
	var key := "ctrl_special" if active_form <= 0 else "form_ability_" + str(clampi(active_form, 1, 4))
	button.text = _locale_text(key)
	button.tooltip_text = button.text


func update_enemy_health(current: float, maximum: float, display_name: String = "") -> void:
''',
            "contextual signature ability HUD label",
        )
        HUD.write_text(hud, encoding="utf-8")

    world = WORLD.read_text(encoding="utf-8")
    world = replace_once(
        world,
        '''func _on_player_transformation_changed(active_form: int, unlocked_form: int) -> void:
	if is_instance_valid(hud):
		hud.update_rift_energy(player.rift_power.energy, RiftTransformationSystem.MAX_ENERGY, active_form, unlocked_form)
''',
        '''func _on_player_transformation_changed(active_form: int, unlocked_form: int) -> void:
	if is_instance_valid(hud):
		hud.update_rift_energy(player.rift_power.energy, RiftTransformationSystem.MAX_ENERGY, active_form, unlocked_form)
		hud.update_special_ability(active_form)
''',
        "refresh special ability label after form change",
    )
    WORLD.write_text(world, encoding="utf-8")

    locale = LOCALE.read_text(encoding="utf-8")
    locale = replace_once(
        locale,
        '''"ctrl_guard": "حراسة", "ctrl_parry": "صد", "ctrl_lock": "قفل", "ctrl_transform": "تحول", "ctrl_special": "انفجار",''',
        '''"ctrl_guard": "حراسة", "ctrl_parry": "صد", "ctrl_lock": "قفل", "ctrl_transform": "تحول", "ctrl_special": "قدرة",
		"form_ability_1": "انفجار الصدع", "form_ability_2": "مُحطّم الأرض", "form_ability_3": "الرمح النجمي", "form_ability_4": "صدمة الفراغ",
		"form_ability_used_1": "انفجار الصدع!", "form_ability_used_2": "مُحطّم الأرض!", "form_ability_used_3": "الرمح النجمي!", "form_ability_used_4": "صدمة الفراغ!",''',
        "Arabic signature ability labels",
    )
    locale = replace_once(
        locale,
        '''"ctrl_guard": "Guard", "ctrl_parry": "Parry", "ctrl_lock": "Lock", "ctrl_transform": "Awaken", "ctrl_special": "Burst",''',
        '''"ctrl_guard": "Guard", "ctrl_parry": "Parry", "ctrl_lock": "Lock", "ctrl_transform": "Awaken", "ctrl_special": "Ability",
		"form_ability_1": "Rift Burst", "form_ability_2": "Earthbreaker", "form_ability_3": "Astral Spear", "form_ability_4": "Void Impact",
		"form_ability_used_1": "Rift Burst!", "form_ability_used_2": "Earthbreaker!", "form_ability_used_3": "Astral Spear!", "form_ability_used_4": "Void Impact!",''',
        "English signature ability labels",
    )
    LOCALE.write_text(locale, encoding="utf-8")

    # Keep older regression checks aligned with the shared impact/knockback helpers.
    combat_feedback_test = ROOT / "tests/test_combat_hit_feedback.py"
    feedback_source = combat_feedback_test.read_text(encoding="utf-8")
    feedback_source = replace_once(
        feedback_source,
        'self.assertIn("_spawn_combat_hit_feedback(target as Node3D, burst_direction, true, 42.0 + float(form) * 9.0)", source)',
        'self.assertIn("_apply_signature_damage(target, 51.0, direction, 7.2)", source)\n'
        '        self.assertIn("_spawn_combat_hit_feedback(target, push_direction, true, damage)", source)',
        "legacy Rift Burst impact assertion",
    )
    combat_feedback_test.write_text(feedback_source, encoding="utf-8")

    typing_test = ROOT / "tests/test_locale_and_player_typing.py"
    typing_source = typing_test.read_text(encoding="utf-8")
    typing_source = replace_once(
        typing_source,
        'self.assertRegex(source, re.compile(r"^\\s*var\\s+away\\s*=", re.MULTILINE))',
        'self.assertRegex(source, re.compile(r"^\\s*var\\s+impulse\\s*:\\s*Vector3\\s*=\\s*push_direction", re.MULTILINE))',
        "legacy away-vector declaration assertion",
    )
    typing_test.write_text(typing_source, encoding="utf-8")

    smoke = SMOKE.read_text(encoding="utf-8")
    anchor = '''	# Stop one active voice and release every synthesized WAV resource before shutdown.
'''
    block = '''	# Each transformation owns a distinct signature ability; use a fresh enemy unaffected by earlier combat tests.
	var signature_target := stalker_scene.instantiate() as RiftStalker
	if signature_target == null:
		push_error("A fresh signature-ability test enemy could not be instantiated.")
		instance.queue_free()
		quit(1)
		return
	signature_target.max_health = 1500.0
	instance.add_child(signature_target)
	signature_target.add_to_group("enemies")
	signature_target.set_physics_process(false)
	var ability_direction: Vector3 = -player.visual.global_basis.z
	ability_direction.y = 0.0
	ability_direction = ability_direction.normalized()
	var ability_button := hud.find_child("Secondary_Special", true, false) as Button
	# This smoke starts after the transformation cutscene; prove the real post-cinematic input path.
	player.transformation_cinematic = false
	player.recovering_from_defeat = false
	for ability_form: int in range(1, 5):
		player.rift_power.active_form = ability_form
		# The transformation autoload expires any form whose remaining duration reaches zero.
		player.rift_power.remaining_duration = 30.0
		player.rift_burst_cooldown = 0.0
		player.stamina = 100.0
		player.locked_target = signature_target if ability_form == 4 else null
		var ability_distance: float = 3.5 if ability_form == 1 else (5.2 if ability_form == 2 else (12.5 if ability_form == 3 else 7.5))
		signature_target.global_position = player.global_position + ability_direction * ability_distance
		signature_target.velocity = Vector3.ZERO
		await physics_frame
		signature_target.health = signature_target.max_health
		var probe_center: Vector3 = signature_target.global_position + Vector3.UP * 0.9
		var probe_targets: Array = player._collect_signature_targets(probe_center, 0.05, 32)
		if not probe_targets.has(signature_target):
			push_error("The fresh signature-ability target was not present in the live enemy collision-centre query for form %d." % ability_form)
			player.call("_release_combat_audio")
			instance.queue_free()
			quit(1)
			return
		hud.update_special_ability(ability_form)
		var expected_ability_label: String = str(locale_node.call("t", "form_ability_" + str(ability_form)))
		if ability_button == null or ability_button.text != expected_ability_label:
			push_error("The mobile special-action button did not change to the active transformation's named ability.")
			player.call("_release_combat_audio")
			instance.queue_free()
			quit(1)
			return
		var health_before_signature: float = signature_target.health
		player.call("_rift_burst")
		if ability_form == 4:
			await create_timer(0.78, true).timeout
		if signature_target.health >= health_before_signature:
			push_error("Transformation signature ability %d did not damage its fresh live enemy." % ability_form)
			player.call("_release_combat_audio")
			instance.queue_free()
			quit(1)
			return
	player.rift_power.active_form = 0
	player.locked_target = null
	player.stamina = 100.0
	player.rift_burst_cooldown = 0.0
	signature_target.queue_free()
	hud.update_special_ability(0)
	print("FORM_SIGNATURE_ABILITIES_SMOKE_OK: fresh live target, collision-centre validation, Rift Burst radial blast, Earthbreaker sweep, Astral Spear piercing line, Void Impact delayed detonation and localized mobile button.")

'''
    smoke = replace_once(smoke, anchor, block + anchor, "form-specific signature ability runtime smoke")
    SMOKE.write_text(smoke, encoding="utf-8")

    print("FORM_SIGNATURE_ABILITIES_APPLIED: four mechanically distinct transformation attacks and localized HUD labels.")


if __name__ == "__main__":
    main()
