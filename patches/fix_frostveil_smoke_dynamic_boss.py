"""Use explicit Vector3 typing and dynamic service access in Frostveil smoke checks."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    smoke_path = ROOT / "tests/godot_smoke.gd"
    smoke = smoke_path.read_text(encoding="utf-8")
    smoke = replace_once(
        smoke,
        "var player_position_before_locked_gate := player.global_position",
        "var player_position_before_locked_gate: Vector3 = player.global_position",
        "locked Frost gate player-position type",
    )
    smoke = replace_once(
        smoke,
        'var frost_region := instance.get_node_or_null("FrostveilRegion") as FrostveilRegion\n',
        'var frost_region := instance.get_node_or_null("FrostveilRegion") as FrostveilRegion\n'
        '\tvar frost_boss: Variant = null\n'
        '\tif frost_region != null:\n'
        '\t\tfrost_boss = frost_region.get("boss")\n',
        "dynamic Frostveil boss reference",
    )
    misplaced_block = (
        "var frost_boss: Variant = null\n"
        "if frost_region != null:\n"
        "\tfrost_boss = frost_region.get(\"boss\")\n"
    )
    smoke = smoke.replace(misplaced_block, "", 1)
    smoke = smoke.replace("frost_region.boss", "frost_boss")
    if "frost_region.boss" in smoke:
        raise SystemExit("A statically typed Frostveil boss member reference remains in the smoke test.")
    smoke = replace_once(
        smoke,
        "var frost_save: Dictionary = SaveManager.load_game()",
        'var frost_save: Dictionary = save_manager.call("load_game")',
        "dynamic SaveManager access in Frostveil save verification",
    )
    smoke_path.write_text(smoke, encoding="utf-8")

    test_path = ROOT / "tests/test_frostveil_region.py"
    test_source = test_path.read_text(encoding="utf-8")
    anchor = '        self.assertIn("LOCKED_FROST_GATE_SMOKE_OK", smoke)\n'
    additions = (
        anchor
        + '        self.assertIn("var player_position_before_locked_gate: Vector3 =", smoke)\n'
        + '        self.assertIn("var frost_boss: Variant = null", smoke)\n'
        + '        self.assertNotIn("frost_region.boss", smoke)\n'
        + "        self.assertIn('save_manager.call(\"load_game\")', smoke)\n"
        + '        self.assertNotIn("SaveManager.load_game()", smoke)\n'
    )
    test_source = replace_once(test_source, anchor, additions, "Frostveil dynamic service regression")
    test_path.write_text(test_source, encoding="utf-8")
    print("FROSTVEIL_SMOKE_DYNAMIC_BOSS_AND_SAVE_REFERENCE_FIXED")


if __name__ == "__main__":
    main()
