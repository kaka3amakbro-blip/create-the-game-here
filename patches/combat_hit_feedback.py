"""Add short mobile-budget hit sparks and an expanding emissive impact ring."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = ROOT / "scripts/player/player_controller.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    source = PLAYER.read_text(encoding="utf-8")
    helper = '''func _spawn_combat_hit_feedback(target: Node3D, direction: Vector3, heavy: bool) -> void:
	if not is_instance_valid(target):
		return
	var effect_parent: Node = get_tree().current_scene
	if effect_parent == null:
		effect_parent = get_parent()
	if effect_parent == null:
		effect_parent = get_tree().root
	# Cap simultaneous impact bursts so multi-target Rift Burst stays mobile-friendly.
	if get_tree().get_nodes_in_group("combat_impact_feedback").size() >= 6:
		return
	var accent: Color = Color(0.14, 0.98, 0.78) if rift_power != null and rift_power.active_form > 0 else (Color(1.0, 0.72, 0.32) if heavy else Color(0.78, 0.94, 1.0))
	var impact_position := target.global_position + Vector3.UP * 1.05 + direction.normalized() * 0.10

	# A short one-shot GPU burst gives every confirmed hit a readable contact point.
	var sparks := GPUParticles3D.new()
	sparks.name = "CombatImpactSparks"
	sparks.amount = 18 if heavy else 12
	sparks.lifetime = 0.30 if heavy else 0.24
	sparks.one_shot = true
	sparks.explosiveness = 1.0
	sparks.emitting = false
	sparks.visibility_aabb = AABB(Vector3(-1.5, -1.5, -1.5), Vector3(3.0, 3.0, 3.0))
	var particle_process := ParticleProcessMaterial.new()
	particle_process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	particle_process.emission_sphere_radius = 0.075
	particle_process.direction = Vector3.UP
	particle_process.spread = 180.0
	particle_process.initial_velocity_min = 1.25
	particle_process.initial_velocity_max = 3.9 if heavy else 2.8
	particle_process.gravity = Vector3(0.0, -7.0, 0.0)
	particle_process.scale_min = 0.025
	particle_process.scale_max = 0.06
	particle_process.color = accent
	sparks.process_material = particle_process
	var spark_mesh := BoxMesh.new()
	spark_mesh.size = Vector3(0.035, 0.035, 0.12)
	var spark_material := StandardMaterial3D.new()
	spark_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	spark_material.albedo_color = accent
	spark_material.emission_enabled = true
	spark_material.emission = accent
	spark_material.emission_energy_multiplier = 1.8
	spark_mesh.material = spark_material
	sparks.draw_pass_1 = spark_mesh
	sparks.add_to_group("combat_impact_feedback")
	effect_parent.add_child(sparks)
	sparks.global_position = impact_position
	sparks.emitting = true
	sparks.finished.connect(sparks.queue_free)

	# The ring expands and fades in a quarter second, then frees itself.
	var ring := MeshInstance3D.new()
	ring.name = "CombatImpactRing"
	var ring_mesh := TorusMesh.new()
	ring_mesh.inner_radius = 0.11
	ring_mesh.outer_radius = 0.16
	ring_mesh.rings = 7
	ring_mesh.ring_segments = 20
	ring.mesh = ring_mesh
	ring.rotation.x = PI * 0.5
	var ring_material := StandardMaterial3D.new()
	ring_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_material.albedo_color = Color(accent.r, accent.g, accent.b, 0.92)
	ring_material.emission_enabled = true
	ring_material.emission = accent
	ring_material.emission_energy_multiplier = 1.9
	ring.material_override = ring_material
	effect_parent.add_child(ring)
	ring.global_position = impact_position - Vector3.UP * 0.12
	ring.scale = Vector3.ONE * 0.22
	var ring_tween := create_tween()
	ring_tween.tween_property(ring, "scale", Vector3.ONE * (1.65 if heavy else 1.2), 0.26)
	ring_tween.parallel().tween_property(ring_material, "albedo_color", Color(accent.r, accent.g, accent.b, 0.0), 0.26)
	ring_tween.chain().tween_callback(ring.queue_free)

'''
    helper_start = source.find("func _spawn_combat_hit_feedback(")
    if helper_start >= 0:
        if source.count("func _spawn_combat_hit_feedback(") != 1:
            raise SystemExit("Combat hit feedback helper is duplicated.")
        helper_end = source.find("\nfunc ", helper_start + 1)
        if helper_end < 0:
            raise SystemExit("Could not find the next player function after combat hit feedback.")
        source = source[:helper_start] + helper.rstrip() + source[helper_end:]
    else:
        source = replace_once(
            source,
            "func _perform_bow_attack(damage: float, attack_direction: Vector3, weapon_range: float, energy_gain: float) -> void:",
            helper + "func _perform_bow_attack(damage: float, attack_direction: Vector3, weapon_range: float, energy_gain: float) -> void:",
            "combat impact feedback helper insertion",
        )

    melee_old = '''		target.call("receive_damage", damage)
		if target.has_method("apply_knockback"):
			target.call("apply_knockback", attack_direction, 4.2 if heavy else 2.0)
'''
    melee_new = '''		target.call("receive_damage", damage)
		if target is Node3D:
			_spawn_combat_hit_feedback(target as Node3D, attack_direction, heavy)
		if target.has_method("apply_knockback"):
			target.call("apply_knockback", attack_direction, 4.2 if heavy else 2.0)
'''
    if "_spawn_combat_hit_feedback(target as Node3D, attack_direction, heavy)" not in source:
        source = replace_once(source, melee_old, melee_new, "melee impact feedback")

    bow_old = '''		if target != null and target.has_method("receive_damage"):
			target.call("receive_damage", damage)
			if target.has_method("apply_knockback"):
'''
    bow_new = '''		if target != null and target.has_method("receive_damage"):
			target.call("receive_damage", damage)
			if target is Node3D:
				_spawn_combat_hit_feedback(target as Node3D, attack_direction, false)
			if target.has_method("apply_knockback"):
'''
    if "_spawn_combat_hit_feedback(target as Node3D, attack_direction, false)" not in source:
        source = replace_once(source, bow_old, bow_new, "bow impact feedback")

    burst_old = '''		target.call("receive_damage", 42.0 + float(form) * 9.0)
		if target.has_method("apply_knockback"):
'''
    burst_new = '''		target.call("receive_damage", 42.0 + float(form) * 9.0)
		if target is Node3D:
			var burst_direction: Vector3 = (target as Node3D).global_position - global_position
			_spawn_combat_hit_feedback(target as Node3D, burst_direction, true)
		if target.has_method("apply_knockback"):
'''
    if "_spawn_combat_hit_feedback(target as Node3D, burst_direction, true)" not in source:
        source = replace_once(source, burst_old, burst_new, "Rift Burst impact feedback")

    PLAYER.write_text(source, encoding="utf-8")

    smoke = SMOKE.read_text(encoding="utf-8")
    smoke_anchor = '''	var health_before_guard: float = player.health
'''
    smoke_add = '''	var impact_sparks := instance.find_child("CombatImpactSparks", true, false)
	var impact_ring := instance.find_child("CombatImpactRing", true, false)
	if impact_sparks == null or impact_ring == null:
		push_error("Confirmed melee hits did not spawn their mobile impact sparks and expanding ring.")
		instance.queue_free()
		quit(1)
		return
	print("COMBAT_IMPACT_VFX_SMOKE_OK: pooled-budget GPU sparks and expanding emissive contact ring.")
'''
    if smoke_add.strip() not in smoke:
        smoke = replace_once(smoke, smoke_anchor, smoke_add + smoke_anchor, "combat VFX smoke assertion")
    SMOKE.write_text(smoke, encoding="utf-8")
    print("COMBAT_HIT_FEEDBACK_APPLIED")
    print("COMBAT_IMPACT_VFX_GODOT_SMOKE_APPLIED")


if __name__ == "__main__":
    main()
