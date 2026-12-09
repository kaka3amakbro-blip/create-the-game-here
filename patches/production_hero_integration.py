"""Integrate the pinned, licensed Quaternius rig and retargeted clip library."""
from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERO = ROOT / "scripts/player/hero_visual.gd"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


INTEGRATION = r'''
const PRODUCTION_HERO_PATH: String = "res://assets/vendor/quaternius/night-striker.glb"
const PRODUCTION_ANIMATION_PATH: String = "res://assets/vendor/quaternius/universal-animation-library.glb"
const PRODUCTION_HERO_HEIGHT: float = 1.98

var imported_hero: Node3D
var imported_skeleton: Skeleton3D
var imported_animation_scene: Node3D
var imported_animation_player: AnimationPlayer
var imported_chest_attachment: BoneAttachment3D
var imported_weapon_attachment_right: BoneAttachment3D
var imported_weapon_attachment_left: BoneAttachment3D
var imported_chest_plate: MeshInstance3D
var imported_chest_core: MeshInstance3D
var _imported_model_scale: float = 1.0
var _equipped_weapon_id: String = "single_sword"
var _equipped_armor_id: String = "trail_leather"
var _was_airborne: bool = false
var _landing_animation_time: float = 0.0
var _last_imported_animation: String = ""
var _imported_animation_speed: float = 1.0

func _setup_imported_hero() -> void:
	var hero_pack: PackedScene = load(PRODUCTION_HERO_PATH) as PackedScene
	var animation_pack: PackedScene = load(PRODUCTION_ANIMATION_PATH) as PackedScene
	if hero_pack == null or animation_pack == null:
		push_warning("Production hero assets are unavailable; retaining the procedural fallback rig.")
		return

	imported_hero = hero_pack.instantiate() as Node3D
	if imported_hero == null:
		push_warning("The imported hero scene root is not Node3D; retaining the procedural fallback rig.")
		return
	imported_hero.name = "ImportedHero"
	add_child(imported_hero)
	await get_tree().process_frame
	_fit_imported_hero()

	imported_skeleton = imported_hero.find_child("Skeleton3D", true, false) as Skeleton3D
	if imported_skeleton == null or imported_skeleton.get_bone_count() < 60:
		push_warning("Imported hero skeleton is incomplete; retaining the procedural fallback rig.")
		imported_hero.queue_free()
		imported_hero = null
		return

	imported_animation_scene = animation_pack.instantiate() as Node3D
	if imported_animation_scene == null:
		push_warning("Animation library scene could not be instantiated; retaining the procedural fallback rig.")
		imported_hero.queue_free()
		imported_hero = null
		return
	imported_animation_scene.name = "ProductionAnimationSource"
	add_child(imported_animation_scene)
	var mannequin: MeshInstance3D = imported_animation_scene.find_child("Mannequin", true, false) as MeshInstance3D
	if mannequin != null:
		mannequin.visible = false
	imported_animation_player = imported_animation_scene.get_node_or_null("AnimationPlayer") as AnimationPlayer
	if imported_animation_player == null:
		push_warning("Imported animation library has no AnimationPlayer; retaining the procedural fallback rig.")
		imported_animation_scene.queue_free()
		imported_hero.queue_free()
		imported_animation_scene = null
		imported_hero = null
		return

	# Both source GLBs expose the same 65-bone humanoid skeleton and ordering.
	imported_animation_player.root_node = NodePath("../../ImportedHero")
	imported_animation_scene.visible = false
	if imported_animation_player.get_animation_list().size() < 20:
		push_warning("Imported animation library contains too few clips; retaining the procedural fallback rig.")
		imported_animation_scene.queue_free()
		imported_hero.queue_free()
		imported_animation_scene = null
		imported_hero = null
		imported_animation_player = null
		return

	# Keep the old 20-bone Skeleton3D hidden as a deterministic fallback and
	# preserve the original gameplay-facing animation API.
	if skeleton != null:
		skeleton.visible = false
	imported_weapon_attachment_left = _create_imported_bone_attachment("hand_l", "LeftWeaponMount")
	imported_weapon_attachment_right = _create_imported_bone_attachment("hand_r", "RightWeaponMount")
	left_hand = imported_weapon_attachment_left
	right_hand = imported_weapon_attachment_right
	imported_chest_attachment = _create_imported_bone_attachment("spine_03", "RiftChestAttachment")
	_build_imported_chest_details()

	# Move the existing four designed transformation silhouettes onto the
	# production character rather than leaving them at world origin.
	for form_group: Node3D in form_nodes:
		if form_group.get_parent() != null:
			form_group.get_parent().remove_child(form_group)
		imported_hero.add_child(form_group)
		form_group.scale = Vector3.ONE * 0.74

	set_equipped_weapon(_equipped_weapon_id)
	set_equipped_armor(_equipped_armor_id)
	_play_imported_animation("Idle", 1.0, 0.0)
	print("PRODUCTION_HERO_RUNTIME_READY bones=", imported_skeleton.get_bone_count(), " clips=", imported_animation_player.get_animation_list().size())

func _fit_imported_hero() -> void:
	if imported_hero == null:
		return
	var model_bounds: AABB = AABB()
	var has_bounds: bool = false
	for child: Node in imported_hero.find_children("*", "MeshInstance3D", true, false):
		var mesh_instance: MeshInstance3D = child as MeshInstance3D
		if mesh_instance == null or mesh_instance.mesh == null:
			continue
		var to_model: Transform3D = imported_hero.global_transform.affine_inverse() * mesh_instance.global_transform
		var transformed_bounds: AABB = to_model * mesh_instance.get_aabb()
		if not has_bounds:
			model_bounds = transformed_bounds
			has_bounds = true
		else:
			model_bounds = model_bounds.merge(transformed_bounds)
	if not has_bounds or model_bounds.size.y <= 0.01:
		return
	_imported_model_scale = PRODUCTION_HERO_HEIGHT / model_bounds.size.y
	imported_hero.scale = Vector3.ONE * _imported_model_scale
	imported_hero.position.y = -model_bounds.position.y * _imported_model_scale

func _create_imported_bone_attachment(bone_name: String, attachment_name: String) -> BoneAttachment3D:
	if imported_skeleton == null or imported_skeleton.find_bone(bone_name) < 0:
		return null
	var attachment := BoneAttachment3D.new()
	attachment.name = attachment_name
	attachment.bone_name = bone_name
	imported_skeleton.add_child(attachment)
	return attachment

func _build_imported_chest_details() -> void:
	if imported_chest_attachment == null:
		return
	var armor_material := _material(Color(0.08, 0.16, 0.20), 0.88, 0.24)
	var gold_material := _material(Color(0.76, 0.59, 0.28), 0.82, 0.22)
	var core_material := _material(Color(0.08, 0.96, 0.80), 0.32, 0.18, Color(0.04, 0.88, 0.72))
	imported_chest_plate = _add_box(imported_chest_attachment, Vector3(0.42, 0.23, 0.075), Vector3(0, 0.015, -0.105), armor_material, Vector3.ZERO, "ProductionChestPlate")
	_add_box(imported_chest_attachment, Vector3(0.30, 0.025, 0.018), Vector3(0, 0.11, -0.151), gold_material, Vector3.ZERO, "ProductionChestRidge")
	imported_chest_core = _add_sphere(imported_chest_attachment, 0.064, Vector3(0, -0.015, -0.161), core_material, Vector3(0.9, 1.15, 0.48), "ProductionRiftCore")
	energy_core = imported_chest_core
	base_core_material = core_material
	base_torso_material = armor_material

func _play_imported_animation(clip_name: String, speed_scale: float = 1.0, blend: float = 0.12) -> void:
	if imported_animation_player == null or not imported_animation_player.has_animation(clip_name):
		return
	var safe_speed: float = clampf(speed_scale, 0.35, 4.5)
	if imported_animation_player.current_animation != clip_name or not imported_animation_player.is_playing():
		imported_animation_player.play(clip_name, blend, safe_speed)
	else:
		imported_animation_player.speed_scale = safe_speed
	_last_imported_animation = clip_name
	_imported_animation_speed = safe_speed

func _update_imported_animation(_delta: float) -> void:
	if imported_animation_player == null:
		return
	var clip: String = "Idle"
	var speed: float = 1.0
	if transformation_time > 0.0:
		clip = "Spell_Simple_Enter"
	elif transformation_finish_time > 0.0:
		clip = "Spell_Simple_Shoot"
		speed = 1.12
	elif hit_flash_time > 0.0:
		clip = "Hit_Chest"
		speed = 1.1
	elif parry_pose_time > 0.0:
		clip = "Sword_Attack"
		speed = 2.0
	elif blocking_pose:
		clip = "Sword_Idle"
	elif dodge_pose_time > 0.0:
		clip = "Roll"
		speed = 3.0
	elif attack_time > 0.0:
		if _equipped_weapon_id == "bow":
			clip = "Pistol_Shoot"
			speed = 1.4
		elif _equipped_weapon_id == "rift_blade":
			clip = "Spell_Simple_Shoot"
			speed = 1.6
		elif attack_is_heavy:
			clip = "Sword_Attack"
			speed = 1.25
		elif combo_pose_step == 1:
			clip = "Punch_Jab"
			speed = 1.65
		elif combo_pose_step == 2:
			clip = "Punch_Cross"
			speed = 1.7
		else:
			clip = "Sword_Attack"
			speed = 2.4
	elif _landing_animation_time > 0.0:
		clip = "Jump_Land"
		speed = 1.5
	elif airborne:
		clip = "Jump" if vertical_speed > 0.0 else "Jump_Land"
		speed = 1.4
	elif motion_amount > 0.78:
		clip = "Sprint"
	elif motion_amount > 0.40:
		clip = "Jog_Fwd"
	elif motion_amount > 0.06:
		clip = "Walk"
	_play_imported_animation(clip, speed)
'''


def main() -> None:
    source = HERO.read_text(encoding="utf-8")
    if "PRODUCTION_HERO_RUNTIME_READY" in source:
        print("PRODUCTION_HERO_INTEGRATION_ALREADY_APPLIED")
        return
    source = replace_once(
        source,
        'var animation_state: String = "idle"\n\nfunc _ready() -> void:\n\t_build_rig()\n',
        'var animation_state: String = "idle"\n\nfunc _ready() -> void:\n\t_build_rig()\n\t_setup_imported_hero()\n',
        "hero ready hook",
    )
    source = replace_once(
        source,
        'func set_equipped_weapon(weapon_id: String) -> void:\n\tif is_instance_valid(weapon_root):',
        'func set_equipped_weapon(weapon_id: String) -> void:\n\t_equipped_weapon_id = weapon_id\n\tif is_instance_valid(weapon_root):',
        "weapon selection tracking",
    )
    source = replace_once(
        source,
        'func set_equipped_armor(armor_id: String) -> void:\n\tvar armor_color := Color(0.105, 0.205, 0.245)',
        'func set_equipped_armor(armor_id: String) -> void:\n\t_equipped_armor_id = armor_id\n\tvar armor_color := Color(0.105, 0.205, 0.245)',
        "armor selection tracking",
    )
    source = replace_once(
        source,
        '\tif right_pauldron != null:\n\t\tright_pauldron.material_override = _material(trim_color, 0.78, 0.25)\n\tfor key: String in armor_variant_groups.keys():',
        '\tif right_pauldron != null:\n\t\tright_pauldron.material_override = _material(trim_color, 0.78, 0.25)\n'
        '\tif imported_chest_plate != null:\n'
        '\t\tvar imported_color := armor_color.lightened(0.12)\n'
        '\t\timported_chest_plate.material_override = _material(imported_color, 0.82, 0.24)\n'
        '\tfor key: String in armor_variant_groups.keys():',
        "production armor palette application",
    )
    source = replace_once(
        source,
        '\telif energy_core != null and transformation_time <= 0.0 and transformation_finish_time <= 0.0:\n\t\tenergy_core.scale = energy_core.scale.lerp(Vector3.ONE, minf(1.0, delta * 4.0))\n\nfunc _pose(',
        '\telif energy_core != null and transformation_time <= 0.0 and transformation_finish_time <= 0.0:\n\t\tenergy_core.scale = energy_core.scale.lerp(Vector3.ONE, minf(1.0, delta * 4.0))\n'
        '\t_landing_animation_time = maxf(0.0, _landing_animation_time - delta)\n'
        '\t_update_imported_animation(delta)\n\nfunc _pose(',
        "imported animation update hook",
    )
    source = replace_once(
        source,
        'func set_air_state(is_airborne: bool, y_speed: float) -> void:\n\tairborne = is_airborne\n\tvertical_speed = y_speed',
        'func set_air_state(is_airborne: bool, y_speed: float) -> void:\n'
        '\tif is_airborne and not _was_airborne:\n'
        '\t\t# Leaving the ground commits the locomotion state and interrupts stale ground-only poses.\n'
        '\t\t_landing_animation_time = 0.0\n'
        '\t\tdodge_pose_time = 0.0\n'
        '\t\thit_flash_time = 0.0\n'
        '\t\tparry_pose_time = 0.0\n'
        '\t\tattack_time = 0.0\n'
        '\t\tblocking_pose = false\n'
        '\tif _was_airborne and not is_airborne:\n'
        '\t\t_landing_animation_time = 0.34\n'
        '\tairborne = is_airborne\n'
        '\t_was_airborne = is_airborne\n'
        '\tvertical_speed = y_speed\n'
        '\t_update_imported_animation(0.0)',
        "landing animation transition",
    )
    source += INTEGRATION
    HERO.write_text(source, encoding="utf-8")
    print("PRODUCTION_HERO_INTEGRATION_APPLIED")


if __name__ == "__main__":
    main()
