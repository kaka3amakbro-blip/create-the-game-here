#!/usr/bin/env python3
"""Add readable pre-attack telegraphs to melee and ranged enemies."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, name: str) -> str:
    if new in source:
        return source
    if old not in source:
        raise SystemExit(f"Missing expected section for {name}; refusing a partial patch.")
    return source.replace(old, new, 1)


def patch_stalker() -> None:
    path = ROOT / "scripts/world/rift_stalker.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "var body_visual: MeshInstance3D\n", "var body_visual: MeshInstance3D\nvar attack_telegraph: MeshInstance3D\n", "melee telegraph variable")
    source = replace_once(source, "\t_build_character()\n\thealth_changed.emit(health, max_health)\n", "\t_build_character()\n\t_build_attack_telegraph()\n\thealth_changed.emit(health, max_health)\n", "melee telegraph construction call")
    method = '''func _build_attack_telegraph() -> void:
\tattack_telegraph = MeshInstance3D.new()
\tattack_telegraph.name = "MeleeWarningRing"
\tvar ring := TorusMesh.new()
\tring.inner_radius = 1.46
\tring.outer_radius = 1.68
\tring.rings = 8
\tring.ring_segments = 24
\tattack_telegraph.mesh = ring
\tattack_telegraph.position = Vector3(0.0, 0.075, 0.0)
\tattack_telegraph.visible = false
\tattack_telegraph.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\tvar warning_material := StandardMaterial3D.new()
\twarning_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
\twarning_material.albedo_color = Color(1.0, 0.22, 0.12, 0.96)
\twarning_material.emission_enabled = true
\twarning_material.emission = Color(1.0, 0.055, 0.018)
\twarning_material.emission_energy_multiplier = 2.0
\tattack_telegraph.material_override = warning_material
\tadd_child(attack_telegraph)

'''
    source = replace_once(source, "func _build_character() -> void:\n", method + "func _build_character() -> void:\n", "melee telegraph builder")
    source = replace_once(source, "\t\t\tresolve_attack = true\n\t\t\teye_material.emission_energy_multiplier = 1.5\n", "\t\t\tresolve_attack = true\n\t\t\tattack_telegraph.visible = false\n\t\t\teye_material.emission_energy_multiplier = 1.5\n", "melee telegraph hide after windup")
    source = replace_once(source, "\t\t\t\tattack_windup = 0.34\n\t\t\t\teye_material.emission_energy_multiplier = 3.4\n", "\t\t\t\tattack_windup = 0.34\n\t\t\t\tattack_telegraph.visible = true\n\t\t\t\teye_material.emission_energy_multiplier = 3.4\n", "melee telegraph show at windup")
    source = replace_once(source, "\t\tstagger_time = 0.42\n\t\tattack_windup = 0.0\n\t\teye_material.emission_energy_multiplier = 2.0\n", "\t\tstagger_time = 0.42\n\t\tattack_windup = 0.0\n\t\tattack_telegraph.visible = false\n\t\teye_material.emission_energy_multiplier = 2.0\n", "melee telegraph interruption cleanup")
    path.write_text(source, encoding="utf-8")
    print("RIFT_STALKER_MELEE_ATTACK_TELEGRAPH_APPLIED")


def patch_archer() -> None:
    path = ROOT / "scripts/world/thorn_archer.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "var body_visual: MeshInstance3D\n", "var body_visual: MeshInstance3D\nvar attack_telegraph: MeshInstance3D\nvar telegraph_target_position: Vector3 = Vector3.ZERO\n", "ranged telegraph state")
    source = replace_once(source, "\t_build_character()\n\thealth_changed.emit(health, max_health)\n", "\t_build_character()\n\t_build_attack_telegraph()\n\thealth_changed.emit(health, max_health)\n", "ranged telegraph construction call")
    method = '''func _build_attack_telegraph() -> void:
\tattack_telegraph = MeshInstance3D.new()
\tattack_telegraph.name = "ArcherImpactTelegraph"
\tattack_telegraph.top_level = true
\tvar ring := TorusMesh.new()
\tring.inner_radius = 0.63
\tring.outer_radius = 0.80
\tring.rings = 8
\tring.ring_segments = 24
\tattack_telegraph.mesh = ring
\tattack_telegraph.visible = false
\tattack_telegraph.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\tvar warning_material := StandardMaterial3D.new()
\twarning_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
\twarning_material.albedo_color = Color(1.0, 0.69, 0.16, 0.96)
\twarning_material.emission_enabled = true
\twarning_material.emission = Color(1.0, 0.37, 0.045)
\twarning_material.emission_energy_multiplier = 1.9
\tattack_telegraph.material_override = warning_material
\tadd_child(attack_telegraph)

'''
    source = replace_once(source, "func _build_character() -> void:\n", method + "func _build_character() -> void:\n", "ranged telegraph builder")
    source = replace_once(source, "\t\t\tfire_bolt = true\n\t\t\tbow_material.emission_energy_multiplier = 0.8\n", "\t\t\tfire_bolt = true\n\t\t\tattack_telegraph.visible = false\n\t\t\tbow_material.emission_energy_multiplier = 0.8\n", "ranged telegraph hide after windup")
    source = replace_once(source, "\tif not activated or not is_instance_valid(target):\n\t\tvelocity.x = move_toward(velocity.x, 0.0, move_speed * 2.0 * delta)\n", "\tif not activated or not is_instance_valid(target):\n\t\tattack_telegraph.visible = false\n\t\tvelocity.x = move_toward(velocity.x, 0.0, move_speed * 2.0 * delta)\n", "ranged telegraph hide without target")
    source = replace_once(source, "\t\tif distance <= 18.0 and distance >= 4.5 and stagger_time <= 0.0 and attack_cooldown <= 0.0 and attack_windup <= 0.0:\n\t\t\tattack_windup = 0.72\n", "\t\tif distance <= 18.0 and distance >= 4.5 and stagger_time <= 0.0 and attack_cooldown <= 0.0 and attack_windup <= 0.0:\n\t\t\tattack_windup = 0.72\n\t\t\ttelegraph_target_position = target.global_position\n\t\t\ttelegraph_target_position.y = 0.075\n\t\t\tattack_telegraph.global_position = telegraph_target_position\n\t\t\tattack_telegraph.visible = true\n", "ranged telegraph activation")
    source = replace_once(source, "\t\tif distance_to_target <= 20.0:\n\t\t\t_shoot_bolt(target.global_position + Vector3.UP * 0.95)\n", "\t\tif distance_to_target <= 20.0:\n\t\t\t_shoot_bolt(telegraph_target_position + Vector3.UP * 0.95)\n", "ranged projectile locks to telegraphed location")
    source = replace_once(source, "\t\tstagger_time = 0.5\n\t\tattack_windup = 0.0\n\t\tbow_material.emission_energy_multiplier = 0.25\n", "\t\tstagger_time = 0.5\n\t\tattack_windup = 0.0\n\t\tattack_telegraph.visible = false\n\t\tbow_material.emission_energy_multiplier = 0.25\n", "ranged telegraph interruption cleanup")
    path.write_text(source, encoding="utf-8")
    print("THORN_ARCHER_FIXED_AIM_TELEGRAPH_APPLIED")


def patch_smoke_test() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    if "ENEMY_TELEGRAPH_SMOKE_OK" in source:
        print("ENEMY_TELEGRAPH_SMOKE_ALREADY_APPLIED")
        return
    anchor = '''\tif stalker_count < 2 or archer_count < 1:
\t\tpush_error("Verdant Reach must instantiate fast melee and ranged enemy archetypes.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    if anchor not in source:
        raise SystemExit("Could not find enemy archetype smoke-test insertion point.")
    block = anchor + '''\tvar telegraph_stalker := stalker_scene.instantiate() as RiftStalker
\tvar telegraph_archer := archer_scene.instantiate() as ThornArcher
\tif telegraph_stalker == null or telegraph_archer == null:
\t\tpush_error("Enemy telegraph test actors could not be instantiated.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tinstance.add_child(telegraph_stalker)
\tinstance.add_child(telegraph_archer)
\ttelegraph_stalker.global_position = player.global_position + Vector3(0.0, 0.0, -1.25)
\ttelegraph_stalker.activate_against(player)
\ttelegraph_stalker.call("_physics_process", 0.016)
\tif telegraph_stalker.attack_telegraph == null or telegraph_stalker.attack_telegraph.name != "MeleeWarningRing" or not telegraph_stalker.attack_telegraph.visible or telegraph_stalker.attack_windup <= 0.0:
\t\tpush_error("The melee enemy did not display its warning ring before attacking.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\ttelegraph_stalker.receive_damage(24.0)
\tif telegraph_stalker.attack_telegraph.visible:
\t\tpush_error("A staggered melee enemy did not cancel and hide its attack telegraph.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\ttelegraph_archer.global_position = player.global_position + Vector3(0.0, 0.0, -10.0)
\ttelegraph_archer.activate_against(player)
\ttelegraph_archer.call("_physics_process", 0.016)
\tif telegraph_archer.attack_telegraph == null or telegraph_archer.attack_telegraph.name != "ArcherImpactTelegraph" or not telegraph_archer.attack_telegraph.visible:
\t\tpush_error("The ranged enemy did not show the ground impact marker during its aiming windup.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar warned_position: Vector3 = telegraph_archer.telegraph_target_position
\tvar old_player_position: Vector3 = player.global_position
\tplayer.global_position += Vector3(2.0, 0.0, 0.0)
\ttelegraph_archer.call("_physics_process", 0.73)
\tif telegraph_archer.attack_telegraph.visible or telegraph_archer.telegraph_target_position != warned_position:
\t\tpush_error("The archer did not release its shot against the marked location after the warning.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = old_player_position
\ttelegraph_stalker.queue_free()
\ttelegraph_archer.queue_free()
\tprint("ENEMY_TELEGRAPH_SMOKE_OK: melee range warning, stagger cancellation, ranged impact marker and dodgeable fixed aim.")
'''
    source = source.replace(anchor, block, 1)
    path.write_text(source, encoding="utf-8")
    print("MELEE_AND_RANGED_TELEGRAPH_SMOKE_APPLIED")


def main() -> None:
    required = [
        ROOT / "scripts/world/rift_stalker.gd",
        ROOT / "scripts/world/thorn_archer.gd",
        ROOT / "tests/godot_smoke.gd",
    ]
    if not all(item.is_file() for item in required):
        raise SystemExit("Required enemy scripts or Godot smoke test are missing.")
    patch_stalker()
    patch_archer()
    patch_smoke_test()


if __name__ == "__main__":
    main()
