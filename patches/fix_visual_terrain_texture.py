"""Keep procedural terrain pixel generation inside its mobile texture bounds."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "scripts/world/verdant_reach.gd"


def main() -> None:
    source = WORLD.read_text(encoding="utf-8")
    old = "\tfor y in range(256):\n\t\tfor x in range(256):"
    new = "\tfor y in range(128):\n\t\tfor x in range(128):"
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one terrain texture loop anchor; found {count}.")
    source = source.replace(old, new, 1)
    WORLD.write_text(source, encoding="utf-8")
    print("TERRAIN_TEXTURE_BOUNDS_FIX_OK")


if __name__ == "__main__":
    main()
