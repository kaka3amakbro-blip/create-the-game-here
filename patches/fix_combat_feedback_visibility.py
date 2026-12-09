"""Attach floating damage feedback to the hit target and normalize smoke diagnostics."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = ROOT / "scripts/player/player_controller.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"


def main() -> None:
    source = PLAYER.read_text(encoding="utf-8")
    fn_start = source.find("func _spawn_combat_hit_feedback(")
    if fn_start < 0:
        raise SystemExit("Combat feedback helper is missing.")
    start = source.find("\tif allow_impact_sparks:\n", fn_start)
    ring_anchor = "\n\t# The ring expands and fades in a quarter second, then frees itself.\n"
    end = source.find(ring_anchor, start)
    if start < 0 or end < 0:
        raise SystemExit("Cannot isolate the impact particle block.")
    spark_block = '''\tif allow_impact_sparks:
\t\t# A short one-shot GPU burst gives every confirmed hit a readable contact point.
\t\tvar sparks := GPUParticles3D.new()
\t\tsparks.name = "CombatImpactSparks"
\t\tsparks.amount = 18 if heavy else 12
\t\tsparks.lifetime = 0.30 if heavy else 0.24
\t\tsparks.one_shot = true
\t\tsparks.explosiveness = 1.0
\t\tsparks.emitting = false
\t\tsparks.visibility_aabb = AABB(Vector3(-1.5, -1.5, -1.5), Vector3(3.0, 3.0, 3.0))
\t\tvar particle_process := ParticleProcessMaterial.new()
\t\tparticle_process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
\t\tparticle_process.emission_sphere_radius = 0.075
\t\tparticle_process.direction = Vector3.UP
\t\tparticle_process.spread = 180.0
\t\tparticle_process.initial_velocity_min = 1.25
\t\tparticle_process.initial_velocity_max = 3.9 if heavy else 2.8
\t\tparticle_process.gravity = Vector3(0.0, -7.0, 0.0)
\t\tparticle_process.scale_min = 0.025
\t\tparticle_process.scale_max = 0.06
\t\tparticle_process.color = accent
\t\tsparks.process_material = particle_process
\t\tvar spark_mesh := BoxMesh.new()
\t\tspark_mesh.size = Vector3(0.035, 0.035, 0.12)
\t\tvar spark_material := StandardMaterial3D.new()
\t\tspark_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
\t\tspark_material.albedo_color = accent
\t\tspark_material.emission_enabled = true
\t\tspark_material.emission = accent
\t\tspark_material.emission_energy_multiplier = 1.8
\t\tspark_mesh.material = spark_material
\t\tsparks.draw_pass_1 = spark_mesh
\t\tsparks.add_to_group("combat_impact_feedback")
\t\teffect_parent.add_child(sparks)
\t\tsparks.global_position = impact_position
\t\tsparks.emitting = true
\t\tsparks.finished.connect(sparks.queue_free)
'''
    source = source[:start] + spark_block + source[end:]
    old_parent = "\teffect_parent.add_child(damage_number)\n\tdamage_number.global_position = impact_position + Vector3.UP * 0.55\n"
    new_parent = "\ttarget.add_child(damage_number)\n\tdamage_number.global_position = impact_position + Vector3.UP * 0.55\n"
    if old_parent in source:
        source = source.replace(old_parent, new_parent, 1)
    elif new_parent not in source:
        raise SystemExit("Damage label must be attached to the hit target.")
    PLAYER.write_text(source, encoding="utf-8")

    smoke = SMOKE.read_text(encoding="utf-8")
    if "COMBAT_AUDIO_DIAGNOSTIC damage_found=" not in smoke:
        start = smoke.find('\tvar audio_bank: Dictionary = player.get("_combat_audio_bank")')
        play_anchor = '\tplayer.call("_play_combat_sound", "parry", 1.0)'
        end = smoke.find(play_anchor, start)
        if start < 0 or end < 0:
            raise SystemExit("Could not locate audio/damage smoke assertion region.")
        new_block = '''\tvar audio_bank: Dictionary = player.get("_combat_audio_bank")
\tvar audio_voices: Array = player.get("_combat_audio_players")
\tvar all_damage_labels := instance.find_children("CombatDamageNumber", "Label3D", true, false)
\tvar damage_label_values := PackedStringArray()
\tfor label in all_damage_labels:
\t\tdamage_label_values.append(str(label.text))
\tprint("COMBAT_AUDIO_DIAGNOSTIC damage_found=", found_damage_number, " labels=", damage_label_values, " sounds=", audio_bank.size(), " voices=", audio_voices.size(), " effect_parent=", player.get_parent().name)
\tif not found_damage_number:
\t\tpush_error("A confirmed combat hit did not leave its floating true-damage label in the world tree.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif audio_bank.size() < 7 or audio_voices.size() < 4:
\t\tpush_error("The combat audio bank must initialize seven sounds and four concurrent voices.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
        smoke = smoke[:start] + new_block + smoke[end:]
    elif "damage_label_values" not in smoke:
        raise SystemExit("Existing combat diagnostic line does not include label enumeration.")
    SMOKE.write_text(smoke, encoding="utf-8")
    print("COMBAT_DAMAGE_LABEL_TARGET_ATTACHMENT_OK")
    print("COMBAT_AUDIO_DIAGNOSTICS_SPLIT_OK")


if __name__ == "__main__":
    main()
