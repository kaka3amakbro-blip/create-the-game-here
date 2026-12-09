#!/usr/bin/env python3
"""Make the Ember lazy-load runtime smoke test actually enter through its gate."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "scripts/world/verdant_reach.gd"
SMOKE = ROOT / "tests/godot_smoke.gd"

ENTRY_MARKER = 'func _enter_ember_scar() -> void:'
BUILDER_MARKER = 'func _ensure_ember_scar_built() -> void:'
ASSERTION = (
    '\tif not ember_region.built:\n'
    '\t\tpush_error("Ember Scar was not built after its gate was entered.")\n'
)
ENTRY_CALL = (
    '\tinstance.set("region_completed", true)\n'
    '\tinstance.call("_enter_ember_scar")\n'
)


def function_body(source: str, marker: str) -> str:
    start = source.find(marker)
    if start < 0:
        raise SystemExit(f"Missing required game function: {marker}")
    end = source.find("\nfunc ", start + len(marker))
    return source[start:] if end < 0 else source[start:end]


def main() -> None:
    world = WORLD.read_text(encoding="utf-8")
    builder = function_body(world, BUILDER_MARKER)
    entry = function_body(world, ENTRY_MARKER)
    spawn = function_body(world, 'func _spawn_ember_scar(saved_quests: Dictionary = {}) -> void:')

    if "ember_scar_region.build(" not in builder:
        raise SystemExit("Ember lazy-load builder does not build its region.")
    if "_ensure_ember_scar_built()" not in entry:
        raise SystemExit("Ember entry path does not invoke its lazy-load builder.")
    if "if in_ember_scar:" not in spawn or "_ensure_ember_scar_built()" not in spawn:
        raise SystemExit("Ember save-restore path does not rebuild the saved region.")

    smoke = SMOKE.read_text(encoding="utf-8")
    count = smoke.count(ASSERTION)
    if count != 1:
        raise SystemExit(f"Expected exactly one Ember first-entry assertion, found {count}.")
    assertion_index = smoke.find(ASSERTION)
    if assertion_index < 0:
        raise SystemExit("Ember first-entry assertion was not found.")
    if ENTRY_CALL not in smoke[:assertion_index]:
        smoke = smoke.replace(ASSERTION, ENTRY_CALL + ASSERTION, 1)
        SMOKE.write_text(smoke, encoding="utf-8")

    smoke = SMOKE.read_text(encoding="utf-8")
    call_index = smoke.find('instance.call("_enter_ember_scar")')
    assertion_index = smoke.find(ASSERTION)
    if call_index < 0 or assertion_index < 0 or call_index > assertion_index:
        raise SystemExit("Ember runtime smoke does not enter the gate before asserting the lazy build.")
    if 'instance.set("region_completed", true)' not in smoke[:assertion_index]:
        raise SystemExit("Ember runtime smoke does not unlock the gate before entering.")
    print("EMBER_LAZY_GATE_RUNTIME_SMOKE_FIXED_AND_VERIFIED")


if __name__ == "__main__":
    main()
