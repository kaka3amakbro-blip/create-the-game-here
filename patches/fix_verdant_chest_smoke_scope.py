"""Keep Verdant's chest smoke test scoped to Verdant chests after adding Ember loot."""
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
    tab = "\t"
    old = (
        tab * 2 + "elif interactable is VerdantTreasureChest:" + "\n"
        + tab * 3 + "treasure_chests.append(interactable as VerdantTreasureChest)" + "\n"
    )
    new = (
        tab * 2 + "elif interactable is VerdantTreasureChest:" + "\n"
        + tab * 3 + "var treasure_chest := interactable as VerdantTreasureChest" + "\n"
        + tab * 3 + 'if treasure_chest.name in ["RuinsTreasureChest_A", "RuinsTreasureChest_B", "RootVaultRelicChest"]:' + "\n"
        + tab * 4 + "treasure_chests.append(treasure_chest)" + "\n"
    )
    smoke = replace_once(smoke, old, new, "Verdant-only treasure chest collection")
    smoke_path.write_text(smoke, encoding="utf-8")

    ember_test_path = ROOT / "tests/test_ember_scar_region.py"
    ember_test = ember_test_path.read_text(encoding="utf-8")
    check_anchor = '        self.assertIn("EMBER_BOSS_REWARD_SMOKE_OK", smoke)' + "\n"
    check_add = (
        check_anchor
        + '        self.assertIn(\'treasure_chest.name in ["RuinsTreasureChest_A", "RuinsTreasureChest_B", "RootVaultRelicChest"]\', smoke)' + "\n"
        + '        self.assertIn("treasure_chests.size() != 3", smoke)' + "\n"
    )
    ember_test = replace_once(ember_test, check_anchor, check_add, "Ember regression for separate region loot")
    ember_test_path.write_text(ember_test, encoding="utf-8")
    print("VERDANT_CHEST_SMOKE_SCOPED_TO_ORIGINAL_REGION")


if __name__ == "__main__":
    main()
