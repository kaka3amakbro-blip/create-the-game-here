#!/usr/bin/env python3
"""Build the lazy Ember Scar shell on first entry and when restoring an Ember save."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "scripts/world/verdant_reach.gd"
HELPER_NAME = "_build_ember_scar_for_first_entry"
HELPER = '''func _build_ember_scar_for_first_entry() -> bool:
	if not is_instance_valid(ember_scar_region):
		ember_scar_region = EmberScarRegion.new()
		ember_scar_region.name = "EmberScarRegion"
		ember_scar_region.position = Vector3(190.0, 0.0, 0.0)
		add_child(ember_scar_region)
	if not ember_scar_region.built:
		ember_scar_region.build(
			player,
			ember_scar_boss_defeated,
			bool(opened_chests.get("EmberCoreCache", false)),
			discovered_landmarks,
			collected_resources
		)
	var enemy_callback := Callable(self, "_on_ember_enemy_defeated")
	var health_callback := Callable(self, "_on_ember_boss_health_changed")
	var phase_callback := Callable(self, "_on_ember_boss_phase_changed")
	var defeated_callback := Callable(self, "_on_ember_boss_defeated")
	if not ember_scar_region.enemy_defeated.is_connected(enemy_callback):
		ember_scar_region.enemy_defeated.connect(enemy_callback)
	if not ember_scar_region.boss_health_changed.is_connected(health_callback):
		ember_scar_region.boss_health_changed.connect(health_callback)
	if not ember_scar_region.boss_phase_changed.is_connected(phase_callback):
		ember_scar_region.boss_phase_changed.connect(phase_callback)
	if not ember_scar_region.boss_defeated.is_connected(defeated_callback):
		ember_scar_region.boss_defeated.connect(defeated_callback)
	if is_instance_valid(ember_scar_region.boss):
		_on_ember_boss_health_changed(ember_scar_region.boss.health, ember_scar_region.boss.max_health)
	return ember_scar_region.built

'''


def function_bounds(source: str, signature: str) -> tuple[int, int]:
    marker = f"func {signature}"
    start = source.find(marker)
    if start < 0:
        raise SystemExit(f"Missing {marker} in {WORLD}.")
    match = re.search(r"(?m)^func ", source[start + len(marker):])
    end = start + len(marker) + match.start() if match else len(source)
    return start, end


def replace_or_insert_helper(source: str) -> str:
    marker = f"func {HELPER_NAME}() -> bool:"
    if marker in source:
        start, end = function_bounds(source, f"{HELPER_NAME}() -> bool:")
        return source[:start] + HELPER + source[end:]
    entry_start, _ = function_bounds(source, "_enter_ember_scar() -> void:")
    return source[:entry_start] + HELPER + source[entry_start:]


def main() -> None:
    source = WORLD.read_text(encoding="utf-8")
    source = replace_or_insert_helper(source)

    entry_start, entry_end = function_bounds(source, "_enter_ember_scar() -> void:")
    entry = source[entry_start:entry_end]

    # A null/unbuilt lazy shell is not a reason to refuse the gate; build it first.
    guard_pattern = re.compile(
        r"(?m)^\tif (?=[^\n]*\bin_ember_scar\b)[^\n]*:\n\t\treturn\n"
    )
    guards = list(guard_pattern.finditer(entry))
    if not guards:
        raise SystemExit("Could not find the Ember re-entry guard to preserve.")
    first_guard = guards[0]
    entry = entry[:first_guard.start()] + "\tif in_ember_scar:\n\t\treturn\n" + entry[first_guard.end():]

    ensure_call = (
        f"\tif not {HELPER_NAME}():\n"
        '\t\tpush_error("Ember Scar could not build its region on first entry.")\n'
        "\t\treturn\n"
    )
    if ensure_call not in entry:
        anchor = "\tember_scar_return_position = player.global_position\n"
        if entry.count(anchor) != 1:
            raise SystemExit("Could not locate Ember entry transition anchor.")
        entry = entry.replace(anchor, ensure_call + anchor, 1)
    source = source[:entry_start] + entry + source[entry_end:]

    # Also build before enabling Ember Scar when a save resumes inside that region.
    spawn_start, spawn_end = function_bounds(source, "_spawn_ember_scar(saved_quests: Dictionary = {}) -> void:")
    spawn = source[spawn_start:spawn_end]
    restore_block = (
        "\tif in_ember_scar:\n"
        f"\t\tif {HELPER_NAME}():\n"
        "\t\t\tember_scar_region.set_active(true)\n"
    )
    restore_pattern = re.compile(
        r"(?m)^\tif in_ember_scar:\n\t\t(?:if [^\n]+:\n)?\t\t\tember_scar_region\.set_active\(true\)\n"
    )
    if restore_block not in spawn:
        if restore_pattern.search(spawn):
            spawn = restore_pattern.sub(restore_block, spawn, count=1)
        else:
            anchor = "\tif in_ember_scar and world_atmosphere != null:\n"
            if spawn.count(anchor) != 1:
                raise SystemExit("Could not locate Ember save-restore insertion point.")
            spawn = spawn.replace(anchor, restore_block + anchor, 1)
        source = source[:spawn_start] + spawn + source[spawn_end:]

    WORLD.write_text(source, encoding="utf-8")
    updated = WORLD.read_text(encoding="utf-8")
    entry_start, entry_end = function_bounds(updated, "_enter_ember_scar() -> void:")
    entry = updated[entry_start:entry_end]
    spawn_start, spawn_end = function_bounds(updated, "_spawn_ember_scar(saved_quests: Dictionary = {}) -> void:")
    spawn = updated[spawn_start:spawn_end]
    if updated.count(f"func {HELPER_NAME}() -> bool:") != 1:
        raise SystemExit("Expected exactly one lazy Ember builder.")
    if entry.count(f"{HELPER_NAME}()") != 1 or "ember_scar_return_position = player.global_position" not in entry:
        raise SystemExit("Ember first-entry build call did not verify.")
    if "ember_scar_region.build(" not in updated or "return ember_scar_region.built" not in updated:
        raise SystemExit("Ember lazy builder does not build and verify the region.")
    if restore_block not in spawn:
        raise SystemExit("Ember save-restore path does not rebuild and activate the region.")
    print("EMBER_SCAR_FIRST_ENTRY_AND_SAVE_RESTORE_BUILD_READY")


if __name__ == "__main__":
    main()
