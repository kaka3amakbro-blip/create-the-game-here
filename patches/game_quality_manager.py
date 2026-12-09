#!/usr/bin/env python3
"""Add persistent mobile quality presets, FPS cap and a live frame-time overlay."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "project.godot"
LOCALE = ROOT / "scripts/systems/game_locale.gd"
MENU = ROOT / "scripts/ui/main_menu.gd"
WORLD = ROOT / "scripts/world/verdant_reach.gd"
MANAGER = ROOT / "scripts/systems/game_quality_manager.gd"

MANAGER_SOURCE = '''extends Node

const SETTINGS_PATH: String = "user://echoes_of_the_rift_quality.cfg"
const PRESETS: Dictionary = {
	"performance": {"scale": 0.67, "particle_scale": 0.55, "directional_shadows": false},
	"balanced": {"scale": 0.78, "particle_scale": 0.78, "directional_shadows": true},
	"high": {"scale": 1.0, "particle_scale": 1.0, "directional_shadows": true}
}

var active_preset: String = "balanced"
var target_fps: int = 60
var diagnostics_enabled: bool = false
var _frame_samples: Array[float] = []
var _diagnostic_accumulator: float = 0.0
var _diagnostic_layer: CanvasLayer
var _diagnostic_panel: PanelContainer
var _diagnostic_label: Label


func _ready() -> void:
	_load_preferences()
	apply_preset(active_preset, false)
	Engine.max_fps = target_fps
	get_tree().node_added.connect(_on_runtime_node_added)
	call_deferred("_apply_to_current_scene")
	_update_diagnostic_overlay()


func _process(delta: float) -> void:
	if not diagnostics_enabled:
		return
	if delta > 0.0:
		_frame_samples.append(delta)
		if _frame_samples.size() > 120:
			_frame_samples.pop_front()
	_diagnostic_accumulator += delta
	if _diagnostic_accumulator >= 0.4:
		_diagnostic_accumulator = 0.0
		_update_diagnostic_text()


func _load_preferences() -> void:
	var config := ConfigFile.new()
	if config.load(SETTINGS_PATH) != OK:
		return
	var stored_preset := str(config.get_value("graphics", "preset", "balanced"))
	active_preset = stored_preset if PRESETS.has(stored_preset) else "balanced"
	target_fps = 30 if int(config.get_value("graphics", "target_fps", 60)) == 30 else 60
	diagnostics_enabled = bool(config.get_value("diagnostics", "frame_time_overlay", false))


func _save_preferences() -> void:
	var config := ConfigFile.new()
	config.set_value("graphics", "preset", active_preset)
	config.set_value("graphics", "target_fps", target_fps)
	config.set_value("diagnostics", "frame_time_overlay", diagnostics_enabled)
	config.save(SETTINGS_PATH)


func apply_preset(preset_id: String, save: bool = true) -> bool:
	if not PRESETS.has(preset_id):
		return false
	active_preset = preset_id
	var preset: Dictionary = PRESETS[preset_id]
	var viewport := get_tree().root
	var scale_value: float = float(preset["scale"])
	# Android uses Godot's Mobile renderer. FSR1 is Forward+-only.
	# Use the supported bilinear path instead of triggering a silent fallback.
	viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	viewport.scaling_3d_scale = scale_value
	Engine.max_fps = target_fps
	apply_to_scene(get_tree().root)
	if save:
		_save_preferences()
	return true


func set_target_fps(value: int) -> void:
	target_fps = 30 if value <= 30 else 60
	Engine.max_fps = target_fps
	_save_preferences()


func set_diagnostics_enabled(value: bool) -> void:
	diagnostics_enabled = value
	_update_diagnostic_overlay()
	_save_preferences()


func apply_to_scene(root: Node) -> void:
	if root == null:
		return
	var pending: Array[Node] = [root]
	var preset: Dictionary = PRESETS.get(active_preset, PRESETS["balanced"])
	while not pending.is_empty():
		var node: Node = pending.pop_back()
		if node is GPUParticles3D:
			_apply_particle_budget(node as GPUParticles3D, float(preset["particle_scale"]))
		elif node is DirectionalLight3D:
			(node as DirectionalLight3D).shadow_enabled = bool(preset["directional_shadows"])
		for child: Node in node.get_children():
			pending.append(child)


func _apply_particle_budget(particles: GPUParticles3D, ratio: float) -> void:
	if not particles.has_meta("quality_base_particle_amount"):
		particles.set_meta("quality_base_particle_amount", particles.amount)
	var base_amount: int = int(particles.get_meta("quality_base_particle_amount"))
	var desired_amount: int = 0 if base_amount <= 0 else maxi(8, roundi(float(base_amount) * clampf(ratio, 0.1, 1.0)))
	# amount_ratio only changes emission density and does not reduce allocated GPU work.
	# Scaling amount changes the actual workload; selecting a preset may restart each emitter once.
	if particles.amount != desired_amount:
		particles.amount = desired_amount


func _apply_to_current_scene() -> void:
	var current := get_tree().current_scene
	if current != null:
		apply_to_scene(current)


func _on_runtime_node_added(node: Node) -> void:
	var preset: Dictionary = PRESETS.get(active_preset, PRESETS["balanced"])
	if node is GPUParticles3D:
		_apply_particle_budget(node as GPUParticles3D, float(preset["particle_scale"]))
	elif node is DirectionalLight3D:
		(node as DirectionalLight3D).shadow_enabled = bool(preset["directional_shadows"])


func _update_diagnostic_overlay() -> void:
	if diagnostics_enabled:
		if is_instance_valid(_diagnostic_layer):
			_diagnostic_layer.visible = true
			return
		_diagnostic_layer = CanvasLayer.new()
		_diagnostic_layer.name = "PerformanceDiagnostics"
		_diagnostic_layer.layer = 30
		get_tree().root.add_child(_diagnostic_layer)
		_diagnostic_panel = PanelContainer.new()
		_diagnostic_panel.name = "FrameTimePanel"
		_diagnostic_panel.anchor_left = 1.0
		_diagnostic_panel.anchor_top = 0.0
		_diagnostic_panel.anchor_right = 1.0
		_diagnostic_panel.anchor_bottom = 0.0
		_diagnostic_panel.offset_left = -300.0
		_diagnostic_panel.offset_top = 92.0
		_diagnostic_panel.offset_right = -14.0
		_diagnostic_panel.offset_bottom = 145.0
		_diagnostic_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var style := StyleBoxFlat.new()
		style.bg_color = Color(0.015, 0.045, 0.055, 0.78)
		style.border_color = Color(0.20, 0.68, 0.61, 0.8)
		style.set_border_width_all(1)
		style.set_corner_radius_all(9)
		style.set_content_margin_all(7)
		_diagnostic_panel.add_theme_stylebox_override("panel", style)
		_diagnostic_layer.add_child(_diagnostic_panel)
		_diagnostic_label = Label.new()
		_diagnostic_label.name = "FrameTimeReadout"
		_diagnostic_label.add_theme_font_size_override("font_size", 11)
		_diagnostic_label.add_theme_color_override("font_color", Color(0.80, 0.97, 0.91))
		_diagnostic_panel.add_child(_diagnostic_label)
		_update_diagnostic_text()
	else:
		if is_instance_valid(_diagnostic_layer):
			_diagnostic_layer.queue_free()
		_diagnostic_layer = null
		_diagnostic_panel = null
		_diagnostic_label = null


func _update_diagnostic_text() -> void:
	if not is_instance_valid(_diagnostic_label) or _frame_samples.is_empty():
		return
	var sorted_samples: Array[float] = _frame_samples.duplicate()
	sorted_samples.sort()
	var total: float = 0.0
	for sample: float in sorted_samples:
		total += sample
	var average_ms: float = total / float(sorted_samples.size()) * 1000.0
	var percentile_index: int = clampi(int(ceil(float(sorted_samples.size()) * 0.95)) - 1, 0, sorted_samples.size() - 1)
	var p95_ms: float = sorted_samples[percentile_index] * 1000.0
	var estimated_fps: float = 1000.0 / maxf(0.1, average_ms)
	var preset_name: String = str(GameLocale.call("t", "quality_" + active_preset))
	_diagnostic_label.text = "FPS %.0f  |  AVG %.1f ms  |  P95 %.1f ms  |  %s" % [estimated_fps, average_ms, p95_ms, preset_name]
'''

def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor, found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    if not MANAGER.exists() or MANAGER.read_text(encoding="utf-8") != MANAGER_SOURCE:
        MANAGER.write_text(MANAGER_SOURCE, encoding="utf-8")

    project = PROJECT.read_text(encoding="utf-8")
    project = replace_once(
        project,
        'SaveManager="*res://scripts/systems/save_manager.gd"\n',
        'SaveManager="*res://scripts/systems/save_manager.gd"\nGameQualityManager="*res://scripts/systems/game_quality_manager.gd"\n',
        "GameQualityManager autoload",
    )
    PROJECT.write_text(project, encoding="utf-8")

    locale = LOCALE.read_text(encoding="utf-8")
    locale = replace_once(
        locale,
        '"settings_title": "إعدادات اللعب", "sensitivity": "حساسية الكاميرا", "vibration": "الاهتزاز",',
        '"settings_title": "إعدادات اللعب", "sensitivity": "حساسية الكاميرا", "vibration": "الاهتزاز", "graphics_quality": "جودة الرسوميات", "quality_performance": "الأداء", "quality_balanced": "متوازن", "quality_high": "مرتفع", "frame_limit": "حد الإطارات", "performance_monitor": "مراقبة الأداء وزمن الإطار",',
        "Arabic quality labels",
    )
    locale = replace_once(
        locale,
        '"settings_title": "Game Settings", "sensitivity": "Camera sensitivity", "vibration": "Vibration",',
        '"settings_title": "Game Settings", "sensitivity": "Camera Sensitivity", "vibration": "Vibration", "graphics_quality": "Graphics Quality", "quality_performance": "Performance", "quality_balanced": "Balanced", "quality_high": "High", "frame_limit": "Frame Limit", "performance_monitor": "Frame-time Monitor",',
        "English quality labels",
    )
    LOCALE.write_text(locale, encoding="utf-8")

    menu = MENU.read_text(encoding="utf-8")
    menu = replace_once(
        menu,
        '\t_build_3d_backdrop()\n\t_build_menu()\n',
        '\t_build_3d_backdrop()\n\t_build_menu()\n\tGameQualityManager.apply_to_scene(self)\n',
        "main-menu quality application",
    )
    menu = replace_once(
        menu,
        '\tsettings_popup.size = Vector2i(480, 280)\n',
        '\tsettings_popup.size = Vector2i(520, 460)\n',
        "quality settings popup size",
    )
    quality_controls = '''\tvar quality_label := Label.new()
\tquality_label.text = GameLocale.t("graphics_quality")
\tcolumn.add_child(quality_label)
\tvar quality_options := OptionButton.new()
\tquality_options.custom_minimum_size = Vector2(400, 42)
\tquality_options.add_item(GameLocale.t("quality_performance"), 0)
\tquality_options.add_item(GameLocale.t("quality_balanced"), 1)
\tquality_options.add_item(GameLocale.t("quality_high"), 2)
\tvar quality_ids: Array[String] = ["performance", "balanced", "high"]
\tquality_options.selected = quality_ids.find(GameQualityManager.active_preset)
\tquality_options.item_selected.connect(func(index: int) -> void:
\t\tif index >= 0 and index < quality_ids.size():
\t\t\tGameQualityManager.apply_preset(quality_ids[index])
\t)
\tcolumn.add_child(quality_options)
\tvar frame_limit_label := Label.new()
\tframe_limit_label.text = GameLocale.t("frame_limit")
\tcolumn.add_child(frame_limit_label)
\tvar frame_limit := OptionButton.new()
\tframe_limit.add_item("60 FPS", 60)
\tframe_limit.add_item("30 FPS", 30)
\tframe_limit.selected = 0 if GameQualityManager.target_fps == 60 else 1
\tframe_limit.item_selected.connect(func(index: int) -> void:
\t\tGameQualityManager.set_target_fps(int(frame_limit.get_item_id(index)))
\t)
\tcolumn.add_child(frame_limit)
\tvar frame_monitor := CheckButton.new()
\tframe_monitor.text = GameLocale.t("performance_monitor")
\tframe_monitor.button_pressed = GameQualityManager.diagnostics_enabled
\tframe_monitor.toggled.connect(func(value: bool) -> void:
\t\tGameQualityManager.set_diagnostics_enabled(value)
\t)
\tcolumn.add_child(frame_monitor)
'''
    menu = replace_once(
        menu,
        '\tvibration.toggled.connect(func(value: bool) -> void: GameLocale.set_vibration_enabled(value))\n\tcolumn.add_child(vibration)\n',
        '\tvibration.toggled.connect(func(value: bool) -> void: GameLocale.set_vibration_enabled(value))\n\tcolumn.add_child(vibration)\n' + quality_controls,
        "quality control insertion",
    )
    MENU.write_text(menu, encoding="utf-8")

    world = WORLD.read_text(encoding="utf-8")
    world = replace_once(
        world,
        '\t_spawn_hud()\n\t_start_autosave()\n',
        '\t_spawn_hud()\n\tGameQualityManager.apply_to_scene(self)\n\t_start_autosave()\n',
        "world quality application",
    )
    world = replace_once(
        world,
        '\tember_scar_region.build(player, ember_scar_boss_defeated, bool(opened_chests.get("EmberCoreCache", false)), discovered_landmarks, collected_resources)\n\tprint("REGION_LAZY_BUILD_OK: EmberScar")',
        '\tember_scar_region.build(player, ember_scar_boss_defeated, bool(opened_chests.get("EmberCoreCache", false)), discovered_landmarks, collected_resources)\n\tGameQualityManager.apply_to_scene(ember_scar_region)\n\tprint("REGION_LAZY_BUILD_OK: EmberScar")',
        "Ember lazy-build quality application",
    )
    world = replace_once(
        world,
        '\tfrostveil_region.build(player, frostveil_boss_defeated, bool(opened_chests.get("FrostheartCache", false)), discovered_landmarks, collected_resources)\n\tprint("REGION_LAZY_BUILD_OK: Frostveil")',
        '\tfrostveil_region.build(player, frostveil_boss_defeated, bool(opened_chests.get("FrostheartCache", false)), discovered_landmarks, collected_resources)\n\tGameQualityManager.apply_to_scene(frostveil_region)\n\tprint("REGION_LAZY_BUILD_OK: Frostveil")',
        "Frostveil lazy-build quality application",
    )
    world = replace_once(
        world,
        '\tdrowned_mire_region.call("build", player, drowned_mire_boss_defeated, bool(opened_chests.get("MireheartCache", false)), discovered_landmarks, collected_resources)\n\tprint("REGION_LAZY_BUILD_OK: DrownedMire")',
        '\tdrowned_mire_region.call("build", player, drowned_mire_boss_defeated, bool(opened_chests.get("MireheartCache", false)), discovered_landmarks, collected_resources)\n\tGameQualityManager.apply_to_scene(drowned_mire_region)\n\tprint("REGION_LAZY_BUILD_OK: DrownedMire")',
        "Drowned Mire lazy-build quality application",
    )
    world = replace_once(
        world,
        '\thollow_citadel_region.call("build", player, hollow_citadel_boss_defeated, bool(opened_chests.get("RiftglassCache", false)), discovered_landmarks, collected_resources)\n\tprint("REGION_LAZY_BUILD_OK: HollowCitadel")',
        '\thollow_citadel_region.call("build", player, hollow_citadel_boss_defeated, bool(opened_chests.get("RiftglassCache", false)), discovered_landmarks, collected_resources)\n\tGameQualityManager.apply_to_scene(hollow_citadel_region)\n\tprint("REGION_LAZY_BUILD_OK: HollowCitadel")',
        "Hollow Citadel lazy-build quality application",
    )
    WORLD.write_text(world, encoding="utf-8")

    if 'GameQualityManager="*res://scripts/systems/game_quality_manager.gd"' not in PROJECT.read_text(encoding="utf-8"):
        raise SystemExit("GameQualityManager autoload was not registered.")
    if 'GameQualityManager.set_target_fps(int(frame_limit.get_item_id(index)))' not in MENU.read_text(encoding="utf-8"):
        raise SystemExit("Frame-limit setting was not connected.")
    print("MOBILE_GRAPHICS_PRESETS_FRAME_LIMIT_AND_DIAGNOSTICS_APPLIED")


if __name__ == "__main__":
    main()
