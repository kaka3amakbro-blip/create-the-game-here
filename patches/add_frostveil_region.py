#!/usr/bin/env python3
"""Add Frostveil as a connected frozen region with hazards, quest, enemies and a multi-phase boss."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


def write_project_file(relative_path: str, content: str) -> None:
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def create_frost_wraith() -> None:
    write_project_file("scripts/world/frost_wraith.gd", '''class_name FrostWraith
extends RiftStalker

func _build_character() -> void:
\tsuper._build_character()
\tvar glacier := StandardMaterial3D.new()
\tglacier.albedo_color = Color(0.27, 0.48, 0.61)
\tglacier.metallic = 0.52
\tglacier.roughness = 0.32
\tvar frost := StandardMaterial3D.new()
\tfrost.albedo_color = Color(0.66, 0.92, 1.0)
\tfrost.emission_enabled = true
\tfrost.emission = Color(0.20, 0.77, 1.0)
\tfrost.emission_energy_multiplier = 2.7
\tif body_visual != null:
\t\tbody_visual.material_override = glacier
\tif eye_material != null:
\t\teye_material.albedo_color = Color(0.73, 0.96, 1.0)
\t\teye_material.emission = Color(0.20, 0.82, 1.0)
\t\teye_material.emission_energy_multiplier = 3.1
\tfor side in [-1.0, 1.0]:
\t\tvar ice_fin := MeshInstance3D.new()
\t\tice_fin.name = "FrostCrownFin_%s" % str(side)
\t\tvar fin_mesh := PrismMesh.new()
\t\tfin_mesh.size = Vector3(0.32, 0.92, 0.20)
\t\tice_fin.mesh = fin_mesh
\t\tice_fin.position = Vector3(side * 0.28, 1.78, 0.08)
\t\tice_fin.rotation.z = side * -0.34
\t\tice_fin.material_override = frost
\t\tadd_child(ice_fin)
\tvar chest_shard := MeshInstance3D.new()
\tchest_shard.name = "FrozenHeartShard"
\tvar shard_mesh := PrismMesh.new()
\tshard_mesh.size = Vector3(0.34, 0.70, 0.22)
\tchest_shard.mesh = shard_mesh
\tchest_shard.position = Vector3(0.0, 1.10, -0.36)
\tchest_shard.material_override = frost
\tadd_child(chest_shard)
''')
    print("FROST WRAITH ENEMY CREATED")


def create_frost_archer() -> None:
    write_project_file("scripts/world/frost_archer.gd", '''class_name FrostArcher
extends ThornArcher

func _build_character() -> void:
\tsuper._build_character()
\tvar ice_robe := StandardMaterial3D.new()
\tice_robe.albedo_color = Color(0.13, 0.30, 0.45)
\tice_robe.metallic = 0.36
\tice_robe.roughness = 0.62
\tvar crystal := StandardMaterial3D.new()
\tcrystal.albedo_color = Color(0.57, 0.88, 1.0)
\tcrystal.emission_enabled = true
\tcrystal.emission = Color(0.16, 0.64, 1.0)
\tcrystal.emission_energy_multiplier = 2.5
\tif body_visual != null:
\t\tbody_visual.material_override = ice_robe
\tif bow_material != null:
\t\tbow_material.albedo_color = Color(0.25, 0.76, 1.0)
\t\tbow_material.emission = Color(0.13, 0.69, 1.0)
\t\tbow_material.emission_energy_multiplier = 2.0
\tif eye_material != null:
\t\teye_material.albedo_color = Color(0.70, 0.96, 1.0)
\t\teye_material.emission = Color(0.18, 0.76, 1.0)
\t\teye_material.emission_energy_multiplier = 2.8
\tfor side in [-1.0, 1.0]:
\t\tvar shoulder_crystal := MeshInstance3D.new()
\t\tshoulder_crystal.name = "FrostArcherCrystal_%s" % str(side)
\t\tvar crystal_mesh := PrismMesh.new()
\t\tcrystal_mesh.size = Vector3(0.24, 0.62, 0.22)
\t\tshoulder_crystal.mesh = crystal_mesh
\t\tshoulder_crystal.position = Vector3(side * 0.35, 1.58, 0.02)
\t\tshoulder_crystal.rotation.z = side * -0.3
\t\tshoulder_crystal.material_override = crystal
\t\tadd_child(shoulder_crystal)
''')
    print("FROST ARCHER ENEMY CREATED")


def create_glacial_sentinel() -> None:
    write_project_file("scripts/world/glacial_sentinel.gd", '''class_name GlacialSentinel
extends TrainingEnemy

func _ready() -> void:
\tmax_health = 540.0
\tmove_speed = 2.15
\tsuper._ready()

func _build_character() -> void:
\tsuper._build_character()
\tvar deep_ice := StandardMaterial3D.new()
\tdeep_ice.albedo_color = Color(0.065, 0.16, 0.28)
\tdeep_ice.metallic = 0.62
\tdeep_ice.roughness = 0.30
\tvar silver := StandardMaterial3D.new()
\tsilver.albedo_color = Color(0.48, 0.72, 0.82)
\tsilver.metallic = 0.70
\tsilver.roughness = 0.28
\tvar frozen_core := StandardMaterial3D.new()
\tfrozen_core.albedo_color = Color(0.55, 0.91, 1.0)
\tfrozen_core.emission_enabled = true
\tfrozen_core.emission = Color(0.12, 0.68, 1.0)
\tfrozen_core.emission_energy_multiplier = 3.2
\tfor mesh_node in find_children("*", "MeshInstance3D", true, false):
\t\tvar mesh_instance := mesh_node as MeshInstance3D
\t\tif mesh_instance == weakpoint_core or mesh_instance == attack_telegraph:
\t\t\tcontinue
\t\tif mesh_instance.name.begins_with("WardenShoulder") or mesh_instance.name.begins_with("FrostCrown"):
\t\t\tmesh_instance.material_override = silver
\t\telif mesh_instance.name.begins_with("Boss") or mesh_instance.name.begins_with("Magma"):
\t\t\tmesh_instance.material_override = frozen_core
\t\telse:
\t\t\tmesh_instance.material_override = deep_ice
\tif visual_head != null:
\t\tvisual_head.material_override = frozen_core
\tif weakpoint_material != null:
\t\tweakpoint_material.albedo_color = Color(0.37, 0.80, 1.0)
\t\tweakpoint_material.emission = Color(0.10, 0.70, 1.0)
\t\tweakpoint_material.emission_energy_multiplier = 1.7
\tfor side in [-1.0, 1.0]:
\t\tvar crown := MeshInstance3D.new()
\t\tcrown.name = "FrostCrown_%s" % str(side)
\t\tvar crown_mesh := PrismMesh.new()
\t\tcrown_mesh.size = Vector3(0.30, 1.20, 0.25)
\t\tcrown.mesh = crown_mesh
\t\tcrown.position = Vector3(side * 0.38, 2.33, 0.02)
\t\tcrown.rotation.z = side * -0.28
\t\tcrown.material_override = silver
\t\tadd_child(crown)
\tvar chest_plate := MeshInstance3D.new()
\tchest_plate.name = "GlacialCoreFrame"
\tvar plate_mesh := PrismMesh.new()
\tplate_mesh.size = Vector3(0.72, 0.94, 0.18)
\tchest_plate.mesh = plate_mesh
\tchest_plate.position = Vector3(0.0, 1.22, -0.41)
\tchest_plate.material_override = silver
\tadd_child(chest_plate)

func _choose_attack_pattern(distance: float) -> String:
\tif boss_phase == 1:
\t\treturn "ice_lance" if distance > 4.5 else "frost_wave"
\tif boss_phase == 2:
\t\treturn "frost_wave" if distance <= 3.8 and attack_sequence % 2 == 0 else "ice_lance"
\treturn "glacial_burst" if attack_sequence % 2 == 0 else "ice_lance"

func _begin_boss_attack(pattern: String) -> void:
\tcurrent_attack = pattern
\tvar warning_color := Color(0.25, 0.78, 1.0)
\tmatch pattern:
\t\t"ice_lance":
\t\t\tattack_windup = 0.90 if boss_phase == 1 else 0.72
\t\t\tcurrent_attack_radius = 9.5
\t\t\tcurrent_attack_damage = 17.0 + float(boss_phase - 1) * 3.0
\t\t\tvar lane := BoxMesh.new()
\t\t\tlane.size = Vector3(1.9, 0.075, 9.4)
\t\t\tattack_telegraph.mesh = lane
\t\t\tattack_telegraph.position = Vector3(0.0, 0.075, -4.7)
\t\t\tattack_telegraph.rotation = Vector3.ZERO
\t\t\twarning_color = Color(0.30, 0.83, 1.0)
\t\t"frost_wave":
\t\t\tattack_windup = 0.82 if boss_phase == 1 else 0.64
\t\t\tcurrent_attack_radius = 4.45
\t\t\tcurrent_attack_damage = 15.0 + float(boss_phase - 1) * 2.8
\t\t\tvar wave := TorusMesh.new()
\t\t\twave.inner_radius = 0.72
\t\t\twave.outer_radius = 0.90
\t\t\twave.rings = 8
\t\t\twave.ring_segments = 32
\t\t\tattack_telegraph.mesh = wave
\t\t\tattack_telegraph.position = Vector3(0.0, 0.075, 0.0)
\t\t\tattack_telegraph.rotation = Vector3.ZERO
\t\t\tattack_telegraph.scale = Vector3.ONE * (current_attack_radius / 1.6)
\t\t\twarning_color = Color(0.20, 0.94, 1.0)
\t\t"glacial_burst":
\t\t\tattack_windup = 1.08
\t\t\tcurrent_attack_radius = 6.4
\t\t\tcurrent_attack_damage = 24.0
\t\t\tvar burst := TorusMesh.new()
\t\t\tburst.inner_radius = 0.72
\t\t\tburst.outer_radius = 0.92
\t\t\tburst.rings = 8
\t\t\tburst.ring_segments = 32
\t\t\tattack_telegraph.mesh = burst
\t\t\tattack_telegraph.position = Vector3(0.0, 0.075, 0.0)
\t\t\tattack_telegraph.rotation = Vector3.ZERO
\t\t\tattack_telegraph.scale = Vector3.ONE * (current_attack_radius / 1.6)
\t\t\twarning_color = Color(0.80, 0.96, 1.0)
\t\t_:
\t\t\tcurrent_attack = "frost_wave"
\t\t\tattack_windup = 0.82
\t\t\tcurrent_attack_radius = 4.45
\t\t\tcurrent_attack_damage = 15.0
\t\tattack_telegraph.scale = Vector3.ONE * (current_attack_radius / 1.6)
\tattack_telegraph.visible = true
\tvar warning := attack_telegraph.material_override as StandardMaterial3D
\tif warning != null:
\t\twarning.albedo_color = warning_color
\t\twarning.emission = warning_color
\t\twarning.emission_energy_multiplier = 3.0
\tif weakpoint_material != null:
\t\tweakpoint_material.emission_energy_multiplier = 0.22

func _resolve_boss_attack() -> void:
\tattack_telegraph.visible = false
\tvar hit := false
\tif is_instance_valid(target):
\t\tvar offset := target.global_position - global_position
\t\tvar distance := offset.length()
\t\tvar is_in_attack := distance <= current_attack_radius
\t\tif current_attack == "ice_lance":
\t\t\tvar horizontal := offset
\t\t\thorizontal.y = 0.0
\t\t\tvar forward := Vector3(sin(rotation.y), 0.0, cos(rotation.y))
\t\t\tis_in_attack = horizontal.length() <= 9.5 and horizontal.length() > 0.1 and forward.dot(horizontal.normalized()) >= 0.58
\t\tif is_in_attack and target.has_method("receive_damage"):
\t\t\ttarget.call("receive_damage", current_attack_damage, global_position)
\t\t\thit = true
\tattack_cooldown = 1.62 if boss_phase == 1 else (1.30 if boss_phase == 2 else 1.05)
\tboss_exposure_timer = 1.45 if not hit else 1.0
\tattack_sequence += 1
\tcurrent_attack = ""
\t_refresh_weakpoint_visual()

func _refresh_weakpoint_visual() -> void:
\tif weakpoint_material == null:
\t\treturn
\tif boss_exposure_timer > 0.0:
\t\tweakpoint_material.albedo_color = Color(0.88, 0.99, 1.0)
\t\tweakpoint_material.emission = Color(0.42, 0.94, 1.0)
\t\tweakpoint_material.emission_energy_multiplier = 4.1
\telif boss_phase == 3:
\t\tweakpoint_material.albedo_color = Color(0.72, 0.83, 1.0)
\t\tweakpoint_material.emission = Color(0.36, 0.60, 1.0)
\t\tweakpoint_material.emission_energy_multiplier = 3.1
\telif boss_phase == 2:
\t\tweakpoint_material.albedo_color = Color(0.40, 0.84, 1.0)
\t\tweakpoint_material.emission = Color(0.15, 0.73, 1.0)
\t\tweakpoint_material.emission_energy_multiplier = 2.2
\telse:
\t\tweakpoint_material.albedo_color = Color(0.32, 0.68, 0.90)
\t\tweakpoint_material.emission = Color(0.10, 0.58, 0.95)
\t\tweakpoint_material.emission_energy_multiplier = 1.5

func receive_damage(amount: float) -> void:
\tif health <= 0.0 or amount <= 0.0:
\t\treturn
\tvar previous_health := health
\tsuper.receive_damage(amount)
\tif health < previous_health:
\t\tRiftCombatFX.spawn_impact(get_parent(), global_position + Vector3(0.0, 1.25, 0.0), Color(0.30, 0.82, 1.0), clampf(amount / 26.0, 0.7, 1.7))
''')
    print("GLACIAL SENTINEL BOSS CREATED")


def create_frostveil_region() -> None:
    write_project_file("scripts/world/frostveil_region.gd", '''class_name FrostveilRegion
extends Node3D

signal enemy_defeated
signal boss_defeated
signal boss_health_changed(current: float, maximum: float)
signal boss_phase_changed(phase: int)

var player_target: Node3D
var boss: GlacialSentinel
var scout: VerdantVillageNPC
var chest: VerdantTreasureChest
var return_portal: Node3D
var castle_altar: Node3D
var wraiths: Array[FrostWraith] = []
var archers: Array[FrostArcher] = []
var resources: Array[VerdantResourceNode] = []
var discoveries: Dictionary = {}
var chest_opened: bool = false
var boss_is_defeated: bool = false
var ice_hazard_count: int = 0
var built: bool = false

func _locale_text(key: String) -> String:
\tvar locale_node := get_node_or_null("/root/GameLocale")
\treturn str(locale_node.call("t", key)) if locale_node != null else key

func _add_box_collision(parent: Node3D, node_name: String, at: Vector3, size: Vector3) -> void:
\tvar body := StaticBody3D.new()
\tbody.name = node_name
\tbody.position = at
\tvar collision := CollisionShape3D.new()
\tcollision.name = node_name + "Shape"
\tvar shape := BoxShape3D.new()
\tshape.size = size
\tcollision.shape = shape
\tbody.add_child(collision)
\tparent.add_child(body)

func build(target: Node3D, defeated: bool, cache_opened: bool, saved_discoveries: Dictionary, saved_resources: Dictionary) -> void:
\tif built:
\t\treturn
\tbuilt = true
\tplayer_target = target
\tboss_is_defeated = defeated
\tchest_opened = cache_opened
\tdiscoveries = saved_discoveries.duplicate(true)
\t_build_snowfield()
\t_build_frozen_lake()
\t_build_snowy_forest()
\t_build_frozen_village()
\t_build_ice_cave()
\t_build_ice_citadel()
\t_spawn_scout()
\t_spawn_return_portal()
\t_spawn_resources(saved_resources)
\t_spawn_discoveries()
\t_spawn_cache()
\t_spawn_frost_enemies()
\tif not boss_is_defeated:
\t\t_spawn_boss()
\t_spawn_snow_motes()

func set_active(value: bool) -> void:
\tvisible = value
\tprocess_mode = Node.PROCESS_MODE_INHERIT if value else Node.PROCESS_MODE_DISABLED
\tset_process(value)
\tset_physics_process(value)
\tif value:
\t\tfor wraith in wraiths:
\t\t\tif is_instance_valid(wraith):
\t\t\t\twraith.activate_against(player_target)
\t\tfor archer in archers:
\t\t\tif is_instance_valid(archer):
\t\t\t\tarcher.activate_against(player_target)

func activate_boss() -> bool:
\tif boss_is_defeated or not is_instance_valid(boss) or boss.activated:
\t\treturn false
\tboss.activated = true
\treturn true

func _build_snowfield() -> void:
\tvar ground := MeshInstance3D.new()
\tground.name = "FrostveilSnowTerrain"
\tvar ground_mesh := PlaneMesh.new()
\tground_mesh.size = Vector2(116.0, 116.0)
\tground_mesh.subdivide_width = 2
\tground_mesh.subdivide_depth = 2
\tground.mesh = ground_mesh
\tvar snow := StandardMaterial3D.new()
\tsnow.albedo_color = Color(0.74, 0.86, 0.93)
\tsnow.roughness = 0.96
\tsnow.metallic = 0.015
\tground.material_override = snow
\tground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\tadd_child(ground)
\tvar collision_body := StaticBody3D.new()
\tcollision_body.name = "FrostveilTerrainCollision"
\tvar collision := CollisionShape3D.new()
\tvar shape := BoxShape3D.new()
\tshape.size = Vector3(116.0, 0.7, 116.0)
\tcollision.shape = shape
\tcollision.position.y = -0.35
\tcollision_body.add_child(collision)
\tadd_child(collision_body)
\tvar snow_path := MeshInstance3D.new()
\tsnow_path.name = "PilgrimSnowTrail"
\tvar path_mesh := PlaneMesh.new()
\tpath_mesh.size = Vector2(6.8, 88.0)
\tsnow_path.mesh = path_mesh
\tsnow_path.position = Vector3(0.0, 0.014, 0.0)
\tvar path_material := StandardMaterial3D.new()
\tpath_material.albedo_color = Color(0.50, 0.66, 0.75)
\tpath_material.roughness = 0.86
\tpath_material.metallic = 0.07
\tsnow_path.material_override = path_material
\tsnow_path.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\tadd_child(snow_path)
\nfunc _build_frozen_lake() -> void:
\tvar lake := MeshInstance3D.new()
\tlake.name = "MirrorfrostFrozenLake"
\tvar lake_mesh := PlaneMesh.new()
\tlake_mesh.size = Vector2(28.0, 60.0)
\tlake_mesh.subdivide_width = 34
\tlake_mesh.subdivide_depth = 64
\tlake.mesh = lake_mesh
\tlake.position = Vector3(0.0, 0.035, -3.0)
\tvar shader := Shader.new()
\tshader.code = """shader_type spatial;\nrender_mode cull_disabled;\nuniform vec3 deep_ice : source_color = vec3(0.08, 0.25, 0.38);\nuniform vec3 pale_ice : source_color = vec3(0.58, 0.86, 0.96);\nvoid fragment() {\n    float fracture = smoothstep(0.62, 0.91, sin(UV.x * 62.0 + sin(UV.y * 17.0) * 2.2) * cos(UV.y * 75.0) * 0.5 + 0.5);\n    float shimmer = 0.5 + 0.5 * sin(UV.x * 19.0 + UV.y * 9.0 + TIME * 0.27);\n    vec3 ice = mix(deep_ice, pale_ice, 0.28 + shimmer * 0.23 + fracture * 0.32);\n    ALBEDO = ice;\n    METALLIC = 0.26;\n    ROUGHNESS = 0.20;\n    SPECULAR = 0.9;\n    EMISSION = ice * (0.035 + fracture * 0.09);\n}\n"""
\tvar ice_material := ShaderMaterial.new()
\tice_material.shader = shader
\tlake.material_override = ice_material
\tlake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\tadd_child(lake)
\t# Two cracked-ice zones flank the raised bridge; the marked crossing is safe.
\tfor center_z in [-25.5, 16.5]:
\t\tvar hazard := Area3D.new()
\t\thazard.name = "CrackingIceZone_%s" % str(center_z)
\t\thazard.collision_layer = 0
\t\thazard.collision_mask = 1
\t\thazard.monitoring = true
\t\tvar hazard_shape := CollisionShape3D.new()
\t\tvar box := BoxShape3D.new()
\t\tbox.size = Vector3(27.0, 0.52, 14.0)
\t\thazard_shape.shape = box
\t\thazard_shape.position.y = 0.14
\t\thazard.add_child(hazard_shape)
\t\thazard.position = Vector3(0.0, -0.16, center_z)
\t\thazard.body_entered.connect(_on_ice_body_entered)
\t\tadd_child(hazard)
\t\tice_hazard_count += 1
\tvar bridge := StaticBody3D.new()
\tbridge.name = "FrozenLakeBridge"
\tbridge.position = Vector3(0.0, 0.42, -4.5)
\tvar deck := MeshInstance3D.new()
\tdeck.name = "FrozenBridgeDeck"
\tvar deck_mesh := BoxMesh.new()
\tdeck_mesh.size = Vector3(6.0, 0.52, 27.0)
\tdeck.mesh = deck_mesh
\tvar deck_material := StandardMaterial3D.new()
\tdeck_material.albedo_color = Color(0.38, 0.64, 0.78)
\tdeck_material.metallic = 0.18
\tdeck_material.roughness = 0.25
\tdeck_material.emission_enabled = true
\tdeck_material.emission = Color(0.08, 0.23, 0.36)
\tdeck_material.emission_energy_multiplier = 0.55
\tdeck.material_override = deck_material
\tdeck.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\tbridge.add_child(deck)
\tvar collision := CollisionShape3D.new()
\tcollision.name = "BridgeWalkableCollision"
\tvar collision_shape := BoxShape3D.new()
\tcollision_shape.size = Vector3(6.0, 0.56, 27.0)
\tcollision.shape = collision_shape
\tbridge.add_child(collision)
\tvar rail_material := StandardMaterial3D.new()
\trail_material.albedo_color = Color(0.24, 0.43, 0.55)
\trail_material.metallic = 0.34
\tfor side in [-1.0, 1.0]:
\t\tvar rail := MeshInstance3D.new()
\t\tvar rail_mesh := BoxMesh.new()
\t\trail_mesh.size = Vector3(0.25, 0.34, 27.0)
\t\trail.mesh = rail_mesh
\t\trail.position = Vector3(side * 2.72, 0.42, 0.0)
\t\trail.material_override = rail_material
\t\tbridge.add_child(rail)
\tadd_child(bridge)
\nfunc _build_snowy_forest() -> void:
\tvar forest := Node3D.new()\n\tforest.name = "WhisperpineForest"\n\tadd_child(forest)\n\tvar bark := StandardMaterial3D.new()
\tbark.albedo_color = Color(0.18, 0.24, 0.29)
\tbark.roughness = 0.95
\tvar pine := StandardMaterial3D.new()
\tpine.albedo_color = Color(0.10, 0.26, 0.34)
\tpine.roughness = 0.9
\tvar snow_cap := StandardMaterial3D.new()
\tsnow_cap.albedo_color = Color(0.78, 0.91, 0.98)
\tsnow_cap.roughness = 0.92
\tvar locations: Array[Vector3] = [\n\t\tVector3(-43.0, 0.0, -34.0), Vector3(-34.0, 0.0, -41.0), Vector3(-26.0, 0.0, -34.0),\n\t\tVector3(35.0, 0.0, -39.0), Vector3(45.0, 0.0, -27.0), Vector3(39.0, 0.0, -17.0),\n\t\tVector3(-43.0, 0.0, 12.0), Vector3(-39.0, 0.0, 29.0), Vector3(-31.0, 0.0, 40.0),\n\t\tVector3(39.0, 0.0, 13.0), Vector3(44.0, 0.0, 28.0), Vector3(34.0, 0.0, 40.0),\n\t\tVector3(-18.0, 0.0, -43.0), Vector3(18.0, 0.0, -45.0), Vector3(-48.0, 0.0, -2.0), Vector3(49.0, 0.0, 0.0)\n\t]
\tfor index in range(locations.size()):
\t\tvar at: Vector3 = locations[index]
\t\tvar tree := Node3D.new()
\t\ttree.name = "FrostPine_%02d" % index
\t\tvar trunk := MeshInstance3D.new()
\t\tvar trunk_mesh := CylinderMesh.new()
\t\ttrunk_mesh.top_radius = 0.18
\t\ttrunk_mesh.bottom_radius = 0.30
\t\ttrunk_mesh.height = 4.8
\t\ttrunk.mesh = trunk_mesh
\t\ttrunk.position.y = 2.4
\t\ttrunk.material_override = bark
\t\ttree.add_child(trunk)
\t\tfor tier in range(3):
\t\t\tvar canopy := MeshInstance3D.new()
\t\t\tvar cone := CylinderMesh.new()
\t\t\tcone.top_radius = 0.0
\t\t\tcone.bottom_radius = 1.55 - float(tier) * 0.31
\t\t\tcone.height = 2.9 - float(tier) * 0.26
\t\t\tcone.radial_segments = 8
\t\t\tcanopy.mesh = cone
\t\t\tcanopy.position.y = 3.0 + float(tier) * 0.86
\t\t\tcanopy.material_override = pine
\t\t\ttree.add_child(canopy)
\t\t\tvar snow_layer := MeshInstance3D.new()
\t\t\tvar snow_cone := CylinderMesh.new()
\t\t\tsnow_cone.top_radius = 0.0
\t\t\tsnow_cone.bottom_radius = 1.18 - float(tier) * 0.26
\t\t\tsnow_cone.height = 0.62
\t\t\tsnow_cone.radial_segments = 8
\t\t\tsnow_layer.mesh = snow_cone
\t\t\tsnow_layer.position.y = 3.9 + float(tier) * 0.86
\t\t\tsnow_layer.material_override = snow_cap
\t\t\ttree.add_child(snow_layer)
\t\tvar trunk_body := StaticBody3D.new()
\t\tvar trunk_collision := CollisionShape3D.new()
\t\tvar trunk_shape := CylinderShape3D.new()
\t\ttrunk_shape.radius = 0.28
\t\ttrunk_shape.height = 4.7
\t\ttrunk_collision.shape = trunk_shape
\t\ttrunk_collision.position.y = 2.35
\t\ttrunk_body.add_child(trunk_collision)
\t\ttree.add_child(trunk_body)
\t\ttree.position = at
\t\ttree.rotation.y = float(index) * 0.71
\t\ttree.cast_shadow = false
\t\tforest.add_child(tree)
\nfunc _build_frozen_village() -> void:
\tvar dark_wood := StandardMaterial3D.new()
\tdark_wood.albedo_color = Color(0.18, 0.27, 0.34)
\tdark_wood.roughness = 0.9
\tvar frost_stone := StandardMaterial3D.new()
\tfrost_stone.albedo_color = Color(0.47, 0.65, 0.75)
\tfrost_stone.roughness = 0.88
\tvar roof_snow := StandardMaterial3D.new()
\troof_snow.albedo_color = Color(0.82, 0.94, 1.0)
\troof_snow.roughness = 0.96
\tfor index in range(4):
\t\tvar hut := Node3D.new()
\t\thut.name = "FrozenVillageHut_%02d" % (index + 1)
\t\tvar x := -25.0 + float(index % 2) * 11.0
\t\tvar z := 23.0 + float(index / 2) * 9.0
\t\tvar floor := MeshInstance3D.new()
\t\tfloor.name = "HutFloor"
\t\tvar floor_mesh := BoxMesh.new()
\t\tfloor_mesh.size = Vector3(7.0, 0.24, 5.8)
\t\tfloor.mesh = floor_mesh
\t\tfloor.position.y = 0.12
\t\tfloor.material_override = frost_stone
\t\thut.add_child(floor)
\t\t_add_box_collision(hut, "HutFloorCollision", Vector3(0.0, 0.12, 0.0), Vector3(7.0, 0.24, 5.8))
\t\tvar wall_parts: Array[Dictionary] = [
\t\t\t{"name": "HutLeftWall", "size": Vector3(0.28, 3.2, 5.8), "at": Vector3(-3.36, 1.6, 0.0)},
\t\t\t{"name": "HutRightWall", "size": Vector3(0.28, 3.2, 5.8), "at": Vector3(3.36, 1.6, 0.0)},
\t\t\t{"name": "HutRearWall", "size": Vector3(7.0, 3.2, 0.28), "at": Vector3(0.0, 1.6, 2.76)},
\t\t\t{"name": "HutFrontLeftWall", "size": Vector3(2.25, 3.2, 0.28), "at": Vector3(-2.375, 1.6, -2.76)},
\t\t\t{"name": "HutFrontRightWall", "size": Vector3(2.25, 3.2, 0.28), "at": Vector3(2.375, 1.6, -2.76)}
\t\t]
\t\tfor wall_data: Dictionary in wall_parts:
\t\t\tvar wall := MeshInstance3D.new()
\t\t\twall.name = str(wall_data["name"])
\t\t\tvar wall_mesh := BoxMesh.new()
\t\t\tvar wall_size: Vector3 = wall_data["size"]
\t\t\tvar wall_position: Vector3 = wall_data["at"]
\t\t\twall_mesh.size = wall_size
\t\t\twall.mesh = wall_mesh
\t\t\twall.position = wall_position
\t\t\twall.material_override = dark_wood
\t\t\thut.add_child(wall)
\t\t\t_add_box_collision(hut, str(wall_data["name"]) + "Collision", wall_position, wall_size)
\t\tvar roof := MeshInstance3D.new()
\t\tvar roof_mesh := PrismMesh.new()
\t\troof_mesh.size = Vector3(8.2, 2.4, 6.8)
\t\troof.mesh = roof_mesh
\t\troof.position.y = 3.5
\t\troof.material_override = roof_snow
\t\thut.add_child(roof)
\t\tvar door := MeshInstance3D.new()
\t\tvar door_mesh := BoxMesh.new()
\t\tdoor_mesh.size = Vector3(1.0, 2.25, 0.14)
\t\tdoor.mesh = door_mesh
\t\tdoor.position = Vector3(-1.25, 1.1, -2.82)
\t\tdoor.rotation.y = deg_to_rad(-58.0)
\t\tdoor.material_override = frost_stone
\t\thut.add_child(door)
\t\thut.position = Vector3(x, 0.0, z)
\t\tadd_child(hut)
\tvar village_well := MeshInstance3D.new()
\tvillage_well.name = "FrozenVillageWell"
\tvar well_mesh := CylinderMesh.new()
\twell_mesh.top_radius = 1.3
\twell_mesh.bottom_radius = 1.5
\twell_mesh.height = 1.0
\tvillage_well.mesh = well_mesh
\tvillage_well.position = Vector3(-18.5, 0.5, 19.0)
\tvillage_well.material_override = frost_stone
\tadd_child(village_well)
\tvar frost_lamp := OmniLight3D.new()
\tfrost_lamp.name = "VillageFrostLamp"
\tfrost_lamp.position = Vector3(-18.5, 2.3, 19.0)
\tfrost_lamp.light_color = Color(0.27, 0.72, 1.0)
\tfrost_lamp.light_energy = 1.25
\tfrost_lamp.omni_range = 9.5
\tfrost_lamp.shadow_enabled = false
\tadd_child(frost_lamp)
\nfunc _build_ice_cave() -> void:
\tvar cave := Node3D.new()
\tcave.name = "BlueglassIceCave"
\tvar rock := StandardMaterial3D.new()
\trock.albedo_color = Color(0.15, 0.29, 0.39)
\trock.metallic = 0.12
\trock.roughness = 0.72
\tvar crystal := StandardMaterial3D.new()
\tcrystal.albedo_color = Color(0.55, 0.88, 1.0)
\tcrystal.emission_enabled = true
\tcrystal.emission = Color(0.15, 0.64, 1.0)
\tcrystal.emission_energy_multiplier = 2.6
\tvar cave_floor := MeshInstance3D.new()
\tvar floor_mesh := BoxMesh.new()
\tfloor_mesh.size = Vector3(21.0, 0.35, 23.0)
\tcave_floor.mesh = floor_mesh
\tcave_floor.position = Vector3(31.0, 0.10, 9.0)
\tcave_floor.material_override = rock
\tcave.add_child(cave_floor)
\t_add_box_collision(cave, "BlueglassCaveFloorCollision", Vector3(31.0, 0.10, 9.0), Vector3(21.0, 0.35, 23.0))
\tfor side in [-1.0, 1.0]:
\t\tvar wall := MeshInstance3D.new()
\t\tvar wall_mesh := BoxMesh.new()
\t\twall_mesh.size = Vector3(2.4, 6.5, 22.0)
\t\twall.mesh = wall_mesh
\t\tvar wall_position := Vector3(31.0 + side * 10.0, 3.1, 9.0)
\t\twall.position = wall_position
\t\twall.material_override = rock
\t\tcave.add_child(wall)
\t\t_add_box_collision(cave, "BlueglassCaveWallCollision_%s" % str(side), wall_position, Vector3(2.4, 6.5, 22.0))
\tfor index in range(8):
\t\tvar shard := MeshInstance3D.new()
\t\tshard.name = "BlueglassCrystal_%02d" % index
\t\tvar shard_mesh := PrismMesh.new()
\t\tshard_mesh.size = Vector3(0.9 + float(index % 3) * 0.22, 2.0 + float(index % 4) * 0.45, 0.75)
\t\tshard.mesh = shard_mesh
\t\tshard.position = Vector3(23.0 + float(index % 4) * 5.0, 1.15, 1.0 + float(index / 4) * 15.0)
\t\tshard.rotation_degrees.z = -11.0 if index % 2 == 0 else 9.0
\t\tshard.material_override = crystal
\t\tcave.add_child(shard)
\tadd_child(cave)
\nfunc _build_ice_citadel() -> void:
\tvar citadel := Node3D.new()
\tcitadel.name = "IceboundCitadel"
\tvar deep_ice := StandardMaterial3D.new()
\tdeep_ice.albedo_color = Color(0.10, 0.22, 0.34)
\tdeep_ice.metallic = 0.45
\tdeep_ice.roughness = 0.36
\tvar silver := StandardMaterial3D.new()
\tsilver.albedo_color = Color(0.62, 0.83, 0.92)
\tsilver.metallic = 0.55
\tsilver.roughness = 0.28
\tfor index in range(4):
\t\tvar tower := MeshInstance3D.new()
\t\tvar tower_mesh := CylinderMesh.new()
\t\ttower_mesh.top_radius = 0.75
\t\ttower_mesh.bottom_radius = 1.35
\t\ttower_mesh.height = 12.0
\t\ttower_mesh.radial_segments = 9
\t\ttower.mesh = tower_mesh
\t\ttower.position = Vector3(19.0 + float(index % 2) * 14.0, 6.0, -37.0 + float(index / 2) * 14.0)
\t\ttower.material_override = deep_ice
\t\tcitadel.add_child(tower)
\t\tvar tower_body := StaticBody3D.new()
\t\ttower_body.name = "CitadelTowerCollision_%02d" % index
\t\ttower_body.position = tower.position
\t\tvar tower_collider := CollisionShape3D.new()
\t\tvar tower_shape := CylinderShape3D.new()
\t\ttower_shape.radius = 1.18
\t\ttower_shape.height = 12.0
\t\ttower_collider.shape = tower_shape
\t\ttower_body.add_child(tower_collider)
\t\tcitadel.add_child(tower_body)
\t\tvar crown := MeshInstance3D.new()
\t\tvar crown_mesh := PrismMesh.new()
\t\tcrown_mesh.size = Vector3(2.0, 3.0, 2.0)
\t\tcrown.mesh = crown_mesh
\t\tcrown.position = tower.position + Vector3(0.0, 7.0, 0.0)
\t\tcrown.material_override = silver
\t\tcitadel.add_child(crown)
\tvar back_wall := MeshInstance3D.new()
\tvar wall_mesh := BoxMesh.new()
\twall_mesh.size = Vector3(29.0, 7.0, 1.8)
\tback_wall.mesh = wall_mesh
\tback_wall.position = Vector3(26.0, 3.5, -44.0)
\tback_wall.material_override = deep_ice
\tcitadel.add_child(back_wall)
\t_add_box_collision(citadel, "IceCitadelBackWallCollision", Vector3(26.0, 3.5, -44.0), Vector3(29.0, 7.0, 1.8))
\tvar entrance := MeshInstance3D.new()
\tvar entrance_mesh := BoxMesh.new()
\tentrance_mesh.size = Vector3(6.5, 5.5, 0.38)
\tentrance.mesh = entrance_mesh
\tentrance.position = Vector3(26.0, 2.75, -42.95)
\tentrance.material_override = silver
\tcitadel.add_child(entrance)
\tadd_child(citadel)
\tcastle_altar = Node3D.new()
\tcastle_altar.name = "GlacialSentinelAltar"
\tcastle_altar.position = Vector3(26.0, 0.0, -25.0)
\tcastle_altar.add_to_group("world_interactables")
\tvar plinth := MeshInstance3D.new()
\tvar plinth_mesh := CylinderMesh.new()
\tplinth_mesh.top_radius = 2.0
\tplinth_mesh.bottom_radius = 2.6
\tplinth_mesh.height = 0.9
\tplinth.mesh = plinth_mesh
\tplinth.position.y = 0.45
\tplinth.material_override = deep_ice
\tcastle_altar.add_child(plinth)
\tvar core := MeshInstance3D.new()
\tvar core_mesh := PrismMesh.new()
\tcore_mesh.size = Vector3(0.92, 1.85, 0.86)
\tcore.mesh = core_mesh
\tcore.position.y = 1.65
\tvar core_material := StandardMaterial3D.new()
\tcore_material.albedo_color = Color(0.52, 0.88, 1.0)
\tcore_material.emission_enabled = true
\tcore_material.emission = Color(0.12, 0.66, 1.0)
\tcore_material.emission_energy_multiplier = 3.4
\tcore.material_override = core_material
\tcastle_altar.add_child(core)
\tvar label := Label3D.new()
\tlabel.name = "GlacialAltarLabel"
\tlabel.text = _locale_text("frost_castle_altar")
\tlabel.position.y = 2.65
\tlabel.font_size = 22
\tlabel.outline_size = 5
\tlabel.billboard = BaseMaterial3D.BILLBOARD_ENABLED
\tcastle_altar.add_child(label)
\tadd_child(castle_altar)
\tvar castle_light := OmniLight3D.new()
\tcastle_light.position = Vector3(26.0, 3.0, -26.0)
\tcastle_light.light_color = Color(0.26, 0.70, 1.0)
\tcastle_light.light_energy = 1.4
\tcastle_light.omni_range = 20.0
\tcastle_light.shadow_enabled = false
\tadd_child(castle_light)
\nfunc _spawn_scout() -> void:
\tscout = VerdantVillageNPC.new()
\tscout.name = "FrostveilScout"
\tscout.configure("elder", _locale_text("frost_scout_name"), Color(0.10, 0.25, 0.39), Color(0.55, 0.88, 1.0))
\tscout.position = Vector3(-17.0, 0.0, 20.0)
\tadd_child(scout)
\nfunc _spawn_return_portal() -> void:
\treturn_portal = Node3D.new()
\treturn_portal.name = "FrostveilReturnPortal"
\treturn_portal.position = Vector3(0.0, 0.0, 43.0)
\treturn_portal.add_to_group("world_interactables")
\tvar stone := StandardMaterial3D.new()
\tstone.albedo_color = Color(0.18, 0.30, 0.40)
\tstone.metallic = 0.42
\tvar glow := StandardMaterial3D.new()
\tglow.albedo_color = Color(0.42, 0.85, 1.0)
\tglow.emission_enabled = true
\tglow.emission = Color(0.12, 0.72, 1.0)
\tglow.emission_energy_multiplier = 3.0
\tfor side in [-1.0, 1.0]:
\t\tvar pillar := MeshInstance3D.new()
\t\tvar pillar_mesh := CylinderMesh.new()
\t\tpillar_mesh.top_radius = 0.22
\t\tpillar_mesh.bottom_radius = 0.34
\t\tpillar_mesh.height = 3.0
\t\tpillar.mesh = pillar_mesh
\t\tpillar.position = Vector3(side * 0.95, 1.5, 0.0)
\t\tpillar.material_override = stone
\t\treturn_portal.add_child(pillar)
\tvar ring := MeshInstance3D.new()
\tvar ring_mesh := TorusMesh.new()
\tring_mesh.inner_radius = 0.78
\tring_mesh.outer_radius = 0.93
\tring.mesh = ring_mesh
\tring.rotation.x = deg_to_rad(90.0)
\tring.position.y = 1.62
\tring.material_override = glow
\treturn_portal.add_child(ring)
\tvar label := Label3D.new()
\tlabel.text = _locale_text("frost_return_portal")
\tlabel.position.y = 3.45
\tlabel.font_size = 22
\tlabel.outline_size = 5
\tlabel.billboard = BaseMaterial3D.BILLBOARD_ENABLED
\treturn_portal.add_child(label)
\tadd_child(return_portal)
\nfunc _spawn_resources(saved_resources: Dictionary) -> void:
\tvar positions: Array[Vector3] = [Vector3(-30.0, 0.0, 7.0), Vector3(9.0, 0.0, 18.0), Vector3(34.0, 0.0, 2.0), Vector3(-31.0, 0.0, -21.0)]
\tfor index in range(positions.size()):
\t\tvar id := "FrostShard_%02d" % (index + 1)
\t\tif bool(saved_resources.get(id, false)):
\t\t\tcontinue
\t\tvar node := VerdantResourceNode.new()
\t\tnode.name = id
\t\tnode.resource_id = "frost_shard"
\t\tnode.resource_amount = 1
\t\tnode.experience_reward = 12
\t\tnode.position = positions[index]
\t\tadd_child(node)
\t\tresources.append(node)
\t\tif node.glow_orb != null:
\t\t\tvar glow := node.glow_orb.material_override as StandardMaterial3D
\t\t\tif glow != null:
\t\t\t\tglow.albedo_color = Color(0.62, 0.94, 1.0)
\t\t\tglow.emission = Color(0.18, 0.74, 1.0)
\t\t\tglow.emission_energy_multiplier = 3.2
\t\tvar crystal := MeshInstance3D.new()
\t\tvar shard_mesh := PrismMesh.new()
\t\tshard_mesh.size = Vector3(0.25, 0.72, 0.24)
\t\tcrystal.mesh = shard_mesh
\t\tcrystal.position.y = 0.42
\t\tvar crystal_material := StandardMaterial3D.new()
\t\tcrystal_material.albedo_color = Color(0.65, 0.94, 1.0)
\t\tcrystal_material.emission_enabled = true
\t\tcrystal_material.emission = Color(0.15, 0.68, 1.0)
\t\tcrystal_material.emission_energy_multiplier = 3.0
\t\tcrystal.material_override = crystal_material
\t\tnode.add_child(crystal)
\nfunc _spawn_discoveries() -> void:
\tvar entries: Array[Dictionary] = [\n\t\t{"id": "frost_mirror_lake", "at": Vector3(0.0, 0.0, -5.0), "title": "frost_discovery_lake", "message": "frost_discovery_lake_found", "reward": 38},\n\t\t{"id": "frost_whispering_pines", "at": Vector3(-38.0, 0.0, 28.0), "title": "frost_discovery_forest", "message": "frost_discovery_forest_found", "reward": 32},\n\t\t{"id": "frost_icebound_citadel", "at": Vector3(39.0, 0.0, -37.0), "title": "frost_discovery_citadel", "message": "frost_discovery_citadel_found", "reward": 48}\n\t]
\tfor entry in entries:
\t\tvar marker := VerdantDiscovery.new()
\t\tmarker.name = "Discovery_" + str(entry["id"])
\t\tmarker.configure(str(entry["id"]), str(entry["title"]), str(entry["message"]), Color(0.24, 0.78, 1.0), int(entry["reward"]), {"frost_crystal": 1, "frost_shard": 1})
\t\tmarker.position = entry["at"]
\t\tadd_child(marker)
\t\tif bool(discoveries.get(str(entry["id"]), false)):
\t\t\tmarker.restore_claimed()
\nfunc _spawn_cache() -> void:
\tchest = VerdantTreasureChest.new()
\tchest.name = "FrostheartCache"
\tchest.position = Vector3(-31.0, 0.0, -25.0)
\tchest.configure(96, {"frost_core": 1, "frost_shard": 3, "rift_shard": 3})
\tadd_child(chest)
\tif chest_opened:
\t\tchest.restore_opened()
\nfunc _spawn_frost_enemies() -> void:
\tfor at in [Vector3(-13.0, 0.0, 2.5), Vector3(12.0, 0.0, 16.0)]:
\t\tvar wraith := FrostWraith.new()
\t\twraith.name = "FrostWraith_%02d" % (wraiths.size() + 1)
\t\twraith.position = at
\t\twraith.target = player_target
\t\twraith.activated = false
\t\twraith.add_to_group("frostveil_enemies")
\t\tadd_child(wraith)
\t\twraith.defeated.connect(func() -> void: enemy_defeated.emit())
\t\twraiths.append(wraith)
\tvar archer := FrostArcher.new()
\tarcher.name = "FrostArcher_01"
\tarcher.position = Vector3(30.0, 0.0, 8.0)
\tarcher.target = player_target
\tarcher.activated = false
\tarcher.add_to_group("frostveil_enemies")
\tadd_child(archer)
\tarcher.defeated.connect(func() -> void: enemy_defeated.emit())
\tarchers.append(archer)
\nfunc _spawn_boss() -> void:
\tboss = GlacialSentinel.new()
\tboss.name = "GlacialSentinel"
\tboss.position = Vector3(26.0, 0.08, -30.0)
\tboss.target = player_target
\tboss.activated = false
\tboss.add_to_group("frostveil_enemies")
\tadd_child(boss)
\tboss.health_changed.connect(func(current: float, maximum: float) -> void: boss_health_changed.emit(current, maximum))
\tboss.phase_changed.connect(func(phase: int) -> void: boss_phase_changed.emit(phase))
\tboss.defeated.connect(_on_boss_fell)
\nfunc _on_boss_fell() -> void:
\tboss_is_defeated = true
\tboss_defeated.emit()
\nfunc _on_ice_body_entered(body: Node3D) -> void:
\tif body is PlayerController:
\t\t(body as PlayerController).receive_damage(12.0, global_position)
\nfunc _spawn_snow_motes() -> void:
\tvar snow := GPUParticles3D.new()
\tsnow.name = "FrostveilIceMotes"
\tsnow.amount = 48
\tsnow.lifetime = 5.0
\tsnow.preprocess = 1.0
\tsnow.emitting = true
\tsnow.visibility_aabb = AABB(Vector3(-52.0, -3.0, -52.0), Vector3(104.0, 18.0, 104.0))
\tvar particle := ParticleProcessMaterial.new()
\tparticle.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
\tparticle.emission_box_extents = Vector3(46.0, 8.0, 46.0)
\tparticle.direction = Vector3(0.35, -0.4, 0.12)
\tparticle.spread = 35.0
\tparticle.gravity = Vector3(0.0, -0.1, 0.0)
\tparticle.initial_velocity_min = 0.10
\tparticle.initial_velocity_max = 0.42
\tparticle.scale_min = 0.025
\tparticle.scale_max = 0.075
\tsnow.process_material = particle
\tvar flake := SphereMesh.new()
\tflake.radius = 0.045
\tflake.height = 0.09
\tvar flake_material := StandardMaterial3D.new()
\tflake_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
\tflake_material.albedo_color = Color(0.76, 0.93, 1.0, 0.84)
\tflake.material = flake_material
\tsnow.draw_pass_1 = flake
\tadd_child(snow)
''')
    print("FROSTVEIL REGION CREATED")


def patch_progression() -> None:
    path = ROOT / "scripts/systems/player_progression.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(
        source,
        'const ITEM_KEYS: Array[String] = ["rift_shard", "verdant_essence", "forest_herb", "root_sigil", "ember_fragment", "ember_core"]',
        'const ITEM_KEYS: Array[String] = ["rift_shard", "verdant_essence", "forest_herb", "root_sigil", "ember_fragment", "ember_core", "frost_shard", "frost_core", "frost_crystal"]',
        "Frostveil material inventory keys",
    )
    source = replace_once(
        source,
        'var inventory: Dictionary = {"rift_shard": 0, "verdant_essence": 0, "forest_herb": 0, "root_sigil": 0, "ember_fragment": 0, "ember_core": 0}',
        'var inventory: Dictionary = {"rift_shard": 0, "verdant_essence": 0, "forest_herb": 0, "root_sigil": 0, "ember_fragment": 0, "ember_core": 0, "frost_shard": 0, "frost_core": 0, "frost_crystal": 0}',
        "Frostveil material inventory defaults",
    )
    path.write_text(source, encoding="utf-8")
    print("FROSTVEIL MATERIALS ADDED TO INVENTORY")


def patch_locale() -> None:
    path = ROOT / "scripts/systems/game_locale.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(
        source,
        '"weather_clear": "صافٍ", "weather_mist": "ضباب", "weather_rain": "مطر", "weather_storm": "عاصفة",',
        '"weather_clear": "صافٍ", "weather_mist": "ضباب", "weather_rain": "مطر", "weather_storm": "عاصفة", "weather_snow": "ثلج", "weather_blizzard": "عاصفة ثلجية",',
        "Arabic snow weather labels",
    )
    source = replace_once(
        source,
        '"ember_core": "قلب الجمر", "ember_fragment": "شظية جمرية",',
        '"ember_core": "قلب الجمر", "ember_fragment": "شظية جمرية",\n\t\t"frostveil_gate": "بوابة مملكة الجليد", "frost_gate_locked": "اهزمي حارس الجمر أولاً لفتح الطريق إلى مملكة الجليد.", "frostveil_entered": "دخلتِ مملكة الجليد. راقبي تشققات البحيرة والعاصفة الثلجية.", "frostveil_returned": "عدتِ إلى أرض اللهب.",\n\t\t"frostveil_objective": "استكشفي الغابة الثلجية والقرية المتجمدة، واجمعي شظايا الصقيع واعثري على القلعة.", "frost_return_portal": "العودة إلى أرض اللهب", "frost_castle_altar": "عرش الحارس الجليدي",\n\t\t"boss_glacial_sentinel": "حارس الصقيع الأبدي", "frost_boss_activated": "استيقظ حارس الصقيع! تفادي رمحه المثلج وموجات التجمد.", "frost_boss_already_defeated": "تحطم قلب حارس الصقيع. يمكنك استكشاف القلعة والكهوف بأمان.", "frost_boss_phase_two": "حارس الصقيع: زحف الجليد!", "frost_boss_phase_three": "حارس الصقيع: العاصفة البيضاء!", "frost_boss_defeated": "سقط حارس الصقيع! انفتحت هيئة القوة النجميّة الثالثة.",\n\t\t"frost_scout_name": "الكشّافة إيلارا", "frost_scout_offer": "أنا إيلارا، آخر كشّافة القرية. اجمعي ثلاث شظايا صقيع من البحيرة والغابة وسأريك طريق القلعة.", "frost_scout_objective": "مهمة إيلارا: اجمعي ثلاث شظايا صقيع", "frost_scout_need": "ما زلت أحتاج إلى شظايا إضافية. المتبقي:", "frost_scout_reward": "أحسنتِ! هذه خريطة الممر الجليدي ومكافأتك.", "frost_scout_thanks": "أصبح الطريق آمناً. ستتذكر القرية مساعدتك.", "frost_scout_quest_complete": "اكتملت مهمة إيلارا!",\n\t\t"frost_discovery_lake": "بحيرة المرآة المتجمدة", "frost_discovery_lake_found": "كشفتِ خطوط الجليد القديمة في البحيرة واستعدتِ صدى من الماء المتجمد.", "frost_discovery_forest": "غابة الصنوبر الهمس", "frost_discovery_forest_found": "اكتشفتِ غابة الصنوبر واستعدتِ بلورة صقيع نادرة.", "frost_discovery_citadel": "القلعة الجليدية", "frost_discovery_citadel_found": "بلغتِ القلعة الجليدية واكتشفتِ ختم الحارس القديم.",\n\t\t"frost_shard": "شظية صقيع", "frost_core": "قلب الصقيع", "frost_crystal": "بلورة جليدية",',
        "Arabic Frostveil localization",
    )
    source = replace_once(
        source,
        '"weather_clear": "Clear", "weather_mist": "Mist", "weather_rain": "Rain", "weather_storm": "Storm",',
        '"weather_clear": "Clear", "weather_mist": "Mist", "weather_rain": "Rain", "weather_storm": "Storm", "weather_snow": "Snow", "weather_blizzard": "Blizzard",',
        "English snow weather labels",
    )
    source = replace_once(
        source,
        '"ember_core": "Ember Core", "ember_fragment": "Ember Fragment",',
        '"ember_core": "Ember Core", "ember_fragment": "Ember Fragment",\n\t\t"frostveil_gate": "Gate to Frostveil", "frost_gate_locked": "Defeat the Cinder Warden first to open the road to Frostveil.", "frostveil_entered": "You entered Frostveil. Watch the cracked lake ice and blizzard winds.", "frostveil_returned": "You returned to Ember Scar.",\n\t\t"frostveil_objective": "Explore the frozen forest and village, gather Frost Shards and find the citadel.", "frost_return_portal": "Return to Ember Scar", "frost_castle_altar": "Glacial Sentinel Throne",\n\t\t"boss_glacial_sentinel": "Glacial Sentinel", "frost_boss_activated": "The Glacial Sentinel awakens! Dodge its ice lance and freezing waves.", "frost_boss_already_defeated": "The Glacial Sentinel is shattered. Explore the citadel and caves safely.", "frost_boss_phase_two": "Glacial Sentinel: Icebound Advance!", "frost_boss_phase_three": "Glacial Sentinel: Whiteout!", "frost_boss_defeated": "The Glacial Sentinel has fallen! The third Astral form is unlocked.",\n\t\t"frost_scout_name": "Ilara the Scout", "frost_scout_offer": "I am Ilara, the village\'s last scout. Bring me three Frost Shards from the lake and pines, and I will reveal the citadel path.", "frost_scout_objective": "Ilara\'s Request: Gather three Frost Shards", "frost_scout_need": "I still need more shards. Remaining:", "frost_scout_reward": "Well done! Here is the frozen pass map and your reward.", "frost_scout_thanks": "The path is safer now. The village will remember your help.", "frost_scout_quest_complete": "Ilara’s request is complete!",\n\t\t"frost_discovery_lake": "Mirrorfrost Lake", "frost_discovery_lake_found": "You traced the ancient ice lines and recovered an echo from the frozen water.", "frost_discovery_forest": "Whisperpine Forest", "frost_discovery_forest_found": "You discovered the snow pines and recovered a rare frost crystal.", "frost_discovery_citadel": "Icebound Citadel", "frost_discovery_citadel_found": "You reached the citadel and uncovered the old guardian seal.",\n\t\t"frost_shard": "Frost Shard", "frost_core": "Frost Core", "frost_crystal": "Ice Crystal",',
        "English Frostveil localization",
    )
    path.write_text(source, encoding="utf-8")
    print("FROSTVEIL ARABIC AND ENGLISH LOCALIZATION APPLIED")


def patch_atmosphere() -> None:
    path = ROOT / "scripts/systems/world_atmosphere.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, 'const WEATHER_TYPES: Array[String] = ["clear", "mist", "rain", "storm"]', 'const WEATHER_TYPES: Array[String] = ["clear", "mist", "rain", "storm", "snow", "blizzard"]', "snow weather identifiers")
    source = replace_once(source, "var rain_particles: GPUParticles3D\n", "var rain_particles: GPUParticles3D\nvar snow_particles: GPUParticles3D\n", "snow particle state")
    source = replace_once(source, "\tadd_child(rain_particles)\n", '''\tadd_child(rain_particles)
\tsnow_particles = GPUParticles3D.new()
\tsnow_particles.name = "FrostSnowParticles"
\tsnow_particles.amount = 120
\tsnow_particles.lifetime = 6.8
\tsnow_particles.preprocess = 1.5
\tsnow_particles.explosiveness = 0.0
\tsnow_particles.emitting = false
\tvar snow_process := ParticleProcessMaterial.new()
\tsnow_process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
\tsnow_process.emission_box_extents = Vector3(27.0, 9.0, 27.0)
\tsnow_process.direction = Vector3(0.12, -1.0, 0.06)
\tsnow_process.spread = 16.0
\tsnow_process.gravity = Vector3(0.08, -0.28, 0.04)
\tsnow_process.initial_velocity_min = 0.45
\tsnow_process.initial_velocity_max = 1.45
\tsnow_process.scale_min = 0.6
\tsnow_process.scale_max = 1.35
\tsnow_particles.process_material = snow_process
\tvar snow_flake := SphereMesh.new()
\tsnow_flake.radius = 0.055
\tsnow_flake.height = 0.11
\tvar flake_material := StandardMaterial3D.new()
\tflake_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
\tflake_material.albedo_color = Color(0.82, 0.94, 1.0, 0.86)
\tsnow_flake.material = flake_material
\tsnow_particles.draw_pass_1 = snow_flake
\tsnow_particles.visibility_aabb = AABB(Vector3(-29.0, -8.0, -29.0), Vector3(58.0, 28.0, 58.0))
\tadd_child(snow_particles)
''', "snow particle system")
    source = replace_once(source, '''\tif is_instance_valid(follow_target) and rain_particles != null:
\t\train_particles.global_position = follow_target.global_position + Vector3(0.0, 9.0, 0.0)
''', '''\tif is_instance_valid(follow_target):
\t\tif rain_particles != null:
\t\t\train_particles.global_position = follow_target.global_position + Vector3(0.0, 9.0, 0.0)
\t\tif snow_particles != null:
\t\t\tsnow_particles.global_position = follow_target.global_position + Vector3(0.0, 8.0, 0.0)
''', "follow player with rain and snow")
    source = replace_once(source, '''func set_region_style(style: String) -> void:
\tregion_style = "ember" if style == "ember" else "verdant"
\t_apply_day_night()
\t_apply_weather()
''', '''func set_region_style(style: String) -> void:
\tregion_style = style if ["verdant", "ember", "frost"].has(style) else "verdant"
\tif region_style == "frost" and weather_id in ["rain", "storm"]:
\t\tweather_id = "snow"
\telif region_style != "frost" and weather_id in ["snow", "blizzard"]:
\t\tweather_id = "clear"
\t_apply_day_night()
\t_apply_weather()
''', "region-specific atmosphere style")
    source = replace_once(source, '''func _roll_weather() -> void:
\tvar roll := random.randf()
\tif roll < 0.48:
\t\tset_weather("clear")
\telif roll < 0.70:
\t\tset_weather("mist")
\telif roll < 0.93:
\t\tset_weather("rain")
\telse:
\t\tset_weather("storm")
''', '''func _roll_weather() -> void:
\tvar roll := random.randf()
\tif region_style == "frost":
\t\tif roll < 0.27:
\t\t\tset_weather("clear")
\t\telif roll < 0.52:
\t\t\tset_weather("mist")
\t\telif roll < 0.82:
\t\t\tset_weather("snow")
\t\telse:
\t\t\tset_weather("blizzard")
\t\treturn
\tif roll < 0.48:
\t\tset_weather("clear")
\telif roll < 0.70:
\t\tset_weather("mist")
\telif roll < 0.93:
\t\tset_weather("rain")
\telse:
\t\tset_weather("storm")
''', "frost biome weather cycle")
    source = replace_once(source, '''\tif region_style == "ember":
\t\tnight_top = Color(0.045, 0.008, 0.022)
\t\tday_top = Color(0.22, 0.072, 0.035)
\t\tnight_horizon = Color(0.18, 0.035, 0.028)
\t\tday_horizon = Color(0.62, 0.24, 0.105)
\t\tnight_ground = Color(0.035, 0.014, 0.012)
\t\tday_ground = Color(0.20, 0.075, 0.035)
\t\tnight_haze = Color(0.12, 0.035, 0.028)
\t\tday_haze = Color(0.42, 0.16, 0.075)
\t\tnight_sun = Color(0.62, 0.24, 0.16)
\t\tday_sun = Color(1.0, 0.60, 0.32)
\t\tnight_ambient = Color(0.25, 0.085, 0.06)
\t\tday_ambient = Color(0.62, 0.27, 0.13)
''', '''\tif region_style == "ember":
\t\tnight_top = Color(0.045, 0.008, 0.022)
\t\tday_top = Color(0.22, 0.072, 0.035)
\t\tnight_horizon = Color(0.18, 0.035, 0.028)
\t\tday_horizon = Color(0.62, 0.24, 0.105)
\t\tnight_ground = Color(0.035, 0.014, 0.012)
\t\tday_ground = Color(0.20, 0.075, 0.035)
\t\tnight_haze = Color(0.12, 0.035, 0.028)
\t\tday_haze = Color(0.42, 0.16, 0.075)
\t\tnight_sun = Color(0.62, 0.24, 0.16)
\t\tday_sun = Color(1.0, 0.60, 0.32)
\t\tnight_ambient = Color(0.25, 0.085, 0.06)
\t\tday_ambient = Color(0.62, 0.27, 0.13)
\telif region_style == "frost":
\t\tnight_top = Color(0.012, 0.035, 0.085)
\t\tday_top = Color(0.22, 0.43, 0.62)
\t\tnight_horizon = Color(0.055, 0.14, 0.23)
\t\tday_horizon = Color(0.69, 0.85, 0.94)
\t\tnight_ground = Color(0.018, 0.055, 0.09)
\t\tday_ground = Color(0.33, 0.53, 0.66)
\t\tnight_haze = Color(0.08, 0.17, 0.26)
\t\tday_haze = Color(0.62, 0.78, 0.87)
\t\tnight_sun = Color(0.36, 0.54, 0.86)
\t\tday_sun = Color(0.78, 0.90, 1.0)
\t\tnight_ambient = Color(0.16, 0.27, 0.43)
\t\tday_ambient = Color(0.55, 0.72, 0.88)
''', "Frostveil day/night palette")
    source = replace_once(source, 'var weather_dimming := 0.72 if weather_id == "rain" else (0.56 if weather_id == "storm" else 1.0)', 'var weather_dimming := 0.56 if weather_id in ["storm", "blizzard"] else (0.72 if weather_id == "rain" else (0.82 if weather_id == "snow" else 1.0))', "snow weather daylight dimming")
    source = replace_once(source, '''\tif region_style == "ember":
\t\tif rain_particles != null:
\t\t\train_particles.emitting = false
\t\tworld_environment.fog_enabled = true
\t\tworld_environment.fog_density = 0.010 if weather_id == "storm" else 0.0075
\t\tworld_environment.fog_light_color = Color(0.40, 0.15, 0.075)
\t\t_apply_day_night()
\t\treturn
\tvar wet := weather_id == "rain" or weather_id == "storm"
''', '''\tif region_style == "ember":
\t\tif rain_particles != null:
\t\t\train_particles.emitting = false
\t\tif snow_particles != null:
\t\t\tsnow_particles.emitting = false
\t\tworld_environment.fog_enabled = true
\t\tworld_environment.fog_density = 0.010 if weather_id == "storm" else 0.0075
\t\tworld_environment.fog_light_color = Color(0.40, 0.15, 0.075)
\t\t_apply_day_night()
\t\treturn
\tif region_style == "frost":
\t\tif rain_particles != null:
\t\t\train_particles.emitting = false
\t\tif snow_particles != null:
\t\t\tsnow_particles.emitting = weather_id == "snow" or weather_id == "blizzard"
\t\t\tsnow_particles.amount = 220 if weather_id == "blizzard" else 120
\t\tworld_environment.fog_enabled = weather_id != "clear"
\t\tmatch weather_id:
\t\t\t"mist":
\t\t\t\tworld_environment.fog_density = 0.012
\t\t\t"snow":
\t\t\t\tworld_environment.fog_density = 0.008
\t\t\t"blizzard":
\t\t\t\tworld_environment.fog_density = 0.016
\t\t\t_:
\t\t\t\tworld_environment.fog_density = 0.0015
\t\tworld_environment.fog_light_color = Color(0.62, 0.80, 0.92)
\t\t_apply_day_night()
\t\treturn
\tif snow_particles != null:
\t\tsnow_particles.emitting = false
\tvar wet := weather_id == "rain" or weather_id == "storm"
''', "Frostveil snow and blizzard rendering")
    path.write_text(source, encoding="utf-8")
    print("FROSTVEIL DAY NIGHT AND SNOW WEATHER APPLIED")


def patch_world() -> None:
    path = ROOT / "scripts/world/verdant_reach.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source,
        'var ember_scar_return_position: Vector3 = Vector3(50.0, 0.12, -22.0)\n',
        'var ember_scar_return_position: Vector3 = Vector3(50.0, 0.12, -22.0)\n'
        'var frostveil_region: FrostveilRegion\n'
        'var frostveil_gate: Node3D\n'
        'var frostveil_unlocked: bool = false\n'
        'var frostveil_boss_defeated: bool = false\n'
        'var in_frostveil: bool = false\n'
        'var frostveil_return_position: Vector3 = Vector3(225.0, 0.12, 31.0)\n'
        'var frost_scout_quest_state: String = "not_started"\n',
        "Frostveil world state")
    source = replace_once(source, '\t_spawn_ember_scar(saved.get("quests", {}))\n', '\t_spawn_ember_scar(saved.get("quests", {}))\n\t_spawn_frostveil(saved.get("quests", {}))\n', "spawn Frostveil after Ember")
    source = replace_once(source,
        '\tin_ember_scar = bool(saved_quests.get("in_ember_scar", false))\n',
        '\tin_ember_scar = bool(saved_quests.get("in_ember_scar", false))\n'
        '\tin_frostveil = bool(saved_quests.get("in_frostveil", false))\n'
        '\tfrostveil_unlocked = bool(saved_quests.get("frostveil_unlocked", false))\n'
        '\tfrostveil_boss_defeated = bool(saved_quests.get("frostveil_boss_defeated", false))\n'
        '\tfrost_scout_quest_state = str(saved_quests.get("frost_scout_quest", "not_started"))\n'
        '\tvar frost_return: Variant = saved_quests.get("frostveil_return_position", frostveil_return_position)\n'
        '\tif frost_return is Vector3:\n'
        '\t\tfrostveil_return_position = frost_return\n',
        "load Frostveil world and quest state")
    source = replace_once(source, '\tif in_ember_scar:\n\t\tin_root_dungeon = false\n', '\tif in_ember_scar or in_frostveil:\n\t\tin_root_dungeon = false\n\tif in_frostveil:\n\t\tin_ember_scar = false\n', "resolve active region on load")
    source = replace_once(source,
        '\tif in_ember_scar and world_atmosphere != null:\n\t\tworld_atmosphere.set_region_style("ember")\n',
        '\tif in_ember_scar and world_atmosphere != null:\n\t\tworld_atmosphere.set_region_style("ember")\n',
        "keep Ember load palette")
    # Insert the Frost region builder after Ember region builder.
    anchor = 'func _enter_ember_scar() -> void:\n'
    builder = '''func _spawn_frostveil(saved_quests: Dictionary = {}) -> void:
\tvar saved_discoveries: Variant = saved_quests.get("discovered_landmarks", {})
\tvar saved_chests: Variant = saved_quests.get("opened_chests", {})
\tvar saved_resources: Variant = saved_quests.get("collected_resources", {})
\tvar discovery_state: Dictionary = saved_discoveries if saved_discoveries is Dictionary else {}
\tvar chest_state: Dictionary = saved_chests if saved_chests is Dictionary else {}
\tvar resource_state: Dictionary = saved_resources if saved_resources is Dictionary else {}
\tfrostveil_unlocked = frostveil_unlocked or ember_scar_boss_defeated
\tfrostveil_region = FrostveilRegion.new()
\tfrostveil_region.name = "FrostveilRegion"
\tfrostveil_region.position = Vector3(390.0, 0.0, 0.0)
\tadd_child(frostveil_region)
\tfrostveil_region.build(player, frostveil_boss_defeated, bool(chest_state.get("FrostheartCache", false)), discovery_state, resource_state)
\tfrostveil_region.enemy_defeated.connect(_on_frost_enemy_defeated)
\tfrostveil_region.boss_health_changed.connect(_on_frost_boss_health_changed)
\tfrostveil_region.boss_phase_changed.connect(_on_frost_boss_phase_changed)
\tfrostveil_region.boss_defeated.connect(_on_frost_boss_defeated)
\tfrostveil_region.set_active(in_frostveil)
\tfrostveil_gate = _create_root_portal("FrostveilGate", Vector3(225.0, 0.0, 31.0), _locale_text("frostveil_gate"), Color(0.32, 0.78, 1.0))
\tif in_frostveil and world_atmosphere != null:
\t\tworld_atmosphere.set_region_style("frost")
\tif is_instance_valid(frostveil_region.boss):
\t\t_on_frost_boss_health_changed(frostveil_region.boss.health, frostveil_region.boss.max_health)

'''
    source = replace_once(source, anchor, builder + anchor, "Frostveil spawn insertion")
    # Insert connected transition methods before HUD construction.
    anchor = 'func _spawn_hud() -> void:\n'
    transitions = '''func _enter_frostveil() -> void:
\tif not frostveil_unlocked or not ember_scar_boss_defeated:
\t\tif is_instance_valid(hud):
\t\t\thud.show_message(_locale_text("frost_gate_locked"))
\t\treturn
\tif in_frostveil or frostveil_region == null:
\t\treturn
\tfrostveil_return_position = player.global_position
\tin_frostveil = true
\tin_ember_scar = false
\tin_root_dungeon = false
\tplayer.velocity = Vector3.ZERO
\tif ember_scar_region != null:
\t\tember_scar_region.set_active(false)
\tfrostveil_region.global_position = Vector3(390.0, 0.0, 0.0)
\tfrostveil_region.set_active(true)
\tplayer.global_position = frostveil_region.global_position + Vector3(0.0, 0.16, 37.0)
\tif world_atmosphere != null:
\t\tworld_atmosphere.set_region_style("frost")
\tif is_instance_valid(hud):
\t\thud.show_message(_locale_text("frostveil_entered"))
\t\t_update_frost_scout_objective()
\t_save_progress(false)

func _leave_frostveil() -> void:
\tif not in_frostveil:
\t\treturn
\tin_frostveil = false
\tin_ember_scar = true
\tplayer.velocity = Vector3.ZERO
\tfrostveil_region.set_active(false)
\tif ember_scar_region != null:
\t\tember_scar_region.set_active(true)
\tplayer.global_position = frostveil_return_position
\tif world_atmosphere != null:
\t\tworld_atmosphere.set_region_style("ember")
\tif is_instance_valid(hud):
\t\thud.show_message(_locale_text("frostveil_returned"))
\t_save_progress(false)

func _activate_frost_boss() -> void:
\tif frostveil_boss_defeated:
\t\thud.show_message(_locale_text("frost_boss_already_defeated"))
\t\treturn
\tif frostveil_region != null and frostveil_region.activate_boss():
\t\thud.show_message(_locale_text("frost_boss_activated"))
\t\thud.update_enemy_health(frostveil_region.boss.health, frostveil_region.boss.max_health, _locale_text("boss_glacial_sentinel"))
\t\t_save_progress(false)
\telse:
\t\thud.show_message(_locale_text("frost_boss_activated"))

'''
    source = replace_once(source, anchor, transitions + anchor, "Frostveil transitions insertion")
    # HUD objective selection.
    source = replace_once(source,
        '\tif in_ember_scar:\n\t\tif ember_scar_boss_defeated:\n',
        '\tif in_frostveil:\n\t\tif frostveil_boss_defeated:\n\t\t\thud.set_objective(_locale_text("frost_boss_already_defeated"))\n\t\telif frost_scout_quest_state == "active":\n\t\t\t_update_frost_scout_objective()\n\t\telse:\n\t\t\thud.set_objective(_locale_text("frostveil_objective"))\n\telif in_ember_scar:\n\t\tif ember_scar_boss_defeated:\n',
        "Frostveil HUD objective")
    # Interaction branches for gate, return portal, altar and NPC.
    source = replace_once(source,
        '\telif nearest == ember_scar_gate:\n\t\t_enter_ember_scar()\n\telif nearest == ember_scar_region.return_portal:\n\t\t_leave_ember_scar()\n\telif nearest == ember_scar_region.temple_altar:\n\t\t_activate_ember_boss()\n',
        '\telif nearest == ember_scar_gate:\n\t\t_enter_ember_scar()\n\telif nearest == ember_scar_region.return_portal:\n\t\t_leave_ember_scar()\n\telif nearest == ember_scar_region.temple_altar:\n\t\t_activate_ember_boss()\n\telif nearest == frostveil_gate:\n\t\t_enter_frostveil()\n\telif nearest == frostveil_region.return_portal:\n\t\t_leave_frostveil()\n\telif nearest == frostveil_region.castle_altar:\n\t\t_activate_frost_boss()\n\telif nearest == frostveil_region.scout:\n\t\t_interact_frost_scout()\n',
        "Frostveil portal and scout interactions")
    source = replace_once(source,
        '\t\t\tif resource_node.resource_id == "forest_herb" and herbalist_quest_state == "active":\n\t\t\t\t_update_herbalist_objective()\n',
        '\t\t\tif resource_node.resource_id == "forest_herb" and herbalist_quest_state == "active":\n\t\t\t\t_update_herbalist_objective()\n\t\t\telif resource_node.resource_id == "frost_shard" and frost_scout_quest_state == "active":\n\t\t\t\t_update_frost_scout_objective()\n',
        "Frost shard objective progress")
    # Add quest methods before save method.
    anchor = 'func _save_progress(show_feedback: bool = true) -> void:\n'
    quest_methods = '''func _interact_frost_scout() -> void:
\tmatch frost_scout_quest_state:
\t\t"not_started":
\t\t\tfrost_scout_quest_state = "active"
\t\t\thud.show_message(_locale_text("frost_scout_offer"))
\t\t\t_update_frost_scout_objective()
\t\t\t_save_progress(false)
\t\t"active":
\t\t\tvar shards := int(player.progression.inventory.get("frost_shard", 0))
\t\t\tif shards < 3:
\t\t\t\thud.show_message(_locale_text("frost_scout_need") + " " + str(3 - shards))
\t\t\t\t_update_frost_scout_objective()
\t\t\t\treturn
\t\t\tif player.progression.remove_item("frost_shard", 3):
\t\t\t\tfrost_scout_quest_state = "completed"
\t\t\t\tplayer.grant_progression_reward(72, {"frost_crystal": 2, "rift_shard": 2})
\t\t\t\thud.show_message(_locale_text("frost_scout_reward"))
\t\t\t\thud.set_objective(_locale_text("frost_scout_quest_complete"))
\t\t\t\t_save_progress(false)
\t\t"completed":
\t\t\thud.show_message(_locale_text("frost_scout_thanks"))

func _update_frost_scout_objective() -> void:
\tif not is_instance_valid(hud) or player == null:
\t\treturn
\tvar shards := int(player.progression.inventory.get("frost_shard", 0))
\thud.set_objective(_locale_text("frost_scout_objective") + "  " + str(mini(shards, 3)) + " / 3")

'''
    source = replace_once(source, anchor, quest_methods + anchor, "Frost Scout quest methods")
    # Save Frostveil state in quest section.
    source = replace_once(source,
        '\t\t\t"ember_scar_boss_defeated": ember_scar_boss_defeated\n',
        '\t\t\t"ember_scar_boss_defeated": ember_scar_boss_defeated,\n'
        '\t\t\t"in_frostveil": in_frostveil,\n'
        '\t\t\t"frostveil_return_position": frostveil_return_position,\n'
        '\t\t\t"frostveil_unlocked": frostveil_unlocked,\n'
        '\t\t\t"frostveil_boss_defeated": frostveil_boss_defeated,\n'
        '\t\t\t"frost_scout_quest": frost_scout_quest_state\n',
        "Frostveil autosave state")
    # Add reward callbacks before return to menu.
    anchor = 'func _return_to_menu() -> void:\n'
    callbacks = '''func _on_frost_enemy_defeated() -> void:
\tplayer.grant_progression_reward(26, {"frost_shard": 1, "rift_shard": 1})
\tplayer.rift_power.add_energy(15.0)
\tif is_instance_valid(hud):
\t\thud.show_message(_locale_text("field_enemy_down"))
\t_save_progress(false)

func _on_frost_boss_health_changed(current: float, maximum: float) -> void:
\tif is_instance_valid(hud):
\t\thud.update_enemy_health(current, maximum, _locale_text("boss_glacial_sentinel"))

func _on_frost_boss_phase_changed(phase: int) -> void:
\tif not is_instance_valid(hud):
\t\treturn
\tif phase == 2:
\t\thud.show_message(_locale_text("frost_boss_phase_two"))
\telif phase == 3:
\t\thud.show_message(_locale_text("frost_boss_phase_three"))

func _on_frost_boss_defeated() -> void:
\tif frostveil_boss_defeated:
\t\treturn
\tfrostveil_boss_defeated = true
\tfrostveil_unlocked = true
\tplayer.grant_progression_reward(95, {"frost_core": 1, "frost_shard": 4, "frost_crystal": 3})
\tplayer.unlock_transformation(3)
\tplayer.rift_power.add_energy(RiftTransformationSystem.MAX_ENERGY)
\tif is_instance_valid(hud):
\t\thud.show_message(_locale_text("frost_boss_defeated") + " " + _locale_text("transformation_unlocked"))
\t\thud.set_objective(_locale_text("frost_boss_already_defeated"))
\t_save_progress(false)

'''
    source = replace_once(source, anchor, callbacks + anchor, "Frostveil reward callbacks")
    source = replace_once(source,
        '	ember_scar_boss_defeated = true\n',
        '	ember_scar_boss_defeated = true\n\tfrostveil_unlocked = true\n',
        "unlock Frostveil immediately after Cinder Warden defeat")
    path.write_text(source, encoding="utf-8")
    print("FROSTVEIL CONNECTED TO WORLD GATES, QUEST, SAVE AND BOSS REWARD")


def patch_smoke() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    old_marker = '\tprint("SMOKE_TEST_OK: connected Verdant Reach and Ember Scar regions, Cinder Warden, mobile combat/progression, equipment, quests, save flow and four unique transformation cinematics.")\n'
    block = '''\tvar frost_region := instance.get_node_or_null("FrostveilRegion") as FrostveilRegion
\tvar frost_gate := instance.get_node_or_null("FrostveilGate") as Node3D
\tif frost_region == null or frost_gate == null or frost_region.ice_hazard_count < 2 or frost_region.chest == null or frost_region.return_portal == null or frost_region.castle_altar == null or frost_region.scout == null:
\t\tpush_error("Frostveil is missing its connected gate, cracked ice, village scout, cache, return portal or citadel altar.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif frost_region.get_node_or_null("FrozenLakeBridge/BridgeWalkableCollision") == null or frost_region.get_node_or_null("FrostveilSnowTerrain") == null or frost_region.get_node_or_null("FrozenVillageHut_01/HutFloorCollision") == null or frost_region.get_node_or_null("BlueglassIceCave/BlueglassCaveFloorCollision") == null or frost_region.get_node_or_null("IceboundCitadel/IceCitadelBackWallCollision") == null or frost_region.wraiths.size() < 2 or frost_region.archers.size() < 1:
\t\tpush_error("Frostveil needs a collision-backed snowfield, frozen bridge, ice cave, ice citadel and distinct frost enemies.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not bool(instance.get("frostveil_unlocked")) or not bool(instance.get("ember_scar_boss_defeated")) or player.rift_power.highest_unlocked_form < 2:
\t\tpush_error("The Cinder Warden victory did not unlock the next connected world region.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = frost_gate.global_position
\tvar frost_return_position: Vector3 = player.global_position
\tinstance.call("_handle_interaction")
\tif not bool(instance.get("in_frostveil")) or not frost_region.visible or ember_region.visible or ember_atmosphere.region_style != "frost" or player.global_position.distance_to(frost_region.global_position) > 50.0:
\t\tpush_error("The Frostveil gate did not transition from Ember Scar or apply the frozen biome palette.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not frost_region.wraiths[0].activated or not frost_region.archers[0].activated or frost_region.boss == null:
\t\tpush_error("Frostveil enemy activation or Glacial Sentinel spawning failed on region entry.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tember_atmosphere.set_weather("blizzard")
\tif not ember_atmosphere.snow_particles.emitting or ember_atmosphere.rain_particles.emitting:
\t\tpush_error("Frostveil blizzard did not emit snow without the rain particle system.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar scout_position: Vector3 = frost_region.scout.global_position
\tplayer.global_position = scout_position
\tinstance.call("_handle_interaction")
\tif str(instance.get("frost_scout_quest_state")) != "active":
\t\tpush_error("Interacting with Ilara did not start the Frost Shard collection quest.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tfor resource_node in frost_region.resources:
\t\tif not is_instance_valid(resource_node):
\t\t\tcontinue
\t\tplayer.global_position = resource_node.global_position
\t\tinstance.call("_handle_interaction")
\tif int(player.progression.inventory.get("frost_shard", 0)) < 3:
\t\tpush_error("Frostveil resource nodes did not award three persistent Frost Shards.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = scout_position
\tinstance.call("_handle_interaction")
\tif str(instance.get("frost_scout_quest_state")) != "completed" or int(player.progression.inventory.get("frost_shard", 0)) != 1:
\t\tpush_error("Ilara's Frost Shard quest did not consume three shards and award its materials.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tprint("FROSTVEIL_SMOKE_OK: connected Frostveil gate, snow palette, blizzard snow particles, frozen lake hazards, safe bridge, snowy forest, frozen village quest, ice cave, citadel and frost enemies.")
\tplayer.global_position = frost_region.castle_altar.global_position
\tinstance.call("_handle_interaction")
\tif not frost_region.boss.activated:
\t\tpush_error("The Ice Citadel altar did not awaken the Glacial Sentinel.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tfrost_region.boss.receive_damage(200.0)
\tif frost_region.boss.boss_phase != 2:
\t\tpush_error("The Glacial Sentinel did not enter its second ice phase at the expected health threshold.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tfrost_region.boss.receive_damage(200.0)
\tif frost_region.boss.boss_phase != 3:
\t\tpush_error("The Glacial Sentinel did not enter its final whiteout phase at the expected health threshold.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tfrost_region.boss.receive_damage(9999.0)
\tif not bool(instance.get("frostveil_boss_defeated")) or player.rift_power.highest_unlocked_form < 3 or int(player.progression.inventory.get("frost_core", 0)) < 1:
\t\tpush_error("Defeating the Glacial Sentinel did not persist victory, unlock form three and award the Frost Core.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tprint("GLACIAL_SENTINEL_REWARD_SMOKE_OK: three boss phases, unique ice attacks, Frost Core reward, saved victory and third-form unlock.")
\tplayer.global_position = frost_region.chest.global_position
\tinstance.call("_handle_interaction")
\tif not frost_region.chest.opened or not bool(instance.get("opened_chests").get("FrostheartCache", false)):
\t\tpush_error("The Frostheart Cache did not open and persist through the shared treasure system.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = frost_region.return_portal.global_position
\tinstance.call("_handle_interaction")
\tif bool(instance.get("in_frostveil")) or not bool(instance.get("in_ember_scar")) or frost_region.visible or not ember_region.visible or ember_atmosphere.region_style != "ember" or not player.global_position.is_equal_approx(frost_return_position):
\t\tpush_error("The Frostveil return portal did not restore Ember Scar and the saved inter-region position.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tinstance.call("_save_progress", false)
\tvar frost_save: Dictionary = SaveManager.load_game()
\tvar saved_frost_quests: Dictionary = frost_save.get("quests", {})
\tif not bool(saved_frost_quests.get("frostveil_boss_defeated", false)) or str(saved_frost_quests.get("frost_scout_quest", "")) != "completed":
\t\tpush_error("Frostveil boss victory and the village quest did not persist into the saved journey.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tinstance.call("_leave_ember_scar")
\tif bool(instance.get("in_ember_scar")) or ember_region.visible or ember_atmosphere.region_style != "verdant" or not player.global_position.is_equal_approx(gate_return_position):
\t\tpush_error("The Ember Scar return portal did not restore Verdant Reach after leaving Frostveil.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
'''
    legacy_ember_return = """\tinstance.call("_leave_ember_scar")
\tif bool(instance.get("in_ember_scar")) or ember_region.visible or ember_atmosphere.region_style != "verdant" or not player.global_position.is_equal_approx(gate_return_position):
\t\tpush_error("The Ember Scar return portal did not restore Verdant Reach, camera-world palette and the saved return position.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn

"""
    source = source.replace(legacy_ember_return, "")
    frost_start_marker = '\tvar frost_region := instance.get_node_or_null("FrostveilRegion") as FrostveilRegion\n'
    if frost_start_marker in source:
        start = source.index(frost_start_marker)
        new_marker = '\tprint("SMOKE_TEST_OK: connected Verdant Reach, Ember Scar and Frostveil regions, both regional bosses, quests, snow/volcanic weather, progression, equipment, save flow and four unique transformation cinematics.")\n'
        target_marker = old_marker if old_marker in source[start:] else new_marker
        end = source.index(target_marker, start)
        source = source[:start] + block + source[end:]
    else:
        source = replace_once(source, old_marker, block + old_marker, "Frostveil scene smoke tests")
    source = source.replace("SMOKE_TEST_OK: connected Verdant Reach and Ember Scar regions, Cinder Warden, mobile combat/progression, equipment, quests, save flow and four unique transformation cinematics.", "SMOKE_TEST_OK: connected Verdant Reach, Ember Scar and Frostveil regions, both regional bosses, quests, snow/volcanic weather, progression, equipment, save flow and four unique transformation cinematics.")
    path.write_text(source, encoding="utf-8")
    print("FROSTVEIL GODOT SMOKE TESTS APPLIED")


def patch_frost_gate_lock_smoke() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    if "LOCKED_FROST_GATE_SMOKE_OK" in source:
        print("FROST GATE LOCK SMOKE ALREADY APPLIED")
        return
    anchor = '\tvar gate_return_position: Vector3 = player.global_position\n'
    block = (
        '\tvar locked_frost_gate := instance.get_node_or_null("FrostveilGate") as Node3D\n'
        '\tif locked_frost_gate == null or bool(instance.get("frostveil_unlocked")) or bool(instance.get("ember_scar_boss_defeated")):\n'
        '\t\tpush_error("Frostveil must begin locked before Cinder Warden is defeated.")\n'
        '\t\tinstance.queue_free()\n'
        '\t\tquit(1)\n'
        '\t\treturn\n'
        '\tvar player_position_before_locked_gate := player.global_position\n'
        '\tplayer.global_position = locked_frost_gate.global_position\n'
        '\tinstance.call("_handle_interaction")\n'
        '\tif bool(instance.get("in_frostveil")) or bool(instance.get("frostveil_unlocked")) or bool(instance.get_node_or_null("FrostveilRegion").visible):\n'
        '\t\tpush_error("The Frostveil gate allowed access before the Cinder Warden victory.")\n'
        '\t\tinstance.queue_free()\n'
        '\t\tquit(1)\n'
        '\t\treturn\n'
        '\tplayer.global_position = player_position_before_locked_gate\n'
        '\tprint("LOCKED_FROST_GATE_SMOKE_OK: access denied before Cinder Warden defeat.")\n'
    )
    source = replace_once(source, anchor, block + anchor, "pre-Cinder Frostveil gate lock smoke")
    path.write_text(source, encoding="utf-8")
    print("FROST GATE LOCK SMOKE APPLIED")


def create_tests() -> None:
    write_project_file("tests/test_frostveil_region.py", '''"""Regression coverage for the connected Frostveil frozen-kingdom vertical slice."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class FrostveilRegionTests(unittest.TestCase):
    def test_region_has_snowfield_frozen_lake_hazards_bridge_cave_village_and_citadel(self):
        source = (ROOT / "scripts/world/frostveil_region.gd").read_text(encoding="utf-8")
        for marker in ("FrostveilSnowTerrain", "MirrorfrostFrozenLake", "CrackingIceZone_", "FrozenLakeBridge", "BridgeWalkableCollision", "WhisperpineForest", "FrozenVillageHut_", "BlueglassIceCave", "IceboundCitadel"):
            self.assertIn(marker, source)
        self.assertIn("ice_hazard_count += 1", source)
        self.assertIn("_on_ice_body_entered", source)
        self.assertIn("HutFloorCollision", source)
        self.assertIn("BlueglassCaveFloorCollision", source)
        self.assertIn("IceCitadelBackWallCollision", source)

    def test_region_spawns_distinct_frost_enemies_boss_treasure_resources_and_discoveries(self):
        region = (ROOT / "scripts/world/frostveil_region.gd").read_text(encoding="utf-8")
        for marker in ("FrostWraith.new()", "FrostArcher.new()", "GlacialSentinel.new()", "FrostheartCache", "frost_shard", "frost_mirror_lake", "frost_whispering_pines", "frost_icebound_citadel"):
            self.assertIn(marker, region)
        boss = (ROOT / "scripts/world/glacial_sentinel.gd").read_text(encoding="utf-8")
        for pattern in ("ice_lance", "frost_wave", "glacial_burst"):
            self.assertIn(pattern, boss)
        self.assertIn("func _choose_attack_pattern", boss)
        self.assertIn("func _resolve_boss_attack", boss)

    def test_frost_gate_is_locked_by_ember_boss_and_transitions_are_saved(self):
        world = (ROOT / "scripts/world/verdant_reach.gd").read_text(encoding="utf-8")
        for marker in ("_spawn_frostveil", "_enter_frostveil", "_leave_frostveil", "_activate_frost_boss", "in_frostveil", "frostveil_return_position", "frostveil_boss_defeated", "frost_scout_quest_state"):
            self.assertIn(marker, world)
        self.assertIn("not frostveil_unlocked or not ember_scar_boss_defeated", world)
        ember_callback = world.split("func _on_ember_boss_defeated()", 1)[1].split("\\nfunc ", 1)[0]
        self.assertIn("frostveil_unlocked = true", ember_callback)
        self.assertIn("player.unlock_transformation(3)", world)
        self.assertIn('"frostveil_boss_defeated": frostveil_boss_defeated', world)
        self.assertIn('"frost_scout_quest": frost_scout_quest_state', world)

    def test_snow_and_blizzard_are_region_specific_and_mobile_budgeted(self):
        atmosphere = (ROOT / "scripts/systems/world_atmosphere.gd").read_text(encoding="utf-8")
        self.assertIn('region_style = style if ["verdant", "ember", "frost"].has(style)', atmosphere)
        self.assertIn('snow_particles.emitting = weather_id == "snow" or weather_id == "blizzard"', atmosphere)
        self.assertIn('snow_particles.amount = 220 if weather_id == "blizzard" else 120', atmosphere)
        self.assertIn('if region_style == "frost":', atmosphere)

    def test_frost_materials_and_arabic_english_localization_exist(self):
        progression = (ROOT / "scripts/systems/player_progression.gd").read_text(encoding="utf-8")
        locale = (ROOT / "scripts/systems/game_locale.gd").read_text(encoding="utf-8")
        for item_id in ("frost_shard", "frost_core", "frost_crystal"):
            self.assertIn(f'"{item_id}"', progression)
            self.assertGreaterEqual(locale.count(f'"{item_id}"'), 2)
        for key in ("frostveil_gate", "boss_glacial_sentinel", "frost_scout_offer", "frost_discovery_lake_found", "weather_snow", "weather_blizzard"):
            self.assertGreaterEqual(locale.count(f'"{key}"'), 2)

    def test_godot_smoke_covers_frost_region_scout_boss_reward_and_return_save(self):
        smoke = (ROOT / "tests/godot_smoke.gd").read_text(encoding="utf-8")
        for marker in ("FROSTVEIL_SMOKE_OK", "GLACIAL_SENTINEL_REWARD_SMOKE_OK", 'get_node_or_null("FrozenLakeBridge/BridgeWalkableCollision")', 'get_node_or_null("FrozenVillageHut_01/HutFloorCollision")', 'get_node_or_null("BlueglassIceCave/BlueglassCaveFloorCollision")', 'get_node_or_null("IceboundCitadel/IceCitadelBackWallCollision")', 'get_node_or_null("BlueglassIceCave/BlueglassCaveFloorCollision")', 'get_node_or_null("IceboundCitadel/IceCitadelBackWallCollision")', 'set_weather("blizzard")', 'frost_scout_quest_state', 'frostveil_boss_defeated'):
            self.assertIn(marker, smoke)
        self.assertIn("LOCKED_FROST_GATE_SMOKE_OK", smoke)


if __name__ == "__main__":
    unittest.main()
''')
    print("FROSTVEIL PYTHON REGRESSION TESTS CREATED")


def patch_atmosphere_tests() -> None:
    path = ROOT / "tests/test_world_atmosphere.py"
    source = path.read_text(encoding="utf-8")
    old_weather = 'for weather in ("clear", "mist", "rain", "storm"):'
    new_weather = 'for weather in ("clear", "mist", "rain", "storm", "snow", "blizzard"):'
    if old_weather in source:
        source = source.replace(old_weather, new_weather, 1)
    elif new_weather not in source:
        raise SystemExit("Could not find the weather variant regression assertion.")
    anchor = '        self.assertIn("rain_particles.amount = 320", source)\n'
    additions = (
        anchor
        + '        self.assertIn("snow_particles.amount = 220", source)\n'
        + "        self.assertIn('region_style == \"frost\"', source)\n"
    )
    if 'self.assertIn("snow_particles.amount = 220", source)' not in source:
        source = replace_once(source, anchor, additions, "snow weather regression checks")
    path.write_text(source, encoding="utf-8")
    print("WORLD ATMOSPHERE REGRESSION TESTS EXTENDED FOR SNOW")


def main() -> None:
    create_frost_wraith()
    create_frost_archer()
    create_glacial_sentinel()
    create_frostveil_region()
    patch_progression()
    patch_locale()
    patch_atmosphere()
    patch_world()
    patch_smoke()
    patch_frost_gate_lock_smoke()
    create_tests()
    patch_atmosphere_tests()
    print("FROSTVEIL_CONNECTED_REGION_PATCH_APPLIED")


if __name__ == "__main__":
    main()