#!/usr/bin/env python3
"""Improve lock-on target selection and add a visible target ring; extend real combat smoke coverage."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, name: str) -> str:
    if new in source:
        return source
    if old not in source:
        raise SystemExit(f"Missing expected source section for {name}; refusing a partial patch.")
    return source.replace(old, new, 1)


def patch_player() -> None:
    path = ROOT / "scripts/player/player_controller.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(
        source,
        "var locked_target: Node3D\n",
        "var locked_target: Node3D\nvar lock_marker: MeshInstance3D\n",
        "lock marker state",
    )
    source = replace_once(
        source,
        '''\tif is_instance_valid(locked_target) and not locked_target.is_inside_tree():
\t\tlocked_target = null
\t\tlock_state_changed.emit(false)
''',
        '''\tif is_instance_valid(locked_target) and not _is_valid_combat_target(locked_target):
\t\t_clear_lock_on()
\telif not is_instance_valid(locked_target) and is_instance_valid(lock_marker):
\t\tlock_marker = null
''',
        "automatic stale target cleanup",
    )

    start = source.find("func toggle_lock_on() -> void:\n")
    end = source.find("func unlock_transformation(form: int) -> void:\n", start)
    if start < 0 or end < 0:
        if "func _find_best_lock_target() -> Node3D:" in source and "LockOnIndicator" in source:
            print("TARGET_LOCK_IMPROVEMENT_ALREADY_APPLIED")
            return
        raise SystemExit("Could not locate lock-on method section.")
    replacement = '''func toggle_lock_on() -> void:
\tif is_instance_valid(locked_target):
\t\t_clear_lock_on()
\t\treturn
\tlocked_target = _find_best_lock_target()
\tif is_instance_valid(locked_target):
\t\t_attach_lock_marker(locked_target)
\tlock_state_changed.emit(is_instance_valid(locked_target))

func _is_valid_combat_target(candidate: Node) -> bool:
\tif candidate == null or candidate == self or not candidate.is_inside_tree():
\t\treturn false
\tif candidate.is_queued_for_deletion() or not candidate.is_in_group("enemies"):
\t\treturn false
\tif not candidate.has_method("receive_damage"):
\t\treturn false
\tfor property: Dictionary in candidate.get_property_list():
\t\tif str(property.get("name", "")) == "health":
\t\t\tvar health_value: Variant = candidate.get("health")
\t\t\tif (typeof(health_value) == TYPE_FLOAT or typeof(health_value) == TYPE_INT) and float(health_value) <= 0.0:
\t\t\t\treturn false
\t\t\tbreak
\treturn true

func _find_best_lock_target() -> Node3D:
\tvar camera_forward := -camera_pivot.global_basis.z
\tcamera_forward.y = 0.0
\tif camera_forward.length_squared() < 0.001:
\t\tcamera_forward = -global_basis.z
\tcamera_forward = camera_forward.normalized()
\tvar best_target: Node3D
\tvar best_score: float = INF
\tfor candidate: Node in get_tree().get_nodes_in_group("enemies"):
\t\tif not candidate is Node3D or not _is_valid_combat_target(candidate):
\t\t\tcontinue
\t\tvar enemy := candidate as Node3D
\t\tvar offset := enemy.global_position - global_position
\t\toffset.y = 0.0
\t\tvar distance := offset.length()
\t\tif distance <= 0.15 or distance > 22.0:
\t\t\tcontinue
\t\tvar alignment := camera_forward.dot(offset / distance)
\t\tvar score := distance + (1.0 - alignment) * 5.5
\t\tif alignment < -0.45:
\t\t\tscore += 4.0
\t\tif score < best_score:
\t\t\tbest_score = score
\t\t\tbest_target = enemy
\treturn best_target

func _attach_lock_marker(target: Node3D) -> void:
\tif is_instance_valid(lock_marker):
\t\tlock_marker.queue_free()
\tvar indicator := MeshInstance3D.new()
\tindicator.name = "LockOnIndicator"
\tvar ring := TorusMesh.new()
\tring.inner_radius = 0.47
\tring.outer_radius = 0.61
\tring.rings = 8
\tring.ring_segments = 24
\tindicator.mesh = ring
\tindicator.position = Vector3(0.0, 0.075, 0.0)
\tindicator.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\tvar material := StandardMaterial3D.new()
\tmaterial.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
\tmaterial.albedo_color = Color(0.30, 0.94, 0.80, 0.94)
\tmaterial.emission_enabled = true
\tmaterial.emission = Color(0.12, 0.95, 0.76)
\tmaterial.emission_energy_multiplier = 1.65
\tindicator.material_override = material
\ttarget.add_child(indicator)
\tlock_marker = indicator

func _clear_lock_on() -> void:
\tvar had_lock := is_instance_valid(locked_target) or is_instance_valid(lock_marker)
\tif is_instance_valid(lock_marker):
\t\tlock_marker.queue_free()
\tlock_marker = null
\tlocked_target = null
\tif had_lock:
\t\tlock_state_changed.emit(false)

func _find_nearest_enemy(max_distance: float) -> Node3D:
\tvar best_target: Node3D
\tvar best_distance := max_distance
\tfor candidate: Node in get_tree().get_nodes_in_group("enemies"):
\t\tif not candidate is Node3D or not _is_valid_combat_target(candidate):
\t\t\tcontinue
\t\tvar enemy := candidate as Node3D
\t\tvar distance := global_position.distance_to(enemy.global_position)
\t\tif distance < best_distance:
\t\t\tbest_distance = distance
\t\t\tbest_target = enemy
\treturn best_target

'''
    source = source[:start] + replacement + source[end:]
    path.write_text(source, encoding="utf-8")
    print("CAMERA_AWARE_LOCK_ON_WITH_VISIBLE_TARGET_RING_APPLIED")


def patch_smoke_test() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    anchor = '''\tif not player.has_method("toggle_lock_on") or not player.has_method("unlock_transformation") or not player.has_method("restore_transformation"):
\t\tpush_error("The player combat and transformation progression methods are missing.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    if "LOCK_ON_SMOKE_OK" in source:
        print("LOCK_ON_AND_COMBAT_GODOT_SMOKE_ALREADY_APPLIED")
        return
    if anchor not in source:
        raise SystemExit("Could not find combat smoke-test insertion point.")
    new_block = anchor + '''\tplayer.camera_pivot.rotation.y = 0.0
\tvar front_target := stalker_scene.instantiate() as RiftStalker
\tvar rear_target := stalker_scene.instantiate() as RiftStalker
\tif front_target == null or rear_target == null:
\t\tpush_error("Combat lock-on test enemies could not be instantiated.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tfront_target.max_health = 160.0
\trear_target.max_health = 160.0
\tinstance.add_child(front_target)
\tinstance.add_child(rear_target)
\tfront_target.global_position = player.global_position + Vector3(0.0, 0.0, -1.9)
\trear_target.global_position = player.global_position + Vector3(0.0, 0.0, 1.15)
\tawait physics_frame
\tplayer.toggle_lock_on()
\tif player.locked_target != front_target:
\t\tpush_error("Lock-on did not prioritize the enemy in the camera-facing direction over a closer enemy behind the hero.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar target_indicator := front_target.get_node_or_null("LockOnIndicator")
\tif target_indicator == null or not target_indicator is MeshInstance3D:
\t\tpush_error("The locked enemy is missing its visible 3D target ring.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar target_health_before: float = front_target.health
\tvar stamina_before_light: float = player.stamina
\tplayer._attack(false)
\tif front_target.health >= target_health_before or player.stamina >= stamina_before_light:
\t\tpush_error("A light combo attack did not register real enemy hit damage and stamina cost.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tfront_target_health_before = front_target.health
\tplayer.attack_cooldown = 0.0
\tplayer._attack(true)
\tif front_target.health >= front_target_health_before or player.stamina <= 0.0:
\t\tpush_error("A heavy attack did not register real enemy hit damage.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar health_before_guard: float = player.health
\tplayer.blocking = true
\tplayer.stamina = player.max_stamina
\tplayer.receive_damage(20.0, front_target.global_position)
\tif not is_equal_approx(player.health, health_before_guard - 5.6):
\t\tpush_error("Guard did not mitigate incoming damage to the expected reduced amount.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.blocking = false
\tvar health_before_dodge: float = player.health
\tplayer.dodge_invulnerability_timer = 0.15
\tplayer.receive_damage(18.0, front_target.global_position)
\tif not is_equal_approx(player.health, health_before_dodge):
\t\tpush_error("Dodge invulnerability did not prevent incoming damage.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.dodge_invulnerability_timer = 0.0
\tvar health_before_parry: float = player.health
\tvar target_health_before_parry: float = front_target.health
\tplayer.parry_window = 0.2
\tplayer.receive_damage(20.0, front_target.global_position)
\tif not is_equal_approx(player.health, health_before_parry) or front_target.health >= target_health_before_parry:
\t\tpush_error("Perfect parry did not negate damage and counterattack the locked enemy.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.toggle_lock_on()
\tif player.locked_target != null:
\t\tpush_error("Lock-on did not clear its target when toggled off.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tprint("LOCK_ON_SMOKE_OK: camera-prioritized target, visible ring, light/heavy hit detection, guard, dodge invulnerability and parry counter.")
'''
    new_block = new_block.replace("front_target_health_before = front_target.health", "var front_target_health_before: float = front_target.health")
    source = source.replace(anchor, new_block, 1)
    path.write_text(source, encoding="utf-8")
    print("LOCK_ON_AND_REAL_COMBAT_GODOT_SMOKE_APPLIED")


def main() -> None:
    player = ROOT / "scripts/player/player_controller.gd"
    smoke = ROOT / "tests/godot_smoke.gd"
    if not player.is_file() or not smoke.is_file():
        raise SystemExit("Required player controller or Godot smoke test is missing.")
    patch_player()
    patch_smoke_test()


if __name__ == "__main__":
    main()
