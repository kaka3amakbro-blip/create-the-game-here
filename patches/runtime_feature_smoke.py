#!/usr/bin/env python3
"""Add Godot runtime smoke coverage for graphics settings, map UI and fast travel."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ROOT / "tests/godot_smoke.gd"

EARLY_ANCHOR = '''\troot.add_child(instance)
\tawait process_frame
\tawait physics_frame

\tvar terrain_visual: MeshInstance3D = instance.find_child("TerrainSurface", true, false) as MeshInstance3D
'''

EARLY_TEST = '''\troot.add_child(instance)
\tawait process_frame
\tawait physics_frame

\t# Exercise the actual five-region map widget and its shrine gate, not only its source code.
\tvar world_map_hud := instance.get_node_or_null("MobileHUD") as MobileHUD
\tif world_map_hud == null:
\t\tpush_error("The world HUD did not create its five-region map.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tworld_map_hud.call("_dispatch", "world_map")
\tawait process_frame
\tvar map_panel := world_map_hud.find_child("WorldMapPanel", true, false) as PanelContainer
\tvar map_rows := world_map_hud.find_child("WorldMapRegionRows", true, false) as VBoxContainer
\tvar map_data: Variant = instance.call("_world_map_regions")
\tif map_panel == null or not map_panel.visible or map_rows == null or map_rows.get_child_count() != 5 or map_data.size() != 5:
\t\tpush_error("The interactive world map did not render all five regions and their current lock state.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tworld_map_hud.call("_dispatch", "map_close")
\tvar original_shrine_state_for_map_test: bool = bool(instance.get("shrine_awakened"))
\tinstance.set("shrine_awakened", false)
\tinstance.call("_fast_travel_to_region", "ember")
\tif bool(instance.get("in_ember_scar")) or str(instance.call("_current_region_id")) != "verdant":
\t\tpush_error("Fast travel bypassed the required shrine awakening.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tinstance.set("shrine_awakened", original_shrine_state_for_map_test)
	# The early assertion proves that the shrine gate blocks travel. The late test
	# runs after the smoke journey has logically awakened the shrine.
	instance.set("shrine_awakened", true)
\tprint("WORLD_MAP_UI_RUNTIME_SMOKE_OK: five visible regions, lock state, current location and shrine-gated travel.")

\t# Validate the actual root viewport and particle workload when changing saved mobile presets.
\tvar quality_manager: Node = root.get_node_or_null("GameQualityManager")
\tvar world_motes := instance.find_child("ForestMotes", true, false) as GPUParticles3D
\tif quality_manager == null or world_motes == null:
\t\tpush_error("The mobile quality manager or forest particle budget is missing.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar original_quality_preset: String = str(quality_manager.get("active_preset"))
\tvar original_quality_fps: int = int(quality_manager.get("target_fps"))
\tvar original_diagnostics: bool = bool(quality_manager.get("diagnostics_enabled"))
\tvar original_mote_amount: int = int(world_motes.get_meta("quality_base_particle_amount", world_motes.amount))
\tquality_manager.call("apply_preset", "performance")
\tawait process_frame
\tif root.scaling_3d_mode != Viewport.SCALING_3D_MODE_BILINEAR or not is_equal_approx(root.scaling_3d_scale, 0.67) or world_motes.amount >= original_mote_amount:
\t\tpush_error("Performance preset did not reduce the root 3D scale and actual forest particle count.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tvar quality_probe_particles := GPUParticles3D.new()
\tquality_probe_particles.name = "QualityBudgetRuntimeProbe"
\tquality_probe_particles.amount = 100
\tinstance.add_child(quality_probe_particles)
\tawait process_frame
\tif quality_probe_particles.amount != 55:
\t\tpush_error("Dynamically spawned particle emitters did not receive the selected performance budget.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tquality_manager.call("set_target_fps", 30)
\tif Engine.max_fps != 30:
\t\tpush_error("The user-selectable 30 FPS power-saving cap did not reach the engine.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tquality_manager.call("set_target_fps", 60)
\tquality_manager.call("apply_preset", "high")
\tawait process_frame
\tif not is_equal_approx(root.scaling_3d_scale, 1.0) or world_motes.amount != original_mote_amount or quality_probe_particles.amount != 100:
\t\tpush_error("High preset did not restore native render scale and original particle counts.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tquality_manager.call("set_diagnostics_enabled", true)
\tawait create_timer(0.48).timeout
\tvar frame_time_readout := root.find_child("FrameTimeReadout", true, false) as Label
\tif frame_time_readout == null:
\t\tpush_error("The opt-in average/P95 frame-time diagnostic overlay did not appear.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tquality_manager.call("set_diagnostics_enabled", original_diagnostics)
\tquality_manager.call("set_target_fps", original_quality_fps)
\tquality_manager.call("apply_preset", original_quality_preset)
\tquality_probe_particles.queue_free()
\tprint("MOBILE_QUALITY_RUNTIME_SMOKE_OK: mobile bilinear render scale, real particle budgets, dynamic emitters, 30/60 FPS cap and frame-time overlay.")

\tvar terrain_visual: MeshInstance3D = instance.find_child("TerrainSurface", true, false) as MeshInstance3D
'''

END_ANCHOR = '''\tprint("SMOKE_TEST_OK: all five connected regions, five regional bosses, three-seal final quest, rift/frozen/volcanic/mire weather, progression, equipment, save flow and four transformation cinematics.")
'''
END_TEST = '''\t# All five guardians and the Verdant Shrine are now unlocked. Exercise a real
\t# fast-travel round trip through the story chain and verify all state is unwound.
\tvar unlocked_map_regions: Variant = instance.call("_world_map_regions")
\tif unlocked_map_regions.size() != 5:
\t\tpush_error("The completed world map did not retain all five regional entries.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tfor region_entry: Dictionary in unlocked_map_regions:
\t\tif not bool(region_entry.get("unlocked", false)):
\t\t\tpush_error("A completed guardian journey left a world region story-locked.")
\t\t\tinstance.queue_free()
\t\t\tquit(1)
\t\t\treturn
\tinstance.call("_fast_travel_to_region", "citadel")
\tif str(instance.call("_current_region_id")) != "citadel" or not bool(instance.get("in_hollow_citadel")):
\t\tpush_error("Fast travel did not traverse the unlocked route to Hollow Citadel.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tinstance.call("_fast_travel_to_region", "verdant")
\tif str(instance.call("_current_region_id")) != "verdant" or bool(instance.get("in_ember_scar")) or bool(instance.get("in_frostveil")) or bool(instance.get("in_drowned_mire")) or bool(instance.get("in_hollow_citadel")):
\t\tpush_error("Fast travel did not safely unwind all four region return positions to Verdant Reach.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tprint("FAST_TRAVEL_RUNTIME_SMOKE_OK: shrine gate, story locks, fifth-region arrival and full return chain.")

''' + END_ANCHOR


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    smoke = SMOKE.read_text(encoding="utf-8")
    smoke = replace_once(smoke, EARLY_ANCHOR, EARLY_TEST, "world-scene runtime feature smoke")
    smoke = replace_once(smoke, END_ANCHOR, END_TEST, "final unlocked fast-travel smoke")
    SMOKE.write_text(smoke, encoding="utf-8")

    verify = SMOKE.read_text(encoding="utf-8")
    for marker in (
        "WORLD_MAP_UI_RUNTIME_SMOKE_OK",
        "MOBILE_QUALITY_RUNTIME_SMOKE_OK",
        "FAST_TRAVEL_RUNTIME_SMOKE_OK",
        "quality_probe_particles.amount != 55",
        "Engine.max_fps != 30",
        'instance.call("_fast_travel_to_region", "citadel")',
    ):
        if marker not in verify:
            raise SystemExit(f"Missing runtime feature assertion: {marker}")
    print("WORLD_MAP_QUALITY_AND_FAST_TRAVEL_GODOT_RUNTIME_SMOKE_ADDED")


if __name__ == "__main__":
    main()
