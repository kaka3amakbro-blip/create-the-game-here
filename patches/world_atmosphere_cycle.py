#!/usr/bin/env python3
"""Add a persisted, mobile-conscious day/night and forest weather atmosphere system."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, name: str) -> str:
    if new in source:
        return source
    if old not in source:
        raise SystemExit(f"Missing expected section for {name}; refusing a partial patch.")
    return source.replace(old, new, 1)


def create_atmosphere_system() -> None:
    path = ROOT / "scripts/systems/world_atmosphere.gd"
    path.write_text(r'''class_name WorldAtmosphere
extends Node

signal time_changed(hour: float, period: String)
signal weather_changed(weather_id: String)

const DAY_LENGTH_SECONDS: float = 720.0
const WEATHER_TYPES: Array[String] = ["clear", "mist", "rain", "storm"]

var current_hour: float = 9.25
var weather_id: String = "clear"
var world_environment: Environment
var sun_light: DirectionalLight3D
var follow_target: Node3D
var rain_particles: GPUParticles3D
var random := RandomNumberGenerator.new()
var weather_clock: float = 0.0
var next_weather_change: float = 125.0
var sync_clock: float = 0.0
var lightning_clock: float = 0.0
var lightning_flash_time: float = 0.0
var base_sun_energy: float = 1.05
var base_ambient_energy: float = 0.72

func configure(environment: Environment, sun: DirectionalLight3D, target: Node3D) -> void:
	world_environment = environment
	sun_light = sun
	follow_target = target
	random.randomize()
	if is_instance_valid(sun_light):
		base_sun_energy = sun_light.light_energy
	if world_environment != null:
		base_ambient_energy = world_environment.ambient_light_energy
	_build_weather_particles()
	_apply_atmosphere()

func _build_weather_particles() -> void:
	rain_particles = GPUParticles3D.new()
	rain_particles.name = "ForestRainParticles"
	rain_particles.amount = 190
	rain_particles.lifetime = 1.3
	rain_particles.preprocess = 1.0
	rain_particles.explosiveness = 0.0
	rain_particles.emitting = false
	var process_material := ParticleProcessMaterial.new()
	process_material.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process_material.emission_box_extents = Vector3(26.0, 1.0, 26.0)
	process_material.direction = Vector3(0.0, -1.0, 0.0)
	process_material.spread = 4.0
	process_material.gravity = Vector3(0.0, -18.0, 0.0)
	process_material.initial_velocity_min = 14.0
	process_material.initial_velocity_max = 19.0
	process_material.scale_min = 0.8
	process_material.scale_max = 1.25
	rain_particles.process_material = process_material
	var rain_streak := BoxMesh.new()
	rain_streak.size = Vector3(0.018, 0.62, 0.018)
	var rain_material := StandardMaterial3D.new()
	rain_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rain_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rain_material.albedo_color = Color(0.54, 0.76, 0.92, 0.62)
	rain_streak.material = rain_material
	rain_particles.draw_pass_1 = rain_streak
	rain_particles.visibility_aabb = AABB(Vector3(-28.0, -8.0, -28.0), Vector3(56.0, 25.0, 56.0))
	add_child(rain_particles)

func _process(delta: float) -> void:
	current_hour = fposmod(current_hour + delta * 24.0 / DAY_LENGTH_SECONDS, 24.0)
	if is_instance_valid(follow_target) and rain_particles != null:
		rain_particles.global_position = follow_target.global_position + Vector3(0.0, 9.0, 0.0)
	weather_clock += delta
	if weather_clock >= next_weather_change:
		weather_clock = 0.0
		next_weather_change = random.randf_range(95.0, 165.0)
		_roll_weather()
	if weather_id == "storm":
		lightning_clock += delta
		if lightning_flash_time > 0.0:
			lightning_flash_time = maxf(0.0, lightning_flash_time - delta)
		elif lightning_clock >= random.randf_range(8.0, 15.0):
			lightning_clock = 0.0
			lightning_flash_time = 0.12
	if sun_light != null and lightning_flash_time > 0.0:
		sun_light.light_energy = 4.8
	sync_clock += delta
	if sync_clock >= 0.4:
		sync_clock = 0.0
		_apply_day_night()

func set_time_of_day(hour: float) -> void:
	current_hour = fposmod(hour, 24.0)
	_apply_day_night()
	time_changed.emit(current_hour, get_period())

func set_weather(next_weather: String) -> void:
	if not WEATHER_TYPES.has(next_weather):
		return
	weather_id = next_weather
	_apply_weather()
	weather_changed.emit(weather_id)

func _roll_weather() -> void:
	var roll := random.randf()
	if roll < 0.48:
		set_weather("clear")
	elif roll < 0.70:
		set_weather("mist")
	elif roll < 0.93:
		set_weather("rain")
	else:
		set_weather("storm")

func get_period() -> String:
	if current_hour >= 5.0 and current_hour < 8.0:
		return "dawn"
	if current_hour >= 8.0 and current_hour < 12.0:
		return "morning"
	if current_hour >= 12.0 and current_hour < 17.0:
		return "afternoon"
	if current_hour >= 17.0 and current_hour < 20.0:
		return "sunset"
	return "night"

func get_state() -> Dictionary:
	return {"hour": current_hour, "weather": weather_id}

func restore_state(data: Dictionary) -> void:
	set_time_of_day(float(data.get("hour", 9.25)))
	var saved_weather := str(data.get("weather", "clear"))
	set_weather(saved_weather if WEATHER_TYPES.has(saved_weather) else "clear")

func _apply_atmosphere() -> void:
	_apply_day_night()
	_apply_weather()

func _apply_day_night() -> void:
	if world_environment == null or sun_light == null:
		return
	var daylight := clampf(sin((current_hour - 6.0) / 12.0 * PI), 0.0, 1.0)
	var night_top := Color(0.012, 0.025, 0.075)
	var day_top := Color(0.045, 0.13, 0.18)
	var night_horizon := Color(0.075, 0.11, 0.19)
	var day_horizon := Color(0.31, 0.43, 0.36)
	var sky := world_environment.sky
	if sky != null and sky.sky_material is ProceduralSkyMaterial:
		var sky_material := sky.sky_material as ProceduralSkyMaterial
		sky_material.sky_top_color = night_top.lerp(day_top, daylight)
		sky_material.sky_horizon_color = night_horizon.lerp(day_horizon, daylight)
		sky_material.ground_bottom_color = Color(0.018, 0.027, 0.035).lerp(Color(0.07, 0.13, 0.095), daylight)
		sky_material.ground_horizon_color = Color(0.07, 0.095, 0.13).lerp(Color(0.27, 0.33, 0.22), daylight)
	sun_light.rotation_degrees = Vector3(12.0 - 70.0 * daylight, sin(current_hour / 24.0 * TAU) * 155.0 - 28.0, 0.0)
	var weather_dimming := 0.72 if weather_id == "rain" else (0.56 if weather_id == "storm" else 1.0)
	sun_light.light_energy = lerpf(0.055, base_sun_energy, daylight) * weather_dimming
	sun_light.light_color = Color(0.39, 0.48, 0.76).lerp(Color(1.0, 0.91, 0.75), daylight)
	world_environment.ambient_light_energy = lerpf(0.13, base_ambient_energy, daylight) * weather_dimming
	world_environment.ambient_light_color = Color(0.22, 0.29, 0.46).lerp(Color(0.42, 0.52, 0.42), daylight)
	time_changed.emit(current_hour, get_period())

func _apply_weather() -> void:
	if world_environment == null:
		return
	var wet := weather_id == "rain" or weather_id == "storm"
	if rain_particles != null:
		rain_particles.emitting = wet
		rain_particles.amount = 320 if weather_id == "storm" else 190
		world_environment.fog_enabled = weather_id != "clear"
		match weather_id:
			"mist":
				world_environment.fog_density = 0.012
				world_environment.fog_light_color = Color(0.50, 0.61, 0.64)
			"rain":
				world_environment.fog_density = 0.006
				world_environment.fog_light_color = Color(0.38, 0.48, 0.57)
			"storm":
				world_environment.fog_density = 0.009
				world_environment.fog_light_color = Color(0.26, 0.34, 0.47)
			_:
				world_environment.fog_density = 0.0
	_apply_day_night()

''', encoding="utf-8")
    print("WORLD_ATMOSPHERE_DAY_NIGHT_WEATHER_SYSTEM_CREATED")


def patch_world() -> None:
    path = ROOT / "scripts/world/verdant_reach.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "var save_timer: Timer\n", "var save_timer: Timer\nvar game_environment: Environment\nvar sun_light: DirectionalLight3D\nvar world_atmosphere: WorldAtmosphere\n", "world atmosphere references")
    source = replace_once(source, "\t_spawn_player()\n\t_spawn_training_enemy()\n", "\t_spawn_player()\n\t_spawn_atmosphere(saved.get(\"atmosphere\", {}))\n\t_spawn_training_enemy()\n", "world atmosphere setup order")
    source = replace_once(source, "\tworld_environment.environment = environment\n\tadd_child(world_environment)\n", "\tgame_environment = environment\n\tworld_environment.environment = environment\n\tadd_child(world_environment)\n", "store shared environment reference")
    source = replace_once(source, "\tsun.shadow_enabled = true\n\tsun.directional_shadow_max_distance = 48.0\n\tadd_child(sun)\n", "\tsun.shadow_enabled = true\n\tsun.directional_shadow_max_distance = 48.0\n\tsun_light = sun\n\tadd_child(sun)\n", "store directional sunlight reference")
    source = replace_once(source, "func _spawn_training_enemy() -> void:\n", '''func _spawn_atmosphere(saved_state: Dictionary = {}) -> void:
\tworld_atmosphere = WorldAtmosphere.new()
\tworld_atmosphere.name = "WorldAtmosphere"
\tadd_child(world_atmosphere)
\tworld_atmosphere.configure(game_environment, sun_light, player)
\tif not saved_state.is_empty():
\t\tworld_atmosphere.restore_state(saved_state)

func _spawn_training_enemy() -> void:
''', "attach world atmosphere after player creation")
    source = replace_once(source, "\tplayer.progression.to_save_data()\n\t)\n", "\tplayer.progression.to_save_data(), world_atmosphere.get_state() if world_atmosphere != null else {}\n\t)\n", "persist atmosphere state")
    source = replace_once(source, "\thud.attribute_upgrade_requested.connect(_on_attribute_upgrade_requested)\n", "\thud.attribute_upgrade_requested.connect(_on_attribute_upgrade_requested)\n\tif world_atmosphere != null:\n\t\tworld_atmosphere.time_changed.connect(_on_atmosphere_time_changed)\n\t\tworld_atmosphere.weather_changed.connect(_on_atmosphere_weather_changed)\n\t\thud.update_atmosphere(world_atmosphere.current_hour, world_atmosphere.get_period(), world_atmosphere.weather_id)\n", "connect atmospheric display updates")
    source = replace_once(source, "func _on_player_health_changed(current: float, maximum: float) -> void:\n", '''func _on_atmosphere_time_changed(hour: float, period: String) -> void:
\tif is_instance_valid(hud) and world_atmosphere != null:
\t\thud.update_atmosphere(hour, period, world_atmosphere.weather_id)

func _on_atmosphere_weather_changed(weather_id: String) -> void:
\tif is_instance_valid(hud) and world_atmosphere != null:
\t\thud.update_atmosphere(world_atmosphere.current_hour, world_atmosphere.get_period(), weather_id)

func _on_player_health_changed(current: float, maximum: float) -> void:
''', "route atmosphere updates to HUD")
    path.write_text(source, encoding="utf-8")
    print("VERDANT_REACH_WORLD_CLOCK_WEATHER_AND_SAVE_INTEGRATION_APPLIED")


def patch_save_manager() -> None:
    path = ROOT / "scripts/systems/save_manager.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "progression_data: Dictionary = {}) -> bool:", "progression_data: Dictionary = {}, atmosphere_data: Dictionary = {}) -> bool:", "atmosphere save parameter")
    source = replace_once(source, 'data.set_value("progression", "data", progression_data.duplicate(true))\n', 'data.set_value("progression", "data", progression_data.duplicate(true))\n\tdata.set_value("world", "atmosphere", atmosphere_data.duplicate(true))\n', "save world clock and weather")
    source = replace_once(source, 'data.set_value("meta", "save_version", 3)', 'data.set_value("meta", "save_version", 4)', "save version 4 atmosphere migration")
    source = replace_once(source, '"progression": data.get_value("progression", "data", {}),\n', '"progression": data.get_value("progression", "data", {}),\n\t\t"atmosphere": data.get_value("world", "atmosphere", {}),\n', "load world atmosphere")
    path.write_text(source, encoding="utf-8")
    print("SAVE_VERSION_4_WORLD_ATMOSPHERE_PERSISTENCE_APPLIED")


def patch_hud() -> None:
    path = ROOT / "scripts/ui/mobile_hud.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, "var attribute_buttons: Dictionary = {}\n", "var attribute_buttons: Dictionary = {}\nvar atmosphere_label: Label\n", "HUD atmosphere label state")
    source = replace_once(source, '''\troot.add_child(objective_label)

\tvar enemy_bar := ProgressBar.new()
''', '''\troot.add_child(objective_label)

\tatmosphere_label = Label.new()
\tatmosphere_label.name = "AtmosphereLabel"
\tatmosphere_label.anchor_left = 0.5
\tatmosphere_label.anchor_top = 0.0
\tatmosphere_label.anchor_right = 0.5
\tatmosphere_label.anchor_bottom = 0.0
\tatmosphere_label.offset_left = -155
\tatmosphere_label.offset_top = 18
\tatmosphere_label.offset_right = 155
\tatmosphere_label.offset_bottom = 46
\tatmosphere_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
\tatmosphere_label.add_theme_font_size_override("font_size", 12)
\tatmosphere_label.add_theme_color_override("font_color", Color(0.81, 0.91, 0.94, 0.92))
\troot.add_child(atmosphere_label)

\tvar enemy_bar := ProgressBar.new()
''', "HUD world time and weather label")
    source = replace_once(source, "func update_inventory(items: Dictionary) -> void:\n", '''func update_atmosphere(hour: float, period: String, weather_id: String) -> void:
\tif atmosphere_label == null:
\t\treturn
\tvar whole_hour := int(floor(hour))
\tvar minute := int(floor((hour - float(whole_hour)) * 60.0))
\tvar clock_text := "%02d:%02d" % [whole_hour, minute]
\tatmosphere_label.text = clock_text + "  ·  " + GameLocale.t("time_" + period) + "  ·  " + GameLocale.t("weather_" + weather_id)

func update_inventory(items: Dictionary) -> void:
''', "HUD atmosphere refresh method")
    path.write_text(source, encoding="utf-8")
    print("HUD_CLOCK_AND_WEATHER_READOUT_APPLIED")


def patch_locale() -> None:
    path = ROOT / "scripts/systems/game_locale.gd"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, '"level": "مستوى", "skill_points":', '"time_dawn": "الفجر", "time_morning": "الصباح", "time_afternoon": "بعد الظهر", "time_sunset": "الغروب", "time_night": "الليل", "weather_clear": "صافٍ", "weather_mist": "ضباب", "weather_rain": "مطر", "weather_storm": "عاصفة",\n\t\t"level": "مستوى", "skill_points":', "Arabic time and weather labels")
    source = replace_once(source, '"level": "Level", "skill_points":', '"time_dawn": "Dawn", "time_morning": "Morning", "time_afternoon": "Afternoon", "time_sunset": "Sunset", "time_night": "Night", "weather_clear": "Clear", "weather_mist": "Mist", "weather_rain": "Rain", "weather_storm": "Storm",\n\t\t"level": "Level", "skill_points":', "English time and weather labels")
    path.write_text(source, encoding="utf-8")
    print("ARABIC_AND_ENGLISH_ATMOSPHERE_LABELS_APPLIED")


def patch_legacy_test() -> None:
    path = ROOT / "tests/test_project_structure.py"
    source = path.read_text(encoding="utf-8")
    source = replace_once(source, 'self.assertIn(\'save_version", 3\', save_manager)', 'self.assertIn(\'save_version", 4\', save_manager)', "save version 4 test expectation")
    source = replace_once(source, 'self.assertIn(\'progression_data.duplicate(true)\', save_manager)', 'self.assertIn(\'atmosphere_data.duplicate(true)\', save_manager)', "persist atmosphere test expectation")
    path.write_text(source, encoding="utf-8")
    print("LEGACY_SAVE_TESTS_UPDATED_TO_VERSION_4")


def patch_smoke_test() -> None:
    path = ROOT / "tests/godot_smoke.gd"
    source = path.read_text(encoding="utf-8")
    if "ATMOSPHERE_SMOKE_OK" in source:
        print("WORLD_ATMOSPHERE_SMOKE_ALREADY_APPLIED")
        return
    anchor = '''\tprint("PROGRESSION_SMOKE_OK: XP, level-ups, points, six skill branches, attribute upgrades, loot inventory, save/restore and mobile progression UI.")
'''
    if anchor not in source:
        raise SystemExit("Could not find progression smoke completion marker.")
    block = anchor + '''\tvar atmosphere := instance.get_node_or_null("WorldAtmosphere") as WorldAtmosphere
\tif atmosphere == null or atmosphere.rain_particles == null:
\t\tpush_error("Verdant Reach did not initialize its world atmosphere and weather particle system.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tatmosphere.set_time_of_day(12.0)
\tif not is_equal_approx(atmosphere.current_hour, 12.0) or atmosphere.get_period() != "afternoon":
\t\tpush_error("The world clock did not move to the expected afternoon period.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tatmosphere.set_weather("rain")
\tif not atmosphere.rain_particles.emitting or not atmosphere.world_environment.fog_enabled:
\t\tpush_error("Rain did not enable the lightweight particle and mist effects.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tatmosphere.set_weather("storm")
\tif atmosphere.rain_particles.amount < 250 or atmosphere.weather_id != "storm":
\t\tpush_error("The storm state did not enable the stronger rain effect.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar atmosphere_snapshot: Dictionary = atmosphere.get_state()
\tatmosphere.set_weather("clear")
\tatmosphere.restore_state(atmosphere_snapshot)
\tif atmosphere.weather_id != "storm" or not atmosphere.rain_particles.emitting or not is_equal_approx(atmosphere.current_hour, 12.0):
\t\tpush_error("Saved world time and weather did not restore correctly.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tif hud.get_node_or_null("HUDRoot/AtmosphereLabel") == null:
\t\tpush_error("The HUD is missing its local time and weather readout.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\thud.update_atmosphere(atmosphere.current_hour, atmosphere.get_period(), atmosphere.weather_id)
\tprint("ATMOSPHERE_SMOKE_OK: day/night clock, dawn-to-night periods, mist, rain, storm, HUD readout and save/restore.")
'''
    source = source.replace(anchor, block, 1)
    path.write_text(source, encoding="utf-8")
    print("WORLD_ATMOSPHERE_GODOT_SMOKE_APPLIED")


def main() -> None:
    required = [
        ROOT / "scripts/world/verdant_reach.gd",
        ROOT / "scripts/systems/save_manager.gd",
        ROOT / "scripts/ui/mobile_hud.gd",
        ROOT / "scripts/systems/game_locale.gd",
        ROOT / "tests/godot_smoke.gd",
        ROOT / "tests/test_project_structure.py",
    ]
    if not all(path.is_file() for path in required):
        raise SystemExit("A required atmosphere integration file is missing.")
    create_atmosphere_system()
    patch_world()
    patch_save_manager()
    patch_hud()
    patch_locale()
    patch_legacy_test()
    patch_smoke_test()


if __name__ == "__main__":
    main()
