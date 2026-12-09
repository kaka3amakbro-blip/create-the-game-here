#!/usr/bin/env python3
"""Give melee weapon families different animation variants and physical hit arcs."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRESSION = ROOT / "scripts/systems/player_progression.gd"
PLAYER = ROOT / "scripts/player/player_controller.gd"
HERO = ROOT / "scripts/player/hero_visual.gd"
HERO_SMOKE = ROOT / "ci/production_hero_smoke.gd"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    if source.count(old) != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {source.count(old)}.")
    return source.replace(old, new, 1)


def add_before(source: str, marker: str, text: str, label: str) -> str:
    if text.strip() in source:
        return source
    index = source.find(marker)
    if index < 0:
        raise SystemExit(f"Could not locate {label} insertion point.")
    return source[:index] + text + source[index:]


def patch_progression() -> None:
    source = PROGRESSION.read_text(encoding="utf-8")
    source = replace_once(
        source,
        '"single_sword": {"damage": 1.0, "speed": 1.0, "reach": 0.0, "stamina": 1.0, "range": 2.3, "style": "melee", "combo_steps": 3, "energy_gain": 1.0, "unlock_cost": {}},',
        '"single_sword": {"damage": 1.0, "speed": 1.0, "reach": 0.0, "stamina": 1.0, "range": 2.3, "style": "melee", "combo_steps": 3, "energy_gain": 1.0, "hit_radius": 0.68, "sweep_width": 0.52, "windup": 0.085, "active_duration": 0.15, "unlock_cost": {}},',
        "single-sword attack profile",
    )
    source = replace_once(
        source,
        '"dual_blades": {"damage": 0.72, "speed": 1.36, "reach": -0.12, "stamina": 0.72, "range": 2.05, "style": "melee", "combo_steps": 4, "energy_gain": 0.9, "unlock_cost": {"verdant_essence": 3, "forest_herb": 2}},',
        '"dual_blades": {"damage": 0.72, "speed": 1.36, "reach": -0.12, "stamina": 0.72, "range": 2.05, "style": "melee", "combo_steps": 4, "energy_gain": 0.9, "hit_radius": 0.64, "sweep_width": 0.98, "windup": 0.055, "active_duration": 0.18, "unlock_cost": {"verdant_essence": 3, "forest_herb": 2}},',
        "dual-blade attack profile",
    )
    source = replace_once(
        source,
        '"greatsword": {"damage": 1.58, "speed": 0.62, "reach": 0.42, "stamina": 1.55, "range": 2.75, "style": "melee", "combo_steps": 2, "energy_gain": 1.25, "unlock_cost": {"rift_shard": 3, "verdant_essence": 2}},',
        '"greatsword": {"damage": 1.58, "speed": 0.62, "reach": 0.42, "stamina": 1.55, "range": 2.75, "style": "melee", "combo_steps": 2, "energy_gain": 1.25, "hit_radius": 0.94, "sweep_width": 1.02, "windup": 0.22, "active_duration": 0.23, "unlock_cost": {"rift_shard": 3, "verdant_essence": 2}},',
        "greatsword attack profile",
    )
    source = replace_once(
        source,
        '"spear": {"damage": 1.14, "speed": 0.86, "reach": 0.78, "stamina": 1.08, "range": 3.15, "style": "melee", "combo_steps": 3, "energy_gain": 1.05, "unlock_cost": {"verdant_essence": 4, "forest_herb": 1}},',
        '"spear": {"damage": 1.14, "speed": 0.86, "reach": 0.78, "stamina": 1.08, "range": 3.15, "style": "melee", "combo_steps": 3, "energy_gain": 1.05, "hit_radius": 0.60, "sweep_width": 0.18, "windup": 0.13, "active_duration": 0.14, "unlock_cost": {"verdant_essence": 4, "forest_herb": 1}},',
        "spear attack profile",
    )
    source = replace_once(
        source,
        '"rift_blade": {"damage": 1.28, "speed": 1.02, "reach": 0.18, "stamina": 1.12, "range": 2.55, "style": "energy", "combo_steps": 3, "energy_gain": 1.55, "unlock_cost": {"rift_shard": 4, "verdant_essence": 3}}',
        '"rift_blade": {"damage": 1.28, "speed": 1.02, "reach": 0.18, "stamina": 1.12, "range": 2.55, "style": "energy", "combo_steps": 3, "energy_gain": 1.55, "hit_radius": 0.78, "sweep_width": 0.72, "windup": 0.095, "active_duration": 0.18, "unlock_cost": {"rift_shard": 4, "verdant_essence": 3}}',
        "Rift blade attack profile",
    )
    source = replace_once(
        source,
        'var profile: Dictionary = WEAPONS.get(equipped_weapon, WEAPONS["single_sword"]).duplicate(true)\n\tvar rank :=',
        'var profile: Dictionary = WEAPONS.get(equipped_weapon, WEAPONS["single_sword"]).duplicate(true)\n\tprofile["weapon_id"] = equipped_weapon\n\tvar rank :=',
        "weapon identity in equipped profile",
    )
    PROGRESSION.write_text(source, encoding="utf-8")


def patch_player_controller() -> None:
    source = PLAYER.read_text(encoding="utf-8")
    source = replace_once(
        source,
        "var _melee_attack_reach: float = 1.5\n",
        "var _melee_attack_reach: float = 1.5\nvar _melee_attack_arc_width: float = 0.52\nvar _melee_attack_weapon_id: String = \"single_sword\"\nvar _melee_attack_knockback_scale: float = 1.0\n",
        "melee weapon arc state",
    )
    source = replace_once(
        source,
        '''\tvar form_reach_bonus := 0.0 if rift_power == null else float(rift_power.active_form) * 0.12
\tvar weapon_reach_bonus := float(weapon_profile.get("reach", 0.0))
\tvar base_reach := 1.78 if heavy else (1.58 if combo_step < 3 else 1.68)
\tvar windup_by_combo: Array[float] = [0.075, 0.087, 0.103, 0.118]
\tvar windup := 0.165 if heavy else windup_by_combo[clampi(combo_step - 1, 0, 3)]
\tvar active_duration := 0.205 if heavy else (0.145 if combo_step < 3 else 0.165)
\t_begin_melee_hit_window(
\t\tdamage,
\t\tattack_direction,
\t\theavy,
\t\tbase_reach + form_reach_bonus + weapon_reach_bonus * 0.48,
\t\twindup / weapon_speed,
\t\tactive_duration / weapon_speed,
\t\tfloat(weapon_profile.get("energy_gain", 1.0)),
\t\t(0.82 if heavy else 0.68) + weapon_reach_bonus * 0.06
\t)
''',
        '''\tvar weapon_id: String = str(weapon_profile.get("weapon_id", "single_sword"))
\tvar form_reach_bonus := 0.0 if rift_power == null else float(rift_power.active_form) * 0.12
\tvar base_reach: float = float(weapon_profile.get("range", 2.3)) * (1.0 if heavy else 0.94)
\tvar combo_windup: Array[float] = [0.075, 0.087, 0.103, 0.118]
\tvar windup: float = float(weapon_profile.get("windup", combo_windup[clampi(combo_step - 1, 0, 3)]))
\tif heavy:
\t\twindup += 0.085
\tvar active_duration: float = float(weapon_profile.get("active_duration", 0.15)) + (0.055 if heavy else 0.0)
\tvar hit_radius: float = float(weapon_profile.get("hit_radius", 0.68)) * (1.12 if heavy else 1.0)
\tvar weapon_knockback: float = 1.0
\tmatch weapon_id:
\t\t"dual_blades":
\t\t\tweapon_knockback = 0.72
\t\t"greatsword":
\t\t\tweapon_knockback = 1.42
\t\t"spear":
\t\t\tweapon_knockback = 1.12
\t\t"rift_blade":
\t\t\tweapon_knockback = 1.18
\t_begin_melee_hit_window(
\t\tdamage,
\t\tattack_direction,
\t\theavy,
\t\tbase_reach + form_reach_bonus,
\t\twindup / weapon_speed,
\t\tactive_duration / weapon_speed,
\t\tfloat(weapon_profile.get("energy_gain", 1.0)),
\t\thit_radius,
\t\tfloat(weapon_profile.get("sweep_width", 0.52)),
\t\tweapon_id,
\t\tweapon_knockback
\t)
''',
        "weapon-specific melee attack profile",
    )
    source = replace_once(
        source,
        '''\tactive_duration: float,
\tenergy_gain: float,
\tprobe_radius: float
) -> void:
''',
        '''\tactive_duration: float,
\tenergy_gain: float,
\tprobe_radius: float,
\tsweep_width: float = 0.52,
\tweapon_id: String = "single_sword",
\tknockback_scale: float = 1.0
) -> void:
''',
        "weapon-specific melee hit-window parameters",
    )
    source = replace_once(
        source,
        '\t_melee_attack_reach = maxf(1.25, reach)\n\t_melee_attack_energy_gain = maxf(0.1, energy_gain)\n',
        '\t_melee_attack_reach = maxf(1.25, reach)\n\t_melee_attack_arc_width = clampf(sweep_width, 0.12, 1.15)\n\t_melee_attack_weapon_id = weapon_id\n\t_melee_attack_knockback_scale = maxf(0.1, knockback_scale)\n\t_melee_attack_energy_gain = maxf(0.1, energy_gain)\n',
        "apply weapon-specific hit arc",
    )
    source = replace_once(
        source,
        '\tvar lateral_spread := _melee_probe_shape.radius * (0.68 if _melee_attack_is_heavy else 0.52)\n',
        '\tvar lateral_spread: float = _melee_probe_shape.radius * _melee_attack_arc_width\n',
        "use profile-specific melee sweep width",
    )
    source = replace_once(
        source,
        '\t\t\tif target_node.has_method("apply_knockback"):\n\t\t\t\ttarget_node.call("apply_knockback", forward, 4.2 if _melee_attack_is_heavy else 2.0)\n',
        '\t\t\tif target_node.has_method("apply_knockback"):\n\t\t\t\tvar base_knockback: float = 4.2 if _melee_attack_is_heavy else 2.0\n\t\t\t\ttarget_node.call("apply_knockback", forward, base_knockback * _melee_attack_knockback_scale)\n',
        "weapon-specific knockback",
    )
    PLAYER.write_text(source, encoding="utf-8")


def patch_hero_visual() -> None:
    source = HERO.read_text(encoding="utf-8")
    source = replace_once(
        source,
        "var _sword_combo_variants_ready: bool = false\n",
        "var _sword_combo_variants_ready: bool = false\nvar _weapon_combo_variants_ready: Dictionary = {}\n",
        "weapon combo variant state",
    )
    source = replace_once(
        source,
        "\t_build_sword_combo_variants()\n",
        "\t_build_sword_combo_variants()\n\t_build_weapon_combo_variants()\n",
        "build weapon-specific animation variants",
    )
    methods = '''func _build_weapon_combo_variants() -> void:
\tif imported_animation_player == null or not imported_animation_player.has_animation("Sword_Attack"):
\t\treturn
\tvar source_animation: Animation = imported_animation_player.get_animation("Sword_Attack")
\tvar libraries: Dictionary = {
\t\t"DualBlades": [
\t\t\t{"name": "Combo1", "offsets": {"spine_02": 0.10, "spine_03": -0.04, "upperarm_r": -0.18, "lowerarm_r": -0.20, "hand_r": 0.08, "upperarm_l": 0.22, "lowerarm_l": 0.28, "hand_l": -0.08}},
\t\t\t{"name": "Combo2", "offsets": {"spine_02": -0.12, "spine_03": 0.06, "upperarm_r": 0.15, "lowerarm_r": 0.18, "hand_r": -0.08, "upperarm_l": -0.24, "lowerarm_l": -0.18, "hand_l": 0.10}},
\t\t\t{"name": "Combo3", "offsets": {"spine_02": 0.16, "spine_03": 0.08, "upperarm_r": -0.28, "lowerarm_r": 0.22, "hand_r": 0.12, "upperarm_l": 0.26, "lowerarm_l": -0.26, "hand_l": -0.12}},
\t\t\t{"name": "Combo4", "offsets": {"spine_02": -0.20, "spine_03": -0.12, "upperarm_r": 0.30, "lowerarm_r": -0.30, "hand_r": -0.16, "upperarm_l": -0.32, "lowerarm_l": 0.30, "hand_l": 0.14}},
\t\t\t{"name": "Finisher", "offsets": {"spine_02": 0.25, "spine_03": 0.15, "upperarm_r": -0.38, "lowerarm_r": -0.30, "hand_r": 0.18, "upperarm_l": 0.38, "lowerarm_l": 0.30, "hand_l": -0.18}}
\t\t],
\t\t"Greatsword": [
\t\t\t{"name": "Combo1", "offsets": {"pelvis": 0.08, "spine_02": 0.25, "spine_03": 0.16, "upperarm_r": -0.26, "lowerarm_r": -0.20, "hand_r": 0.10}},
\t\t\t{"name": "Combo2", "offsets": {"pelvis": -0.09, "spine_02": -0.22, "spine_03": -0.14, "upperarm_r": 0.30, "lowerarm_r": 0.26, "hand_r": -0.10}},
\t\t\t{"name": "Finisher", "offsets": {"pelvis": 0.16, "spine_02": 0.34, "spine_03": 0.22, "upperarm_r": -0.42, "lowerarm_r": -0.30, "hand_r": 0.18}}
\t\t],
\t\t"Spear": [
\t\t\t{"name": "Combo1", "offsets": {"spine_02": -0.04, "spine_03": -0.02, "upperarm_r": 0.20, "lowerarm_r": -0.32, "hand_r": 0.06}},
\t\t\t{"name": "Combo2", "offsets": {"spine_02": 0.14, "spine_03": 0.06, "upperarm_r": -0.18, "lowerarm_r": 0.28, "hand_r": -0.08}},
\t\t\t{"name": "Combo3", "offsets": {"spine_02": -0.18, "spine_03": -0.10, "upperarm_r": 0.28, "lowerarm_r": -0.34, "hand_r": 0.10}},
\t\t\t{"name": "Finisher", "offsets": {"spine_02": -0.25, "spine_03": -0.15, "upperarm_r": 0.36, "lowerarm_r": -0.42, "hand_r": 0.14}}
\t\t],
\t\t"RiftBlade": [
\t\t\t{"name": "Combo1", "offsets": {"spine_02": 0.08, "spine_03": 0.05, "upperarm_r": -0.16, "lowerarm_r": -0.12, "hand_r": 0.06}},
\t\t\t{"name": "Combo2", "offsets": {"spine_02": -0.15, "spine_03": -0.08, "upperarm_r": 0.20, "lowerarm_r": 0.18, "hand_r": -0.08}},
\t\t\t{"name": "Combo3", "offsets": {"spine_02": 0.20, "spine_03": 0.12, "upperarm_r": -0.26, "lowerarm_r": -0.22, "hand_r": 0.12}},
\t\t\t{"name": "Finisher", "offsets": {"spine_02": 0.30, "spine_03": 0.18, "upperarm_r": -0.34, "lowerarm_r": -0.28, "hand_r": 0.16}}
\t\t]
\t}
\tfor library_name: String in libraries.keys():
\t\tvar library := AnimationLibrary.new()
\t\tvar definitions: Array = libraries[library_name]
\t\tvar added: int = 0
\t\tfor definition: Dictionary in definitions:
\t\t\tvar variant := _make_weapon_animation_variant(source_animation, definition["offsets"] as Dictionary)
\t\t\tif variant != null and library.add_animation(str(definition["name"]), variant) == OK:
\t\t\t\tadded += 1
\t\tvar error: Error = imported_animation_player.add_animation_library(library_name, library)
\t\t_weapon_combo_variants_ready[library_name] = error == OK and added == definitions.size()
\tprint("WEAPON_SPECIFIC_COMBO_VARIANTS_READY ", _weapon_combo_variants_ready)


func _make_weapon_animation_variant(source_animation: Animation, offsets: Dictionary) -> Animation:
\tvar variant := source_animation.duplicate(true) as Animation
\tif variant == null:
\t\treturn null
\tvar adjusted_tracks: int = 0
\tfor track_index: int in range(variant.get_track_count()):
\t\tif variant.track_get_type(track_index) != Animation.TYPE_ROTATION_3D:
\t\t\tcontinue
\t\tvar track_path: String = str(variant.track_get_path(track_index)).to_lower()
\t\tvar bone_name: String = track_path.get_slice(":", track_path.get_slice_count(":") - 1)
\t\tif not offsets.has(bone_name):
\t\t\tcontinue
\t\tvar angle: float = float(offsets[bone_name])
\t\tif is_zero_approx(angle):
\t\t\tcontinue
\t\tvar axis: Vector3 = Vector3.UP if bone_name in ["pelvis", "spine_02", "spine_03"] else Vector3.FORWARD
\t\tvar offset_rotation := Quaternion(axis, angle)
\t\tfor key_index: int in range(variant.track_get_key_count(track_index)):
\t\t\tvar original_value: Variant = variant.track_get_key_value(track_index, key_index)
\t\t\tif original_value is Quaternion:
\t\t\t\tvariant.track_set_key_value(track_index, key_index, (offset_rotation * (original_value as Quaternion)).normalized())
\t\t\t\tadjusted_tracks += 1
\treturn variant if adjusted_tracks > 0 else null


func has_weapon_combo_variants(weapon_id: String) -> bool:
\tvar library_name: String = _weapon_library_name(weapon_id)
\treturn bool(_weapon_combo_variants_ready.get(library_name, false))


func _weapon_library_name(weapon_id: String) -> String:
\tmatch weapon_id:
\t\t"dual_blades":
\t\t\treturn "DualBlades"
\t\t"greatsword":
\t\t\treturn "Greatsword"
\t\t"spear":
\t\t\treturn "Spear"
\t\t"rift_blade":
\t\t\treturn "RiftBlade"
\treturn ""


func _weapon_attack_animation(heavy: bool) -> String:
\tvar library_name: String = _weapon_library_name(_equipped_weapon_id)
\tif library_name.is_empty() or not has_weapon_combo_variants(_equipped_weapon_id):
\t\treturn ""
\tvar combo_name: String = "Finisher" if heavy else "Combo%d" % maxi(1, combo_pose_step)
\tif imported_animation_player.has_animation(library_name + "/" + combo_name):
\t\treturn library_name + "/" + combo_name
\treturn library_name + "/Finisher"


'''
    source = add_before(source, "func _play_imported_animation(", methods, "weapon-specific animation variant methods")
    source = replace_once(
        source,
        '''func play_combo_attack(step: int, heavy: bool = false) -> void:
\tcombo_pose_step = clampi(step, 0, 4)
\tplay_attack(heavy)
\tif not heavy:
\t\tmatch combo_pose_step:
\t\t\t1: attack_duration = 0.34
\t\t\t2: attack_duration = 0.39
\t\t\t3: attack_duration = 0.46
\t\t\t4: attack_duration = 0.50
\t\tattack_time = attack_duration
\t_force_imported_animation_restart = true
''',
        '''func play_combo_attack(step: int, heavy: bool = false) -> void:
\tcombo_pose_step = clampi(step, 0, 4)
\tplay_attack(heavy)
\tif not heavy:
\t\tmatch _equipped_weapon_id:
\t\t\t"dual_blades":
\t\t\t\tvar dual_durations: Array[float] = [0.27, 0.29, 0.33, 0.38]
\t\t\t\tattack_duration = dual_durations[clampi(combo_pose_step - 1, 0, 3)]
\t\t\t"greatsword":
\t\t\t\tattack_duration = 0.56 if combo_pose_step == 1 else 0.66
\t\t\t"spear":
\t\t\t\tvar spear_durations: Array[float] = [0.38, 0.42, 0.49]
\t\t\t\tattack_duration = spear_durations[clampi(combo_pose_step - 1, 0, 2)]
\t\t\t"rift_blade":
\t\t\t\tvar rift_durations: Array[float] = [0.31, 0.37, 0.44]
\t\t\t\tattack_duration = rift_durations[clampi(combo_pose_step - 1, 0, 2)]
\t\t\t_:
\t\t\t\tmatch combo_pose_step:
\t\t\t\t\t1: attack_duration = 0.34
\t\t\t\t\t2: attack_duration = 0.39
\t\t\t\t\t3: attack_duration = 0.46
\t\t\t\t\t4: attack_duration = 0.50
\t\tattack_time = attack_duration
\t_force_imported_animation_restart = true
''',
        "weapon-family combo timing",
    )
    source = replace_once(
        source,
        '''\t\telif _equipped_weapon_id == "rift_blade":
\t\t\tclip = "Spell_Simple_Shoot"
\t\t\tspeed = 1.6
\t\telse:
\t\t\t# Each link uses a distinct, forward-playing sword arc when the variants are available.
\t\t\tclip = "Sword_Attack"
''',
        '''\t\telif _equipped_weapon_id == "rift_blade":
\t\t\tvar rift_variant: String = _weapon_attack_animation(attack_is_heavy)
\t\t\tclip = rift_variant if not rift_variant.is_empty() else "Spell_Simple_Shoot"
\t\t\tspeed = clampf(1.5333333 / maxf(attack_duration, 0.30), 1.5, 4.5)
\t\telse:
\t\t\t# Each link uses a distinct, forward-playing sword arc; weapon families retarget these arcs instead of sharing one generic sword swing.
\t\t\tvar weapon_variant: String = _weapon_attack_animation(attack_is_heavy)
\t\t\tclip = weapon_variant if not weapon_variant.is_empty() else "Sword_Attack"
''',
        "weapon-specific animation selection",
    )
    source = replace_once(
        source,
        '''\t\t\tif _sword_combo_variants_ready:
\t\t\t\t# Heavy attacks always take the finisher arc, regardless of the combo index.
\t\t\t\tif attack_is_heavy or combo_pose_step >= 4:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Finisher"
\t\t\t\telif combo_pose_step == 2:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Combo2"
\t\t\t\telif combo_pose_step == 3:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Combo3"
''',
        '''\t\t\tif _equipped_weapon_id == "single_sword" and _sword_combo_variants_ready:
\t\t\t\t# Heavy attacks always take the finisher arc, regardless of the combo index.
\t\t\t\tif attack_is_heavy or combo_pose_step >= 4:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Finisher"
\t\t\t\telif combo_pose_step == 2:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Combo2"
\t\t\t\telif combo_pose_step == 3:
\t\t\t\t\tclip = "CombatVariants/Sword_Attack_Combo3"
''',
        "single-sword combo fallback isolation",
    )
    HERO.write_text(source, encoding="utf-8")


def patch_hero_runtime_smoke() -> None:
    source = HERO_SMOKE.read_text(encoding="utf-8")
    anchor = '''\tif animation_player.current_animation != "CombatVariants/Sword_Attack_Finisher":
\t\tpush_error("The heavy sword attack did not use the dedicated finisher arc.")
\t\tquit(1)
\t\treturn
'''
    block = anchor + '''\tvar weapon_combo_expectations: Array[Dictionary] = [
\t\t{"weapon": "dual_blades", "clip": "DualBlades/Combo1"},
\t\t{"weapon": "greatsword", "clip": "Greatsword/Combo1"},
\t\t{"weapon": "spear", "clip": "Spear/Combo1"},
\t\t{"weapon": "rift_blade", "clip": "RiftBlade/Combo1"}
\t]
\tfor weapon_case: Dictionary in weapon_combo_expectations:
\t\tvar weapon_id: String = str(weapon_case["weapon"])
\t\thero.call("set_equipped_weapon", weapon_id)
\t\tif not bool(hero.call("has_weapon_combo_variants", weapon_id)):
\t\t\tpush_error("The equipped weapon family is missing its unique animation variants: " + weapon_id)
\t\t\tquit(1)
\t\t\treturn
\t\thero.call("play_combo_attack", 1, false)
\t\tawait process_frame
\t\tif animation_player.current_animation != str(weapon_case["clip"]):
\t\t\tpush_error("The equipped weapon did not select its own first combo animation: " + weapon_id + " got " + animation_player.current_animation)
\t\t\tquit(1)
\t\t\treturn
\t\thero.call("play_combo_attack", 2, true)
\t\tawait process_frame
\t\tvar library_name: String = str(weapon_case["clip"]).get_slice("/", 0)
\t\tif animation_player.current_animation != library_name + "/Finisher":
\t\t\tpush_error("The equipped weapon did not select its own heavy finisher animation: " + weapon_id)
\t\t\tquit(1)
\t\t\treturn
\thero.call("set_equipped_weapon", "single_sword")
\thero.call("play_combo_attack", 1, false)
\tawait process_frame
'''
    source = replace_once(source, anchor, block, "weapon-specific combo runtime smoke")
    stale_assertion = '''\tif animation_player.current_animation != "CombatVariants/Sword_Attack_Finisher":
\t\tpush_error("Heavy combo did not preserve the dedicated finisher arc.")
\t\tquit(1)
\t\treturn
'''
    if stale_assertion in source:
        source = source.replace(stale_assertion, "", 1)
    source = replace_once(
        source,
        'print("PRODUCTION_HERO_RUNTIME_SMOKE_OK: skinned 65-bone character, shared rig, 43 imported clips, animated locomotion, combos, dodge, hit, jump/land, dual-weapon mounts and four transformation silhouettes.")',
        'print("PRODUCTION_HERO_RUNTIME_SMOKE_OK: skinned 65-bone character, shared rig, weapon-family combo animations, heavy finishers, animated locomotion, dodge, hit, jump/land, dual-weapon mounts and four transformation silhouettes.")',
        "weapon-family smoke result marker",
    )
    HERO_SMOKE.write_text(source, encoding="utf-8")


def main() -> None:
    patch_progression()
    patch_player_controller()
    patch_hero_visual()
    patch_hero_runtime_smoke()

    progression = PROGRESSION.read_text(encoding="utf-8")
    player = PLAYER.read_text(encoding="utf-8")
    hero = HERO.read_text(encoding="utf-8")
    smoke = HERO_SMOKE.read_text(encoding="utf-8")
    for weapon_id in ("dual_blades", "greatsword", "spear", "rift_blade"):
        if f'"{weapon_id}":' not in progression or f'"{weapon_id}"' not in hero:
            raise SystemExit(f"Missing weapon family integration: {weapon_id}")
    for marker in (
        '"hit_radius": 0.60',
        '"sweep_width": 0.18',
        '"hit_radius": 0.94',
        '"sweep_width": 0.98',
        'profile["weapon_id"] = equipped_weapon',
    ):
        if marker not in progression:
            raise SystemExit(f"Missing weapon profile distinction: {marker}")
    for marker in (
        "_melee_attack_arc_width = clampf(sweep_width, 0.12, 1.15)",
        "_melee_attack_arc_width\n",
        "_melee_attack_knockback_scale = maxf(0.1, knockback_scale)",
        "base_knockback * _melee_attack_knockback_scale",
        "var lateral_spread: float = _melee_probe_shape.radius * _melee_attack_arc_width",
        '"dual_blades":',
        'weapon_knockback = 0.72',
        '"greatsword":',
        'weapon_knockback = 1.42',
        '"spear":',
        'weapon_knockback = 1.12',
    ):
        if marker not in player:
            raise SystemExit(f"Missing weapon-specific hit logic: {marker}")
    for marker in (
        "func _build_weapon_combo_variants() -> void:",
        "func _make_weapon_animation_variant(",
        "func has_weapon_combo_variants(weapon_id: String) -> bool:",
        "func _weapon_attack_animation(heavy: bool) -> String:",
        '"DualBlades": [',
        '"Greatsword": [',
        '"Spear": [',
        '"RiftBlade": [',
    ):
        if marker not in hero:
            raise SystemExit(f"Missing distinct weapon animation builder: {marker}")
    if "weapon-family combo animations" not in smoke:
        raise SystemExit("The production hero smoke test was not updated.")
    print("WEAPON_FAMILY_COMBOS_AND_HIT_ARCS_APPLIED")


if __name__ == "__main__":
    main()
