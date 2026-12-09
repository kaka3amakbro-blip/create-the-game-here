"""Harden Frostveil's generated boss script and avoid a global-class parse dependency."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

GLACIAL_SENTINEL = '''class_name GlacialSentinel
extends TrainingEnemy

func _ready() -> void:
	max_health = 540.0
	move_speed = 2.15
	super._ready()

func _build_character() -> void:
	super._build_character()
	var deep_ice := StandardMaterial3D.new()
	deep_ice.albedo_color = Color(0.045, 0.13, 0.23)
	deep_ice.metallic = 0.64
	deep_ice.roughness = 0.28
	var silver_ice := StandardMaterial3D.new()
	silver_ice.albedo_color = Color(0.48, 0.76, 0.88)
	silver_ice.metallic = 0.72
	silver_ice.roughness = 0.24
	var crystal_glow := StandardMaterial3D.new()
	crystal_glow.albedo_color = Color(0.52, 0.91, 1.0)
	crystal_glow.emission_enabled = true
	crystal_glow.emission = Color(0.12, 0.68, 1.0)
	crystal_glow.emission_energy_multiplier = 3.0
	for child in get_children():
		var part := child as MeshInstance3D
		if part == null or part == weakpoint_core or part == attack_telegraph:
			continue
		part.material_override = deep_ice
	if visual_head != null:
		visual_head.material_override = crystal_glow
	if weakpoint_material != null:
		weakpoint_material.albedo_color = Color(0.37, 0.80, 1.0)
		weakpoint_material.emission = Color(0.10, 0.70, 1.0)
		weakpoint_material.emission_energy_multiplier = 1.8
	for side in [-1.0, 1.0]:
		var crown_fin := MeshInstance3D.new()
		crown_fin.name = "GlacialCrownFin_%s" % str(side)
		var fin_mesh := CylinderMesh.new()
		fin_mesh.top_radius = 0.015
		fin_mesh.bottom_radius = 0.15
		fin_mesh.height = 1.0
		fin_mesh.radial_segments = 6
		crown_fin.mesh = fin_mesh
		crown_fin.position = Vector3(side * 0.38, 2.22, 0.03)
		crown_fin.rotation.z = side * -0.40
		crown_fin.material_override = silver_ice
		add_child(crown_fin)
	var chest_frame := MeshInstance3D.new()
	chest_frame.name = "GlacialCoreFrame"
	var frame_mesh := BoxMesh.new()
	frame_mesh.size = Vector3(0.78, 0.92, 0.16)
	chest_frame.mesh = frame_mesh
	chest_frame.position = Vector3(0.0, 1.20, -0.42)
	chest_frame.material_override = silver_ice
	add_child(chest_frame)
	var core_shard := MeshInstance3D.new()
	core_shard.name = "GlacialHeartCrystal"
	var core_mesh := PrismMesh.new()
	core_mesh.size = Vector3(0.34, 0.62, 0.20)
	core_shard.mesh = core_mesh
	core_shard.position = Vector3(0.0, 1.22, -0.53)
	core_shard.material_override = crystal_glow
	add_child(core_shard)

func _choose_attack_pattern(distance: float) -> String:
	if boss_phase == 1:
		return "ice_lance" if distance > 4.5 else "frost_wave"
	if boss_phase == 2:
		return "frost_wave" if distance <= 3.8 and attack_sequence % 2 == 0 else "ice_lance"
	return "glacial_burst" if attack_sequence % 2 == 0 else "ice_lance"

func _begin_boss_attack(pattern: String) -> void:
	current_attack = pattern
	var warning_color: Color = Color(0.25, 0.78, 1.0)
	var windup: float = 0.86
	var radius: float = 4.45
	var damage: float = 15.0
	if pattern == "ice_lance":
		windup = 0.90 if boss_phase == 1 else 0.72
		radius = 9.5
		damage = 17.0 + float(boss_phase - 1) * 3.0
		warning_color = Color(0.30, 0.83, 1.0)
		var lane := BoxMesh.new()
		lane.size = Vector3(1.9, 0.075, 9.4)
		attack_telegraph.mesh = lane
		attack_telegraph.position = Vector3(0.0, 0.075, -4.7)
		attack_telegraph.rotation = Vector3.ZERO
	elif pattern == "frost_wave":
		windup = 0.82 if boss_phase == 1 else 0.64
		radius = 4.45
		damage = 15.0 + float(boss_phase - 1) * 2.8
		warning_color = Color(0.20, 0.94, 1.0)
		var wave := TorusMesh.new()
		wave.inner_radius = 0.72
		wave.outer_radius = 0.90
		wave.rings = 8
		wave.ring_segments = 32
		attack_telegraph.mesh = wave
		attack_telegraph.position = Vector3(0.0, 0.075, 0.0)
		attack_telegraph.rotation = Vector3.ZERO
	else:
		current_attack = "glacial_burst"
		windup = 1.08
		radius = 6.4
		damage = 24.0
		warning_color = Color(0.80, 0.96, 1.0)
		var burst := TorusMesh.new()
		burst.inner_radius = 0.72
		burst.outer_radius = 0.92
		burst.rings = 8
		burst.ring_segments = 32
		attack_telegraph.mesh = burst
		attack_telegraph.position = Vector3(0.0, 0.075, 0.0)
		attack_telegraph.rotation = Vector3.ZERO
	current_attack_radius = radius
	current_attack_damage = damage
	attack_windup = windup
	attack_telegraph.scale = Vector3.ONE * (radius / 1.6)
	attack_telegraph.visible = true
	var warning := attack_telegraph.material_override as StandardMaterial3D
	if warning != null:
		warning.albedo_color = warning_color
		warning.emission = warning_color
		warning.emission_energy_multiplier = 3.0
	if weakpoint_material != null:
		weakpoint_material.emission_energy_multiplier = 0.22

func _resolve_boss_attack() -> void:
	attack_telegraph.visible = false
	var hit := false
	if is_instance_valid(target):
		var offset: Vector3 = target.global_position - global_position
		var distance: float = offset.length()
		var is_in_attack: bool = distance <= current_attack_radius
		if current_attack == "ice_lance":
			var horizontal: Vector3 = offset
			horizontal.y = 0.0
			var forward: Vector3 = Vector3(sin(rotation.y), 0.0, cos(rotation.y))
			is_in_attack = horizontal.length() <= 9.5 and horizontal.length() > 0.1
			is_in_attack = is_in_attack and forward.dot(horizontal.normalized()) >= 0.58
		if is_in_attack and target.has_method("receive_damage"):
			target.call("receive_damage", current_attack_damage, global_position)
			hit = true
	attack_cooldown = 1.62 if boss_phase == 1 else (1.30 if boss_phase == 2 else 1.05)
	boss_exposure_timer = 1.45 if not hit else 1.0
	attack_sequence += 1
	current_attack = ""
	_refresh_weakpoint_visual()

func _refresh_weakpoint_visual() -> void:
	if weakpoint_material == null:
		return
	if boss_exposure_timer > 0.0:
		weakpoint_material.albedo_color = Color(0.88, 0.99, 1.0)
		weakpoint_material.emission = Color(0.42, 0.94, 1.0)
		weakpoint_material.emission_energy_multiplier = 4.1
	elif boss_phase == 3:
		weakpoint_material.albedo_color = Color(0.72, 0.83, 1.0)
		weakpoint_material.emission = Color(0.36, 0.60, 1.0)
		weakpoint_material.emission_energy_multiplier = 3.1
	elif boss_phase == 2:
		weakpoint_material.albedo_color = Color(0.40, 0.84, 1.0)
		weakpoint_material.emission = Color(0.15, 0.73, 1.0)
		weakpoint_material.emission_energy_multiplier = 2.2
	else:
		weakpoint_material.albedo_color = Color(0.32, 0.68, 0.90)
		weakpoint_material.emission = Color(0.10, 0.58, 0.95)
		weakpoint_material.emission_energy_multiplier = 1.5

func receive_damage(amount: float) -> void:
	if health <= 0.0 or amount <= 0.0:
		return
	var vulnerability_multiplier: float = 1.65 if boss_exposure_timer > 0.0 else 1.0
	var applied_damage: float = amount * vulnerability_multiplier
	RiftCombatFX.spawn_impact(get_parent(), global_position + Vector3(0.0, 1.1, 0.0), Color(0.30, 0.82, 1.0), clampf(applied_damage / 24.0, 0.65, 1.8))
	health = maxf(0.0, health - applied_damage)
	if amount >= 25.0:
		stagger_time = 0.48
		_cancel_boss_attack()
	health_changed.emit(health, max_health)
	_update_boss_phase()
	if health <= 0.0:
		RiftCombatFX.spawn_defeat(get_parent(), global_position + Vector3(0.0, 1.0, 0.0), Color(0.32, 0.86, 1.0))
		attack_telegraph.visible = false
		defeated.emit()
		queue_free()
'''


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    (ROOT / "scripts/world/glacial_sentinel.gd").write_text(GLACIAL_SENTINEL, encoding="utf-8")

    region_path = ROOT / "scripts/world/frostveil_region.gd"
    region = region_path.read_text(encoding="utf-8")
    region = replace_once(region, "var boss: GlacialSentinel", "var boss: TrainingEnemy", "Frostveil boss type")
    region = replace_once(
        region,
        "\tboss = GlacialSentinel.new()",
        '\tvar boss_script: Script = load("res://scripts/world/glacial_sentinel.gd") as Script\n'
        '\tif boss_script == null:\n'
        '\t\tpush_error("Frostveil could not load the Glacial Sentinel script.")\n'
        '\t\treturn\n'
        '\tboss = boss_script.new() as TrainingEnemy\n'
        '\tif boss == null:\n'
        '\t\tpush_error("Frostveil Glacial Sentinel did not inherit TrainingEnemy.")\n'
        '\t\treturn',
        "dynamic Glacial Sentinel construction",
    )
    region = replace_once(region, "\\ttree.cast_shadow = false\\n", "", "invalid Node3D shadow assignment")
    region_path.write_text(region, encoding="utf-8")

    test_path = ROOT / "tests/test_frostveil_region.py"
    test_source = test_path.read_text(encoding="utf-8")
    test_source = replace_once(
        test_source,
        '"GlacialSentinel.new()"',
        '"load(\\\"res://scripts/world/glacial_sentinel.gd\\\")"',
        "Frostveil dynamic boss script assertion",
    )
    test_source += '''

class FrostveilBossTypingRegressionTests(unittest.TestCase):
    def test_glacial_boss_uses_existing_training_enemy_contract(self):
        boss = (ROOT / "scripts/world/glacial_sentinel.gd").read_text(encoding="utf-8")
        region = (ROOT / "scripts/world/frostveil_region.gd").read_text(encoding="utf-8")
        self.assertIn("extends TrainingEnemy", boss)
        self.assertIn("var boss: TrainingEnemy", region)
        self.assertIn("boss_script.new() as TrainingEnemy", region)
        self.assertNotIn("body_visual", boss)
        self.assertNotIn("eye_material", boss)
        for attack in ("ice_lance", "frost_wave", "glacial_burst"):
            self.assertIn(attack, boss)
'''
    test_path.write_text(test_source, encoding="utf-8")
    print("FROSTVEIL_GDSCRIPT_AND_GLOBAL_CLASS_DEPENDENCY_FIXED")


if __name__ == "__main__":
    main()
