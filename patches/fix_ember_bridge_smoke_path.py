"""Align Ember smoke-test node paths with the actual bridge collision node."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(source: str, old: str, new: str, label: str) -> str:
    if new in source:
        return source
    if source.count(old) != 1:
        raise SystemExit(f"Expected one {label} anchor; found {source.count(old)}.")
    return source.replace(old, new, 1)


def main() -> None:
    smoke_path = ROOT / "tests/godot_smoke.gd"
    smoke = smoke_path.read_text(encoding="utf-8")
    smoke = replace_once(
        smoke,
        'ember_region.get_node_or_null("MoltenRiverBridge/BridgeDeckCollision")',
        'ember_region.get_node_or_null("MoltenRiverBridge/BridgeWalkableCollision")',
        "actual Ember bridge collision node path",
    )
    smoke_path.write_text(smoke, encoding="utf-8")

    test_path = ROOT / "tests/test_ember_scar_region.py"
    test_source = test_path.read_text(encoding="utf-8")
    anchor = '        self.assertIn("EMBER_BOSS_REWARD_SMOKE_OK", smoke)' + "\n"
    addition = (
        anchor
        + "        self.assertIn('get_node_or_null(\"MoltenRiverBridge/BridgeWalkableCollision\")', smoke)\n"
        + '        self.assertNotIn("MoltenRiverBridge/BridgeDeckCollision", smoke)\n'
    )
    test_source = replace_once(test_source, anchor, addition, "Ember bridge path regression")
    test_path.write_text(test_source, encoding="utf-8")
    print("EMBER_BRIDGE_COLLISION_SMOKE_PATH_FIXED")


if __name__ == "__main__":
    main()
