from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

VILLAGER_SCRIPT = 'class_name VerdantVillageNPC\nextends Node3D\n\n@export var npc_role: String = "elder"\n@export var display_name: String = "Nara"\n@export var primary_color: Color = Color(0.16, 0.31, 0.25)\n@export var accent_color: Color = Color(0.72, 0.57, 0.29)\n\nvar idle_time: float = 0.0\nvar body: MeshInstance3D\n\nfunc configure(role: String, title: String, robe: Color, trim: Color) -> void:\n    npc_role = role\n    display_name = title\n    primary_color = robe\n    accent_color = trim\n\nfunc _ready() -> void:\n    add_to_group("world_interactables")\n    _build_character()\n\nfunc _process(delta: float) -> void:\n    idle_time += delta\n    if body != null:\n        body.position.y = 0.98 + sin(idle_time * 1.25) * 0.022\n\nfunc _build_character() -> void:\n    var robe := StandardMaterial3D.new()\n    robe.albedo_color = primary_color\n    robe.roughness = 0.88\n    var trim := StandardMaterial3D.new()\n    trim.albedo_color = accent_color\n    trim.metallic = 0.22\n    trim.roughness = 0.55\n    var skin := StandardMaterial3D.new()\n    skin.albedo_color = Color(0.63, 0.43, 0.30)\n    skin.roughness = 0.9\n    var dark := StandardMaterial3D.new()\n    dark.albedo_color = Color(0.075, 0.11, 0.095)\n    dark.roughness = 0.94\n\n    body = MeshInstance3D.new()\n    body.name = "VillagerRobe"\n    var robe_mesh := CapsuleMesh.new()\n    robe_mesh.radius = 0.38\n    robe_mesh.height = 1.34\n    body.mesh = robe_mesh\n    body.position.y = 0.98\n    body.material_override = robe\n    body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF\n    add_child(body)\n\n    var mantle := MeshInstance3D.new()\n    var mantle_mesh := SphereMesh.new()\n    mantle_mesh.radius = 0.43\n    mantle_mesh.height = 0.74\n    mantle.mesh = mantle_mesh\n    mantle.position = Vector3(0.0, 1.28, 0.13)\n    mantle.scale = Vector3(1.0, 0.92, 0.72)\n    mantle.material_override = dark if npc_role == "blacksmith" else robe\n    mantle.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF\n    add_child(mantle)\n\n    var head := MeshInstance3D.new()\n    var head_mesh := SphereMesh.new()\n    head_mesh.radius = 0.245\n    head_mesh.height = 0.49\n    head_mesh.radial_segments = 10\n    head_mesh.rings = 6\n    head.mesh = head_mesh\n    head.position.y = 1.82\n    head.material_override = skin\n    head.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF\n    add_child(head)\n\n    var hood_or_hair := MeshInstance3D.new()\n    var hood_mesh := SphereMesh.new()\n    hood_mesh.radius = 0.275\n    hood_mesh.height = 0.33\n    hood_or_hair.mesh = hood_mesh\n    hood_or_hair.position = Vector3(0.0, 1.99, 0.035)\n    hood_or_hair.scale = Vector3(1.0, 0.58, 0.92)\n    hood_or_hair.material_override = dark\n    hood_or_hair.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF\n    add_child(hood_or_hair)\n\n    var belt := MeshInstance3D.new()\n    var belt_mesh := TorusMesh.new()\n    belt_mesh.inner_radius = 0.31\n    belt_mesh.outer_radius = 0.355\n    belt.mesh = belt_mesh\n    belt.position.y = 0.82\n    belt.rotation.x = deg_to_rad(90.0)\n    belt.material_override = trim\n    belt.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF\n    add_child(belt)\n\n    var tool_handle := MeshInstance3D.new()\n    var handle_mesh := CylinderMesh.new()\n    handle_mesh.top_radius = 0.035\n    handle_mesh.bottom_radius = 0.055\n    handle_mesh.height = 1.35\n    tool_handle.mesh = handle_mesh\n    tool_handle.position = Vector3(-0.48, 0.83, 0.06)\n    tool_handle.rotation.z = deg_to_rad(-12.0)\n    tool_handle.material_override = dark\n    tool_handle.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF\n    add_child(tool_handle)\n\n    var tool_head := MeshInstance3D.new()\n    if npc_role == "blacksmith":\n        var hammer_mesh := BoxMesh.new()\n        hammer_mesh.size = Vector3(0.48, 0.22, 0.24)\n        tool_head.mesh = hammer_mesh\n    else:\n        var lantern_mesh := SphereMesh.new()\n        lantern_mesh.radius = 0.15\n        lantern_mesh.height = 0.30\n        tool_head.mesh = lantern_mesh\n    tool_head.position = Vector3(-0.48, 1.48, 0.06)\n    var tool_material := StandardMaterial3D.new()\n    tool_material.albedo_color = accent_color\n    tool_material.emission_enabled = npc_role != "blacksmith"\n    tool_material.emission = accent_color * 0.38\n    tool_material.emission_energy_multiplier = 1.2\n    tool_head.material_override = tool_material\n    tool_head.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF\n    add_child(tool_head)\n\n    var nameplate := Label3D.new()\n    nameplate.name = "VillagerNameplate"\n    nameplate.text = display_name\n    nameplate.position.y = 2.48\n    nameplate.font_size = 28\n    nameplate.outline_size = 5\n    nameplate.modulate = Color(0.96, 0.87, 0.68)\n    nameplate.billboard = BaseMaterial3D.BILLBOARD_ENABLED\n    add_child(nameplate)'

WORLD_VARS_OLD = '''var collected_resources: Dictionary = {}
'''
WORLD_VARS_NEW = '''var collected_resources: Dictionary = {}
var hamlet_elder: VerdantVillageNPC
var hamlet_blacksmith: VerdantVillageNPC
var root_dungeon_entrance: Node3D
var root_dungeon_exit: Node3D
var root_dungeon_chest: VerdantTreasureChest
var root_dungeon_quest_state: String = "not_started"
var in_root_dungeon: bool = false
var root_dungeon_return_position: Vector3 = Vector3(43.0, 0.12, 20.0)
var smith_supply_claimed: bool = false
var root_dungeon_enemies_spawned: bool = false
'''

WORLD_READY_OLD = '''\t_spawn_world_interactables(saved.get("quests", {}))
\t_spawn_hud()
'''
WORLD_READY_NEW = '''\t_spawn_world_interactables(saved.get("quests", {}))
\t_build_root_dungeon()
\tif in_root_dungeon:
\t\t_spawn_root_dungeon_enemies()
\t_spawn_hud()
'''

WORLD_TREE_OLD = '''\t\t\tif absf(x) < 8.5 and absf(z) < 9.5:
\t\t\t\tcontinue
\t\t\tif x < -12.5 and x > -21.0:
'''
WORLD_TREE_NEW = '''\t\t\tif absf(x) < 8.5 and absf(z) < 9.5:
\t\t\t\tcontinue
\t\t\tif x >= 20.0 and x <= 49.0 and z >= 6.0 and z <= 35.0:
\t\t\t\tcontinue
\t\t\tif x >= 0.0 and x <= 45.0 and z >= 15.0 and z <= 20.5:
\t\t\t\tcontinue
\t\t\tif x < -12.5 and x > -21.0:
'''

WORLD_ROCK_OLD = '''\t\tif rock_position.length() > 12.0:
\t\t\t_spawn_rock(rock_position, rng.randf_range(0.55, 1.35), rng)

\t_build_ruined_archway()
'''
WORLD_ROCK_NEW = '''\t\tvar inside_hamlet := rock_position.x >= 20.0 and rock_position.x <= 49.0 and rock_position.z >= 6.0 and rock_position.z <= 35.0
\t\tif rock_position.length() > 12.0 and not inside_hamlet:
\t\t\t_spawn_rock(rock_position, rng.randf_range(0.55, 1.35), rng)

\t_build_ruined_archway()
\t_build_hamlet_path()
\t_build_verdant_hamlet()
'''

WORLD_INSERT_BEFORE_PLAYER = r'''func _add_architecture_box(parent: Node3D, size: Vector3, at: Vector3, material: Material, solid: bool = false) -> MeshInstance3D:
    var mesh_instance := MeshInstance3D.new()
    var box := BoxMesh.new()
    box.size = size
    mesh_instance.mesh = box
    mesh_instance.position = at
    mesh_instance.material_override = material
    mesh_instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    parent.add_child(mesh_instance)
    if solid and parent is StaticBody3D:
        var collision := CollisionShape3D.new()
        var shape := BoxShape3D.new()
        shape.size = size
        collision.shape = shape
        collision.position = at
        parent.add_child(collision)
    return mesh_instance

func _build_hamlet_path() -> void:
    var path_material := StandardMaterial3D.new()
    path_material.albedo_color = Color(0.34, 0.29, 0.19)
    path_material.roughness = 1.0
    var path := MeshInstance3D.new()
    var path_mesh := PlaneMesh.new()
    path_mesh.size = Vector2(43.0, 3.8)
    path.mesh = path_mesh
    path.position = Vector3(21.5, 0.016, 17.8)
    path.material_override = path_material
    path.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(path)

    var square := MeshInstance3D.new()
    var square_mesh := PlaneMesh.new()
    square_mesh.size = Vector2(23.0, 17.0)
    square.mesh = square_mesh
    square.position = Vector3(33.2, 0.019, 19.0)
    square.material_override = path_material
    square.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(square)

func _spawn_hamlet_house(house_name: String, at: Vector3, turn: float, wall_color: Color, roof_color: Color) -> void:
    var house := StaticBody3D.new()
    house.name = house_name
    house.position = at
    house.rotation.y = turn
    add_child(house)

    var walls := StandardMaterial3D.new()
    walls.albedo_color = wall_color
    walls.roughness = 0.94
    var timber := StandardMaterial3D.new()
    timber.albedo_color = Color(0.17, 0.105, 0.065)
    timber.roughness = 0.9
    var roof := StandardMaterial3D.new()
    roof.albedo_color = roof_color
    roof.roughness = 0.95
    var window_glow := StandardMaterial3D.new()
    window_glow.albedo_color = Color(0.78, 0.59, 0.29)
    window_glow.emission_enabled = true
    window_glow.emission = Color(0.38, 0.20, 0.065)
    window_glow.emission_energy_multiplier = 0.8

    _add_architecture_box(house, Vector3(4.5, 0.22, 4.5), Vector3(0.0, 0.11, 0.0), timber, true)
    _add_architecture_box(house, Vector3(0.34, 3.0, 4.4), Vector3(-2.08, 1.62, 0.0), walls, true)
    _add_architecture_box(house, Vector3(0.34, 3.0, 4.4), Vector3(2.08, 1.62, 0.0), walls, true)
    _add_architecture_box(house, Vector3(4.5, 3.0, 0.34), Vector3(0.0, 1.62, -2.08), walls, true)
    _add_architecture_box(house, Vector3(1.55, 2.75, 0.34), Vector3(-1.42, 1.48, 2.08), walls, true)
    _add_architecture_box(house, Vector3(1.55, 2.75, 0.34), Vector3(1.42, 1.48, 2.08), walls, true)
    _add_architecture_box(house, Vector3(4.5, 0.42, 0.38), Vector3(0.0, 2.95, 2.08), timber, true)

    var left_roof := _add_architecture_box(house, Vector3(2.7, 0.24, 5.0), Vector3(-0.73, 3.42, 0.0), roof)
    left_roof.rotation.z = deg_to_rad(34.0)
    var right_roof := _add_architecture_box(house, Vector3(2.7, 0.24, 5.0), Vector3(0.73, 3.42, 0.0), roof)
    right_roof.rotation.z = deg_to_rad(-34.0)
    _add_architecture_box(house, Vector3(0.2, 0.25, 5.15), Vector3(0.0, 4.15, 0.0), timber)

    # The hinged door is deliberately left open so the player can walk into each hut.
    var door := _add_architecture_box(house, Vector3(1.0, 2.35, 0.12), Vector3(0.58, 1.18, 2.02), timber)
    door.rotation.y = deg_to_rad(72.0)
    _add_architecture_box(house, Vector3(0.16, 2.7, 0.18), Vector3(-0.62, 1.48, 2.12), timber)
    _add_architecture_box(house, Vector3(0.16, 2.7, 0.18), Vector3(0.62, 1.48, 2.12), timber)

    for side in [-1.0, 1.0]:
        var window := _add_architecture_box(house, Vector3(0.055, 0.72, 0.9), Vector3(side * 2.26, 1.9, -0.25), window_glow)
        window.rotation.y = deg_to_rad(90.0)
        _add_architecture_box(house, Vector3(0.09, 0.10, 1.0), Vector3(side * 2.29, 1.9, -0.25), timber)

    _add_architecture_box(house, Vector3(1.0, 0.28, 0.82), Vector3(0.0, 0.34, -0.65), timber)
    _add_architecture_box(house, Vector3(0.2, 0.85, 0.2), Vector3(-0.35, 0.78, -0.65), timber)
    _add_architecture_box(house, Vector3(0.2, 0.85, 0.2), Vector3(0.35, 0.78, -0.65), timber)

func _spawn_hamlet_lantern(at: Vector3) -> void:
    var post := MeshInstance3D.new()
    var post_mesh := CylinderMesh.new()
    post_mesh.top_radius = 0.055
    post_mesh.bottom_radius = 0.085
    post_mesh.height = 2.6
    post.mesh = post_mesh
    post.position = at + Vector3(0.0, 1.3, 0.0)
    var wood := StandardMaterial3D.new()
    wood.albedo_color = Color(0.16, 0.11, 0.075)
    post.material_override = wood
    post.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(post)

    var lantern := MeshInstance3D.new()
    var lantern_mesh := BoxMesh.new()
    lantern_mesh.size = Vector3(0.34, 0.48, 0.34)
    lantern.mesh = lantern_mesh
    lantern.position = at + Vector3(0.0, 2.45, 0.0)
    var glow := StandardMaterial3D.new()
    glow.albedo_color = Color(1.0, 0.72, 0.35)
    glow.emission_enabled = true
    glow.emission = Color(1.0, 0.42, 0.13)
    glow.emission_energy_multiplier = 1.6
    lantern.material_override = glow
    lantern.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(lantern)

    var light := OmniLight3D.new()
    light.position = at + Vector3(0.0, 2.35, 0.0)
    light.light_color = Color(1.0, 0.70, 0.39)
    light.light_energy = 0.52
    light.omni_range = 7.5
    light.shadow_enabled = false
    add_child(light)

func _build_verdant_hamlet() -> void:
    _spawn_hamlet_house("HamletHouse_01", Vector3(26.0, 0.0, 10.0), 0.0, Color(0.43, 0.34, 0.23), Color(0.19, 0.30, 0.21))
    _spawn_hamlet_house("HamletHouse_02", Vector3(40.0, 0.0, 10.0), 0.0, Color(0.48, 0.39, 0.27), Color(0.28, 0.22, 0.16))
    _spawn_hamlet_house("HamletHouse_03", Vector3(26.0, 0.0, 28.0), PI, Color(0.38, 0.34, 0.26), Color(0.22, 0.29, 0.20))
    _spawn_hamlet_house("HamletHouse_04", Vector3(40.0, 0.0, 28.0), PI, Color(0.45, 0.37, 0.27), Color(0.25, 0.24, 0.18))

    var well := StaticBody3D.new()
    well.name = "HamletStoneWell"
    well.position = Vector3(33.0, 0.0, 19.0)
    add_child(well)
    var stone := StandardMaterial3D.new()
    stone.albedo_color = Color(0.32, 0.39, 0.34)
    stone.roughness = 0.95
    var water := StandardMaterial3D.new()
    water.albedo_color = Color(0.05, 0.27, 0.29)
    water.metallic = 0.26
    water.roughness = 0.24
    _add_architecture_box(well, Vector3(2.2, 0.22, 2.2), Vector3(0.0, 0.11, 0.0), stone, true)
    for side in [-1.0, 1.0]:
        var rim := MeshInstance3D.new()
        var rim_mesh := CylinderMesh.new()
        rim_mesh.top_radius = 0.76
        rim_mesh.bottom_radius = 0.92
        rim_mesh.height = 0.85
        rim.mesh = rim_mesh
        rim.position = Vector3(0.0, 0.48, 0.0)
        rim.material_override = stone
        rim.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        well.add_child(rim)
        break
    var water_surface := MeshInstance3D.new()
    var water_mesh := CylinderMesh.new()
    water_mesh.top_radius = 0.68
    water_mesh.bottom_radius = 0.68
    water_mesh.height = 0.035
    water_surface.mesh = water_mesh
    water_surface.position.y = 0.76
    water_surface.material_override = water
    water_surface.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    well.add_child(water_surface)

    var forge := StaticBody3D.new()
    forge.name = "HamletBlacksmithForge"
    forge.position = Vector3(43.0, 0.0, 25.0)
    add_child(forge)
    var forge_stone := StandardMaterial3D.new()
    forge_stone.albedo_color = Color(0.22, 0.25, 0.23)
    forge_stone.roughness = 1.0
    var ember := StandardMaterial3D.new()
    ember.albedo_color = Color(1.0, 0.31, 0.08)
    ember.emission_enabled = true
    ember.emission = Color(1.0, 0.19, 0.025)
    ember.emission_energy_multiplier = 2.4
    _add_architecture_box(forge, Vector3(2.1, 0.75, 1.65), Vector3(0.0, 0.38, 0.0), forge_stone, true)
    _add_architecture_box(forge, Vector3(1.2, 0.24, 0.95), Vector3(0.0, 0.87, 0.0), ember)
    var forge_light := OmniLight3D.new()
    forge_light.position = Vector3(43.0, 1.35, 25.0)
    forge_light.light_color = Color(1.0, 0.31, 0.12)
    forge_light.light_energy = 0.85
    forge_light.omni_range = 8.0
    forge_light.shadow_enabled = false
    add_child(forge_light)

    for lantern_position in [Vector3(23.0, 0.0, 17.0), Vector3(33.0, 0.0, 9.0), Vector3(43.0, 0.0, 17.0), Vector3(33.0, 0.0, 29.0)]:
        _spawn_hamlet_lantern(lantern_position)

    hamlet_elder = VerdantVillageNPC.new()
    hamlet_elder.name = "ElderNara"
    hamlet_elder.position = Vector3(31.1, 0.0, 16.7)
    hamlet_elder.configure("elder", GameLocale.t("npc_hamlet_elder"), Color(0.14, 0.30, 0.25), Color(0.78, 0.62, 0.31))
    add_child(hamlet_elder)

    hamlet_blacksmith = VerdantVillageNPC.new()
    hamlet_blacksmith.name = "SmithBram"
    hamlet_blacksmith.position = Vector3(41.5, 0.0, 24.0)
    hamlet_blacksmith.configure("blacksmith", GameLocale.t("npc_hamlet_smith"), Color(0.34, 0.20, 0.13), Color(0.78, 0.48, 0.19))
    add_child(hamlet_blacksmith)

    root_dungeon_entrance = _create_root_portal("RootVaultEntrance", Vector3(46.2, 0.0, 19.0), GameLocale.t("root_vault_entrance"), Color(0.20, 0.82, 0.62))

func _create_root_portal(portal_name: String, at: Vector3, title: String, glow_color: Color) -> Node3D:
    var portal := Node3D.new()
    portal.name = portal_name
    portal.position = at
    portal.add_to_group("world_interactables")
    add_child(portal)

    var stone := StandardMaterial3D.new()
    stone.albedo_color = Color(0.25, 0.34, 0.31)
    stone.roughness = 0.9
    var energy := StandardMaterial3D.new()
    energy.albedo_color = glow_color
    energy.emission_enabled = true
    energy.emission = glow_color
    energy.emission_energy_multiplier = 2.1
    energy.metallic = 0.28
    for side in [-1.0, 1.0]:
        var pillar := MeshInstance3D.new()
        var pillar_mesh := CylinderMesh.new()
        pillar_mesh.top_radius = 0.28
        pillar_mesh.bottom_radius = 0.42
        pillar_mesh.height = 3.3
        pillar.mesh = pillar_mesh
        pillar.position = Vector3(side * 1.0, 1.65, 0.0)
        pillar.material_override = stone
        pillar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        portal.add_child(pillar)
    var lintel := MeshInstance3D.new()
    var lintel_mesh := BoxMesh.new()
    lintel_mesh.size = Vector3(2.6, 0.48, 0.72)
    lintel.mesh = lintel_mesh
    lintel.position.y = 3.32
    lintel.material_override = stone
    lintel.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    portal.add_child(lintel)
    var ring := MeshInstance3D.new()
    var ring_mesh := TorusMesh.new()
    ring_mesh.inner_radius = 0.79
    ring_mesh.outer_radius = 0.94
    ring.mesh = ring_mesh
    ring.rotation.x = deg_to_rad(90.0)
    ring.position = Vector3(0.0, 1.76, -0.06)
    ring.material_override = energy
    ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    portal.add_child(ring)
    var core := MeshInstance3D.new()
    var core_mesh := SphereMesh.new()
    core_mesh.radius = 0.68
    core_mesh.height = 1.7
    core.mesh = core_mesh
    core.position = Vector3(0.0, 1.76, -0.08)
    var core_material := StandardMaterial3D.new()
    core_material.albedo_color = Color(glow_color.r, glow_color.g, glow_color.b, 0.28)
    core_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
    core_material.emission_enabled = true
    core_material.emission = glow_color * 0.62
    core_material.emission_energy_multiplier = 1.0
    core.material_override = core_material
    core.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    portal.add_child(core)
    var label := Label3D.new()
    label.text = title
    label.position.y = 3.82
    label.font_size = 24
    label.outline_size = 5
    label.modulate = Color(0.76, 1.0, 0.91)
    label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
    portal.add_child(label)
    var light := OmniLight3D.new()
    light.position.y = 1.8
    light.light_color = glow_color
    light.light_energy = 0.72
    light.omni_range = 7.0
    light.shadow_enabled = false
    portal.add_child(light)
    return portal

func _build_root_dungeon() -> void:
    var room := Node3D.new()
    room.name = "AncientRootVault"
    add_child(room)

    var floor_material := StandardMaterial3D.new()
    floor_material.albedo_color = Color(0.075, 0.105, 0.10)
    floor_material.roughness = 0.98
    var wall_material := StandardMaterial3D.new()
    wall_material.albedo_color = Color(0.14, 0.20, 0.18)
    wall_material.roughness = 0.95
    var trim_material := StandardMaterial3D.new()
    trim_material.albedo_color = Color(0.29, 0.38, 0.30)
    trim_material.metallic = 0.18
    var crystal_material := StandardMaterial3D.new()
    crystal_material.albedo_color = Color(0.19, 0.85, 0.62)
    crystal_material.emission_enabled = true
    crystal_material.emission = Color(0.07, 0.72, 0.46)
    crystal_material.emission_energy_multiplier = 2.4

    var structure := StaticBody3D.new()
    structure.name = "RootVaultArchitecture"
    room.add_child(structure)
    _add_architecture_box(structure, Vector3(28.0, 0.6, 30.0), Vector3(55.0, -18.55, 25.0), floor_material, true)
    _add_architecture_box(structure, Vector3(0.8, 10.6, 30.0), Vector3(41.0, -13.0, 25.0), wall_material, true)
    _add_architecture_box(structure, Vector3(0.8, 10.6, 30.0), Vector3(69.0, -13.0, 25.0), wall_material, true)
    _add_architecture_box(structure, Vector3(28.0, 10.6, 0.8), Vector3(55.0, -13.0, 10.0), wall_material, true)
    _add_architecture_box(structure, Vector3(28.0, 10.6, 0.8), Vector3(55.0, -13.0, 40.0), wall_material, true)
    _add_architecture_box(structure, Vector3(28.8, 0.6, 30.8), Vector3(55.0, -7.7, 25.0), wall_material)

    for pillar_position in [Vector3(45.0, -18.0, 15.0), Vector3(65.0, -18.0, 15.0), Vector3(45.0, -18.0, 35.0), Vector3(65.0, -18.0, 35.0)]:
        var pillar := MeshInstance3D.new()
        var pillar_mesh := CylinderMesh.new()
        pillar_mesh.top_radius = 0.48
        pillar_mesh.bottom_radius = 0.64
        pillar_mesh.height = 5.4
        pillar.mesh = pillar_mesh
        pillar.position = pillar_position + Vector3(0.0, 2.7, 0.0)
        pillar.material_override = trim_material
        pillar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        room.add_child(pillar)
        var crystal := MeshInstance3D.new()
        var crystal_mesh := PrismMesh.new()
        crystal_mesh.size = Vector3(0.48, 1.3, 0.48)
        crystal.mesh = crystal_mesh
        crystal.position = pillar_position + Vector3(0.0, 5.35, 0.0)
        crystal.material_override = crystal_material
        crystal.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        room.add_child(crystal)

    for light_position in [Vector3(47.0, -12.5, 20.0), Vector3(63.0, -12.5, 30.0)]:
        var vault_light := OmniLight3D.new()
        vault_light.position = light_position
        vault_light.light_color = Color(0.26, 0.82, 0.62)
        vault_light.light_energy = 0.82
        vault_light.omni_range = 16.0
        vault_light.shadow_enabled = false
        room.add_child(vault_light)

    root_dungeon_exit = _create_root_portal("RootVaultExit", Vector3(55.0, -18.22, 36.0), GameLocale.t("root_vault_exit"), Color(0.40, 0.70, 1.0))

func _spawn_root_dungeon_enemies() -> void:
    if root_dungeon_enemies_spawned:
        return
    root_dungeon_enemies_spawned = true
    var stalker_scene: PackedScene = load("res://scenes/world/rift_stalker.tscn")
    var archer_scene: PackedScene = load("res://scenes/world/thorn_archer.tscn")
    if stalker_scene != null:
        for spawn_position in [Vector3(49.0, -18.18, 27.0), Vector3(60.0, -18.18, 29.0)]:
            var stalker := stalker_scene.instantiate() as RiftStalker
            if stalker == null:
                continue
            stalker.target = player
            stalker.activated = true
            stalker.position = spawn_position
            stalker.add_to_group("root_dungeon_enemies")
            add_child(stalker)
            stalker.health_changed.connect(_on_enemy_health_changed)
            stalker.defeated.connect(_on_field_enemy_defeated)
    if archer_scene != null:
        var archer := archer_scene.instantiate() as ThornArcher
        if archer != null:
            archer.target = player
            archer.activated = true
            archer.position = Vector3(63.0, -18.18, 19.0)
            archer.add_to_group("root_dungeon_enemies")
            add_child(archer)
            archer.health_changed.connect(_on_enemy_health_changed)
            archer.defeated.connect(_on_field_enemy_defeated)

func _enter_root_dungeon() -> void:
    if in_root_dungeon:
        return
    root_dungeon_return_position = player.global_position
    in_root_dungeon = true
    player.velocity = Vector3.ZERO
    player.global_position = Vector3(55.0, -18.16, 16.2)
    _spawn_root_dungeon_enemies()
    hud.show_message(GameLocale.t("root_vault_entered"))
    _save_progress(false)

func _leave_root_dungeon() -> void:
    if not in_root_dungeon:
        return
    in_root_dungeon = false
    player.velocity = Vector3.ZERO
    player.global_position = root_dungeon_return_position
    hud.show_message(GameLocale.t("root_vault_returned"))
    _save_progress(false)

func _interact_hamlet_elder() -> void:
    match root_dungeon_quest_state:
        "not_started":
            root_dungeon_quest_state = "active"
            if int(player.progression.inventory.get("root_sigil", 0)) > 0:
                root_dungeon_quest_state = "relic_found"
            hud.show_message(GameLocale.t("root_quest_offer"))
            _update_root_dungeon_objective()
            _save_progress(false)
        "active":
            if int(player.progression.inventory.get("root_sigil", 0)) > 0:
                root_dungeon_quest_state = "relic_found"
                hud.show_message(GameLocale.t("root_quest_relic_found"))
            else:
                hud.show_message(GameLocale.t("root_quest_need"))
            _update_root_dungeon_objective()
        "relic_found":
            if player.progression.remove_item("root_sigil", 1):
                root_dungeon_quest_state = "completed"
                player.grant_progression_reward(120, {"rift_shard": 4, "verdant_essence": 5})
                hud.show_message(GameLocale.t("root_quest_reward"))
                hud.set_objective(GameLocale.t("root_quest_complete"))
                _save_progress(false)
        "completed":
            hud.show_message(GameLocale.t("root_quest_thanks"))

func _interact_hamlet_blacksmith() -> void:
    if not smith_supply_claimed:
        smith_supply_claimed = true
        player.grant_progression_reward(15, {"rift_shard": 2, "verdant_essence": 1})
        hud.show_message(GameLocale.t("hamlet_smith_welcome"))
        _save_progress(false)
    else:
        hud.show_message(GameLocale.t("hamlet_smith_advice"))

func _update_root_dungeon_objective() -> void:
    if not is_instance_valid(hud):
        return
    if root_dungeon_quest_state == "relic_found":
        hud.set_objective(GameLocale.t("root_quest_return"))
    elif root_dungeon_quest_state == "active":
        hud.set_objective(GameLocale.t("root_quest_objective"))

'''

WORLD_QUEST_LOAD_OLD = '''\tcollected_resources = stored_resources.duplicate(true) if stored_resources is Dictionary else {}
\tif not ["not_started", "active", "completed"].has(herbalist_quest_state):
'''
WORLD_QUEST_LOAD_NEW = '''\tcollected_resources = stored_resources.duplicate(true) if stored_resources is Dictionary else {}
\troot_dungeon_quest_state = str(saved_quests.get("root_dungeon_quest", "not_started"))
\tif not ["not_started", "active", "relic_found", "completed"].has(root_dungeon_quest_state):
\t\troot_dungeon_quest_state = "not_started"
\tin_root_dungeon = bool(saved_quests.get("in_root_dungeon", false))
\tsmith_supply_claimed = bool(saved_quests.get("smith_supply_claimed", false))
\tvar saved_return_position: Variant = saved_quests.get("root_dungeon_return_position", root_dungeon_return_position)
\tif saved_return_position is Vector3:
\t\troot_dungeon_return_position = saved_return_position
\tif not ["not_started", "active", "completed"].has(herbalist_quest_state):
'''

WORLD_NPC_OLD = '''\therbalist.position = Vector3(-4.6, 0.0, 4.8)
\tadd_child(herbalist)

\tvar herb_positions: Array[Vector3] = [
'''
WORLD_NPC_NEW = '''\therbalist.position = Vector3(-4.6, 0.0, 4.8)
\tadd_child(herbalist)

\tif is_instance_valid(hamlet_elder):
\t\thamlet_elder.display_name = GameLocale.t("npc_hamlet_elder")
\t\tvar elder_label := hamlet_elder.get_node_or_null("VillagerNameplate") as Label3D
\t\tif elder_label != null:
\t\t\telder_label.text = hamlet_elder.display_name
\tif is_instance_valid(hamlet_blacksmith):
\t\thamlet_blacksmith.display_name = GameLocale.t("npc_hamlet_smith")
\t\tvar smith_label := hamlet_blacksmith.get_node_or_null("VillagerNameplate") as Label3D
\t\tif smith_label != null:
\t\t\tsmith_label.text = hamlet_blacksmith.display_name

\tvar herb_positions: Array[Vector3] = [
'''

WORLD_CHEST_OLD = '''\tif bool(opened_chests.get(second_chest.name, false)):
\t\tsecond_chest.restore_opened()

func _spawn_hud() -> void:
'''
WORLD_CHEST_NEW = '''\tif bool(opened_chests.get(second_chest.name, false)):
\t\tsecond_chest.restore_opened()

\troot_dungeon_chest = VerdantTreasureChest.new()
\troot_dungeon_chest.name = "RootVaultRelicChest"
\troot_dungeon_chest.position = Vector3(63.0, -18.22, 25.0)
\troot_dungeon_chest.configure(42, {"root_sigil": 1, "rift_shard": 3, "verdant_essence": 2})
\tadd_child(root_dungeon_chest)
\tif bool(opened_chests.get(root_dungeon_chest.name, false)):
\t\troot_dungeon_chest.restore_opened()

func _spawn_hud() -> void:
'''

WORLD_OBJECTIVE_OLD = '''\tif herbalist_quest_state == "active":
\t\t_update_herbalist_objective()
'''
WORLD_OBJECTIVE_NEW = '''\tif root_dungeon_quest_state == "active" or root_dungeon_quest_state == "relic_found":
\t\t_update_root_dungeon_objective()
\telif herbalist_quest_state == "active":
\t\t_update_herbalist_objective()
'''

WORLD_INTERACTION_OLD = '''\tif shrine_distance <= 3.8 and shrine_distance <= nearest_distance:
\t\t_handle_shrine_interaction()
\telif nearest == herbalist:
\t\t_interact_herbalist()
'''
WORLD_INTERACTION_NEW = '\tif shrine_distance <= 3.8 and shrine_distance <= nearest_distance:\n\t\t_handle_shrine_interaction()\n\telif nearest == root_dungeon_entrance:\n\t\t_enter_root_dungeon()\n\telif nearest == root_dungeon_exit:\n\t\t_leave_root_dungeon()\n\telif nearest == hamlet_elder:\n\t\t_interact_hamlet_elder()\n\telif nearest == hamlet_blacksmith:\n\t\t_interact_hamlet_blacksmith()\n\telif nearest == herbalist:\n\t\t_interact_herbalist()\n'

WORLD_CHEST_INTERACT_OLD = '''\t\tif chest.open_for_player(player):
\t\t\topened_chests[chest_name] = true
\t\t\thud.show_message(GameLocale.t("chest_opened"))
\t\t\t_save_progress(false)
'''
WORLD_CHEST_INTERACT_NEW = '\t\tif chest.open_for_player(player):\n\t\t\topened_chests[chest_name] = true\n\t\t\tif chest == root_dungeon_chest and root_dungeon_quest_state == "active":\n\t\t\t\troot_dungeon_quest_state = "relic_found"\n\t\t\t\thud.show_message(GameLocale.t("root_quest_relic_found"))\n\t\t\t\t_update_root_dungeon_objective()\n\t\t\telse:\n\t\t\t\thud.show_message(GameLocale.t("chest_opened"))\n\t\t\t_save_progress(false)\n'

WORLD_SAVE_OLD = '''\t\t{"herbalist": herbalist_quest_state, "opened_chests": opened_chests.duplicate(true), "collected_resources": collected_resources.duplicate(true)}
'''
WORLD_SAVE_NEW = '\t\t{\n\t\t\t"herbalist": herbalist_quest_state,\n\t\t\t"opened_chests": opened_chests.duplicate(true),\n\t\t\t"collected_resources": collected_resources.duplicate(true),\n\t\t\t"root_dungeon_quest": root_dungeon_quest_state,\n\t\t\t"in_root_dungeon": in_root_dungeon,\n\t\t\t"root_dungeon_return_position": root_dungeon_return_position,\n\t\t\t"smith_supply_claimed": smith_supply_claimed\n\t\t}\n'

LOCALE_AR_OLD = '''"interaction_hint": "اقتربي من شخصية أو مورد أو صندوق ثم اضغطي تفاعل.",'''
LOCALE_AR_NEW = '"interaction_hint": "اقتربي من شخصية أو مورد أو بوابة ثم اضغطي تفاعل.",\n\t\t"npc_hamlet_elder": "حارسة القرية نارا", "npc_hamlet_smith": "الحدّاد برام",\n\t\t"root_vault_entrance": "قبو الجذور القديمة", "root_vault_exit": "العودة إلى القرية", "root_vault_entered": "دخلتِ قبو الجذور القديمة. احذري مخلوقات الصدع.", "root_vault_returned": "عدتِ إلى قرية فيردانت.",\n\t\t"root_quest_offer": "أنا نارا، حارسة فيردانت. استعيدي ختم الجذر من القبو أسفل القرية وسأمنحكِ مكافأة نادرة.", "root_quest_objective": "مهمة نارا: ادخلي القبو واعثري على ختم الجذر.", "root_quest_need": "الختم ما زال في القبو. ابحثي عن الصندوق الحجري.", "root_quest_relic_found": "وجدتِ ختم الجذر! عودي إلى نارا في القرية.", "root_quest_return": "أعيدي ختم الجذر إلى نارا في القرية.", "root_quest_reward": "أعدتِ ختم الجذر! منحتكِ نارا مواد نادرة وخبرة.", "root_quest_complete": "اكتملت مهمة ختم الجذر القديم.", "root_quest_thanks": "لقد عاد الختم إلى مكانه. ستبقى فيردانت مدينة لكِ.",\n\t\t"hamlet_smith_welcome": "مرحباً بكِ في حدادة برام. خذي هذه المواد كبداية، ويمكنكِ تطوير معداتكِ من قائمة المعدات.", "hamlet_smith_advice": "افحصي أسلحتكِ ودروعكِ في قائمة المعدات؛ المواد التي تجمعينها تفتح ترقيات جديدة.", "root_sigil": "ختم الجذر القديم",'
LOCALE_EN_OLD = '''"interaction_hint": "Move close to a character, resource or chest, then press Interact.",'''
LOCALE_EN_NEW = '"interaction_hint": "Move close to a character, resource or portal, then press Interact.",\n\t\t"npc_hamlet_elder": "Village Keeper Nara", "npc_hamlet_smith": "Bram the Smith",\n\t\t"root_vault_entrance": "Ancient Root Vault", "root_vault_exit": "Return to Hamlet", "root_vault_entered": "You entered the Ancient Root Vault. Rift creatures are nearby.", "root_vault_returned": "You returned to Verdant Hamlet.",\n\t\t"root_quest_offer": "I am Nara, keeper of Verdant. Recover the Root Sigil from the vault beneath our hamlet, and I will reward you.", "root_quest_objective": "Nara\'s Request: Enter the vault and find the Root Sigil.", "root_quest_need": "The sigil is still in the vault. Search for the stone coffer.", "root_quest_relic_found": "You found the Root Sigil! Return it to Nara in the hamlet.", "root_quest_return": "Return the Root Sigil to Nara in the hamlet.", "root_quest_reward": "The Root Sigil is restored! Nara rewarded you with rare materials and experience.", "root_quest_complete": "Ancient Root Sigil quest complete.", "root_quest_thanks": "The sigil is home again. Verdant will remember your kindness.",\n\t\t"hamlet_smith_welcome": "Welcome to Bram\'s forge. Take these starter materials, then improve your gear from the Equipment panel.", "hamlet_smith_advice": "Review your weapons and armor in the Equipment panel. Gathered materials unlock new upgrades.", "root_sigil": "Ancient Root Sigil",'


class PatchError(RuntimeError):
    pass


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    source = path.read_text(encoding="utf-8")
    if new in source:
        print(f"ALREADY_APPLIED: {label}")
        return
    count = source.count(old)
    if count != 1:
        raise PatchError(f"Expected exactly one anchor for {label}; found {count} in {path.relative_to(ROOT)}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")
    print(f"APPLIED: {label}")


def _normalize_gdscript_block(block: str) -> str:
    normalized: list[str] = []
    for line in block.splitlines():
        prefix = len(line) - len(line.lstrip(" "))
        tabs, remainder = divmod(prefix, 4)
        normalized.append(("\t" * tabs) + (" " * remainder) + line[prefix:])
    return "\n".join(normalized) + ("\n" if block.endswith("\n") else "")


def insert_before(path: Path, anchor: str, block: str, label: str) -> None:
    source = path.read_text(encoding="utf-8")
    block = _normalize_gdscript_block(block)
    if block.strip() in source:
        print(f"ALREADY_APPLIED: {label}")
        return
    count = source.count(anchor)
    if count != 1:
        raise PatchError(f"Expected exactly one insertion anchor for {label}; found {count}")
    path.write_text(source.replace(anchor, block + anchor, 1), encoding="utf-8")
    print(f"APPLIED: {label}")


def write_villager_script() -> None:
    path = ROOT / "scripts/world/verdant_village_npc.gd"
    if path.exists() and path.read_text(encoding="utf-8") == VILLAGER_SCRIPT:
        print("ALREADY_APPLIED: village NPC model script")
        return
    path.write_text(VILLAGER_SCRIPT, encoding="utf-8")
    print("APPLIED: village NPC model script")


def patch_world() -> None:
    path = ROOT / "scripts/world/verdant_reach.gd"
    if not path.is_file():
        raise PatchError("Verdant Reach world script is missing")
    replace_once(path, WORLD_VARS_OLD, WORLD_VARS_NEW, "hamlet and dungeon runtime state")
    replace_once(path, WORLD_READY_OLD, WORLD_READY_NEW, "vault construction and restore order")
    replace_once(path, WORLD_TREE_OLD, WORLD_TREE_NEW, "clear hamlet footprint and approach path")
    replace_once(path, WORLD_ROCK_OLD, WORLD_ROCK_NEW, "clear the hamlet building footprint")
    insert_before(path, "func _spawn_player() -> void:\n", WORLD_INSERT_BEFORE_PLAYER, "hamlet and root vault world builders")
    replace_once(path, WORLD_QUEST_LOAD_OLD, WORLD_QUEST_LOAD_NEW, "persistent root vault quest state")
    replace_once(path, WORLD_NPC_OLD, WORLD_NPC_NEW, "villager nameplate localization")
    replace_once(path, WORLD_CHEST_OLD, WORLD_CHEST_NEW, "root vault relic chest")
    replace_once(path, WORLD_OBJECTIVE_OLD, WORLD_OBJECTIVE_NEW, "root vault quest HUD objective")
    replace_once(path, WORLD_INTERACTION_OLD, WORLD_INTERACTION_NEW, "hamlet and dungeon interaction routing")
    replace_once(path, WORLD_CHEST_INTERACT_OLD, WORLD_CHEST_INTERACT_NEW, "relic chest quest progression")
    replace_once(path, WORLD_SAVE_OLD, WORLD_SAVE_NEW, "persist root vault quest and dungeon location")


def patch_locale() -> None:
    path = ROOT / "scripts/systems/game_locale.gd"
    replace_once(path, LOCALE_AR_OLD, LOCALE_AR_NEW, "Arabic hamlet and vault localization")
    replace_once(path, LOCALE_EN_OLD, LOCALE_EN_NEW, "English hamlet and vault localization")


def patch_smoke_test() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    if "VERDANT_HAMLET_DUNGEON_SMOKE_OK" in source:
        print("ALREADY_APPLIED: hamlet and dungeon Godot smoke test")
        return
    source = source.replace("if resource_nodes.size() < 5 or treasure_chests.size() != 2:", "if resource_nodes.size() < 5 or treasure_chests.size() != 3:", 1)
    marker = '''\tprint("VERDANT_QUEST_SMOKE_OK: Aerin NPC, nearest-target interaction, herb gathering, one-time treasure, three-herb turn-in, XP/material reward and persistent quest/chest/resource state.")
'''
    if source.count(marker) != 1:
        raise PatchError("Could not find the Verdant quest smoke-test insertion point")
    block = marker + r'''\tvar elder := instance.get_node_or_null("ElderNara") as VerdantVillageNPC
\tvar smith := instance.get_node_or_null("SmithBram") as VerdantVillageNPC
\tvar hamlet_house := instance.get_node_or_null("HamletHouse_01")
\tvar vault_entrance := instance.get_node_or_null("RootVaultEntrance") as Node3D
\tvar vault_exit := instance.get_node_or_null("RootVaultExit") as Node3D
\tvar vault_chest := instance.get_node_or_null("RootVaultRelicChest") as VerdantTreasureChest
\tif elder == null or smith == null or hamlet_house == null or vault_entrance == null or vault_exit == null or vault_chest == null:
\t\tpush_error("Verdant Hamlet is missing a villager, a walkable hut, a vault portal or the relic chest.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif not elder.is_in_group("world_interactables") or not vault_entrance.is_in_group("world_interactables") or not vault_exit.is_in_group("world_interactables"):
\t\tpush_error("Village NPCs and both root-vault portals must participate in proximity interaction.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar smith_shards_before: int = int(player.progression.inventory.get("rift_shard", 0))
\tplayer.global_position = smith.global_position
\tinstance.call("_handle_interaction")
\tif not bool(instance.get("smith_supply_claimed")) or int(player.progression.inventory.get("rift_shard", 0)) != smith_shards_before + 2:
\t\tpush_error("Bram's welcome supplies were not awarded as a one-time interaction.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = elder.global_position
\tinstance.call("_handle_interaction")
\tif str(instance.get("root_dungeon_quest_state")) != "active":
\t\tpush_error("Nara did not start the Root Sigil quest.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar root_xp_before: int = player.progression.total_experience
\tplayer.global_position = vault_entrance.global_position
\tinstance.call("_handle_interaction")
\tawait process_frame
\tif not bool(instance.get("in_root_dungeon")) or player.global_position.y > -15.0 or instance.get_tree().get_nodes_in_group("root_dungeon_enemies").size() < 2:
\t\tpush_error("The root-vault entrance did not transport the player into the combat-ready dungeon.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar sigils_before: int = int(player.progression.inventory.get("root_sigil", 0))
\tplayer.global_position = vault_chest.global_position
\tinstance.call("_handle_interaction")
\tif not vault_chest.opened or int(player.progression.inventory.get("root_sigil", 0)) != sigils_before + 1 or str(instance.get("root_dungeon_quest_state")) != "relic_found":
\t\tpush_error("The vault relic chest did not advance the active Root Sigil quest.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = vault_exit.global_position
\tinstance.call("_handle_interaction")
\tif bool(instance.get("in_root_dungeon")) or player.global_position.y < -1.0:
\t\tpush_error("The root-vault exit did not restore the player's saved surface location.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tplayer.global_position = elder.global_position
\tinstance.call("_handle_interaction")
\tif str(instance.get("root_dungeon_quest_state")) != "completed" or int(player.progression.inventory.get("root_sigil", 0)) != sigils_before or player.progression.total_experience < root_xp_before + 162:
\t\tpush_error("Nara did not consume the Root Sigil and award the completed quest reward.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar root_xp_after: int = player.progression.total_experience
\tinstance.call("_handle_interaction")
\tif player.progression.total_experience != root_xp_after:
\t\tpush_error("The completed Root Sigil quest granted its reward more than once.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tinstance.call("_save_progress", false)
\tvar root_quest_save: Dictionary = save_manager.call("load_game")
\tvar root_quest_data: Dictionary = root_quest_save.get("quests", {})
\tif str(root_quest_data.get("root_dungeon_quest", "")) != "completed" or not bool(root_quest_data.get("smith_supply_claimed", false)) or not bool(root_quest_data.get("opened_chests", {}).get("RootVaultRelicChest", false)):
\t\tpush_error("The village quest, smith welcome reward and vault chest state were not persisted.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tprint("VERDANT_HAMLET_DUNGEON_SMOKE_OK: four walkable huts, two unique villagers, one-time smith supplies, proximity-activated vault portal, underground enemies, relic chest, return portal, quest rewards and persistent state.")
'''
    block = block.replace("\\t", "\t")
    path.write_text(source.replace(marker, block, 1), encoding="utf-8")
    print("APPLIED: hamlet and dungeon Godot smoke test")


def patch_root_sigil_inventory() -> None:
    progression_path = ROOT / "scripts/systems/player_progression.gd"
    progression = progression_path.read_text(encoding="utf-8")
    old_keys = 'const ITEM_KEYS: Array[String] = ["rift_shard", "verdant_essence", "forest_herb"]'
    new_keys = 'const ITEM_KEYS: Array[String] = ["rift_shard", "verdant_essence", "forest_herb", "root_sigil"]'
    if new_keys not in progression:
        if old_keys not in progression:
            raise SystemExit("Could not locate the canonical inventory item allow-list.")
        progression = progression.replace(old_keys, new_keys, 1)
        progression_path.write_text(progression, encoding="utf-8")
    print("APPLIED: Root Sigil accepted by player inventory and save/restore")

    hud_path = ROOT / "scripts/ui/mobile_hud.gd"
    hud = hud_path.read_text(encoding="utf-8")
    old_hud = 'inventory_label.text = GameLocale.t("inventory") + "  ◆ " + str(items.get("rift_shard", 0)) + "  ◈ " + str(items.get("verdant_essence", 0)) + "  ✦ " + str(items.get("forest_herb", 0))'
    new_hud = 'inventory_label.text = GameLocale.t("inventory") + "  ◆ " + str(items.get("rift_shard", 0)) + "  ◈ " + str(items.get("verdant_essence", 0)) + "  ✦ " + str(items.get("forest_herb", 0)) + "  ⟡ " + str(items.get("root_sigil", 0))'
    if new_hud not in hud:
        if old_hud not in hud:
            raise SystemExit("Could not locate the mobile inventory summary.")
        hud = hud.replace(old_hud, new_hud, 1)
        hud_path.write_text(hud, encoding="utf-8")
    print("APPLIED: Root Sigil visible in mobile inventory HUD")

    locale_path = ROOT / "scripts/systems/game_locale.gd"
    locale = locale_path.read_text(encoding="utf-8")
    arabic_old = '"rift_shard": "شظية الصدع", "verdant_essence": "جوهر الغابة", "forest_herb": "عشبة الغابة",'
    arabic_new = '"rift_shard": "شظية الصدع", "verdant_essence": "جوهر الغابة", "forest_herb": "عشبة الغابة", "root_sigil": "ختم الجذر",'
    english_old = '"rift_shard": "Rift Shard", "verdant_essence": "Verdant Essence", "forest_herb": "Forest Herb",'
    english_new = '"rift_shard": "Rift Shard", "verdant_essence": "Verdant Essence", "forest_herb": "Forest Herb", "root_sigil": "Root Sigil",'
    if arabic_new not in locale:
        if arabic_old not in locale:
            raise SystemExit("Could not locate Arabic inventory item localization.")
        locale = locale.replace(arabic_old, arabic_new, 1)
    if english_new not in locale:
        if english_old not in locale:
            raise SystemExit("Could not locate English inventory item localization.")
        locale = locale.replace(english_old, english_new, 1)
    locale_path.write_text(locale, encoding="utf-8")
    print("APPLIED: Root Sigil inventory localization")


def main() -> None:
    write_villager_script()
    patch_world()
    patch_locale()
    patch_root_sigil_inventory()
    patch_smoke_test()
    print("VERDANT_HAMLET_DUNGEON_PATCH_OK")


if __name__ == "__main__":
    main()