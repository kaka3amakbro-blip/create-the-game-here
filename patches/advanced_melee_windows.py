#!/usr/bin/env python3
"""Replace instant melee damage with animation-synchronized wind-up/active hit windows."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = ROOT / "scripts/player/player_controller.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"

STATE_ANCHOR = "var _combat_restore_time_scale: float = 1.0\n"
STATE = '''var _combat_restore_time_scale: float = 1.0
var _melee_attack_pending: bool = false
var _melee_windup_remaining: float = 0.0
var _melee_active_remaining: float = 0.0
var _melee_attack_damage: float = 0.0
var _melee_attack_reach: float = 1.5
var _melee_attack_direction: Vector3 = Vector3.FORWARD
var _melee_attack_is_heavy: bool = false
var _melee_attack_energy_gain: float = 1.0
var _melee_hit_ids: Dictionary = {}
var _melee_probe_shape: SphereShape3D
var _melee_probe_query: PhysicsShapeQueryParameters3D
'''

NEW_ATTACK = '''func _attack(heavy: bool) -> void:
	if attack_cooldown > 0.0 or blocking or transformation_cinematic or _melee_attack_pending:
		return
	var weapon_profile: Dictionary = progression.get_weapon_profile()
	var weapon_speed := maxf(0.45, float(weapon_profile.get("speed", 1.0)))
	var weapon_stamina := maxf(0.55, float(weapon_profile.get("stamina", 1.0)))
	var combo_steps := clampi(int(weapon_profile.get("combo_steps", 3)), 2, 4)
	var damage: float
	var stamina_cost: float
	if heavy:
		stamina_cost = 14.0 * weapon_stamina
		if stamina < stamina_cost:
			return
		stamina -= stamina_cost
		combo_step = 0
		combo_timer = 0.0
		damage = 32.0
		attack_cooldown = 0.74 / weapon_speed
	else:
		var next_combo_step := 1 if combo_timer <= 0.0 else (combo_step % combo_steps) + 1
		var combo_cost: Array[float] = [4.0, 5.0, 7.0, 8.0]
		stamina_cost = combo_cost[next_combo_step - 1] * weapon_stamina
		if stamina < stamina_cost:
			return
		stamina -= stamina_cost
		combo_step = next_combo_step
		combo_timer = 0.88
		var combo_damage: Array[float] = [16.0, 21.0, 28.0, 33.0]
		damage = combo_damage[combo_step - 1]
		attack_cooldown = (0.30 if combo_step == 1 else (0.34 if combo_step == 2 else (0.46 if combo_step == 3 else 0.50))) / weapon_speed
	stamina_changed.emit(stamina, max_stamina)
	var form_bonus := 1.0 + float(rift_power.active_form) * 0.12 if rift_power != null else 1.0
	damage *= form_bonus * (1.0 + float(progression.attributes.get("might", 0)) * 0.04) * float(weapon_profile.get("damage", 1.0))
	if has_progression_skill("weapon_edge"):
		damage *= 1.12
	if visual.has_method("play_combo_attack"):
		visual.call("play_combo_attack", combo_step, heavy)
	elif visual.has_method("play_attack"):
		visual.call("play_attack", heavy)
	var attack_direction := -visual.global_basis.z
	if is_instance_valid(locked_target):
		attack_direction = locked_target.global_position - global_position
	attack_direction.y = 0.0
	attack_direction = attack_direction.normalized()
	if attack_direction.length() < 0.1:
		attack_direction = -camera_pivot.global_basis.z
		attack_direction.y = 0.0
		attack_direction = attack_direction.normalized()
	var is_ranged_style := str(weapon_profile.get("style", "melee")) == "ranged"
	_play_combat_sound("bow_release" if is_ranged_style else ("heavy_swing" if heavy else "light_swing"), 0.95 if heavy else 1.04)
	if is_ranged_style:
		# Ranged weapons keep their deliberate ray/projectile path; only melee uses timed hit windows.
		_perform_bow_attack(damage, attack_direction, float(weapon_profile.get("range", 18.0)), float(weapon_profile.get("energy_gain", 1.0)))
		return
	var form_reach_bonus := 0.0 if rift_power == null else float(rift_power.active_form) * 0.12
	var weapon_reach_bonus := float(weapon_profile.get("reach", 0.0))
	var base_reach := 1.78 if heavy else (1.58 if combo_step < 3 else 1.68)
	var windup_by_combo: Array[float] = [0.075, 0.087, 0.103, 0.118]
	var windup := 0.165 if heavy else windup_by_combo[clampi(combo_step - 1, 0, 3)]
	var active_duration := 0.205 if heavy else (0.145 if combo_step < 3 else 0.165)
	_begin_melee_hit_window(
		damage,
		attack_direction,
		heavy,
		base_reach + form_reach_bonus + weapon_reach_bonus * 0.48,
		windup / weapon_speed,
		active_duration / weapon_speed,
		float(weapon_profile.get("energy_gain", 1.0)),
		(0.82 if heavy else 0.68) + weapon_reach_bonus * 0.06
	)

func _setup_melee_probe() -> void:
	if _melee_probe_shape == null:
		_melee_probe_shape = SphereShape3D.new()
	if _melee_probe_query == null:
		_melee_probe_query = PhysicsShapeQueryParameters3D.new()
	_melee_probe_query.shape = _melee_probe_shape
	_melee_probe_query.collision_mask = 2
	_melee_probe_query.collide_with_areas = false
	_melee_probe_query.collide_with_bodies = true

func _begin_melee_hit_window(
	damage: float,
	direction: Vector3,
	heavy: bool,
	reach: float,
	windup: float,
	active_duration: float,
	energy_gain: float,
	probe_radius: float
) -> void:
	_setup_melee_probe()
	_melee_attack_pending = true
	_melee_windup_remaining = maxf(0.0, windup)
	_melee_active_remaining = maxf(0.06, active_duration)
	_melee_attack_damage = damage
	_melee_attack_direction = direction.normalized()
	_melee_attack_is_heavy = heavy
	_melee_attack_reach = maxf(1.25, reach)
	_melee_attack_energy_gain = maxf(0.1, energy_gain)
	_melee_hit_ids.clear()
	_melee_probe_shape.radius = clampf(probe_radius, 0.58, 1.0)
	# A short-lived wind-up followed by several forward arc samples makes contact
	# happen during the weapon swing rather than on the button press.
	if _melee_windup_remaining <= 0.0:
		_tick_melee_attack_window(0.0)

func _tick_melee_attack_window(delta: float) -> void:
	if not _melee_attack_pending:
		return
	if _melee_windup_remaining > 0.0:
		_melee_windup_remaining = maxf(0.0, _melee_windup_remaining - delta)
		if _melee_windup_remaining > 0.0:
			return
	if _melee_probe_query == null or _melee_probe_shape == null:
		_setup_melee_probe()
	var forward := _melee_attack_direction.normalized()
	if forward.length_squared() < 0.01:
		forward = -visual.global_basis.z.normalized()
	var right := Vector3.UP.cross(forward).normalized()
	if right.length_squared() < 0.01:
		right = global_basis.x.normalized()
	var origin := global_position + Vector3.UP * 1.08
	var lateral_spread := _melee_probe_shape.radius * (0.68 if _melee_attack_is_heavy else 0.52)
	var sweep_centers: Array[Vector3] = [
		origin + forward * (_melee_attack_reach * 0.43),
		origin + forward * (_melee_attack_reach * 0.70) + right * lateral_spread,
		origin + forward * (_melee_attack_reach * 0.70) - right * lateral_spread,
		origin + forward * _melee_attack_reach
	]
	var space_state: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	for center: Vector3 in sweep_centers:
		_melee_probe_query.transform = Transform3D(Basis.IDENTITY, center)
		var results := space_state.intersect_shape(_melee_probe_query, 12)
		for result: Dictionary in results:
			var target_object: Object = result.get("collider")
			if not target_object is Node:
				continue
			var target_node := target_object as Node
			if not _is_valid_combat_target(target_node):
				continue
			var target_id: int = target_node.get_instance_id()
			if _melee_hit_ids.has(target_id):
				continue
			_melee_hit_ids[target_id] = true
			target_node.call("receive_damage", _melee_attack_damage)
			if target_node is Node3D:
				_spawn_combat_hit_feedback(target_node as Node3D, forward, _melee_attack_is_heavy, _melee_attack_damage)
			if target_node.has_method("apply_knockback"):
				target_node.call("apply_knockback", forward, 4.2 if _melee_attack_is_heavy else 2.0)
			_add_rift_energy((9.0 if _melee_attack_is_heavy else 6.0) * _melee_attack_energy_gain)
			if has_progression_skill("combo_flow"):
				stamina = minf(max_stamina, stamina + 2.0)
				stamina_changed.emit(stamina, max_stamina)
	_melee_active_remaining = maxf(0.0, _melee_active_remaining - delta)
	if _melee_active_remaining <= 0.0:
		_melee_attack_pending = false
		_melee_hit_ids.clear()

func _cancel_melee_attack() -> void:
	_melee_attack_pending = false
	_melee_windup_remaining = 0.0
	_melee_active_remaining = 0.0
	_melee_hit_ids.clear()

'''

def replace_between(source: str, start: str, end: str, new_text: str, label: str) -> str:
    start_at = source.find(start)
    if start_at < 0:
        raise SystemExit(f"Missing {label} start marker.")
    end_at = source.find(end, start_at + len(start))
    if end_at < 0:
        raise SystemExit(f"Missing {label} end marker.")
    return source[:start_at] + new_text + source[end_at:]


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one {label} anchor, found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    source = PLAYER.read_text(encoding="utf-8")
    source = replace_once(source, STATE_ANCHOR, STATE, "melee hit-window state")
    source = replace_once(
        source,
        '\t_setup_input_map()\n',
        '\t_setup_input_map()\n\t_setup_melee_probe()\n',
        "melee probe setup in _ready",
    )
    source = replace_once(
        source,
        '\tif combo_timer <= 0.0:\n\t\tcombo_step = 0\n',
        '\tif combo_timer <= 0.0:\n\t\tcombo_step = 0\n',
        "combo timer anchor",
    )
    source = replace_once(
        source,
        '\tif recovering_from_defeat:\n\t\tvelocity = Vector3.ZERO\n\t\treturn\n',
        '\tif recovering_from_defeat:\n\t\t_cancel_melee_attack()\n\t\tvelocity = Vector3.ZERO\n\t\treturn\n\n\t_tick_melee_attack_window(delta)\n',
        "melee hit-window physics tick",
    )
    source = replace_between(source, "func _attack(heavy: bool) -> void:\n", "func _spawn_combat_hit_feedback(", NEW_ATTACK, "melee attack and hit-window methods")
    source = replace_once(
        source,
        'func _dodge() -> void:\n\tif dodge_cooldown > 0.0 or stamina < 15.0:\n\t\treturn\n',
        'func _dodge() -> void:\n\tif dodge_cooldown > 0.0 or stamina < 15.0:\n\t\treturn\n\t_cancel_melee_attack()\n',
        "dodge cancels active melee swing",
    )
    source = replace_once(
        source,
        'func _toggle_block() -> void:\n\tif recovering_from_defeat or transformation_cinematic:\n\t\treturn\n\tif blocking:\n',
        'func _toggle_block() -> void:\n\tif recovering_from_defeat or transformation_cinematic:\n\t\treturn\n\tif not blocking:\n\t\t_cancel_melee_attack()\n\tif blocking:\n',
        "block cancels melee swing",
    )
    source = replace_once(
        source,
        'func _parry() -> void:\n\tif stamina < 10.0 or recovering_from_defeat or transformation_cinematic:\n\t\treturn\n\tblocking = false\n',
        'func _parry() -> void:\n\tif stamina < 10.0 or recovering_from_defeat or transformation_cinematic:\n\t\treturn\n\t_cancel_melee_attack()\n\tblocking = false\n',
        "parry cancels melee swing",
    )
    source = replace_once(
        source,
        '\ttransformation_cinematic = true\n\tcinematic_skip_requested = false\n',
        '\t_cancel_melee_attack()\n\ttransformation_cinematic = true\n\tcinematic_skip_requested = false\n',
        "transformation cancels pending melee",
    )
    PLAYER.write_text(source, encoding="utf-8")

    smoke = SMOKE.read_text(encoding="utf-8")
    old_light = '''\tvar target_health_before: float = front_target.health
\tvar stamina_before_light: float = player.stamina
\tplayer._attack(false)
\tif front_target.health >= target_health_before or player.stamina >= stamina_before_light:
\t\tpush_error("A light combo attack did not register real enemy hit damage and stamina cost.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar front_target_health_before: float = front_target.health
\tplayer.attack_cooldown = 0.0
\tplayer._attack(true)
\tif front_target.health >= front_target_health_before or player.stamina <= 0.0:
\t\tpush_error("A heavy attack did not register real enemy hit damage.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    new_light = '''\tvar target_health_before: float = front_target.health
\tvar stamina_before_light: float = player.stamina
\tplayer._attack(false)
\tif front_target.health != target_health_before or player.stamina >= stamina_before_light:
\t\tpush_error("A light combo must spend stamina immediately but must not deal damage before its blade reaches the active hit window.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tawait create_timer(0.24).timeout
\tif front_target.health >= target_health_before:
\t\tpush_error("The timed light sword hit window did not connect with the enemy in front of the hero.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar front_target_health_before: float = front_target.health
\tplayer.attack_cooldown = 0.0
\tplayer._attack(true)
\tif front_target.health != front_target_health_before:
\t\tpush_error("A heavy sword attack dealt damage before its longer wind-up completed.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tawait create_timer(0.38).timeout
\tif front_target.health >= front_target_health_before or player.stamina <= 0.0:
\t\tpush_error("The timed heavy sword hit window did not connect after its deliberate wind-up.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    if new_light not in smoke:
        if smoke.count(old_light) != 1:
            raise SystemExit("Could not find the existing instantaneous melee smoke assertions.")
        smoke = smoke.replace(old_light, new_light, 1)
        SMOKE.write_text(smoke, encoding="utf-8")

    feedback_test_path = ROOT / "tests/test_combat_hit_feedback.py"
    feedback_test = feedback_test_path.read_text(encoding="utf-8")
    expected_feedback = '_spawn_combat_hit_feedback(target_node as Node3D, forward, _melee_attack_is_heavy, _melee_attack_damage)'
    if expected_feedback not in feedback_test:
        lines = feedback_test.splitlines()
        candidates = [
            index for index, line in enumerate(lines)
            if "self.assertIn(" in line
            and "_spawn_combat_hit_feedback(" in line
            and ("_spawn_combat_hit_feedback(target as Node3D, attack_direction, heavy)" in line or "_spawn_combat_hit_feedback(target as Node3D, attack_direction, heavy, damage)" in line)
        ]
        if len(candidates) != 1:
            raise SystemExit(
                "Expected one legacy direct-melee feedback assertion to migrate; "
                f"found {len(candidates)}."
            )
        indent = lines[candidates[0]][:len(lines[candidates[0]]) - len(lines[candidates[0]].lstrip())]
        lines[candidates[0]] = indent + f'self.assertIn("{expected_feedback}", source)'
        feedback_test_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    player_source = PLAYER.read_text(encoding="utf-8")
    for marker in (
        "func _begin_melee_hit_window(",
        "func _tick_melee_attack_window(delta: float) -> void:",
        "func _cancel_melee_attack() -> void:",
        "space_state.intersect_shape(_melee_probe_query, 12)",
    ):
        if marker not in player_source:
            raise SystemExit(f"Missing required melee hit-window implementation: {marker}")
    if "var results := get_world_3d().direct_space_state.intersect_shape(query, 16)" in player_source:
        raise SystemExit("The old immediate-damage melee sphere query remains.")
    if "await create_timer(0.24).timeout" not in smoke or "await create_timer(0.38).timeout" not in smoke:
        raise SystemExit("Runtime melee smoke is not waiting for the light/heavy hit windows.")
    print("ADVANCED_MELEE_WINDUP_ACTIVE_SWEEP_AND_CANCELS_APPLIED")


if __name__ == "__main__":
    main()
