"""Ensure the forest atmosphere particle system is actually instantiated."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "scripts/world/verdant_reach.gd"


def main() -> None:
    source = WORLD.read_text(encoding="utf-8")
    old = "\t_spawn_forest_understory(rng)\n\t_spawn_river_bank_stones(rng)\n"
    new = old + "\t_spawn_forest_motes()\n"
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one forest visual assembly anchor; found {count}.")
    source = source.replace(old, new, 1)
    WORLD.write_text(source, encoding="utf-8")
    print("FOREST_MOTES_INSTANTIATION_FIX_OK")


if __name__ == "__main__":
    main()
